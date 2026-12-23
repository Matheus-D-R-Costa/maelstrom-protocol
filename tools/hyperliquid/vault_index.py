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


# ----------------------------------------------------------------------------- séries mensais (offline)

ELIG_TVL = 100_000.0
MIN_MONTHS, VOL_MONTHS = 3, 6
CAP = 0.20
MIN_VALID = 5
TOP_V2 = 10
DEFAULT_COMMISSION = 0.10
META_MGMT, META_PERF = 0.01, 0.05
PASS_EXCESS, PASS_CAGR, PASS_SHARPE, PASS_DD, PASS_SHARE, PASS_MONTHS = 0.05, 0.15, 1.0, 0.25, 0.40, 12
STOP_EXCESS, STOP_SHARE = 0.03, 0.50

Points = list[tuple[int, float]]


class Vault:
    def __init__(self, addr: str, name: str, av: Points, pnl: Points, commission: float, allow: bool,
                 closed: bool) -> None:
        self.addr, self.name, self.av, self.pnl = addr, name, av, pnl
        self.commission, self.allow, self.closed = commission, allow, closed


def _alltime(detail: dict[str, Any]) -> tuple[Points, Points]:
    for period, h in detail.get("portfolio") or []:
        if period == "allTime":
            return ([(int(t), _num(v)) for t, v in h["accountValueHistory"]],
                    [(int(t), _num(v)) for t, v in h["pnlHistory"]])
    return [], []


def value_at(series: Points, t: int) -> float | None:
    out = None
    for ts, v in series:
        if ts > t:
            break
        out = v
    return out


def month_starts(first_ms: int, last_ms: int) -> list[int]:
    d = datetime.fromtimestamp(first_ms / 1000, timezone.utc)
    y, m = d.year, d.month
    out = []
    while True:
        t = int(datetime(y, m, 1, tzinfo=timezone.utc).timestamp() * 1000)
        if t > last_ms:
            return out
        out.append(t)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def _month_points(series: Points, a: int, b: int) -> list[float]:
    start = value_at(series, a)
    return ([start] if start is not None else []) + [v for t, v in series if a < t <= b]


def month_return(v: Vault, a: int, b: int) -> float | None:
    """Δ PnL acumulado / valor médio da conta enquanto > 0, limitado a −100%. None sem dado no início."""
    p0, p1 = value_at(v.pnl, a), value_at(v.pnl, b)
    pos = [x for x in _month_points(v.av, a, b) if x > 0]
    if p0 is None or p1 is None or not pos:
        return None
    return max(-1.0, (p1 - p0) / statistics.mean(pos))


def monthly(v: Vault, cuts: list[int]) -> list[float | None]:
    """Retorno do mês k = [cuts[k], cuts[k + 1])."""
    return [month_return(v, cuts[k], cuts[k + 1]) for k in range(len(cuts) - 1)]


def eligible(v: Vault, rets: list[float | None], cuts: list[int], k: int, require_allow: bool) -> bool:
    """No corte cuts[k]: conta viva, TVL médio do mês anterior ≥ 100 mil (zeros incluídos), ≥ 3 meses completos."""
    if k < 1 or (require_allow and not v.allow):
        return False
    at = value_at(v.av, cuts[k])
    prev = _month_points(v.av, cuts[k - 1], cuts[k])
    if not at or at <= 0 or not prev or statistics.mean(prev) < ELIG_TVL:
        return False
    return sum(r is not None for r in rets[:k]) >= MIN_MONTHS


def _recent(rets: list[float | None], k: int) -> list[float]:
    return [r for r in rets[:k] if r is not None][-VOL_MONTHS:]


def weights(variant: str, cands: list[Vault], rets: dict[str, list[float | None]], cuts: list[int],
            k: int) -> dict[str, float]:
    if variant == "V0":
        return {v.addr: min(1 / len(cands), CAP) for v in cands} if cands else {}
    stats = {}
    for v in cands:
        pnl = value_at(v.pnl, cuts[k])
        xs = _recent(rets[v.addr], k)
        if pnl is None or pnl <= 0 or len(xs) < MIN_MONTHS:
            continue
        sd = statistics.stdev(xs)
        if sd > 0:
            stats[v.addr] = (statistics.mean(xs) / sd, sd)
    if variant == "V2":
        stats = dict(sorted(stats.items(), key=lambda kv: (-kv[1][0], kv[0]))[:TOP_V2])
    inv = {a: 1 / sd for a, (_, sd) in stats.items()}
    total = sum(inv.values())
    return {a: min(CAP, x / total) for a, x in inv.items()}


