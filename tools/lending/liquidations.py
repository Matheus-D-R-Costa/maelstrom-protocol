"""Passo 2 da porta D-034: dívida quitada por liquidadores em 180 dias. Regra em plans/2026-12-24-antiliquidacao-porta.md.

Eventos da SQD (Aave, Compound, Euler e, na BSC, Lista) e da API da Morpho; preço por hora do DefiLlama.
Uso: python3 -m tools.lending.liquidations collect|evaluate PASTA
"""
import collections
import concurrent.futures as cf
import json
import re
import statistics as st
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from tools.lending.debt_map import get, verdict_debt, verdict_share

END = int(datetime(2026, 12, 24, tzinfo=timezone.utc).timestamp())
DAYS = 180
START = END - DAYS * 86400
AAVE = "0xe413a321e8681d831f4dbccbca790d2952b56f977908e45be37335533e005286"
MORPHO = "0xa4946ede45d0c6f06a0f5ce92c9ad3b4751452d2fe0e25010783bcab57a67e41"
COMPOUND = "0x298637f684da70674f26509b10f07ec2fbc77a335ab1e7d6215a4b2484d8bb52"
EULER = "0x8246cc71ab01533b5bebc672a636df812f10637ad720797319d5741d5ebb3962"
# rede no DefiLlama: (dataset SQD, prefixo de preço, RPC, id da rede na Morpho)
CHAINS = {
    "Hyperliquid L1": ("hyperliquid-mainnet", "hyperliquid", "https://rpc.hyperliquid.xyz/evm", 999),
    "Binance": ("binance-mainnet", "bsc", "https://bsc-rpc.publicnode.com", None),
    "Ink": ("ink-mainnet", "ink", "https://rpc-gel.inkonchain.com", None),
    "Monad": ("monad-mainnet", "monad", "https://rpc.monad.xyz", 143),
    "Avalanche": ("avalanche-mainnet", "avax", "https://api.avax.network/ext/bc/C/rpc", None),
    "Robinhood Chain": (None, None, None, 4663),
    "Stable": (None, None, None, 988),
    "Arc": (None, None, None, 5042),
}
NOT_EVM = {"hyperliquid-earn"}                              # empréstimo nativo da HyperCore: não é contrato Solidity
UNMEASURED = {"curvance", "aave-v4", "40-acres"}            # evento próprio, fora dos quatro formatos lidos
CLASSES = (("usd", r"USD|DAI|GHO|AUSD|FRAX|lisUSD"), ("hype", r"HYPE"), ("eth", r"ETH"), ("btc", r"BTC"), ("bnb", r"BNB"), ("avax", r"AVAX"), ("mon", r"MON"))


def cls(symbol):
    return next((c for c, rx in CLASSES if re.search(rx, symbol or "", re.I)), None)


def correlated(a, b):
    return cls(a) is not None and cls(a) == cls(b)


def words(data):
    d = data[2:]
    return [d[i:i + 64] for i in range(0, len(d), 64)]


def decode(log):
    """-> (tipo, emissor, id do ativo de dívida, quantia, garantia, quantia da garantia)."""
    t, w, a = log["topics"], words(log["data"]), log["address"].lower()
    addr = lambda x: "0x" + x[-40:].lower()
    if t[0] == AAVE:
        return "aave", a, addr(t[2]), int(w[0], 16), addr(t[1]), int(w[1], 16)
    if t[0] == MORPHO:
        return "morpho", a, t[1], int(w[0], 16), None, int(w[2], 16)
    if t[0] == COMPOUND:
        return "compound", a, a, int(w[2], 16), addr(w[3]), int(w[4], 16)
    if t[0] == EULER:
        return "euler", a, a, int(w[1], 16), addr(w[0]), int(w[2], 16)
    raise ValueError(t[0])


