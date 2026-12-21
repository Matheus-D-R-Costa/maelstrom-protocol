"""Etapa 1 do forward shadow (v5): seleção por consistência em perpétuos (`perpAllTime`) e controle pareado em tamanho.

Somente leitura (leaderboard público + /info), sem chave, ordem ou capital. Todos os limiares são constantes
pré-registradas no topo antes da execução única. Usa exclusivamente `perpAllTime` de `portfolio` (separa spot de perps),
filtra carteiras long/short (agora e por sobreposição temporal em 30d) e pareia o Controle em [0,5x, 2x] do `accountValue`.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import (
    DAY_MS, LEADERBOARD_URL, ProbeClient, _num, estimate_hold_minutes, fetch_user_history,
    hedger_funding_proxy, martingale_signal,
)
from tools.hyperliquid.gate2_backtest import perp_fills, position_cycles

# --- Limiares pré-registrados da v5 (gravados automaticamente em `params` no JSON congelado) ---
MIN_ACCOUNT_VALUE = 25_000.0
MAX_ACCOUNT_VALUE = 5_000_000.0       # corta Mega-Leviathans (MM/HFT); mesma faixa base nos dois grupos
MIN_ALLTIME_PNL = 50_000.0            # pré-filtro leve do leaderboard antes de consultar `portfolio`
MIN_MONTH_VOLUME = 25_000.0
MIN_MONTH_TURNOVER = 0.5              # volume 30d / accountValue: corta contas quase inativas
MAX_MONTH_TURNOVER = 30.0             # corta HFT por giro mensal

# Consistência em perpétuos (`perpAllTime`)
MIN_MONTH_ACCOUNT_VALUE = 10_000.0    # descarta meses com saldo médio pequeno demais (evita explosão de %)
MIN_ACTIVE_MONTHS = 12                # histórico mínimo de meses completos ativos em perps
MIN_POSITIVE_MONTH_FRAC = 0.60        # >= 60% dos meses completos com PnL positivo
LOOKBACK_MONTHS = 12                  # janela recente para o teste anti-"um tiro de sorte"
MAX_BEST_MONTH_SHARE = 0.50           # melhor mês <= 50% do PnL acumulado nos últimos 12 meses
SCORE_VOL_FLOOR = 0.005               # piso de 50 bps/mês no denominador do escore (mediana / desvio)
MIN_CORR_OVERLAP_MONTHS = 6           # mínimo de meses comuns para reportar correlação par-a-par

# Copiabilidade (30d de fills nativos + clearinghouseState atual)
MAX_OPEN_POSITIONS = 3                # reduzido de 10 -> 3: corta carteiras pulverizadas/multi-ativo
MIN_CLOSED_CYCLES = 5                 # elevado de 3 -> 5 ciclos fechados em 30d
MAX_OPPOSITE_OVERLAP = 0.10           # máx. 10% do tempo posicionado com long e short abertos juntos
MAX_FILLS_PER_DAY = 100.0
MIN_HOLD_MIN = 60.0
MAX_HOLD_MIN = 14 * 24 * 60.0

# Orçamento do funil e pareamento do Controle (v5b: apenas alcance de busca ampliado de 400 -> 2000 para cobrir 100% do stage1_perf; filtros de qualidade idênticos à v5)
MAX_PORTFOLIO_CANDIDATES = 2000       # cobre integralmente os ~1.971 elegíveis do pré-filtro em `portfolio` (`perpAllTime`)
MAX_CANDIDATES = 300                  # teto de aprovados em consistência avaliados em fills/state
PRINCIPAL_SIZE = 10
MIN_PRINCIPAL_ACCEPT = 6              # se < 6 passarem, parar e reportar sem relaxar limiares
CONTROL_PAIR_LOW = 0.5                # faixa de pareamento de `accountValue`: [0,5x, 2,0x] do Principal
CONTROL_PAIR_HIGH = 2.0
CONTROL_MAX_TRIES_PER_SLOT = 50       # evita que uma única faixa grande esgote o orçamento dos demais pares
CONTROL_MAX_FETCH = 400               # teto total de tentativas do Controle
SELECT_MAX_INFO_CALLS = 4000
SEED = 20261220


def window(row: dict[str, Any], name: str) -> dict[str, float]:
    for key, val in row.get("windowPerformances") or []:
        if key == name and isinstance(val, dict):
            return {k: _num(v) for k, v in val.items()}
    return {"pnl": 0.0, "roi": 0.0, "vlm": 0.0}


def profile_row(row: dict[str, Any]) -> dict[str, Any]:
    allt, month = window(row, "allTime"), window(row, "month")
    value = _num(row.get("accountValue"))
    return {"address": row["ethAddress"], "account_value": value, "alltime_pnl": allt["pnl"], "alltime_roi": allt["roi"],
            "alltime_vlm": allt["vlm"], "month_pnl": month["pnl"], "month_vlm": month["vlm"],
            "month_turnover": month["vlm"] / value if value > 0 else float("inf"),
            "pnl_per_volume": allt["pnl"] / allt["vlm"] if allt["vlm"] > 0 else 0.0}


def stage1(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Pré-filtro do leaderboard: tamanho + atividade para ambos; `alltime_pnl` mínimo só como triagem inicial."""
    size_active, perf = [], []
    for row in rows:
        if not row.get("ethAddress"):
            continue
        p = profile_row(row)
        if (not MIN_ACCOUNT_VALUE <= p["account_value"] <= MAX_ACCOUNT_VALUE
                or p["month_vlm"] < MIN_MONTH_VOLUME
                or not MIN_MONTH_TURNOVER <= p["month_turnover"] <= MAX_MONTH_TURNOVER):
            continue
        size_active.append(p)
        if p["alltime_pnl"] >= MIN_ALLTIME_PNL:
            perf.append(p)
    return sorted(perf, key=lambda p: (-p["alltime_pnl"], p["address"])), sorted(size_active, key=lambda p: p["address"])


