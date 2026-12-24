"""Rechecagem offline da diferença de preço xyz × io (D-030). Regra em plans/2026-12-24-hip3-xyz-io.md."""
import json
import math
import random
import sys
from pathlib import Path

COINS = ["NVDA", "SNDK", "MU", "META", "GOOGL", "AMD", "TSLA"]
FEE_BPS = 0.9            # taker por lado em growth mode
XYZ_SPREAD_BPS = 0.7     # spread inteiro, pior caso medido no xyz
IO_SPREAD_BPS = {"base": 6.7, "otimista": 1.5}
MAX_HOURS = 168
MIN_HOURS = 25 * 24
HOUR = 3_600_000
MAX_GAP_BPS = 1000        # acima disso é desdobramento ajustado em um lado só (SNDK 8:1, 19/11/2026), não preço


def cost_bps(io_spread):
    """Ida e volta: 4 taxas e um spread inteiro em cada criador."""
    return 4 * FEE_BPS + XYZ_SPREAD_BPS + io_spread


def simulate(xyz, io, fund_xyz, fund_io, cost):
    """xyz/io: {hora: (fechamento, n)}. Decide no fechamento da hora t e executa no de t+1. Trades em bps do nocional."""
    hours = sorted(set(xyz) & set(io))
    gap = lambda t: 1e4 * math.log(io[t][0] / xyz[t][0])
    ok = lambda t: t in xyz and t in io and xyz[t][1] > 0 and io[t][1] > 0 and abs(gap(t)) < MAX_GAP_BPS
    common = sorted(set(fund_xyz) & set(fund_io))
    mean_f = sum(fund_io[t] - fund_xyz[t] for t in common) / len(common) if common else 0.0
    trades, pos = [], None
    for t in hours:
        if not (ok(t) and ok(t + HOUR)):
            continue
        g = gap(t)
        if pos is None:
            if abs(g) >= 2 * cost:
                pos = (t + HOUR, 1 if g > 0 else -1, gap(t + HOUR))
        elif t >= pos[0] and (g * pos[1] <= 0 or t - pos[0] >= MAX_HOURS * HOUR):
            start, side, g0 = pos
            held = range(start + HOUR, t + 2 * HOUR, HOUR)
            # vendido em io e comprado em xyz quando side=+1: recebe funding do io, paga o do xyz
            f = 1e4 * side * sum((fund_io[h] - fund_xyz[h]) if h in fund_io and h in fund_xyz else mean_f for h in held)
            trades.append({"start": start, "hours": len(held), "gap": side * (g0 - gap(t + HOUR)),
                           "funding": f, "net": side * (g0 - gap(t + HOUR)) + f - cost})
            pos = None
    return trades, len(hours), pos is not None


def annual_pct(trades, hours):
    """% a.a. sobre o capital das duas pernas em 1x (capital = 2 x nocional)."""
    return sum(x["net"] for x in trades) / 1e4 / 2 * 8760 / hours * 100 if hours else 0.0


def load(raw):
    out = {}
    for c in COINS:
        row = {}
        for d in ("xyz", "io"):
            row[d] = {k["t"]: (float(k["c"]), k["n"]) for k in json.loads((raw / f"c1h_{d}_{c}.json").read_text())}
            row["f_" + d] = {round(k["time"] / HOUR) * HOUR: float(k["fundingRate"])
                             for k in json.loads((raw / f"fund_{d}_{c}.json").read_text())}
        row["io_usd_h"] = sorted(float(k["v"]) * float(k["c"]) for k in json.loads((raw / f"c1h_io_{c}.json").read_text()))
        out[c] = row
    return out


def growth_modes(raw):
    out = {}
    for d in ("xyz", "io"):
        meta = json.loads((raw / f"ctx_{d}.json").read_text())[0]["universe"]
        out.update({a["name"]: {"growthMode": a.get("growthMode"), "scale": a.get("deployerFeeScale"),
                                "isolated": bool(a.get("onlyIsolated"))} for a in meta if a["name"].split(":")[1] in COINS})
    return out


def run(raw):
    data, res = load(raw), {"growth": growth_modes(raw), "scenarios": {}}
    for name, spread in IO_SPREAD_BPS.items():
        cost, coins, pooled, hours_all, usd = cost_bps(spread), {}, [], 0, 0.0
        for c, r in data.items():
            tr, h, is_open = simulate(r["xyz"], r["io"], r["f_xyz"], r["f_io"], cost)
            size = 0.1 * r["io_usd_h"][len(r["io_usd_h"]) // 2]
            year_usd = sum(x["net"] for x in tr) / 1e4 * size * 8760 / h
            main = h >= MIN_HOURS
            coins[c] = {"hours": h, "main": main, "trades": len(tr), "open": is_open,
                        "gap_bps": sum(x["gap"] for x in tr), "funding_bps": sum(x["funding"] for x in tr),
                        "net_bps": sum(x["net"] for x in tr), "wins": sum(x["net"] > 0 for x in tr),
                        "annual_pct": annual_pct(tr, h), "size_usd": size, "usd_year": year_usd}
            if main:
                pooled += tr
                hours_all += h
                usd += year_usd
        rng, n = random.Random(30), [x["net"] for x in pooled]
        boot = sorted(sum(rng.choices(n, k=len(n))) / len(n) for _ in range(10_000)) if n else [0]
        a = annual_pct(pooled, hours_all)
        ci = [boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot))]]
        res["scenarios"][name] = {"cost_bps": cost, "coins": coins, "trades": len(n), "annual_pct": a,
                                  "mean_net_bps": sum(n) / len(n) if n else 0, "ci95_bps": ci, "usd_year": usd,
                                  "passes": a >= 8 and ci[0] > 0 and usd >= 10_000}
    s = res["scenarios"]
    res["verdict"] = "SOBRA" if s["base"]["passes"] else "INCONCLUSIVO" if s["otimista"]["passes"] else "MORRE"
    return res


if __name__ == "__main__":
    out = run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))