def post(url, body, timeout=60):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"User-Agent": "curl/8", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def patient(fn, tries=12):
    """Repete em sobrecarga, obedecendo ao Retry-After. Outros erros HTTP sobem na hora."""
    for i in range(tries):
        try:
            return fn()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 502, 503, 504, 529) or i == tries - 1:
                raise
            time.sleep(max(int(e.headers.get("Retry-After") or 0), min(5 * 2 ** i, 60)))
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(5)


def collect_sqd(raw, chain):
    ds = CHAINS[chain][0]
    base = f"https://portal.sqd.dev/datasets/{ds}"
    state = raw / f"sqd_{ds}.state.json"
    out = raw / f"sqd_{ds}.ndjson"
    if state.exists():
        s = json.loads(state.read_text())
    else:
        block = lambda ts: patient(lambda: get(f"{base}/timestamps/{ts}/block"))["block_number"]
        s = {"next": block(START), "end": block(END), "requests": 0}
        out.write_text("")
    topics = [AAVE, COMPOUND, EULER] + ([MORPHO] if CHAINS[chain][3] is None else [])
    while s["next"] <= s["end"]:
        q = {"type": "evm", "fromBlock": s["next"], "toBlock": s["end"], "logs": [{"topic0": topics}],
             "fields": {"block": {"number": True, "timestamp": True}, "log": {"address": True, "topics": True, "data": True, "transactionHash": True}}}
        lines = [json.loads(x) for x in patient(lambda: post(base + "/finalized-stream", q)).splitlines() if x.strip()]
        if not lines:
            raise RuntimeError(f"{ds}: resposta vazia em {s['next']}")
        with out.open("a") as f:
            for b in lines:
                for g in b.get("logs", []):
                    f.write(json.dumps({"ts": b["header"]["timestamp"], **g}) + "\n")
        s["next"] = lines[-1]["header"]["number"] + 1
        s["requests"] += 1
        state.write_text(json.dumps(s))
    print(ds, "ok, consultas", s["requests"], flush=True)


def collect_morpho(raw, chain):
    cid, items, since = CHAINS[chain][3], {}, START
    while True:
        q = ("{ marketTransactions(first:500, orderBy:Timestamp, orderDirection:Asc, where:{chainId_in:[%d], type_in:[Liquidation], "
             "timestamp_gte:%d, timestamp_lte:%d}){items{timestamp txHash market{marketId lltv loanAsset{symbol} collateralAsset{symbol}} "
             "data{... on MarketTransactionLiquidationData{repaidAssets repaidAssetsUsd seizedAssetsUsd}}}} }") % (cid, since, END)
        d = json.loads(patient(lambda: post("https://api.morpho.org/graphql", {"query": q})))
        if d.get("errors"):
            raise RuntimeError(d["errors"][0]["message"])
        page = d["data"]["marketTransactions"]["items"]
        new = {json.dumps(x, sort_keys=True): x for x in page}
        fresh = len(new.keys() - items.keys())
        items.update(new)
        if len(page) < 500:
            break
        if not fresh:
            raise RuntimeError("mais de 500 liquidações no mesmo segundo")
        since = int(page[-1]["timestamp"])
        time.sleep(0.5)
    (raw / f"morpho_{cid}.json").write_text(json.dumps(list(items.values())))
    print("morpho", chain, "ok", flush=True)


