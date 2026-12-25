"""Leituras descritivas de D-036, feitas depois do resultado. Não mudam o veredito.

Uso: python3 -m tools.polymarket.maker_gate_audit PASTA BRUTOS_D025
"""
from __future__ import annotations

import gzip
import json
import statistics as st
import sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from tools.polymarket import maker_gate as g


def book_facts(root: Path) -> dict:
    """Quão vazios são os mercados, e se os rivais estimados batem com o campo oficial de concorrência."""
    rows = []
    for p in sorted((root / "raw").glob("snap_*.json.gz")):
        with gzip.open(p, "rt") as f:
            s = json.load(f)
        ms = [m for m in s["markets"].values() if m.get("cat") != "crypto" and m["rate"] > 0]
        ts = [(t, m) for m in ms if (t := g.market_terms(m, s["t"])) and t["cons"] is not None]
        empty = [t for t, _ in ts if t["cons"] <= 0]
        pairs = [(t["cons"], m["comp"]) for t, m in ts if t["cons"] > 0 and m.get("comp")]
        rank = lambda v: {i: k for k, i in enumerate(sorted(range(len(v)), key=v.__getitem__))}
        a, b = rank([x for x, _ in pairs]), rank([y for _, y in pairs])
        rows.append({"markets": len(ts), "median_capital": st.median(t["cap"] for t, _ in ts), "zero_rivals": len(empty),
                     "zero_rivals_pool": sum(t["rate"] for t in empty), "rank_corr_comp": st.correlation([a[i] for i in a], [b[i] for i in a]),
                     "median_ratio_comp": st.median(y / x for x, y in pairs), "below_10_dollars_day": sum(t["rate"] < 10 for t, _ in ts) / len(ts)})
    return {k: st.median(r[k] for r in rows) for k in rows[0]}


def losses(src: Path, dist: float) -> dict:
    markets = {m["condition"]: m for f in (src / "markets/teste").glob("*.json") for m in json.loads(f.read_text())["markets"]}
    files = sorted((src / "follower").glob("*.json"))
    with Pool(4) as pool:
        rs = [r for r in pool.imap(partial(g._jump_job, markets, dist), files, 20) if r]
    out = g.jump_stats(rs)
    top = sorted((r["loss"] for r in rs), reverse=True)
    return {"loss_per_day": out["loss_per_day"], "ci": out["ci"], "hits_per_day": out["hits_per_day"],
            "positive_markets": sum(x > 0 for x in top) / len(top), "top10_share": sum(top[:10]) / sum(top),
            "without_top10": sum(top[10:]) / sum(r["days"] for r in rs)}


def main(root: Path, src: Path) -> None:
    r = json.loads((root / "result.json").read_text())
    med = lambda f: st.median(f(d) for d in r["detail"])
    out = {"books": book_facts(root), "losses": {str(d): losses(src, d) for d in (.01, .02, .03)}, "sizes": {}}
    for k in ("100k", "1M", "6M"):
        out["sizes"][k] = {a: {"per_day": med(lambda d: d[k][a]["day"]), "return_day": med(lambda d: d[k][a]["yield"]) / 365,
                               "markets": med(lambda d: d[k][a]["markets"])} for a in ("fav", "cons")}
    (root / "audit.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