def simulate(variant: str, vaults: dict[str, Vault], hlp: list[float | None], rets: dict[str, list[float | None]],
             cuts: list[int], start: int, require_allow: bool) -> dict[str, Any]:
    """Meses start..fim. Retorno líquido das duas camadas de taxa; contribuição por vault antes da taxa do Meta-Vault."""
    nav = hwm = 1.0
    out: list[float] = []
    contrib: dict[str, float] = defaultdict(float)
    index: dict[str, list[float]] = {}            # addr → [índice bruto, máximo]
    picked: set[str] = set()
    n_held, hlp_share, valid = [], [], 0
    for k in range(start, len(cuts) - 1):
        cands = [v for v in vaults.values() if eligible(v, rets[v.addr], cuts, k, require_allow)]
        valid += len(cands) >= MIN_VALID
        w = weights(variant, cands, rets, cuts, k)
        index = {a: index[a] if a in index and index[a][0] > 0 else [1.0, 1.0] for a in w}   # zerada: recompra do zero
        gross = 0.0
        for a, wa in w.items():
            r = rets[a][k] or 0.0
            idx, peak = index[a]
            new = idx * (1 + r)
            fee = vaults[a].commission * max(0.0, new - peak) / idx
            index[a] = [new, max(peak, new)]
            contrib[a] += wa * (r - fee)
            gross += wa * (r - fee)
            picked.add(a)
        wh = 1 - sum(w.values())
        h = hlp[k] or 0.0
        contrib["HLP"] += wh * h
        gross += wh * h
        pre = nav * (1 + gross) - nav * META_MGMT / 12
        fee = META_PERF * max(0.0, pre - hwm)
        new_nav = pre - fee
        hwm = max(hwm, new_nav)
        out.append(new_nav / nav - 1)
        nav = new_nav
        n_held.append(len(w))
        hlp_share.append(wh)
    closed_picked = [a for a in picked if vaults[a].closed]
    return {"rets": out, "contrib": dict(contrib), "valid_months": valid,
            "avg_vaults": statistics.mean(n_held), "avg_hlp_weight": statistics.mean(hlp_share),
            "picked": len(picked), "picked_closed_now": len(closed_picked),
            "picked_closed_contrib": sum(contrib[a] for a in closed_picked)}


