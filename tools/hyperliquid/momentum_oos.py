"""Momentum fora da amostra 2023–2026 com universo point-in-time (SOMENTE LEITURA, gratuito, só POST /info).

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-22-hyperliquid-momentum-oos.md (D-017).

    python3 -m tools.hyperliquid.momentum_oos meta
    python3 -m tools.hyperliquid.momentum_oos candles --pilot
    python3 -m tools.hyperliquid.momentum_oos candles
    python3 -m tools.hyperliquid.momentum_oos universe     # offline: Top 10/20 por dia e plano do funding
    python3 -m tools.hyperliquid.momentum_oos funding
    python3 -m tools.hyperliquid.momentum_oos analyze      # offline

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá). Retomável: arquivos prontos são pulados.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import ProbeClient, _num
from tools.hyperliquid.momentum import LOOKBACK, M2_EVERY, SIDE_COST, metrics, simulate

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
START_MS = int(datetime(2023, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
VOL_WINDOW = 30
TOP_MAIN, TOP_DIAG = 10, 20
HOLD_AFTER = M2_EVERY                # dias de carteira possíveis depois da decisão
SPAN_GAP_DAYS = 7
FUNDING_PAGE = 500
MAKER_SIDE = 0.0005                  # diagnóstico: 5 bps por lado
YEARS = ("2024", "2025", "2026")
PASS_CAGR, PASS_SHARPE, STOP_CAGR, MAX_SHARE = 0.15, 0.8, 0.08, 0.50
MAX_WEIGHT_PER_MINUTE = 600
MIN_PAUSE = 1.0
OUT = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-momentum-oos")


def _safe(coin: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", coin)


def _client(max_weight: int = MAX_WEIGHT_PER_MINUTE) -> ProbeClient:
    s = requests.Session()
    s.headers["User-Agent"] = "maelstrom-hyperliquid-momentum-oos/1"
    return ProbeClient(s, max_info_calls=10_000, max_weight_per_minute=max_weight, min_pause=MIN_PAUSE)


def _log_run(kind: str, client: ProbeClient, stop: str | None, extra: dict[str, Any],
             root: Path = OUT) -> dict[str, Any]:
    statuses = [r["status"] for r in client.request_log]
    run = {"utc": datetime.now(timezone.utc).isoformat(), "kind": kind, "calls": client.calls,
           "weight": sum(r["weight_estimate"] for r in client.request_log),
           "status_counts": {str(s): statuses.count(s) for s in set(statuses)}, "stop": stop, **extra}
    path = root / "requests.json"
    runs = json.loads(path.read_text(encoding="utf-8"))["runs"] if path.exists() else []
    path.write_text(json.dumps({"runs": runs + [run]}, indent=1) + "\n", encoding="utf-8")
    return run


def _call(client: ProbeClient, payload: dict[str, Any], label: str) -> Any:
    res, err = client.info(payload, label)
    if err or client.rate_limited:
        raise RuntimeError(f"{label}: {err or 'HTTP 429'}")
    return res


# ----------------------------------------------------------------------------- coleta

def fetch_meta() -> dict[str, Any]:
    OUT.mkdir(parents=True, exist_ok=True)
    client, stop = _client(), None
    try:
        meta = _call(client, {"type": "meta"}, "meta")
        end = int(time.time() * 1000) // DAY_MS * DAY_MS          # 00:00 UTC de hoje: só dias completos
        coins = [{"name": u["name"], "delisted": bool(u.get("isDelisted"))} for u in meta["universe"]]
        (OUT / "meta.json").write_text(json.dumps({"end_ms": end, "coins": coins}, indent=1) + "\n", encoding="utf-8")
    except RuntimeError as exc:
        stop = str(exc)
    return _log_run("meta", client, stop, {})


def fetch_candles(pilot: bool) -> dict[str, Any]:
    meta = json.loads((OUT / "meta.json").read_text(encoding="utf-8"))
    coins = meta["coins"]
    if pilot:
        coins = [c for c in coins if c["name"] == "BTC"] + [c for c in coins if c["delisted"]][:1]
    (OUT / "candles").mkdir(parents=True, exist_ok=True)
    client, stop = _client(), None
    try:
        for c in coins:
            path = OUT / "candles" / f"{_safe(c['name'])}.json"
            if path.exists():
                continue
            rows = _call(client, {"type": "candleSnapshot", "req": {"coin": c["name"], "interval": "1d",
                                                                   "startTime": START_MS, "endTime": meta["end_ms"]}},
                         f"candles:{c['name']}")
            keep = [[r["t"], r["c"], r["v"]] for r in rows or [] if int(r["t"]) + DAY_MS <= meta["end_ms"]]
            path.write_text(json.dumps({"coin": c["name"], "delisted": c["delisted"], "candles": keep},
                                       separators=(",", ":")) + "\n", encoding="utf-8")
    except RuntimeError as exc:
        stop = str(exc)
    return _log_run("candles-pilot" if pilot else "candles", client, stop, {})


# ----------------------------------------------------------------------------- universo (offline)

def load_prices() -> tuple[list[int], dict[str, list[float | None]], dict[str, list[float | None]], dict[str, Any]]:
    meta = json.loads((OUT / "meta.json").read_text(encoding="utf-8"))
    raw = {}
    for c in meta["coins"]:
        path = OUT / "candles" / f"{_safe(c['name'])}.json"
        if path.exists():
            raw[c["name"]] = json.loads(path.read_text(encoding="utf-8"))["candles"]
    days = list(range(START_MS, meta["end_ms"], DAY_MS))
    idx = {d: i for i, d in enumerate(days)}
    px: dict[str, list[float | None]] = {}
    dvol: dict[str, list[float | None]] = {}
    for coin, rows in raw.items():
        if not rows:
            continue
        p: list[float | None] = [None] * len(days)
        v: list[float | None] = [None] * len(days)
        for t, c, vol in rows:
            i = idx.get(int(t))
            if i is not None and _num(c) > 0:
                p[i], v[i] = _num(c), _num(c) * _num(vol)
        px[coin], dvol[coin] = p, v
    return days, px, dvol, meta


def top_n(px: dict[str, list[float | None]], dvol: dict[str, list[float | None]], i: int, n: int) -> list[str]:
    """Top n por volume em dólar dos 30 dias até i, entre moedas com fechamento em todos esses 30 dias."""
    if i < VOL_WINDOW - 1:
        return []
    score = {}
    for c, p in px.items():
        window = p[i - VOL_WINDOW + 1:i + 1]
        if all(x is not None for x in window):
            score[c] = sum(dvol[c][i - VOL_WINDOW + 1:i + 1])
    return sorted(score, key=lambda c: (-score[c], c))[:n]


def holding_spans(members: list[list[str]], days: list[int]) -> dict[str, list[list[int]]]:
    """Intervalos [início, fim) em ms em que cada moeda pode estar na carteira (decisão i → dias i+1..i+3)."""
    held: dict[str, set[int]] = {}
    for i, mem in enumerate(members):
        for c in mem:
            held.setdefault(c, set()).update(k for k in range(i + 1, i + 1 + HOLD_AFTER) if k < len(days))
    spans: dict[str, list[list[int]]] = {}
    for c, ks in held.items():
        out: list[list[int]] = []
        for k in sorted(ks):
            if out and k - out[-1][1] <= SPAN_GAP_DAYS:
                out[-1][1] = k
            else:
                out.append([k, k])
        spans[c] = [[days[a], days[b] + DAY_MS] for a, b in out]
    return spans


def build_universe() -> dict[str, Any]:
    days, px, dvol, meta = load_prices()
    tops = {n: [top_n(px, dvol, i, n) for i in range(len(days))] for n in (TOP_MAIN, TOP_DIAG)}
    spans = holding_spans(tops[TOP_DIAG], days)
    hours = sum((b - a) // HOUR_MS for s in spans.values() for a, b in s)
    pages = sum(-(-((b - a) // HOUR_MS) // FUNDING_PAGE) for s in spans.values() for a, b in s)
    start = next(i for i in range(LOOKBACK, len(days)) if len(tops[TOP_MAIN][i]) == TOP_MAIN)
    no_data = [c["name"] for c in meta["coins"] if c["name"] not in px]
    out = {"days": len(days), "start_ms": days[0], "start_day": days[start], "coins_with_candles": len(px),
           "coins_without_candles": no_data,
           "delisted_with_candles": sum(1 for c in meta["coins"] if c["delisted"] and c["name"] in px),
           "delisted_total": sum(1 for c in meta["coins"] if c["delisted"]),
           "ever_top10": sorted({c for m in tops[TOP_MAIN][start:] for c in m}),
           "ever_top20": sorted({c for m in tops[TOP_DIAG] for c in m}),
           "funding_hours": hours, "funding_pages_est": pages, "spans": spans,
           "top10": tops[TOP_MAIN], "top20": tops[TOP_DIAG]}
    (OUT / "universe.json").write_text(json.dumps(out) + "\n", encoding="utf-8")
    return {k: (len(v) if isinstance(v, (list, dict)) and k not in ("coins_without_candles",) else v)
            for k, v in out.items() if k not in ("top10", "top20", "spans")}


def _day_spans(day_set: set[int]) -> list[list[int]]:
    """Dias (ms) → intervalos [início, fim) de dias consecutivos."""
    out: list[list[int]] = []
    for d in sorted(day_set):
        if out and d == out[-1][1]:
            out[-1][1] = d + DAY_MS
        else:
            out.append([d, d + DAY_MS])
    return out


def _span_days(spans: list[list[int]]) -> set[int]:
    return {d for a, b in spans for d in range(a, b, DAY_MS)}


def fetch_days(client: ProbeClient, coin: str, missing: set[int], data: dict[str, Any], path: Path) -> None:
    """Baixa o *funding* dos dias (ms) que faltam, em intervalos contíguos e paginados; grava após cada intervalo.
    A taxa da última hora de um dia vence alguns ms depois das 00:00 seguintes, por isso o pedido vai até b + 1 h − 1 ms."""
    for a, b in _day_spans(missing):
        cursor = a
        while cursor < b:
            page = _call(client, {"type": "fundingHistory", "coin": coin, "startTime": cursor,
                                  "endTime": b + HOUR_MS - 1},
                         f"funding:{coin}")
            data["funding"] += [[f["time"], f["fundingRate"]] for f in page]
            if len(page) < FUNDING_PAGE:
                break
            cursor = int(max(_num(f["time"]) for f in page)) + 1
        data["spans"] = _day_spans(_span_days(data["spans"]) | _span_days([[a, b]]))
        path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def fetch_funding(key: str) -> dict[str, Any]:
    """Etapas: `top10` (oficial) e depois `top20` (diagnóstico), baixando só os dias que ainda faltam."""
    uni = json.loads((OUT / "universe.json").read_text(encoding="utf-8"))
    days = [uni["start_ms"] + i * DAY_MS for i in range(uni["days"])]
    need = holding_spans(uni[key], days)
    (OUT / "funding").mkdir(parents=True, exist_ok=True)
    client, stop = _client(), None
    try:
        for coin, spans in sorted(need.items()):
            path = OUT / "funding" / f"{_safe(coin)}.json"
            data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"coin": coin, "spans": [],
                                                                                         "funding": []}
            fetch_days(client, coin, _span_days(spans) - _span_days(data["spans"]), data, path)
    except RuntimeError as exc:
        stop = str(exc)
    return _log_run(f"funding-{key}", client, stop, {})


def write_manifest(root: Path = OUT, subs: tuple[str, ...] = ("candles", "funding"),
                   pattern: str = "*.json") -> dict[str, Any]:
    """Os dados brutos (subpastas `subs`) ficam fora do git; o manifesto registra contagem e SHA-256 de cada um."""
    files = {}
    for sub in subs:
        for path in sorted((root / sub).glob(pattern)):
            files[f"{sub}/{path.name}"] = {"bytes": path.stat().st_size,
                                           "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    agg = hashlib.sha256("".join(f"{k}:{v['sha256']}\n" for k, v in files.items()).encode()).hexdigest()
    out = {"utc": datetime.now(timezone.utc).isoformat(), "git_ignored": [f"{sub}/" for sub in subs],
           "counts": {sub: sum(k.startswith(sub + "/") for k in files) for sub in subs},
           "total_bytes": sum(v["bytes"] for v in files.values()), "aggregate_sha256": agg, "files": files}
    (root / "manifest.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return {k: v for k, v in out.items() if k != "files"}


# ----------------------------------------------------------------------------- análise (offline)

def daily_funding(days: list[int], spans: list[list[int]], rows: list[list[Any]]) -> list[float | None]:
    """Soma das taxas horárias que vencem em cada dia (hora que termina em t pertence ao dia de t − 1 ms);
    None para dias fora dos intervalos coletados."""
    by_day: dict[int, float] = {}
    for t, r in rows:
        t = int(_num(t)) // HOUR_MS * HOUR_MS
        d = (t - 1) // DAY_MS * DAY_MS
        by_day[d] = by_day.get(d, 0.0) + _num(r)
    covered = {d for a, b in spans for d in range(a, b, DAY_MS) if d + DAY_MS <= b}
    return [by_day.get(d, 0.0) if d in covered else None for d in days]


def verdict(m1: dict[str, Any], m2: dict[str, Any]) -> str:
    def year_pos(m: dict[str, Any]) -> int:
        return sum(1 for y in YEARS if y in m["years"] and m["years"][y]["return"] > 0)

    def year_neg(m: dict[str, Any]) -> int:
        return sum(1 for y in YEARS if y in m["years"] and m["years"][y]["return"] < 0)

    def passes(m: dict[str, Any]) -> bool:
        stable = year_pos(m) >= 2 or all(h > 0 for h in m["halves_cagr"])
        return (m["cagr"] >= PASS_CAGR and m["sharpe"] >= PASS_SHARPE and stable
                and m["max_coin_share"] is not None and m["max_coin_share"] <= MAX_SHARE)

    def fails(m: dict[str, Any]) -> bool:
        return m["cagr"] < STOP_CAGR or year_neg(m) >= 2
    if passes(m1) or passes(m2):
        return "PASSAR"
    if fails(m1) and fails(m2):
        return "PARAR"
    return "INCONCLUSIVO"


def load_funding(days: list[int], px: dict[str, list[float | None]]) -> dict[str, list[float | None]]:
    fund: dict[str, list[float | None]] = {c: [None] * len(days) for c in px}
    for path in sorted((OUT / "funding").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        fund[data["coin"]] = daily_funding(days, data["spans"], data["funding"])
    return fund


def analyze() -> dict[str, Any]:
    days, px, _, meta = load_prices()
    uni = json.loads((OUT / "universe.json").read_text(encoding="utf-8"))
    start = days.index(uni["start_day"])
    fund = load_funding(days, px)
    covered = {c: _span_days(json.loads((OUT / "funding" / f"{_safe(c)}.json").read_text(encoding="utf-8"))["spans"])
               if (OUT / "funding" / f"{_safe(c)}.json").exists() else set() for c in px}
    complete = {key: all(_span_days(s) <= covered[c] for c, s in holding_spans(uni[key], days).items())
                for key in ("top10", "top20")}
    costs = {**SIDE_COST, "maker": MAKER_SIDE}
    if not complete["top10"]:
        raise RuntimeError("funding do top10 incompleto: rode `funding --top top10`")
    out: dict[str, Any] = {"start_day": days[start], "last_day": days[-1], "eval_days": len(days) - 1 - start,
                           "funding_complete": complete, "results": {}}
    for top, key in ((TOP_MAIN, "top10"), (TOP_DIAG, "top20")):
        if not complete[key]:
            continue
        members = uni[key]
        for name in ("M1", "M2", "BTC", "EWU"):
            for scen, cost in costs.items():
                if top == TOP_DIAG and scen == "maker":
                    continue
                sim = simulate(name, days, px, fund, cost, universe=lambda i, m=members: m[i], start=start)
                out["results"][f"{key}|{name}|{scen}"] = {
                    **metrics(sim["rets"], days, sim["contrib"], start=start), "turnover": sim["turnover"],
                    "legs": sim["legs"], "missing_funding_days": sim["missing_funding"]}
    out["verdict"] = verdict(out["results"]["top10|M1|base"], out["results"]["top10|M2|base"])
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["meta", "candles", "universe", "funding", "analyze", "manifest"])
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--top", choices=["top10", "top20"], default="top10")
    a = p.parse_args()
    if a.cmd == "meta":
        res: Any = fetch_meta()
    elif a.cmd == "candles":
        res = fetch_candles(a.pilot)
    elif a.cmd == "universe":
        res = build_universe()
    elif a.cmd == "funding":
        res = fetch_funding(a.top)
    elif a.cmd == "manifest":
        res = write_manifest()
    else:
        out = analyze()
        res = {"verdict": out["verdict"], "eval_days": out["eval_days"]}
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