def eth_call(rpc, to, data):
    d = json.loads(patient(lambda: post(rpc, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": data}, "latest"]})))
    return d.get("result") or "0x"


def load_sqd(raw, chain):
    p = raw / f"sqd_{CHAINS[chain][0]}.ndjson"
    seen, out = set(), []
    for line in p.read_text().splitlines():
        if line not in seen:
            seen.add(line)
            g = json.loads(line)
            if START <= g["ts"] <= END:
                out.append((g["ts"], *decode(g)))
    return out


def collect_prices(raw):
    """Resolve o token de cada mercado e busca preço na hora de cada liquidação."""
    tokens, need = {}, collections.defaultdict(set)
    for chain, (ds, prefix, rpc, _) in CHAINS.items():
        if not ds:
            continue
        for ts, kind, emitter, debt, _, coll, _ in load_sqd(raw, chain):
            for role, key in (("d", debt), ("c", coll)):
                k = f"{chain}|{kind}|{role}|{key}"
                if key is None or k in tokens:
                    continue
                if kind == "aave":
                    tokens[k] = key
                elif kind == "morpho":
                    r = words(eth_call(rpc, emitter, "0x2c3c9157" + key[2:]))
                    tokens[k] = "0x" + r[0][-40:] if len(r) >= 5 else None
                    tokens[f"{chain}|{kind}|c|{key}"] = "0x" + r[1][-40:] if len(r) >= 5 else None
                    tokens[f"{chain}|{kind}|lltv|{key}"] = int(r[4], 16) / 1e18 if len(r) >= 5 else None
                else:
                    r = eth_call(rpc, key, "0x6f307dc3" if kind == "compound" else "0x38d52e0f")
                    tokens[k] = "0x" + r[-40:] if len(r) == 66 else "0x" + "0" * 40      # vBNB/qiAVAX: moeda nativa
            for role, key in (("d", debt), ("c", coll if coll else debt)):
                tok = tokens.get(f"{chain}|{kind}|{role}|{key}")
                if tok:
                    need[f"{prefix}:{tok}"].add(ts // 3600 * 3600)
    (raw / "tokens.json").write_text(json.dumps(tokens))
    prices, meta, coins = {}, {}, sorted(need)
    for i in range(0, len(coins), 40):
        meta.update(patient(lambda: get("https://coins.llama.fi/prices/current/" + ",".join(coins[i:i + 40])))["coins"])
    jobs = [(c, sorted(need[c])[i:i + 60]) for c in coins if c in meta for i in range(0, len(need[c]), 60)]

    def one(job):
        c, hours = job
        q = urllib.request.quote(json.dumps({c: hours}))
        d = patient(lambda: get(f"https://coins.llama.fi/batchHistorical?coins={q}&searchWidth=6h"))["coins"].get(c, {}).get("prices", [])
        time.sleep(0.2)
        return c, [(x["timestamp"], x["price"]) for x in d]

    with cf.ThreadPoolExecutor(3) as ex:
        for c, ps in ex.map(one, jobs):
            prices.setdefault(c, []).extend(ps)
    (raw / "prices.json").write_text(json.dumps({"meta": meta, "prices": prices}))
    print("preços: tokens", len(coins), "sem preço", len(coins) - len(meta), flush=True)


def price_at(series, ts):
    near = min(series, key=lambda x: abs(x[0] - ts), default=None)
    return near[1] if near and abs(near[0] - ts) <= 7 * 3600 else None


def lif(lltv):
    return min(1.15, 1 / (1 - 0.3 * (1 - lltv)))


def rows_for(raw, chain, tokens, book):
    """Uma linha por liquidação: ts, emissor, dívida em US$, bônus (fração ou None), símbolos."""
    ds, prefix, _, cid = CHAINS[chain]
    rows = []
    for ts, kind, emitter, debt, amount, coll, camount in (load_sqd(raw, chain) if ds else []):
        ref = coll if coll else debt
        d, c = tokens.get(f"{chain}|{kind}|d|{debt}"), tokens.get(f"{chain}|{kind}|c|{ref}")
        md, mc = (book["meta"].get(f"{prefix}:{x}") or {} for x in (d, c))
        pd, pc = (price_at(book["prices"].get(f"{prefix}:{x}", []), ts) for x in (d, c))
        usd = amount / 10 ** md["decimals"] * pd if pd and "decimals" in md else None
        bonus = 0.10 if kind == "compound" else None
        if kind == "morpho":
            v = tokens.get(f"{chain}|morpho|lltv|{debt}")
            bonus = lif(v) - 1 if v else None
        elif kind == "aave" and usd and pc and "decimals" in mc:
            bonus = camount / 10 ** mc["decimals"] * pc / usd - 1
        rows.append((ts, f"{kind}:{emitter}", usd, bonus, md.get("symbol"), mc.get("symbol")))
    if cid:
        for x in json.loads((raw / f"morpho_{cid}.json").read_text()):
            m, c = x["market"], x["market"].get("collateralAsset") or {}
            rows.append((int(x["timestamp"]), "morpho:api", (x["data"] or {}).get("repaidAssetsUsd"), lif(int(m["lltv"]) / 1e18) - 1,
                         m["loanAsset"]["symbol"], c.get("symbol")))
    return rows


def summary(rows):
    ok = [r for r in rows if r[2] is not None]
    weeks, em = collections.Counter(), collections.defaultdict(list)
    for r in ok:
        weeks[(r[0] - START) // (7 * 86400)] += r[2]
        em[r[1]].append(r)
    total = sum(r[2] for r in ok)
    fine = 0.0
    for rs in em.values():
        b = [r[3] for r in rs if r[3] is not None]
        fine += sum(r[2] for r in rs) * max(st.median(b), 0) if b else 0.0
    return {"liquidacoes": len(rows), "sem_preco": len(rows) - len(ok), "quitado_usd_180d": round(total), "multa_estimada_usd_180d": round(fine),
            "correlacionado_usd": round(sum(r[2] for r in ok if correlated(r[4], r[5]))),
            "por_emissor": {k: {"n": len(rs), "usd": round(sum(r[2] for r in rs)), "bonus_mediano": round(st.median([r[3] for r in rs if r[3] is not None] or [0]), 4)}
                            for k, rs in sorted(em.items(), key=lambda x: -sum(r[2] for r in x[1]))[:8]}}, weeks


def evaluate(folder):
    raw = folder / "raw"
    tokens, book = json.loads((raw / "tokens.json").read_text()), json.loads((raw / "prices.json").read_text())
    debt = json.loads((folder / "debt.json").read_text())["redes"]
    out, weeks, measured, total_debt, total = {}, collections.Counter(), 0, 0, 0
    evm = {}
    for chain, info in debt.items():
        ps = [p for p in info["protocolos"] if p[1] not in NOT_EVM]
        evm[chain] = sum(p[2] for p in ps)
        good = sum(p[2] for p in ps if p[1] not in UNMEASURED)
        s, w = summary(rows_for(raw, chain, tokens, book))
        weeks.update(w)
        measured, total_debt, total = measured + good, total_debt + evm[chain], total + s["quitado_usd_180d"]
        out[chain] = {"divida_evm_usd": evm[chain], "divida_medida": round(good / evm[chain], 3), **s,
                      "fatia_da_divida_quitada_ao_ano": round(s["quitado_usd_180d"] * 365 / DAYS / evm[chain], 3)}
    year, top = total * 365 / DAYS, max(weeks.values(), default=0) / total if total else 0
    share, v2 = verdict_share(year, measured / total_debt, top)
    res = {"criterio_1": verdict_debt(max(evm.values())), "criterio_2": v2, "fatia_necessaria": round(share, 4), "quitado_por_ano_usd": round(year),
           "cobertura_da_divida": round(measured / total_debt, 3), "maior_semana": round(top, 3),
           "maior_semana_inicio": datetime.fromtimestamp(START + max(weeks, key=weeks.get) * 7 * 86400, timezone.utc).date().isoformat() if weeks else None,
           "semanas_usd": [round(weeks[i]) for i in range(max(weeks, default=0) + 1)], "redes": out}
    (folder / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


def main():
    folder = Path(sys.argv[2])
    raw = folder / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "evaluate":
        return evaluate(folder)
    with cf.ThreadPoolExecutor(2) as sqd, cf.ThreadPoolExecutor(2) as mor:
        jobs = [sqd.submit(collect_sqd, raw, c) for c, x in CHAINS.items() if x[0]] + [mor.submit(collect_morpho, raw, c) for c, x in CHAINS.items() if x[3]]
    for j in jobs:
        j.result()
    collect_prices(raw)


if __name__ == "__main__":
    main()