def series_metrics(rets: list[float], months: list[int], contrib: dict[str, float] | None = None) -> dict[str, Any]:
    def cagr(xs: list[float]) -> float:
        return math.prod(1 + x for x in xs) ** (12 / len(xs)) - 1 if xs else 0.0

    eq = peak = 1.0
    dd = 0.0
    for x in rets:
        eq *= 1 + x
        peak = max(peak, eq)
        dd = max(dd, 1 - eq / peak)
    half = len(rets) // 2
    years: dict[str, list[float]] = defaultdict(list)
    for x, t in zip(rets, months):
        years[datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y")].append(x)
    sd = statistics.pstdev(rets)
    out = {"months": len(rets), "cagr": cagr(rets), "total_return": math.prod(1 + x for x in rets) - 1,
           "sharpe": statistics.mean(rets) / sd * math.sqrt(12) if sd else 0.0, "max_drawdown": dd,
           "halves_cagr": [cagr(rets[:half]), cagr(rets[half:])],
           "years": {y: math.prod(1 + x for x in xs) - 1 for y, xs in sorted(years.items())}}
    if contrib is not None:
        total = sum(contrib.values())
        users = {a: c for a, c in contrib.items() if a != "HLP"}
        out["max_vault_share"] = max(users.values()) / total if users and total > 0 else None
        out["top_vault"] = max(users, key=users.get) if users else None
    return out


def passes(m: dict[str, Any], hlp: dict[str, Any], valid: int) -> bool:
    share_ok = m["max_vault_share"] is None or m["max_vault_share"] <= PASS_SHARE
    risk_ok = m["sharpe"] >= PASS_SHARPE or (m["sharpe"] > hlp["sharpe"] and m["max_drawdown"] <= PASS_DD)
    return (valid >= PASS_MONTHS and m["cagr"] >= hlp["cagr"] + PASS_EXCESS and m["cagr"] >= PASS_CAGR and risk_ok
            and all(h > 0 for h in m["halves_cagr"]) and share_ok)


def viable(m: dict[str, Any], hlp: dict[str, Any]) -> bool:
    share_ok = m["max_vault_share"] is None or m["max_vault_share"] <= STOP_SHARE
    return m["cagr"] >= hlp["cagr"] + STOP_EXCESS and m["sharpe"] >= hlp["sharpe"] and share_ok


def verdict(res: dict[str, dict[str, Any]], hlp: dict[str, Any], valid: int) -> str:
    if any(passes(m, hlp, valid) for m in res.values()):
        return "PASSAR"
    if valid < PASS_MONTHS:
        return "INCONCLUSIVO"
    return "INCONCLUSIVO" if any(viable(m, hlp) for m in res.values()) else "PARAR"


def load_vaults() -> tuple[dict[str, Vault], Vault]:
    rows = {r["summary"]["vaultAddress"].lower(): r for r in load_list()}
    vaults, hlp = {}, None
    for path in sorted((OUT / "details").glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        addr = path.stem
        av, pnl = _alltime(d)
        v = Vault(addr, d.get("name", ""), av, pnl, _num(d.get("leaderCommission"), DEFAULT_COMMISSION),
                  bool(d.get("allowDeposits")), bool(d.get("isClosed")))
        k = kind(rows[addr]) if addr in rows else "normal"
        if k == "parent":
            hlp = v
        elif k == "normal":
            vaults[addr] = v
    if hlp is None:
        raise RuntimeError("HLP sem detalhes")
    return vaults, hlp


def analyze() -> dict[str, Any]:
    rows = load_list()
    if (absent := [a for a in selection(rows, collect_floor(rows)) if not _detail_path(a).exists()]):
        raise RuntimeError(f"detalhes faltando em {len(absent)} vaults: rode `details`")
    vaults, hlp_v = load_vaults()
    first = min(t for v in [*vaults.values(), hlp_v] for t, _ in v.av[:1])
    last = max(t for v in [*vaults.values(), hlp_v] for t, _ in v.av[-1:])
    cuts = month_starts(first, last)
    rets = {a: monthly(v, cuts) for a, v in vaults.items()}
    hlp = monthly(hlp_v, cuts)
    out: dict[str, Any] = {"vaults": len(vaults), "vaults_closed_now": sum(v.closed for v in vaults.values()),
                           "commissions": dict(sorted(
                               {str(v.commission): sum(1 for u in vaults.values() if u.commission == v.commission)
                                for v in vaults.values()}.items())),
                           "allow_false": sum(not v.allow for v in vaults.values()), "runs": {}}
    for label, allow in (("main", False), ("allow_deposits", True)):
        counts = [sum(eligible(v, rets[a], cuts, k, allow) for a, v in vaults.items()) for k in range(len(cuts) - 1)]
        start = next((k for k, n in enumerate(counts) if n >= MIN_VALID), None)
        if start is None:
            out["runs"][label] = {"eligible_counts": counts, "start": None}
            continue
        months = cuts[start:len(cuts) - 1]
        h = [x or 0.0 for x in hlp[start:]]
        hm = series_metrics(h, months)
        res, extra = {}, {}
        for variant in ("V0", "V1", "V2"):
            sim = simulate(variant, vaults, hlp, rets, cuts, start, allow)
            res[variant] = {**series_metrics(sim["rets"], months, sim["contrib"]),
                            **{k: v for k, v in sim.items() if k not in ("rets", "contrib")}}
            extra[variant] = {"rets": sim["rets"],
                              "top_contrib": dict(sorted(sim["contrib"].items(), key=lambda kv: -abs(kv[1]))[:10])}
        valid = res["V0"]["valid_months"]
        out["runs"][label] = {"start_cut": cuts[start], "last_cut": cuts[-2], "eligible_counts": counts[start:],
                              "valid_months": valid, "hlp": {**hm, "rets": h}, "results": res, "detail": extra,
                              "verdict": verdict(res, hm, valid)}
    out["verdict"] = out["runs"]["main"].get("verdict")
    out["names"] = {a: v.name for a, v in vaults.items()}
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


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
        out = analyze()
        res = {"vaults": out["vaults"], "verdict": out["verdict"],
               **{k: {kk: vv for kk, vv in r.items() if kk not in ("results", "detail", "hlp", "eligible_counts")}
                  for k, r in out["runs"].items()}}
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
