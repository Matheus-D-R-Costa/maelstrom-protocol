import json, sys
from pathlib import Path
import tools.hyperliquid.gate2_backtest as g
D=Path("maelstrom-docs/raw/processed/2026-12-18-hyperliquid-gate2")
meta=json.loads((D/"meta.json").read_text()); raw=g._load_gz(D/"fills.json.gz")
fills={a:v["fills"] for a,v in raw.items() if v["complete"]}
store=g._load_gz(D/"market.json.gz"); mk={c:g.build_market(v["candles"],v["funding"]) for c,v in store.items() if v["candles"]}
out={}
def run(label):
    e=g.run_experiment(fills,mk,meta["start_ms"],meta["split_ms"],meta["end_ms"],draws=100)
    c=e["results"]["base|1x|mirror"]; p=e["results"]["pess|1x|mirror"]
    wl=e["watchlists"]
    row={"ranked":len(wl["ranked"]),"top5":wl["top5"],"top10":wl["top10"]}
    for k in ("top5","top10","pool"):
        row[k]={"base":(round(c[k]["net_usd"],2),c[k]["trades"],round(c[k]["max_dd_pct"],1)),"pess":(round(p[k]["net_usd"],2),p[k]["trades"])}
    row["rand5_med"]=round(c["random5"]["median_net_usd"],2); row["rand10_med"]=round(c["random10"]["median_net_usd"],2)
    st=e["stats"]
    def fut(a):  # PnL realizado líquido do próprio alvo nos dias 16-30
        return sum(g._num(f.get("closedPnl"))-g._num(f.get("fee")) for f in g.perp_fills(fills[a]) if f["time"]>=meta["split_ms"])
    row["target_future_pnl_top5"]=[round(fut(a)) for a in wl["top5"]]
    row["target_future_pnl_top10"]=[round(fut(a)) for a in wl["top10"]]
    row["target_future_pnl_pool"]=[round(fut(a)) for a in wl["pool"]]
    out[label]=row
run("min_cycles=5 sem custos(slip0,fee0)") if False else None
g.MIN_CYCLES=2; run("min_cycles=2 com custos")
g.SLIP_BPS["base"]=0.0; g.TAKER_BPS=0.0; run("min_cycles=2 SEM custos (base slip0/fee0)")
g.MIN_CYCLES=5; run("min_cycles=5 SEM custos (base slip0/fee0)")
print(json.dumps(out,indent=1)); (D/"sensitivity-posthoc-v2.json").write_text(json.dumps(out,indent=1))
