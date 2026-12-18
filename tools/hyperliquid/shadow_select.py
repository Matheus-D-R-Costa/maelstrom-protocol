"""Etapa 1 do forward shadow: triagem de longo prazo sobre o leaderboard completo e congelamento das watchlists.

Somente leitura (leaderboard público + /info), sem chave, ordem ou capital. Regras fixadas aqui antes de ver perfis.
Fills usam o `perp_fills()` corrigido do Gate 2 (ordem estável por time + cadeia startPosition; nunca por tid).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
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

MIN_ACCOUNT_VALUE = 25_000.0
MAX_ACCOUNT_VALUE = 5_000_000.0  # corta Mega-Leviathans (quase todos MM/HFT); mesma faixa nos dois grupos
MIN_ALLTIME_PNL = 50_000.0
MAX_ALLTIME_ROI = 10.0        # ROI > 1000% = provável distorção por depósito/saque
MIN_MONTH_VOLUME = 25_000.0
MAX_OPEN_POSITIONS = 10       # clearinghouseState: bots multi-ativo violam a regra de 1 posição por trader
MIN_MONTH_TURNOVER = 0.5      # volume 30d / accountValue: corta contas quase inativas (igual para os dois grupos)
MAX_MONTH_TURNOVER = 30.0     # corta HFT (igual para os dois grupos)
MAX_CANDIDATES = 300          # teto de candidatos avaliados até fechar PRINCIPAL_SIZE aprovados
MAX_FILLS_PER_DAY = 100.0
MIN_HOLD_MIN, MAX_HOLD_MIN = 60.0, 14 * 24 * 60.0
MIN_CLOSED_CYCLES = 3
PRINCIPAL_SIZE = 10
CONTROL_SIZE = 10
CONTROL_MAX_FETCH = 250
SEED = 20261218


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
    """Retorna (elegíveis do eixo tamanho x performance, elegíveis só de tamanho+atividade para o controle)."""
    size_active, perf = [], []
    for row in rows:
        if not row.get("ethAddress"):
            continue
        p = profile_row(row)
        if not MIN_ACCOUNT_VALUE <= p["account_value"] <= MAX_ACCOUNT_VALUE or p["month_vlm"] < MIN_MONTH_VOLUME or not MIN_MONTH_TURNOVER <= p["month_turnover"] <= MAX_MONTH_TURNOVER:
            continue
        size_active.append(p)
        if (p["alltime_pnl"] >= MIN_ALLTIME_PNL and 0 < p["alltime_roi"] <= MAX_ALLTIME_ROI and p["month_pnl"] > 0):
            perf.append(p)
    return sorted(perf, key=lambda p: (-p["alltime_pnl"], p["address"])), sorted(size_active, key=lambda p: p["address"])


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


def copiability(fills: list[dict[str, Any]], complete: bool, days: float = 30.0,
                open_positions: int | None = None) -> dict[str, Any]:
    nat = native_fills(fills)
    cycles = [c for c in position_cycles(nat) if c["t_close"] is not None and not c["pre"]]
    durs = [(c["t_close"] - c["t_open"]) / 60_000 for c in cycles]
    hold = statistics.median(durs) if durs else None
    fpd = len(nat) / days
    out = {"complete": complete, "native_fills": len(nat), "fills_per_day": fpd, "closed_cycles": len(cycles),
           "hold_median_min": hold, "hold_fifo_min": estimate_hold_minutes(nat) if nat else None,
           "jumps": startposition_jumps(nat), "martingale": bool(nat) and martingale_signal(nat),
           "hedger": bool(nat) and hedger_funding_proxy(nat), "assets": sorted({f["coin"] for f in nat})}
    out["hft"] = (not complete) or fpd > MAX_FILLS_PER_DAY or (hold is not None and hold < MIN_HOLD_MIN)
    out["swing_ok"] = len(cycles) >= MIN_CLOSED_CYCLES and hold is not None and MIN_HOLD_MIN <= hold <= MAX_HOLD_MIN
    out["too_many_positions"] = open_positions is not None and open_positions > MAX_OPEN_POSITIONS
    out["passed"] = bool(nat) and not out["too_many_positions"] and not out["hft"] and not out["martingale"] and not out["hedger"] \
        and out["swing_ok"] and out["jumps"] == 0
    out["reasons"] = [k for k in ("hft", "martingale", "hedger") if out[k]] + \
        ([] if out["swing_ok"] else ["swing"]) + (["jumps"] if out["jumps"] else []) + ([] if nat else ["no_native_fills"]) + (["positions"] if out["too_many_positions"] else [])
    return out


def control_pool(size_active: list[dict[str, Any]], principal: set[str]) -> list[dict[str, Any]]:
    """Pool do controle: tamanho+atividade, sem filtro de PnL, estritamente disjunto do Principal."""
    return [p for p in size_active if p["address"] not in principal]


def sha_of(body: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def load_cache(dirs: list[Path]) -> dict[str, dict[str, Any]]:
    """Fills de 30d já consultados hoje (execuções anteriores): {address: {"fills", "complete"}}."""
    cache: dict[str, dict[str, Any]] = {}
    for d in dirs:
        try:
            with gzip.open(d / "fills-30d.json.gz", "rt") as fh:
                fills = json.load(fh)
            meta = json.loads((d / "candidates.json").read_text())
        except FileNotFoundError:
            continue
        complete = {c["address"]: c["complete"] for c in meta["candidates"] + meta["control_tried"]}
        for addr, fl in fills.items():
            if addr in complete:
                cache[addr] = {"fills": fl, "complete": complete[addr]}
    return cache


def evaluate(client: ProbeClient, p: dict[str, Any], start_ms: int, end_ms: int, store: dict[str, Any],
             cache: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    if cache and p["address"] in cache:
        c = cache[p["address"]]
        h = {"fills": [f for f in c["fills"] if _num(f.get("time")) >= start_ms], "complete_30d": c["complete"],
             "error": None}
    else:
        h = fetch_user_history(client, p["address"], start_ms, end_ms, max_pages=3)
    state, err = client.info({"type": "clearinghouseState", "user": p["address"]}, f"state:{p['address'][:8]}")
    positions = []
    if isinstance(state, dict):
        positions = [x.get("position", {}).get("coin") for x in state.get("assetPositions") or []]
    store[p["address"]] = h["fills"]
    return {**p, **copiability(h["fills"], bool(h["complete_30d"]), open_positions=len(positions) if isinstance(state, dict) else None), "open_positions_now": positions, "state_error": err,
            "history_error": h["error"]}


def run(out_dir: Path, plan_path: Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-shadow-select/1"
    resp = session.get(LEADERBOARD_URL, timeout=120)
    resp.raise_for_status()
    rows = resp.json()["leaderboardRows"]
    perf, size_active = stage1(rows)
    now = int(datetime.now(timezone.utc).timestamp() * 1000)
    start = now - 30 * DAY_MS
    client = ProbeClient(session, max_info_calls=700)
    fills_store: dict[str, Any] = {}
    cache = load_cache([Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-shadow-select"),
                        Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-shadow-select-v2"),
                        Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-shadow-select-v3")])
    cands: list[dict[str, Any]] = []
    for p in perf[:MAX_CANDIDATES]:
        if sum(c["passed"] for c in cands) >= PRINCIPAL_SIZE or client.rate_limited:
            break
        cands.append(evaluate(client, p, start, now, fills_store, cache))
    passed = [c for c in cands if c["passed"]]
    principal = passed[:PRINCIPAL_SIZE]
    pool = control_pool(size_active, {c["address"] for c in principal})
    rng = random.Random(SEED)
    rng.shuffle(pool)
    control, control_tried = [], []
    for p in pool[:CONTROL_MAX_FETCH]:
        if len(control) >= CONTROL_SIZE or client.rate_limited:
            break
        c = evaluate(client, p, start, now, fills_store, cache)
        control_tried.append(c)
        if c["passed"]:
            control.append(c)
    keep = ("address", "account_value", "alltime_pnl", "alltime_roi", "month_pnl", "month_vlm", "pnl_per_volume",
            "hold_median_min", "closed_cycles", "fills_per_day", "assets", "open_positions_now")
    body = {"frozen_utc": datetime.fromtimestamp(now / 1000, timezone.utc).isoformat(),
            "window_start_utc": datetime.fromtimestamp(start / 1000, timezone.utc).isoformat(),
            "leaderboard_rows": len(rows), "rank": "alltime_pnl_desc", "stage1_perf_eligible": len(perf), "stage1_size_active": len(size_active),
            "params": {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))},
            "cache_hits": sum(1 for c in cands + control_tried if c["address"] in cache), "cache_hits": sum(1 for c in cands + control_tried if c["address"] in cache), "candidates_evaluated": len(cands), "candidates_passed": len(passed),
            "control_fetched": len(control_tried), "control_passed": len(control),
            "principal": [{k: c[k] for k in keep} for c in principal],
            "control": [{k: c[k] for k in keep} for c in control]}
    assert not {c["address"] for c in principal} & {c["address"] for c in control}, "controle não é disjunto"
    sealed = {**body, "sha256": sha_of(body)}
    plan_path.write_text(json.dumps(sealed, indent=1, ensure_ascii=False) + "\n")
    (out_dir / "candidates.json").write_text(json.dumps({"candidates": cands, "control_tried": control_tried}, indent=1) + "\n")
    with gzip.open(out_dir / "fills-30d.json.gz", "wt") as fh:
        json.dump(fills_store, fh, separators=(",", ":"))
    (out_dir / "requests.json").write_text(json.dumps({"calls": client.calls, "rate_limited": client.rate_limited,
                                                       "http_429": sum(1 for r in client.request_log if r.get("status") == 429)}) + "\n")
    return sealed


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-dir", type=Path, default=Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-shadow-select-v4"))
    p.add_argument("--plan", type=Path, default=Path("maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json"))
    a = p.parse_args()
    res = run(a.out_dir, a.plan)
    print(json.dumps({k: res[k] for k in res if k not in ("principal", "control", "params")}, indent=1))


if __name__ == "__main__":
    main()