def _ym(ts_ms: float) -> str:
    return datetime.fromtimestamp(ts_ms / 1000, timezone.utc).strftime("%Y-%m")


def monthly_returns(portfolio_resp: Any, now_ms: int) -> list[dict[str, Any]]:
    """Extrai retornos mensais completos EXCLUSIVAMENTE de `perpAllTime` (ignora `allTime`/spot e meses parciais)."""
    if not isinstance(portfolio_resp, list):
        return []
    perp = next((val for key, val in portfolio_resp if key == "perpAllTime" and isinstance(val, dict)), None)
    if not perp:
        return []
    pnl_pts = sorted(((_num(ts), _num(v)) for ts, v in (perp.get("pnlHistory") or [])), key=lambda x: x[0])
    av_pts = sorted(((_num(ts), _num(v)) for ts, v in (perp.get("accountValueHistory") or [])), key=lambda x: x[0])
    if len(pnl_pts) < 2:
        return []
    pnl_by_m: dict[str, float] = {}
    for ts, val in pnl_pts:
        pnl_by_m[_ym(ts)] = val
    av_by_m: dict[str, list[float]] = {}
    for ts, val in av_pts:
        av_by_m.setdefault(_ym(ts), []).append(val)
    months = sorted(pnl_by_m)
    if len(months) < 2:
        return []
    current_ym = _ym(now_ms)
    prev_pnl = pnl_by_m[months[0]]  # 1º mês observado é parcial: define a linha de base de PnL acumulado
    out: list[dict[str, Any]] = []
    for ym in months[1:]:
        if ym >= current_ym:        # mês corrente ainda em curso: descartado
            break
        end_pnl = pnl_by_m[ym]
        delta = end_pnl - prev_pnl
        prev_pnl = end_pnl
        avs = av_by_m.get(ym) or []
        avg_av = statistics.mean(avs) if avs else 0.0
        if avg_av < MIN_MONTH_ACCOUNT_VALUE:
            continue
        out.append({"month": ym, "pnl": delta, "avg_av": avg_av, "ret": delta / avg_av})
    return out


