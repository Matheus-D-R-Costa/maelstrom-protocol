"""Arbitragem de *funding* Hyperliquid × Binance, Etapa A, 2023–2026 (SOMENTE LEITURA, gratuito) — D-021.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-23-funding-cross-exchange.md.
Hyperliquid: só o cache em disco (momentum fora da amostra + fator tamanho), zero consultas.
Binance: GET públicos de /fapi/v1/klines (identidade) e /fapi/v1/fundingRate.

    python3 -m tools.hyperliquid.funding_xex pilot      # só BTCUSDT
    python3 -m tools.hyperliquid.funding_xex klines     # velas 1d de todo o universo (retoma do disco)
    python3 -m tools.hyperliquid.funding_xex funding    # *funding* das moedas que passam na identidade
    python3 -m tools.hyperliquid.funding_xex manifest
    python3 -m tools.hyperliquid.funding_xex analyze    # offline

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá).
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import _num
from tools.hyperliquid.momentum import metrics
from tools.hyperliquid.momentum_oos import DAY_MS, HOUR_MS, _log_run, _safe, load_prices, top_n, write_manifest
from tools.hyperliquid.size_factor import load_funding as load_hl_funding

BINANCE = "https://fapi.binance.com"
START_MS = int(datetime(2023, 5, 1, tzinfo=timezone.utc).timestamp() * 1000)
TOP = 30
LOOKBACK = 3
SLOTS, WEIGHT = 5, 0.20
VARIANTS = {"X1": (0.25, 0.05), "X2": (0.40, 0.10)}          # (entrada, saída) em fração a.a.
COSTS = {"maker": 0.0012, "taker": 0.0040}                   # ida e volta completa das 4 pernas, sobre o nocional
EFFS = (0.67, 1.0)
IDENTITY_TOL, IDENTITY_MIN_DAYS = 0.02, 30
PAGE = 1000
PAUSE = 1.0
YEARS = ("2023", "2024", "2025", "2026")
PASS = {"taker": 0.15, "maker": 0.20}
STOP = {"taker": 0.08, "maker": 0.10}
PASS_YEARS, PASS_SHARE = 3, 0.40
OUT = Path("maelstrom-docs/raw/processed/2026-12-23-funding-cross-exchange")

Series = dict[str, list[float | None]]


# ----------------------------------------------------------------------------- coleta (Binance)

class Client:
    """GET sequencial com pausa fixa; registra status e peso estimado no mesmo formato do ProbeClient."""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "maelstrom-funding-xex/1"
        self.calls = 0
        self.request_log: list[dict[str, Any]] = []
        self._last = 0.0

    def get(self, path: str, params: dict[str, Any], weight: int, label: str) -> tuple[int, Any]:
        time.sleep(max(0.0, PAUSE - (time.monotonic() - self._last)))
        self._last = time.monotonic()
        self.calls += 1
        r = self.session.get(BINANCE + path, params=params, timeout=30)
        self.request_log.append({"label": label, "status": r.status_code, "weight_estimate": weight})
        try:
            body = r.json()
        except ValueError:
            body = None
        return r.status_code, body


def symbol(coin: str) -> str:
    return ("1000" + coin[1:] if re.match(r"k[A-Z]", coin) else coin) + "USDT"


def universe(px: Series, dvol: Series) -> list[str]:
    n = len(next(iter(px.values())))
    return sorted({c for i in range(n) for c in top_n(px, dvol, i, TOP)})


def _end_ms() -> int:
    return json.loads((Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-momentum-oos") / "meta.json")
                      .read_text(encoding="utf-8"))["end_ms"]


def _klines(client: Client, coin: str, days: list[int]) -> None:
    path = OUT / "candles" / f"{_safe(coin)}.json"
    if path.exists():
        return
    status, body = client.get("/fapi/v1/klines", {"symbol": symbol(coin), "interval": "1d", "startTime": days[0],
                                                  "endTime": days[-1] + DAY_MS - 1, "limit": 1500}, 10,
                              f"klines:{coin}")
    if status == 400 and isinstance(body, dict) and body.get("code") == -1121:      # símbolo inexistente
        rows = None
    elif status != 200:
        raise RuntimeError(f"klines:{coin}: HTTP {status} {body}")
    else:
        rows = [[int(k[0]), k[4]] for k in body]
    path.write_text(json.dumps({"coin": coin, "symbol": symbol(coin), "candles": rows}, separators=(",", ":"))
                    + "\n", encoding="utf-8")


def _funding(client: Client, coin: str, end_ms: int) -> None:
    """Taxas de START_MS até o fim do último dia (a taxa das 00:00 seguintes vence alguns ms depois)."""
    path = OUT / "funding" / f"{_safe(coin)}.json"
    if path.exists():
        return
    rows: list[list[Any]] = []
    cursor = START_MS
    while True:
        status, page = client.get("/fapi/v1/fundingRate", {"symbol": symbol(coin), "startTime": cursor,
                                                           "endTime": end_ms + HOUR_MS - 1, "limit": PAGE}, 1,
                                  f"funding:{coin}")
        if status != 200:
            raise RuntimeError(f"funding:{coin}: HTTP {status} {page}")
        rows += [[int(f["fundingTime"]), f["fundingRate"]] for f in page]
        if len(page) < PAGE:
            break
        cursor = max(int(f["fundingTime"]) for f in page) + 1
    path.write_text(json.dumps({"coin": coin, "symbol": symbol(coin), "funding": rows}, separators=(",", ":"))
                    + "\n", encoding="utf-8")


def _collect(kind: str, coins: list[str], what: str) -> dict[str, Any]:
    days, _, _, _ = load_prices()
    end = _end_ms()
    for sub in ("candles", "funding"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    client, stop = Client(), None
    try:
        for coin in coins:
            if what in ("klines", "both"):
                _klines(client, coin, days)
            if what in ("funding", "both"):
                _funding(client, coin, end)
    except (RuntimeError, requests.RequestException) as exc:
        stop = str(exc)
    return _log_run(kind, client, stop, {"coins": len(coins)}, root=OUT)


def _bn(sub: str, coin: str) -> dict[str, Any] | None:
    path = OUT / sub / f"{_safe(coin)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


# ----------------------------------------------------------------------------- identidade e séries (offline)

def identity(days: list[int], hl_px: list[float | None], bn_rows: list[list[Any]] | None) -> dict[str, Any]:
    """Mediana de |fechamento HL / fechamento Binance − 1| nos dias com os dois fechamentos."""
    if not bn_rows:
        return {"ok": False, "reason": "sem velas na Binance", "days": 0, "median_gap": None}
    bn = {int(t): _num(c) for t, c in bn_rows}
    gaps = [abs(p / bn[d] - 1) for d, p in zip(days, hl_px) if p and bn.get(d)]
    if len(gaps) < IDENTITY_MIN_DAYS:
        return {"ok": False, "reason": "menos de 30 dias em comum", "days": len(gaps), "median_gap": None}
    med = statistics.median(gaps)
    return {"ok": med <= IDENTITY_TOL, "reason": None if med <= IDENTITY_TOL else "preço diverge", "days": len(gaps),
            "median_gap": med}


def bn_daily(days: list[int], rows: list[list[Any]]) -> list[float | None]:
    """Soma por dia UTC, na convenção do cache da Hyperliquid: t é arredondado para a hora (taxas vencem alguns ms
    depois) e a taxa pertence ao dia de t − 1 ms. Dia sem taxa vira None."""
    total: dict[int, float] = defaultdict(float)
    seen: set[int] = set()
    for t, r in {int(t): r for t, r in rows}.items():
        d = (t // HOUR_MS * HOUR_MS - 1) // DAY_MS * DAY_MS
        total[d] += _num(r)
        seen.add(d)
    return [total[d] if d in seen else None for d in days]


def spreads(days: list[int], coins: list[str], bn: dict[str, list[list[Any]]]) -> Series:
    """s(d) = Binance(d) − Hyperliquid(d), ou None sem dado nos dois lados."""
    hl, hours = load_hl_funding(days, coins)
    out: Series = {}
    for c in coins:
        b = bn_daily(days, bn[c])
        out[c] = [None if b[k] is None or hl[c][k] is None or hours[c][k] == 0 else b[k] - hl[c][k]
                  for k in range(len(days))]
    return out


# ----------------------------------------------------------------------------- simulação (offline)

def _eligible(s: list[float | None], i: int) -> bool:
    return i >= LOOKBACK and all(s[k] is not None for k in range(i - LOOKBACK, i))


def first_day(tops: list[list[str]], s: Series) -> int:
    return next(i for i in range(LOOKBACK, len(tops)) if any(c in s and _eligible(s[c], i) for c in tops[i - 1]))


def simulate(variant: str, cost: float, eff: float, tops: list[list[str]], s: Series, start: int) -> dict[str, Any]:
    """Retornos dos dias start..fim sobre o capital total. `tops[i]` é o Top 30 com dados até o fim do dia i."""
    entry, exit_ = VARIANTS[variant]
    pos: dict[str, int] = {}
    opened: dict[str, int] = {}
    rets: list[float] = []
    contrib: dict[str, float] = defaultdict(float)
    entries = forced = missing_held = idle = 0
    held_days, durations = 0, []
    direction = {"short_binance": 0, "short_hyperliquid": 0}
    leg = WEIGHT * cost / 2

    def close(c: str, i: int) -> float:
        contrib[c] -= eff * leg
        durations.append(i - opened.pop(c))
        del pos[c]
        return leg

    n = len(tops)
    for i in range(start, n):
        paid = 0.0
        for c, d in list(pos.items()):
            x = s[c][i - 1]
            if x is None:
                forced += 1
                paid += close(c, i)
            elif d * x * 365 < exit_:
                paid += close(c, i)
        cands = {}
        for c in tops[i - 1]:
            if c in s and c not in pos and _eligible(s[c], i):
                cands[c] = statistics.mean(s[c][i - LOOKBACK:i]) * 365
        picks = sorted((c for c in cands if abs(cands[c]) >= entry), key=lambda c: (-abs(cands[c]), c))
        for c in picks[:SLOTS - len(pos)]:
            pos[c] = 1 if cands[c] > 0 else -1
            opened[c] = i
            entries += 1
            direction["short_binance" if pos[c] > 0 else "short_hyperliquid"] += 1
            contrib[c] -= eff * leg
            paid += leg
        pnl = 0.0
        for c, d in pos.items():
            x = s[c][i]
            if x is None:
                missing_held += 1
                continue
            pnl += WEIGHT * d * x
            contrib[c] += eff * WEIGHT * d * x
        held_days += len(pos)
        idle += not pos
        rets.append(eff * (pnl - paid))
    final = sum(close(c, n) for c in list(pos))
    rets[-1] = (1 + rets[-1]) * (1 - eff * final) - 1
    return {"rets": rets, "contrib": dict(contrib), "entries": entries, "forced_exits": forced,
            "missing_held_days": missing_held, "idle_days": idle, "avg_positions": held_days / len(rets),
            "mean_duration_days": statistics.mean(durations) if durations else None, "direction": direction}


# ----------------------------------------------------------------------------- critério

def _positive_years(m: dict[str, Any]) -> int:
    return sum(1 for y in YEARS if y in m["years"] and m["years"][y]["return"] > 0)


def consistent(m: dict[str, Any]) -> bool:
    return all(h > 0 for h in m["halves_cagr"]) and _positive_years(m) >= PASS_YEARS


def combo_passes(full: dict[str, Any], low: dict[str, Any], cost: str) -> bool:
    share_ok = full["max_coin_share"] is not None and full["max_coin_share"] <= PASS_SHARE
    return full["cagr"] >= PASS[cost] and low["cagr"] > 0 and consistent(full) and share_ok


def verdict(res: dict[str, dict[str, Any]]) -> str:
    combos = [(v, c) for v in VARIANTS for c in COSTS]
    if any(combo_passes(res[f"{v}|{c}|1.0"], res[f"{v}|{c}|0.67"], c) for v, c in combos):
        return "PASSAR"
    above = [res[f"{v}|{c}|1.0"] for v, c in combos if res[f"{v}|{c}|1.0"]["cagr"] > STOP[c]]
    if not above or not any(consistent(m) for m in above):
        return "PARAR"
    return "INCONCLUSIVO"


# ----------------------------------------------------------------------------- análise

def analyze() -> dict[str, Any]:
    days, px, dvol, meta = load_prices()
    coins = universe(px, dvol)
    ident = {c: identity(days, px[c], (_bn("candles", c) or {}).get("candles")) for c in coins}
    ok = [c for c in coins if ident[c]["ok"]]
    if (absent := [c for c in ok if _bn("funding", c) is None]):
        raise RuntimeError(f"funding da Binance faltando em {len(absent)} moedas: rode `funding`")
    s = spreads(days, ok, {c: _bn("funding", c)["funding"] for c in ok})
    tops = [top_n(px, dvol, i, TOP) for i in range(len(days))]
    start = first_day(tops, s)
    coverage: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for i in range(start, len(days)):
        y = datetime.fromtimestamp(days[i] / 1000, timezone.utc).strftime("%Y")
        for c in tops[i - 1]:
            coverage[y][1] += 1
            coverage[y][0] += c in s and _eligible(s[c], i)
    res: dict[str, Any] = {}
    for v in VARIANTS:
        for cname, cost in COSTS.items():
            for eff in EFFS:
                sim = simulate(v, cost, eff, tops, s, start)
                m = metrics(sim["rets"], days, sim["contrib"], start=start - 1)
                res[f"{v}|{cname}|{eff}"] = {**m, "top_coin": max(m["contrib"], key=m["contrib"].get, default=None),
                                             **{k: val for k, val in sim.items() if k not in ("rets", "contrib")}}
    out = {"start_day": days[start], "last_day": days[-1], "eval_days": len(days) - start,
           "universe": len(coins), "delisted": sum(1 for c in meta["coins"] if c["delisted"] and c["name"] in coins),
           "identity_ok": len(ok), "excluded": {c: ident[c] for c in coins if not ident[c]["ok"]},
           "identity": {c: ident[c]["median_gap"] for c in ok},
           "coverage_top30_eligible": {y: {"eligible": a, "total": b} for y, (a, b) in sorted(coverage.items())},
           "verdict": verdict(res), "results": res}
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["pilot", "klines", "funding", "manifest", "analyze"])
    a = p.parse_args()
    if a.cmd == "pilot":
        res: Any = _collect("pilot", ["BTC"], "both")
    elif a.cmd == "klines":
        _, px, dvol, _ = load_prices()
        res = _collect("klines", universe(px, dvol), "klines")
    elif a.cmd == "funding":
        days, px, dvol, _ = load_prices()
        coins = [c for c in universe(px, dvol)
                 if identity(days, px[c], (_bn("candles", c) or {}).get("candles"))["ok"]]
        res = _collect("funding", coins, "funding")
    elif a.cmd == "manifest":
        res = write_manifest(OUT)
    else:
        out = analyze()
        res = {k: v for k, v in out.items() if k not in ("results", "identity")}
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
