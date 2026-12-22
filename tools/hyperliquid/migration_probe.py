"""Sonda kill-fast do grafo de migração (Bloco 3), SOMENTE LEITURA, só POST /info gratuito.

Wiki: maelstrom-docs/wiki/troca-carteiras-hyperliquid.md. Contas que lucraram em perps, zeraram o saldo perp sem
quebrar e transferiram capital para outra carteira interna: a carteira de destino está ativa, lucrativa, fora do
leaderboard e passa no filtro de copiabilidade (swing) da v5b?

    python3 -m tools.hyperliquid.migration_probe candidates --min-pnl 200000 --max-pnl 1000000
    python3 -m tools.hyperliquid.migration_probe run --min-pnl 200000 --max-pnl 1000000 --name mid20

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá).
"""

from __future__ import annotations

import argparse
import gzip
import json
import random
import time
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import DAY_MS, ProbeClient, _num
from tools.hyperliquid.gate_v5b import CACHE, LEADERBOARD_SNAPSHOT, PIT_CACHE, load_cache, strip_perp
from tools.hyperliquid.shadow_select import evaluate_copiability
from tools.hyperliquid.v6_index import account_value, last_perp_pnl, spot_stables

SEED = 20261222
SAMPLE_N = 20
MIN_PEAK_AV = 50_000.0        # teve saldo relevante
MAX_LAST_AV = 1_000.0         # zerou o saldo perp
KEEP_FRACTION = 0.8           # lucro final >= 80% do pico de lucro: saiu no lucro, não quebrou
MIN_TRANSFER_USD = 10_000.0   # transferência interna relevante
MIN_ACTIVE_AV = 10_000.0      # destino ativo: saldo efetivo (perp + stablecoins do spot)
MAX_DESTINATIONS = 15
INTERNAL = ("send", "subAccountTransfer", "spotTransfer", "internalTransfer")
HLP_VAULT = "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"
MAX_WEIGHT_PER_MINUTE = 600
MIN_PAUSE = 1.0
OUT_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-migration-probe")


def is_system(addr: str) -> bool:
    """Endereços de sistema da Hyperliquid (bridge HyperEVM 0x2000…, HYPE 0x2222…)."""
    a = addr.lower()
    return a.startswith("0x20000000000000000000") or a == "0x" + "2" * 40


def exit_stats(perp: dict[str, Any] | None) -> dict[str, float] | None:
    pnl = sorted((_num(t), _num(v)) for t, v in (perp or {}).get("pnlHistory") or [])
    av = sorted((_num(t), _num(v)) for t, v in (perp or {}).get("accountValueHistory") or [])
    if not pnl or not av:
        return None
    return {"perp_pnl": pnl[-1][1], "peak_pnl": max(v for _, v in pnl), "peak_av": max(v for _, v in av),
            "last_av": av[-1][1]}


def candidates(cache: dict[str, Any], min_pnl: float, max_pnl: float) -> list[dict[str, Any]]:
    """Saíram no lucro: PnL perp final na faixa, pico de saldo >= 50 mil, saldo final < 1 mil, lucro >= 80% do pico."""
    out = []
    for a in sorted(cache):
        s = exit_stats(cache[a])
        if (s and min_pnl <= s["perp_pnl"] < max_pnl and s["peak_av"] >= MIN_PEAK_AV and s["last_av"] < MAX_LAST_AV
                and s["perp_pnl"] >= KEEP_FRACTION * s["peak_pnl"]):
            out.append({"address": a, **s})
    return out


def sample(cands: list[dict[str, Any]], n: int = SAMPLE_N) -> list[dict[str, Any]]:
    ordered = sorted(cands, key=lambda c: c["address"])
    return sorted(random.Random(SEED).sample(ordered, min(n, len(ordered))), key=lambda c: c["address"])


def classify_ledger(addr: str, ledger: list[dict[str, Any]]) -> dict[str, Any]:
    """Saídas da conta: transferências internas relevantes (destino de usuário), bridge de sistema e saques."""
    addr = addr.lower()
    internal: list[dict[str, Any]] = []
    bridge = withdraw = 0.0
    for row in ledger:
        d = row.get("delta") or {}
        kind = d.get("type")
        usd = _num(d.get("usdcValue") or d.get("usdc"))
        if kind == "withdraw":
            withdraw += usd
        if kind not in INTERNAL or str(d.get("user", "")).lower() != addr:
            continue
        dest = str(d.get("destination", "")).lower()
        if not dest or dest == addr:
            continue
        if is_system(dest):
            bridge += usd
        elif usd >= MIN_TRANSFER_USD and dest != HLP_VAULT:
            internal.append({"t": row.get("time"), "type": kind, "usd": usd, "dest": dest})
    route = "internal" if internal else "bridge" if bridge else "withdraw" if withdraw else "unknown"
    return {"route": route, "internal": internal, "bridge_usd": bridge, "withdraw_usd": withdraw}


def top_destinations(results: list[dict[str, Any]], k: int = MAX_DESTINATIONS) -> list[dict[str, Any]]:
    total: dict[str, dict[str, Any]] = {}
    for r in results:
        for t in r.get("internal", []):
            d = total.setdefault(t["dest"], {"dest": t["dest"], "received_usd": 0.0, "from": set()})
            d["received_usd"] += t["usd"]
            d["from"].add(r["address"])
    ranked = sorted(total.values(), key=lambda d: (-d["received_usd"], d["dest"]))[:k]
    return [{**d, "from": sorted(d["from"])} for d in ranked]