def consistency(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Avalia consistência mensal em `perpAllTime` e calcula escore `mediana / max(desvio, piso)`."""
    n = len(rows)
    rets = [r["ret"] for r in rows]
    pos_frac = (sum(1 for x in rets if x > 0) / n) if n else 0.0
    med = statistics.median(rets) if rets else 0.0
    stdev = statistics.pstdev(rets) if len(rets) > 1 else 0.0
    recent = rows[-LOOKBACK_MONTHS:]
    lookback_pnl = sum(r["pnl"] for r in recent)
    best_pnl = max((r["pnl"] for r in recent), default=0.0)
    best_share = (best_pnl / lookback_pnl) if lookback_pnl > 0 else None
    reasons: list[str] = []
    if n < MIN_ACTIVE_MONTHS:
        reasons.append("months")
    if pos_frac < MIN_POSITIVE_MONTH_FRAC:
        reasons.append("positive_fraction")
    if med <= 0:
        reasons.append("median_return")
    if lookback_pnl <= 0:
        reasons.append("lookback_pnl")
    elif best_share is not None and best_share > MAX_BEST_MONTH_SHARE:
        reasons.append("best_month_share")
    score = (med / max(stdev, SCORE_VOL_FLOOR)) if not reasons else 0.0
    return {
        "months": n,
        "positive_fraction": pos_frac,
        "median_month_ret": med,
        "stdev_month_ret": stdev,
        "lookback_12m_pnl": lookback_pnl,
        "best_month_share_12m": best_share,
        "score": score,
        "passed": not reasons,
        "reasons": reasons,
    }


def mean_pairwise_corr(series_by_addr: dict[str, dict[str, float]]) -> float | None:
    """Correlação média par-a-par dos retornos mensais (apenas pares com >= MIN_CORR_OVERLAP_MONTHS em comum)."""
    addrs = sorted(series_by_addr)
    corrs: list[float] = []
    for i, a in enumerate(addrs):
        for b in addrs[i + 1:]:
            common = sorted(set(series_by_addr[a]) & set(series_by_addr[b]))
            if len(common) < MIN_CORR_OVERLAP_MONTHS:
                continue
            xs = [series_by_addr[a][m] for m in common]
            ys = [series_by_addr[b][m] for m in common]
            mx, my = statistics.mean(xs), statistics.mean(ys)
            vx = sum((x - mx) ** 2 for x in xs)
            vy = sum((y - my) ** 2 for y in ys)
            if vx <= 1e-18 or vy <= 1e-18:
                continue
            cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
            corrs.append(cov / math.sqrt(vx * vy))
    return statistics.mean(corrs) if corrs else None


def native_fills(fills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Só perpétuos cripto nativos: sem spot (@, /), outcome (#) nem HIP-3 (dex:coin)."""
    return perp_fills([f for f in fills if ":" not in str(f.get("coin", ""))])


def startposition_jumps(fills: list[dict[str, Any]]) -> int:
    """Saltos de startPosition sem fill (por moeda) entre fills consecutivos já ordenados."""
    last: dict[str, float] = {}
    jumps = 0
    for f in fills:
        before = _num(f.get("startPosition"))
        prev = last.get(f["coin"])
        if prev is not None and abs(prev - before) > 1e-9 * max(1.0, abs(prev), abs(before)):
            jumps += 1
        size = abs(_num(f.get("sz")))
        last[f["coin"]] = before + (size if str(f.get("side")).upper() == "B" else -size)
    return jumps


def opposite_overlap(cycles: list[dict[str, Any]], start_ms: float, end_ms: float) -> float:
    """Fração do tempo posicionado em `[start_ms, end_ms]` em que havia pernas long e short abertas simultaneamente."""
    if end_ms <= start_ms or not cycles:
        return 0.0
    events: list[tuple[float, int, int]] = []
    for c in cycles:
        t0 = start_ms if c.get("t_open") is None else max(start_ms, float(c["t_open"]))
        t1 = end_ms if c.get("t_close") is None else min(end_ms, float(c["t_close"]))
        if t1 <= t0:
            continue
        if int(c["dir"]) > 0:
            events += [(t0, 1, 0), (t1, -1, 0)]
        else:
            events += [(t0, 0, 1), (t1, 0, -1)]
    if not events:
        return 0.0
    events.sort(key=lambda e: e[0])
    n_long = n_short = 0
    active = both = 0.0
    prev_t = events[0][0]
    for t, dl, ds in events:
        dt = t - prev_t
        if dt > 0 and (n_long > 0 or n_short > 0):
            active += dt
            if n_long > 0 and n_short > 0:
                both += dt
        n_long += dl
        n_short += ds
        prev_t = t
    return (both / active) if active > 0 else 0.0


def copiability(fills: list[dict[str, Any]], complete: bool, days: float = 30.0,
                open_positions: int | None = None, open_szi: list[float] | None = None,
                window_bounds: tuple[float, float] | None = None) -> dict[str, Any]:
    nat = native_fills(fills)
    all_cycles = position_cycles(nat)
    cycles = [c for c in all_cycles if c["t_close"] is not None and not c["pre"]]
    durs = [(c["t_close"] - c["t_open"]) / 60_000 for c in cycles]
    hold = statistics.median(durs) if durs else None
    fpd = len(nat) / days
    if window_bounds is not None:
        w0, w1 = window_bounds
    elif nat:
        ts = [_num(f["time"]) for f in nat]
        w0, w1 = min(ts), max(ts)
    else:
        w0 = w1 = 0.0
    opp = opposite_overlap(all_cycles, w0, w1)
    szi_list = [s for s in (open_szi or []) if abs(s) > 0]
    eff_open = len(szi_list) if open_positions is None and open_szi is not None else open_positions
    long_short_now = any(s > 0 for s in szi_list) and any(s < 0 for s in szi_list)
    out = {
        "complete": complete, "native_fills": len(nat), "fills_per_day": fpd, "closed_cycles": len(cycles),
        "hold_median_min": hold, "hold_fifo_min": estimate_hold_minutes(nat) if nat else None,
        "jumps": startposition_jumps(nat), "martingale": bool(nat) and martingale_signal(nat),
        "hedger": bool(nat) and hedger_funding_proxy(nat), "opposite_overlap": opp,
        "hedge_overlap": opp > MAX_OPPOSITE_OVERLAP, "long_short_now": long_short_now,
        "assets": sorted({f["coin"] for f in nat}),
    }
    out["hft"] = (not complete) or fpd > MAX_FILLS_PER_DAY or (hold is not None and hold < MIN_HOLD_MIN)
    out["swing_ok"] = len(cycles) >= MIN_CLOSED_CYCLES and hold is not None and MIN_HOLD_MIN <= hold <= MAX_HOLD_MIN
    out["too_many_positions"] = eff_open is not None and eff_open > MAX_OPEN_POSITIONS
    out["passed"] = (
        bool(nat) and not out["too_many_positions"] and not out["long_short_now"] and not out["hedge_overlap"]
        and not out["hft"] and not out["martingale"] and not out["hedger"] and out["swing_ok"] and out["jumps"] == 0
    )
    out["reasons"] = (
        [k for k in ("hft", "martingale", "hedger", "hedge_overlap", "long_short_now") if out[k]]
        + ([] if out["swing_ok"] else ["swing"])
        + (["jumps"] if out["jumps"] else [])
        + ([] if nat else ["no_native_fills"])
        + (["positions"] if out["too_many_positions"] else [])
    )
    return out


def control_pool(size_active: list[dict[str, Any]], principal: set[str]) -> list[dict[str, Any]]:
    """Pool do controle: tamanho+atividade, sem filtro de PnL/consistência, estritamente disjunto do Principal."""
    return [p for p in size_active if p["address"] not in principal]


def pick_control(pool: list[dict[str, Any]], target_av: float, used: set[str]) -> list[dict[str, Any]]:
    """Filtra candidatos do Controle na banda `[0,5x, 2,0x]` do `accountValue` do Principal pareado, sem repetir."""
    lo, hi = CONTROL_PAIR_LOW * target_av, CONTROL_PAIR_HIGH * target_av
    return [p for p in pool if p["address"] not in used and lo <= p["account_value"] <= hi]


def sha_of(body: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def load_cache(dirs: list[Path], max_lag_ms: int = 6 * 3_600_000) -> dict[str, dict[str, Any]]:
    """Reaproveita fills 30d somente quando o congelamento do cache está a <= `max_lag_ms` de `now_ms`."""
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    cache: dict[str, dict[str, Any]] = {}
    for d in dirs:
        try:
            meta = json.loads((d / "candidates.json").read_text())
            with gzip.open(d / "fills-30d.json.gz", "rt") as fh:
                fills = json.load(fh)
        except FileNotFoundError:
            continue
        all_times = [_num(f.get("time")) for fl in fills.values() for f in fl if isinstance(f, dict) and f.get("time")]
        if not all_times or now_ms - max(all_times) > max_lag_ms:
            continue
        complete = {c["address"]: c["complete"] for c in meta.get("candidates", []) + meta.get("control_tried", [])}
        for addr, fl in fills.items():
            if addr in complete:
                cache[addr] = {"fills": fl, "complete": complete[addr]}
    return cache


def evaluate_copiability(client: ProbeClient, p: dict[str, Any], start_ms: int, end_ms: int,
                         store: dict[str, Any], cache: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    state, err = client.info({"type": "clearinghouseState", "user": p["address"]}, f"state:{p['address'][:8]}")
    positions: list[str] = []
    szi_list: list[float] = []
    if isinstance(state, dict):
        for item in state.get("assetPositions") or []:
            pos = item.get("position") or {}
            szi = _num(pos.get("szi"))
            if pos.get("coin") and abs(szi) > 0:
                positions.append(str(pos["coin"]))
                szi_list.append(szi)
    if cache and p["address"] in cache:
        c = cache[p["address"]]
        h = {"fills": [f for f in c["fills"] if _num(f.get("time")) >= start_ms], "complete_30d": c["complete"],
             "error": None}
    else:
        h = fetch_user_history(client, p["address"], start_ms, end_ms, max_pages=3)
    store[p["address"]] = h["fills"]
    cop = copiability(
        h["fills"], bool(h["complete_30d"]),
        open_positions=len(positions) if isinstance(state, dict) else None,
        open_szi=szi_list if isinstance(state, dict) else None,
        window_bounds=(float(start_ms), float(end_ms)),
    )
    return {**p, **cop, "open_positions_now": positions, "open_szi_now": szi_list,
            "state_error": err, "history_error": h["error"]}


def run(out_dir: Path, plan_path: Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-shadow-select/5"
    resp = session.get(LEADERBOARD_URL, timeout=120)
    resp.raise_for_status()
    rows = resp.json()["leaderboardRows"]
    perf, size_active = stage1(rows)
    now = int(datetime.now(timezone.utc).timestamp() * 1000)
    start = now - 30 * DAY_MS
    client = ProbeClient(session, max_info_calls=SELECT_MAX_INFO_CALLS)
    fills_store: dict[str, Any] = {}
    cache = load_cache([
        Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-shadow-select-v4"),
    ])

    # Etapa 2: consistência mensal exclusivamente em `perpAllTime`, ranqueando pelo escore (mediana / desvio)
    portfolio_screened: list[dict[str, Any]] = []
    monthly_by_addr: dict[str, dict[str, float]] = {}
    for p in perf[:MAX_PORTFOLIO_CANDIDATES]:
        if client.rate_limited:
            break
        port_resp, err = client.info({"type": "portfolio", "user": p["address"]}, f"portfolio:{p['address'][:8]}")
        m_rows = monthly_returns(port_resp, now) if not err else []
        cons = consistency(m_rows)
        if err:
            cons["passed"] = False
            cons["reasons"] = ["portfolio_error"]
        monthly_by_addr[p["address"]] = {r["month"]: r["ret"] for r in m_rows}
        perp_all = next((v for k, v in (port_resp or []) if k == "perpAllTime" and isinstance(v, dict)), {}) if isinstance(port_resp, list) else {}
        perp_month = next((v for k, v in (port_resp or []) if k == "perpMonth" and isinstance(v, dict)), {}) if isinstance(port_resp, list) else {}
        perp_pnl = _num((perp_all.get("pnlHistory") or [[0, 0]])[-1][1]) - _num((perp_all.get("pnlHistory") or [[0, 0]])[0][1])
        perp_m_pnl = _num((perp_month.get("pnlHistory") or [[0, 0]])[-1][1]) - _num((perp_month.get("pnlHistory") or [[0, 0]])[0][1])
        portfolio_screened.append({
            **p, "perp_alltime_pnl": perp_pnl, "perp_alltime_vlm": _num(perp_all.get("vlm")),
            "perp_month_pnl": perp_m_pnl, "perp_month_vlm": _num(perp_month.get("vlm")),
            "consistency": cons, "portfolio_error": err,
        })

    cons_passed = sorted(
        (c for c in portfolio_screened if c["consistency"]["passed"]),
        key=lambda c: (-c["consistency"]["score"], c["address"]),
    )

    # Etapa 3: filtros apertados de copiabilidade em ordem decrescente de escore de consistência
    cands: list[dict[str, Any]] = []
    for p in cons_passed[:MAX_CANDIDATES]:
        if sum(1 for c in cands if c["passed"]) >= PRINCIPAL_SIZE or client.rate_limited:
            break
        cands.append(evaluate_copiability(client, p, start, now, fills_store, cache))
    passed = [c for c in cands if c["passed"]]
    principal = passed[:PRINCIPAL_SIZE]

    if len(principal) < MIN_PRINCIPAL_ACCEPT:
        (out_dir / "candidates.json").write_text(json.dumps({
            "aborted_below_min_principal": True, "principal_found": len(principal),
            "portfolio_screened": portfolio_screened, "candidates": cands, "control_tried": [],
        }, indent=1) + "\n")
        (out_dir / "requests.json").write_text(json.dumps({
            "calls": client.calls, "rate_limited": client.rate_limited,
            "http_429": sum(1 for r in client.request_log if r.get("status") == 429),
        }) + "\n")
        raise RuntimeError(f"Apenas {len(principal)} aprovados no Principal (< {MIN_PRINCIPAL_ACCEPT}); parando sem relaxar limiares.")

    # Etapa 4: Controle pareado em `accountValue` [0,5x, 2,0x] para cada Principal, mesmos filtros de copiabilidade
    pool = control_pool(size_active, {c["address"] for c in principal})
    rng = random.Random(SEED)
    rng.shuffle(pool)
    used_control: set[str] = set()
    control: list[dict[str, Any]] = []
    control_tried: list[dict[str, Any]] = []
    for pr in principal:
        if len(control_tried) >= CONTROL_MAX_FETCH or client.rate_limited:
            break
        slot_tries = 0
        for cand in pick_control(pool, pr["account_value"], used_control):
            if len(control_tried) >= CONTROL_MAX_FETCH or slot_tries >= CONTROL_MAX_TRIES_PER_SLOT or client.rate_limited:
                break
            slot_tries += 1
            used_control.add(cand["address"])
            ev = evaluate_copiability(client, cand, start, now, fills_store, cache)
            ev["paired_to"] = pr["address"]
            ev["paired_target_av"] = pr["account_value"]
            control_tried.append(ev)
            if ev["passed"]:
                control.append(ev)
                break

    # Métricas de diversificação (somente reportadas, sem filtrar)
    asset_counts: dict[str, int] = {}
    for c in principal:
        for a in c["assets"]:
            asset_counts[a] = asset_counts.get(a, 0) + 1
    corr = mean_pairwise_corr({c["address"]: monthly_by_addr.get(c["address"], {}) for c in principal})

    def slim_principal(c: dict[str, Any]) -> dict[str, Any]:
        cons = c["consistency"]
        return {
            "address": c["address"], "account_value": c["account_value"],
            "perp_alltime_pnl": c["perp_alltime_pnl"], "perp_alltime_vlm": c["perp_alltime_vlm"],
            "perp_month_pnl": c["perp_month_pnl"], "perp_month_vlm": c["perp_month_vlm"],
            "consistency_score": cons["score"], "active_months": cons["months"],
            "positive_month_frac": cons["positive_fraction"], "median_month_ret": cons["median_month_ret"],
            "stdev_month_ret": cons["stdev_month_ret"], "best_month_share_12m": cons["best_month_share_12m"],
            "hold_median_min": c["hold_median_min"], "closed_cycles": c["closed_cycles"],
            "fills_per_day": c["fills_per_day"], "opposite_overlap": c["opposite_overlap"],
            "assets": c["assets"], "open_positions_now": c["open_positions_now"],
        }

    def slim_control(c: dict[str, Any]) -> dict[str, Any]:
        return {
            "address": c["address"], "paired_to": c["paired_to"], "paired_target_av": c["paired_target_av"],
            "account_value": c["account_value"], "alltime_pnl": c["alltime_pnl"], "month_pnl": c["month_pnl"],
            "month_vlm": c["month_vlm"], "hold_median_min": c["hold_median_min"],
            "closed_cycles": c["closed_cycles"], "fills_per_day": c["fills_per_day"],
            "opposite_overlap": c["opposite_overlap"], "assets": c["assets"],
            "open_positions_now": c["open_positions_now"],
        }

    body = {
        "version": "v5b",
        "frozen_utc": datetime.fromtimestamp(now / 1000, timezone.utc).isoformat(),
        "window_start_utc": datetime.fromtimestamp(start / 1000, timezone.utc).isoformat(),
        "leaderboard_rows": len(rows),
        "rank": "perp_consistency_score_desc",
        "stage1_perf_eligible": len(perf),
        "stage1_size_active": len(size_active),
        "portfolio_evaluated": len(portfolio_screened),
        "portfolio_passed": len(cons_passed),
        "params": {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))},
        "cache_hits": sum(1 for c in cands + control_tried if c["address"] in cache),
        "candidates_evaluated": len(cands),
        "candidates_passed": len(passed),
        "control_fetched": len(control_tried),
        "control_passed": len(control),
        "diversification": {
            "principal_asset_counts": dict(sorted(asset_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "mean_pairwise_monthly_corr": corr,
        },
        "principal": [slim_principal(c) for c in principal],
        "control": [slim_control(c) for c in control],
    }
    assert not ({c["address"] for c in principal} & {c["address"] for c in control}), "controle não é disjunto"
    sealed = {**body, "sha256": sha_of(body)}
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(json.dumps(sealed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "candidates.json").write_text(json.dumps({
        "portfolio_screened": portfolio_screened, "candidates": cands, "control_tried": control_tried,
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    with gzip.open(out_dir / "fills-30d.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(fills_store, fh, separators=(",", ":"))
    (out_dir / "requests.json").write_text(json.dumps({
        "calls": client.calls, "rate_limited": client.rate_limited,
        "http_429": sum(1 for r in client.request_log if r.get("status") == 429),
    }, indent=1) + "\n", encoding="utf-8")
    return sealed


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-dir", type=Path, default=Path("maelstrom-docs/raw/processed/2026-12-20-hyperliquid-shadow-select-v5b"))
    p.add_argument("--plan", type=Path, default=Path("maelstrom-docs/plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json"))
    a = p.parse_args()
    res = run(a.out_dir, a.plan)
    print(json.dumps({k: res[k] for k in res if k not in ("principal", "control", "params")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
