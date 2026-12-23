"""Índice curado de *User Vaults* contra 100% HLP (SOMENTE LEITURA, gratuito) — D-023.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-23-hyperliquid-vault-index.md.

    python3 -m tools.hyperliquid.vault_index list       # 1 download da lista estática de vaults
    python3 -m tools.hyperliquid.vault_index estimate   # offline: quantos vaults passam no corte de coleta
    python3 -m tools.hyperliquid.vault_index details --pilot   # 1 aberto + 1 fechado
    python3 -m tools.hyperliquid.vault_index details           # retoma do disco
    python3 -m tools.hyperliquid.vault_index manifest
    python3 -m tools.hyperliquid.vault_index analyze    # offline

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá).
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import ProbeClient, _num
from tools.hyperliquid.momentum_oos import _log_run, write_manifest

VAULTS_URL = "https://stats-data.hyperliquid.xyz/Mainnet/vaults"
COLLECT_MIN, COLLECT_MIN_HIGH, COLLECT_MAX_COUNT = 10_000.0, 25_000.0, 1_500
MAX_WEIGHT_PER_MINUTE = 960
MIN_PAUSE = 0.5
OUT = Path("maelstrom-docs/raw/processed/2026-12-23-hyperliquid-vault-index")
SUBS = ("stats", "details")


# ----------------------------------------------------------------------------- lista e corte de coleta

def fetch_list() -> dict[str, Any]:
    (OUT / "stats").mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    resp = requests.get(VAULTS_URL, timeout=120, headers={"User-Agent": "maelstrom-vault-index/1"})
    run = {"utc": started, "kind": "vault-list", "calls": 1, "weight": 0,
           "status_counts": {str(resp.status_code): 1}, "stop": None if resp.ok else f"HTTP {resp.status_code}"}
    if resp.ok:
        (OUT / "stats" / "vaults.json").write_bytes(resp.content)
        run["rows"] = len(resp.json())
    path = OUT / "requests.json"
    runs = json.loads(path.read_text(encoding="utf-8"))["runs"] if path.exists() else []
    path.write_text(json.dumps({"runs": runs + [run]}, indent=1) + "\n", encoding="utf-8")
    return run


def load_list() -> list[dict[str, Any]]:
    return json.loads((OUT / "stats" / "vaults.json").read_text(encoding="utf-8"))


def kind(row: dict[str, Any]) -> str:
    return ((row.get("summary") or {}).get("relationship") or {}).get("type", "normal")


def max_abs_alltime_pnl(row: dict[str, Any]) -> float:
    for period, values in row.get("pnls") or []:
        if period == "allTime":
            return max((abs(_num(v)) for v in values), default=0.0)
    return 0.0


def selection(rows: list[dict[str, Any]], floor: float) -> list[str]:
    """HLP + vaults não-child com max(|PnL allTime|) ≥ floor ou TVL ≥ floor."""
    out = []
    for r in rows:
        k = kind(r)
        if k == "child":
            continue
        s = r["summary"]
        if k == "parent" or max_abs_alltime_pnl(r) >= floor or _num(s.get("tvl")) >= floor:
            out.append(s["vaultAddress"].lower())
    return sorted(set(out))


def collect_floor(rows: list[dict[str, Any]]) -> float:
    return COLLECT_MIN if len(selection(rows, COLLECT_MIN)) <= COLLECT_MAX_COUNT else COLLECT_MIN_HIGH


def estimate() -> dict[str, Any]:
    rows = load_list()
    kinds = defaultdict(int)
    for r in rows:
        kinds[kind(r)] += 1
    floor = collect_floor(rows)
    sel = selection(rows, floor)
    closed = {r["summary"]["vaultAddress"].lower() for r in rows if r["summary"].get("isClosed")}
    out = {"rows": len(rows), "kinds": dict(kinds), "count_at_10k": len(selection(rows, COLLECT_MIN)),
           "count_at_25k": len(selection(rows, COLLECT_MIN_HIGH)), "floor": floor, "selected": len(sel),
           "selected_closed": sum(a in closed for a in sel), "weight_est": 20 * len(sel)}
    (OUT / "estimate.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


# ----------------------------------------------------------------------------- detalhes

def _client() -> ProbeClient:
    s = requests.Session()
    s.headers["User-Agent"] = "maelstrom-vault-index/1"
    return ProbeClient(s, max_info_calls=10_000, max_weight_per_minute=MAX_WEIGHT_PER_MINUTE, min_pause=MIN_PAUSE)


def _detail_path(addr: str) -> Path:
    return OUT / "details" / f"{addr}.json"


def fetch_details(pilot: bool) -> dict[str, Any]:
    rows = load_list()
    sel = selection(rows, collect_floor(rows))
    if pilot:
        by = {r["summary"]["vaultAddress"].lower(): r["summary"] for r in rows}
        opened = [a for a in sel if not by[a].get("isClosed") and kind({"summary": by[a]}) == "normal"]
        closed = [a for a in sel if by[a].get("isClosed")]
        sel = opened[:1] + closed[:1]
    (OUT / "details").mkdir(parents=True, exist_ok=True)
    client, stop = _client(), None
    for addr in sel:
        path = _detail_path(addr)
        if path.exists():
            continue
        res, err = client.info({"type": "vaultDetails", "vaultAddress": addr}, f"vaultDetails:{addr[:10]}")
        if err or client.rate_limited or not isinstance(res, dict):
            stop = f"{addr}: {err or ('HTTP 429' if client.rate_limited else 'resposta inesperada')}"
            break
        path.write_text(json.dumps(res, separators=(",", ":")) + "\n", encoding="utf-8")
    return _log_run("details-pilot" if pilot else "details", client, stop,
                    {"vaults": len(sel), "max_weight_per_minute": MAX_WEIGHT_PER_MINUTE}, root=OUT)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["list", "estimate", "details", "manifest", "analyze"])
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    if a.cmd == "list":
        res: Any = fetch_list()
    elif a.cmd == "estimate":
        res = estimate()
    elif a.cmd == "details":
        res = fetch_details(a.pilot)
    elif a.cmd == "manifest":
        res = write_manifest(OUT, SUBS)
    else:
        raise SystemExit("analyze: ainda não implementado")
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
