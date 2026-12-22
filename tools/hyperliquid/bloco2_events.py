"""Bloco 2, etapa A — reversão depois de choques de preço (SOMENTE LEITURA, gratuito, só POST /info).

Plano: maelstrom-docs/plans/2026-12-22-hyperliquid-bloco2-pos-cascata.md (critério pré-registrado).

    python3 -m tools.hyperliquid.bloco2_events a0          # 0 consultas: cache local
    python3 -m tools.hyperliquid.bloco2_events collect --pilot
    python3 -m tools.hyperliquid.bloco2_events collect
    python3 -m tools.hyperliquid.bloco2_events analyze     # offline

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá).
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import ProbeClient, _num
from tools.hyperliquid.gate2_backtest import SLIP_BPS, TAKER_BPS
from tools.hyperliquid.gate_v5b import CACHE, PIT_CACHE, as_of_rows, forward_rows, load_cache
from tools.hyperliquid.shadow_select import MIN_ACTIVE_MONTHS, consistency

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
N_COINS = 10
N_CANDLES = 5_000
SIGMA_HOURS = 720            # 30 dias de retornos horários anteriores
SHOCK_K = 3.0
COOLDOWN_H = 6
FUNDING_H = 8
FUNDING_DECILE = 0.10
HORIZONS = (1, 4, 24)        # 1 h é diagnóstico extra; 24 h é a saída principal; 4 h a secundária
MAIN_H = 24
COST_BPS = {s: 2 * (TAKER_BPS + SLIP_BPS[s]) for s in ("base", "pess")}   # 39 / 109 bps ida e volta
MIN_EVENTS = 30
CI_FLOOR = -0.0010           # limite inferior do IC 95% acima de −10 bps
MAX_SHARE = 0.40             # um único dia ou moeda não pode explicar > 40% do resultado
BOOT_N = 5_000
SEED = 20261222
MAX_WEIGHT_PER_MINUTE = 600
MIN_PAUSE = 1.0
FUNDING_PAGE = 500
A0_MIN_GROUP = 20
OUT_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-bloco2-stage-a")
BTC_1D = Path("maelstrom-docs/raw/processed/2026-12-21-hyperliquid-gate-v5b/btc-candles-1d.json")


def _ym(ms: float) -> str:
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m")


def _next_ym(ym: str) -> str:
    y, m = int(ym[:4]), int(ym[5:7])
    return f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"


# ----------------------------------------------------------------------------- A0 (cache local, 0 consultas)

def volatile_group(cache: dict[str, Any], cutoff_ym: str) -> list[str]:
    """Definição fixada no plano: ≥ 12 meses até o corte, reprovada na consistência, terço de maior desvio."""
    failed: list[tuple[float, str]] = []
    for a in sorted(cache):
        perp = cache[a]
        if not perp:
            continue
        rows = as_of_rows(perp, cutoff_ym)
        if len(rows) < MIN_ACTIVE_MONTHS:
            continue
        c = consistency(rows)
        if not c["passed"]:
            failed.append((c["stdev_month_ret"], a))
    failed.sort(reverse=True)
    return [a for _, a in failed[: len(failed) // 3]]


def btc_monthly(candles: list[dict[str, Any]]) -> dict[str, float]:
    close: dict[str, float] = {}
    for c in sorted(candles, key=lambda c: c["t"]):
        close[_ym(c["t"])] = _num(c["c"])
    months = sorted(close)
    return {m: close[m] / close[p] - 1 for p, m in zip(months, months[1:])}


def run_a0() -> dict[str, Any]:
    """Resultado mediano das voláteis no mês m (grupo definido até m−1) contra o BTC no mês m+1."""
    cache = load_cache(CACHE) | load_cache(PIT_CACHE)
    btc = btc_monthly(json.loads(BTC_1D.read_text(encoding="utf-8"))["candles"])
    months = sorted(btc)
    rows = []
    for prev, m in zip(months, months[1:]):
        nxt = _next_ym(m)
        if nxt not in btc:
            continue
        group = volatile_group(cache, prev)
        rets = [r["ret"] for a in group for r in forward_rows(cache[a], [m])]
        if len(rets) < A0_MIN_GROUP:
            continue
        rows.append({"month": m, "group": len(group), "with_return": len(rets),
                     "group_median_ret": statistics.median(rets), "btc_same": btc[m], "btc_next": btc[nxt]})
    out: dict[str, Any] = {"months": len(rows), "rows": rows}
    if len(rows) >= 3:
        g = [r["group_median_ret"] for r in rows]
        out["corr_next"] = statistics.correlation(g, [r["btc_next"] for r in rows])
        out["corr_same"] = statistics.correlation(g, [r["btc_same"] for r in rows])
        out["contrarian_hit"] = sum((r["group_median_ret"] < 0) == (r["btc_next"] > 0) for r in rows) / len(rows)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "a0.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return {k: v for k, v in out.items() if k != "rows"}


# ----------------------------------------------------------------------------- coleta (A1)

def top_coins(meta_ctxs: Any, n: int = N_COINS) -> list[str]:
    meta, ctxs = meta_ctxs
    vols = [(_num(c.get("dayNtlVlm")), m["name"]) for m, c in zip(meta["universe"], ctxs)
            if not m.get("isDelisted")]
    return [name for _, name in sorted(vols, key=lambda x: (-x[0], x[1]))[:n]]


def collect(pilot: bool) -> dict[str, Any]:
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-bloco2-stage-a/1"
    client = ProbeClient(session, max_info_calls=400, max_weight_per_minute=MAX_WEIGHT_PER_MINUTE, min_pause=MIN_PAUSE)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    coins_path = OUT_DIR / "coins.json"

    def call(payload: dict[str, Any], label: str) -> Any:
        res, err = client.info(payload, label)
        if err or client.rate_limited:
            raise RuntimeError(f"{label}: {err or 'HTTP 429'}")
        return res

    stop = None
    try:
        if coins_path.exists():
            frozen = json.loads(coins_path.read_text(encoding="utf-8"))
        else:
            now = int(time.time() // 3600 * 3600 * 1000)            # fim da janela: última hora cheia
            frozen = {"utc": datetime.now(timezone.utc).isoformat(), "end_ms": now,
                      "coins": top_coins(call({"type": "metaAndAssetCtxs"}, "metaAndAssetCtxs"))}
            coins_path.write_text(json.dumps(frozen, indent=1) + "\n", encoding="utf-8")
        end, start = frozen["end_ms"], frozen["end_ms"] - N_CANDLES * HOUR_MS
        for coin in frozen["coins"][:1] if pilot else frozen["coins"]:
            path = OUT_DIR / f"data-{coin}.json"
            if path.exists():
                continue
            candles = call({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": start,
                                                              "endTime": end}}, f"candles:{coin}")
            funding: list[dict[str, Any]] = []
            cursor = start
            while cursor < end:
                page = call({"type": "fundingHistory", "coin": coin, "startTime": cursor, "endTime": end},
                            f"funding:{coin}")
                funding += page
                if len(page) < FUNDING_PAGE:
                    break
                cursor = int(max(_num(f["time"]) for f in page)) + 1
            path.write_text(json.dumps({"coin": coin, "candles": [[c["t"], c["o"], c["c"]] for c in candles],
                                        "funding": [[f["time"], f["fundingRate"]] for f in funding]},
                                       separators=(",", ":")) + "\n", encoding="utf-8")
    except RuntimeError as exc:
        stop = str(exc)
    statuses = [r["status"] for r in client.request_log]
    run = {"utc": datetime.now(timezone.utc).isoformat(), "pilot": pilot, "calls": client.calls,
           "weight": sum(r["weight_estimate"] for r in client.request_log),
           "status_counts": {str(s): statuses.count(s) for s in set(statuses)}, "stop": stop}
    req_path = OUT_DIR / "requests.json"
    runs = json.loads(req_path.read_text(encoding="utf-8"))["runs"] if req_path.exists() else []
    req_path.write_text(json.dumps({"runs": runs + [run]}, indent=1) + "\n", encoding="utf-8")
    return run


# ----------------------------------------------------------------------------- análise (funções puras)

def shocks(candles: list[tuple[int, float, float]]) -> list[int]:
    """Índices i de velas com |retorno| ≥ 3σ (σ dos 720 retornos anteriores), ignorando choques a < 6 h de outro."""
    rets = [candles[i][2] / candles[i - 1][2] - 1 for i in range(1, len(candles))]   # rets[j] é da vela j+1
    out: list[int] = []
    last = -10**9
    for j in range(SIGMA_HOURS, len(rets)):
        sigma = statistics.pstdev(rets[j - SIGMA_HOURS:j])
        if sigma > 0 and abs(rets[j]) >= SHOCK_K * sigma:
            i = j + 1
            if i - last >= COOLDOWN_H:
                out.append(i)
            last = i
    return out


def funding_extreme(funding: dict[int, float], t_close: int, down: bool) -> bool:
    """Média das 8 h anteriores no decil extremo das médias de 8 h dos 30 dias anteriores, do lado que perdeu
    (queda: comprados pagavam caro = decil de cima; alta: vendidos = decil de baixo)."""
    def m8(t: int) -> float | None:
        vals = [funding[h] for h in range(t - (FUNDING_H - 1) * HOUR_MS, t + 1, HOUR_MS) if h in funding]
        return statistics.mean(vals) if len(vals) == FUNDING_H else None
    now = m8(t_close)
    hist = [v for v in (m8(t_close - k * HOUR_MS) for k in range(FUNDING_H, SIGMA_HOURS + 1)) if v is not None]
    if now is None or len(hist) < SIGMA_HOURS // 2:
        return False
    hist.sort()
    if down:
        return now >= hist[int((1 - FUNDING_DECILE) * (len(hist) - 1))]
    return now <= hist[int(FUNDING_DECILE * (len(hist) - 1))]


def trade(candles: list[tuple[int, float, float]], funding: dict[int, float], i: int, h: int) -> dict[str, float] | None:
    """Contra o choque da vela i: entra na abertura de i+1, sai no fechamento de i+h; funding horário no período."""
    if i + h >= len(candles):
        return None
    d = -1.0 if candles[i][2] > candles[i - 1][2] else 1.0
    entry, exit_ = candles[i + 1][1], candles[i + h][2]
    t0, t1 = candles[i + 1][0], candles[i + h][0] + HOUR_MS
    fund = -d * sum(r for t, r in funding.items() if t0 < t <= t1)
    gross = d * (exit_ / entry - 1)
    return {"gross": gross, "funding": fund, **{f"net_{s}": gross + fund - c / 10_000 for s, c in COST_BPS.items()}}


def events(data: dict[str, Any], end_ms: int) -> list[dict[str, Any]]:
    """Só velas fechadas até `end_ms` (a hora em andamento na coleta fica fora)."""
    candles = [(int(t), _num(o), _num(c)) for t, o, c in data["candles"] if int(t) + HOUR_MS <= end_ms]
    funding = {int(_num(t)) // HOUR_MS * HOUR_MS: _num(r) for t, r in data["funding"]}
    out = []
    for i in shocks(candles):
        down = candles[i][2] < candles[i - 1][2]
        ev = {"coin": data["coin"], "t": candles[i][0], "day": candles[i][0] // DAY_MS, "down": down,
              "ret": candles[i][2] / candles[i - 1][2] - 1,
              "funding_extreme": funding_extreme(funding, candles[i][0] + HOUR_MS, down)}
        for h in HORIZONS:
            ev[f"h{h}"] = trade(candles, funding, i, h)
        out.append(ev)
    return out


def _boot_ci(evs: list[dict[str, Any]], key: str) -> tuple[float, float]:
    by_day: dict[int, list[float]] = {}
    for e in evs:
        by_day.setdefault(e["day"], []).append(e[key])
    days = sorted(by_day)
    rng = random.Random(SEED)
    means = []
    for _ in range(BOOT_N):
        vals = [v for d in rng.choices(days, k=len(days)) for v in by_day[d]]
        means.append(statistics.mean(vals))
    means.sort()
    return means[int(0.025 * BOOT_N)], means[int(0.975 * BOOT_N) - 1]


def stats(evs: list[dict[str, Any]], h: int, mid_t: int) -> dict[str, Any]:
    rows = [{**e[f"h{h}"], "day": e["day"], "coin": e["coin"], "t": e["t"]} for e in evs if e.get(f"h{h}")]
    if not rows:
        return {"n": 0}
    out: dict[str, Any] = {"n": len(rows), "days": len({r["day"] for r in rows})}
    for k in ("gross", "funding", "net_base", "net_pess"):
        out[f"mean_{k}"] = statistics.mean(r[k] for r in rows)
    if len(rows) >= 2:
        out["ci95_net_base"] = _boot_ci(rows, "net_base")
    halves = [[r["net_base"] for r in rows if r["t"] < mid_t], [r["net_base"] for r in rows if r["t"] >= mid_t]]
    out["halves_net_base"] = [statistics.mean(x) if x else None for x in halves]
    out["halves_n"] = [len(x) for x in halves]
    total = sum(r["net_base"] for r in rows)
    for key in ("day", "coin"):
        part: dict[Any, float] = {}
        for r in rows:
            part[r[key]] = part.get(r[key], 0.0) + r["net_base"]
        out[f"max_share_{key}"] = max(part.values()) / total if total > 0 else None
    return out


def group_verdict(by_h: dict[int, dict[str, Any]]) -> str:
    """Critério pré-registrado: horizonte principal 24 h; média bruta > 109 bps em 4 h ou 24 h."""
    m = by_h[MAIN_H]
    if m.get("n", 0) == 0 or m["mean_net_base"] <= 0:
        return "PARAR"
    if max(m["max_share_day"], m["max_share_coin"]) > MAX_SHARE:
        return "PARAR"
    halves_ok = all(x is not None and x > 0 for x in m["halves_net_base"])
    gross_ok = any(by_h[h].get("mean_gross", 0) > COST_BPS["pess"] / 10_000 for h in (4, 24))
    if m["n"] >= MIN_EVENTS and m["ci95_net_base"][0] > CI_FLOOR and halves_ok and gross_ok:
        return "PASSAR"
    return "INCONCLUSIVO"


def verdict(groups: dict[str, str]) -> str:
    if "PASSAR" in groups.values():
        return "PASSAR"
    if all(v == "PARAR" for v in groups.values()):
        return "PARAR"
    return "INCONCLUSIVO"


def analyze() -> dict[str, Any]:
    frozen = json.loads((OUT_DIR / "coins.json").read_text(encoding="utf-8"))
    evs: list[dict[str, Any]] = []
    first: list[int] = []
    for coin in frozen["coins"]:
        data = json.loads((OUT_DIR / f"data-{coin}.json").read_text(encoding="utf-8"))
        evs += events(data, frozen["end_ms"])
        first.append(int(data["candles"][0][0]))
    start = min(first) + SIGMA_HOURS * HOUR_MS
    mid_t = (start + frozen["end_ms"]) // 2
    groups = {"B0": evs, "B1": [e for e in evs if e["funding_extreme"]]}
    out: dict[str, Any] = {"coins": frozen["coins"], "window": [start, frozen["end_ms"]], "mid_t": mid_t,
                           "events": len(evs), "groups": {}, "diagnostics": {}}
    for g, sel in groups.items():
        by_h = {h: stats(sel, h, mid_t) for h in HORIZONS}
        out["groups"][g] = {"verdict": group_verdict(by_h), "by_horizon": by_h}
        out["diagnostics"][g] = {side: {h: stats([e for e in sel if e["down"] == (side == "down")], h, mid_t)
                                        for h in HORIZONS} for side in ("down", "up")}
        out["diagnostics"][g]["by_coin_24h"] = {c: stats([e for e in sel if e["coin"] == c], MAIN_H, mid_t)
                                                for c in frozen["coins"]}
    out["verdict"] = verdict({g: v["verdict"] for g, v in out["groups"].items()})
    (OUT_DIR / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["a0", "collect", "analyze"])
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.cmd == "a0":
        print(json.dumps(run_a0(), indent=1))
    elif a.cmd == "collect":
        print(json.dumps(collect(a.pilot), indent=1))
    else:
        out = analyze()
        print(json.dumps({"verdict": out["verdict"], "events": out["events"],
                          **{g: {"verdict": v["verdict"], **{f"h{h}": {k: s.get(k) for k in ("n", "mean_gross", "mean_net_base", "ci95_net_base")}
                                                              for h, s in v["by_horizon"].items()}}
                             for g, v in out["groups"].items()}}, indent=1, default=str))


if __name__ == "__main__":
    main()