def leaderboard_addrs() -> set[str]:
    rows = json.loads(gzip.open(LEADERBOARD_SNAPSHOT, "rt", encoding="utf-8").read())["rows"]
    return {r["ethAddress"].lower() for r in rows}


def run(min_pnl: float, max_pnl: float, name: str) -> dict[str, Any]:
    cache = load_cache(CACHE) | load_cache(PIT_CACHE)
    cands = candidates(cache, min_pnl, max_pnl)
    picked = sample(cands)
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-migration-probe/1"
    client = ProbeClient(session, max_info_calls=300, max_weight_per_minute=MAX_WEIGHT_PER_MINUTE, min_pause=MIN_PAUSE)
    out: dict[str, Any] = {"utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seed": SEED,
                           "band": [min_pnl, max_pnl], "candidates": len(cands), "sampled": len(picked),
                           "stop": None, "accounts": [], "destinations": [], "copiability": []}

    def call(payload: dict[str, Any], label: str) -> Any:
        res, err = client.info(payload, label)
        if err or client.rate_limited:
            raise RuntimeError(f"{label}: {err or 'HTTP 429'}")
        return res

    try:
        for c in picked:                                   # etapa 1: rastro de saída
            ledger = call({"type": "userNonFundingLedgerUpdates", "user": c["address"], "startTime": 0},
                          f"ledger:{c['address'][:8]}")
            out["accounts"].append({**c, "ledger_rows": len(ledger), **classify_ledger(c["address"], ledger)})
        lb = leaderboard_addrs()
        for d in top_destinations(out["accounts"]):        # etapa 2: destino ativo, lucrativo, fora do leaderboard?
            st = call({"type": "clearinghouseState", "user": d["dest"]}, f"state:{d['dest'][:8]}")
            sp = call({"type": "spotClearinghouseState", "user": d["dest"]}, f"spot:{d['dest'][:8]}")
            pf = call({"type": "portfolio", "user": d["dest"]}, f"portfolio:{d['dest'][:8]}")
            eff = account_value(st) + (spot_stables(sp) or 0.0)
            pnl = last_perp_pnl(strip_perp(pf))
            out["destinations"].append({**d, "in_leaderboard": d["dest"] in lb, "effective_av": eff, "perp_pnl": pnl,
                                        "open_positions": len(st.get("assetPositions") or []),
                                        "active_profitable": eff >= MIN_ACTIVE_AV and (pnl or 0) > 0})
        now = int(time.time() * 1000)
        for d in out["destinations"]:                      # etapa 3: copiabilidade da v5b
            if not d["active_profitable"]:
                continue
            ev = evaluate_copiability(client, {"address": d["dest"]}, now - 30 * DAY_MS, now, {})
            if ev.get("state_error") or ev.get("history_error") or client.rate_limited:
                raise RuntimeError(f"copiability:{d['dest'][:8]}: {ev.get('state_error') or ev.get('history_error')}")
            out["copiability"].append({"dest": d["dest"], "in_leaderboard": d["in_leaderboard"],
                                       **{k: ev.get(k) for k in ("passed", "reasons", "closed_cycles", "hold_median_min",
                                                                 "fills_per_day", "opposite_overlap",
                                                                 "open_positions_now")}})
    except RuntimeError as exc:
        out["stop"] = str(exc)
    statuses = [r["status"] for r in client.request_log]
    out.update(utc_end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), calls=client.calls,
               weight=sum(r["weight_estimate"] for r in client.request_log),
               status_counts={str(s): statuses.count(s) for s in set(statuses)})
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"probe-{name}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return summary(out)


def summary(out: dict[str, Any]) -> dict[str, Any]:
    routes = [a["route"] for a in out["accounts"]]
    dests = out["destinations"]
    return {"candidates": out["candidates"], "sampled": out["sampled"], "stop": out["stop"], "calls": out.get("calls"),
            "status_counts": out.get("status_counts"), "routes": {r: routes.count(r) for r in sorted(set(routes))},
            "destinations": len(dests), "active_profitable": sum(d["active_profitable"] for d in dests),
            "active_profitable_off_lb": sum(d["active_profitable"] and not d["in_leaderboard"] for d in dests),
            "copiable": sum(bool(c["passed"]) for c in out["copiability"]),
            "copiable_off_lb": sum(bool(c["passed"]) and not c["in_leaderboard"] for c in out["copiability"])}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["candidates", "run"])
    p.add_argument("--min-pnl", type=float, required=True)
    p.add_argument("--max-pnl", type=float, required=True)
    p.add_argument("--name", default="sample")
    a = p.parse_args()
    if a.cmd == "candidates":
        cands = candidates(load_cache(CACHE) | load_cache(PIT_CACHE), a.min_pnl, a.max_pnl)
        print(json.dumps({"candidates": len(cands), "sample": [c["address"] for c in sample(cands)]}, indent=1))
    else:
        print(json.dumps(run(a.min_pnl, a.max_pnl, a.name), indent=1))


if __name__ == "__main__":
    main()
