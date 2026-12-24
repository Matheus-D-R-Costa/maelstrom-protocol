"""Porta de entrada PT/YT da Pendle (D-032). Regra em plans/2026-12-24-pendle-pt-porta.md.

Conta dados e liquidez. Nunca calcula nem imprime taxa, prêmio ou retorno.
Uso: python3 -m tools.pendle.pt_gate collect|onchain|evaluate PASTA
"""
import concurrent.futures as cf
import hashlib
import json
import re
import statistics as st
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://api-v2.pendle.finance/core"
FIELDS = "impliedApy,underlyingApy,ptPrice,syPrice,tvl,tradingVolume"
NEEDED = ("impliedApy", "underlyingApy", "ptPrice", "syPrice")
CUTOFF = datetime(2026, 12, 24, tzinfo=timezone.utc)
MIN_DAYS, MIN_POOL_USD = 30, 1e6
BROKEN = {                       # família: (padrão do símbolo, data do evento)
    "USD0++": (r"USD0(\+\+|PP)", "2025-01-10"),
    "ezETH": (r"ezETH", "2024-04-24"),
    "xUSD (Stream)": (r"(^|[^A-Za-z])xUSD", "2025-11-04"),
    "deUSD (Elixir)": (r"deUSD", "2025-11-06"),
    "USDX (Stables Labs)": (r"(^|[^A-Za-z])s?USDX($|[^A-Za-z])", "2025-11-06"),
    "USR/RLP (Resolv)": (r"(^|[^A-Za-z])(w?st)?USR($|[^A-Za-z])|(^|[^A-Za-z])RLP($|[^A-Za-z])", "2026-03-22"),
}
FACTORIES_URL = "https://raw.githubusercontent.com/pendle-finance/pendle-core-v2-public/main/deployments/1-core.json"
LOGS_RPC = "https://rpc.mevblocker.io"          # nó público que aceita eth_getLogs em faixas de 10 mil blocos
FIRST_BLOCK, SPAN = 15_900_000, 10_000           # out/2022, antes da primeira fábrica da V2
RPC = "https://ethereum-rpc.publicnode.com"
LLAMA = "https://yields.llama.fi"
LOANS = {
    "aave_usdc": f"{LLAMA}/chartLendBorrow/aa70268e-4b52-42bf-a116-608b370f9501",
    "aave_usdt": f"{LLAMA}/chartLendBorrow/f981a304-bb6c-45b8-b0c5-fd2f515ad23a",
    "aave_pyusd": f"{LLAMA}/chartLendBorrow/d118f505-e75f-4152-bad3-49a2dc7482bf",
    "susde_yield": f"{LLAMA}/chart/66985a81-9c51-46ca-9977-42b4fe7bc6df",
}
MORPHO = {
    "morpho_susde_usdc": "0x85c7f4374f3a403b36d54cc284983b2b02bbd8581ee0f3c36494447b87d9fcab",
    "morpho_susde_pyusd": "0x90ef0c5a0dc7c4de4ad4585002d44e9d411d212d2f6258e94948beecf8b4c0d5",
}


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def broken_family(name):
    return next((k for k, (rx, _) in BROKEN.items() if re.search(rx, name)), None)


# ---------- avaliação (pura) ----------

def summarize(market, rows):
    """Só contagens, datas e tamanhos. Taxas entram apenas para saber se existem e se mudam."""
    start, expiry = when(market["timestamp"]), when(market["expiry"])
    end = min(expiry, CUTOFF)
    days = max((end - start).days, 1)
    seen = {r["timestamp"][:10] for r in rows if all(r.get(k) is not None for k in NEEDED)}
    under = [r["underlyingApy"] for r in rows if r.get("underlyingApy") is not None]
    frozen = sum(a == b for a, b in zip(under, under[1:])) / (len(under) - 1) if len(under) > 1 else 1.0
    pool = [r["tvl"] for r in rows if r.get("tvl") is not None]
    recent = [r["tradingVolume"] for r in rows if r.get("tradingVolume") is not None
              and when(r["timestamp"]) >= CUTOFF - timedelta(days=30)]
    sy = [r["syPrice"] for r in rows if r.get("syPrice")]
    return {"id": f"{market['chainId']}-{market['address']}", "name": market["name"], "protocol": market.get("protocol") or "?",
            "chain": market["chainId"], "expiry": market["expiry"][:10], "days": days,
            "points": bool(market.get("points")), "stable": "stables" in (market.get("categoryIds") or []),
            "coverage": min(len(seen) / days, 1.0), "frozen": frozen,
            "pool_median": st.median(pool) if pool else 0.0, "pool_last": pool[-1] if pool else 0.0,
            "volume_median": st.median(recent) if recent else 0.0,
            "last_row": max((r["timestamp"][:10] for r in rows), default=None),
            "first_row": min((r["timestamp"][:10] for r in rows), default=None),
            "sy_drop5": any(b < 0.95 * a for a, b in zip(sy, sy[1:]))}


def capacity(m):
    """Vault cabe em até 5% do pool e até 10% do volume de 30 dias."""
    return min(0.05 * m["pool_last"], 0.10 * 30 * m["volume_median"])


def broken_ok(ms, event):
    """Algum mercado vivo na data do evento, com histórico até 7 dias depois (ou até vencer)."""
    after = (datetime.fromisoformat(event) + timedelta(days=7)).date().isoformat()
    return any(m["first_row"] and m["first_row"] <= event <= m["expiry"]
               and m["last_row"] >= min(after, (datetime.fromisoformat(m["expiry"]) - timedelta(days=2)).date().isoformat())
               for m in ms)


def evaluate(ms, missing_onchain):
    """missing_onchain: nomes dos PT que existem na Ethereum e não estão no catálogo."""
    today = CUTOFF.date().isoformat()
    big = [m for m in ms if m["expiry"] <= today and m["days"] >= MIN_DAYS and m["pool_median"] >= MIN_POOL_USD]
    clean = [m for m in big if not m["points"]]
    protocols, months = {m["protocol"] for m in clean}, {m["expiry"][:7] for m in clean}
    good = [m for m in clean if m["coverage"] >= 0.9 and m["frozen"] < 0.5]
    share = len(good) / len(clean) if clean else 0.0
    fam = {}
    for k, (_, event) in BROKEN.items():
        f = [m for m in ms if broken_family(m["name"]) == k]
        fam[k] = {"mercados": len(f), "historico_no_evento": broken_ok(f, event),
                  "ausentes_na_api": sum(broken_family(n) == k for n in missing_onchain)}
    covered = sum(v["historico_no_evento"] for v in fam.values())
    hidden = [k for k, v in fam.items() if v["ausentes_na_api"] and not v["mercados"]]
    live = [m for m in ms if m["expiry"] >= (CUTOFF + timedelta(days=30)).date().isoformat() and m["pool_last"] > 0]
    cap, live_p = sum(map(capacity, live)), {m["protocol"] for m in live if capacity(m) >= 5e4}
    crit = {"amostra": len(clean) >= 100 and len(protocols) >= 25 and len(months) >= 24,
            "quebrados": covered >= 3 and not hidden,
            "historico": share >= 0.9,
            "liquidez": cap >= 5e6 and len(live_p) >= 10}
    stop = len(clean) < 50 or share < 0.7 or cap < 1e6
    return {"veredito": "PASSAR" if all(crit.values()) else "PARAR" if stop else "INCONCLUSIVO", "criterios": crit,
            "amostra": {"catalogo": len(ms), "vencidos_grandes": len(big), "limpos_sem_pontos": len(clean),
                        "protocolos": len(protocols), "meses_de_vencimento": len(months),
                        "por_ano": {y: sum(m["expiry"][:4] == y for m in clean) for y in sorted({m["expiry"][:4] for m in clean})},
                        "estaveis_limpos": sum(m["stable"] for m in clean)},
            "quebrados": {"familias": fam, "familias_cobertas": covered, "escondidas": hidden,
                          "mercados_estaveis_com_queda_diaria_de_5pct": sum(m["stable"] and m["sy_drop5"] for m in ms),
                          "desses_limpos_e_grandes": sum(m["stable"] and m["sy_drop5"] for m in clean)},
            "historico": {"fracao_boa": round(share, 4), "cobertura_baixa": sum(m["coverage"] < 0.9 for m in clean),
                          "taxa_realizada_congelada": sum(m["frozen"] >= 0.5 for m in clean)},
            "liquidez": {"ativos_30d_ou_mais": len(live), "pool_total_usd": round(sum(m["pool_last"] for m in live)),
                         "volume_diario_mediano_usd": round(sum(m["volume_median"] for m in live)),
                         "capacidade_usd": round(cap), "protocolos_com_50k": len(live_p),
                         "maiores": [[m["name"], m["chain"], m["expiry"], round(m["pool_last"]), round(m["volume_median"]), round(capacity(m))]
                                     for m in sorted(live, key=capacity, reverse=True)[:12]]}}


# ---------- coleta ----------

_lock, _next = threading.Lock(), [0.0]


def fetch(url, body=None, pace=0.0, timeout=40):
    if pace:
        with _lock:
            slot = max(_next[0], time.monotonic())
            _next[0] = slot + pace
        time.sleep(max(0, slot - time.monotonic()))
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None,
                                 {"User-Agent": "curl/8", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def collect_pendle(raw):
    markets, skip = [], 0
    while True:
        page = fetch(f"{API}/v2/markets/all?limit=100&skip={skip}", pace=0.36)
        markets += page["results"]
        skip += 100
        if skip >= page["total"]:
            break
    (raw / "markets.json").write_text(json.dumps(markets))

    def one(m):
        p = raw / f"h_{m['chainId']}_{m['address']}.json"
        if p.exists():
            return None
        try:
            d = fetch(f"{API}/v3/{m['chainId']}/markets/{m['address']}/historical-data?time_frame=day&fields={FIELDS}", pace=0.36)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise
            return f"{m['chainId']}-{m['address']} HTTP {e.code}"
        except (OSError, ValueError) as e:
            return f"{m['chainId']}-{m['address']} {type(e).__name__}"
        p.write_text(json.dumps(d["results"]))
        return None

    with cf.ThreadPoolExecutor(4) as ex:
        errors = [e for e in ex.map(one, markets) if e]
    (raw / "errors.json").write_text(json.dumps(errors))
    print("pendle: mercados", len(markets), "erros", len(errors))


def eth_calls(addresses, selector):
    out = {}
    for i in range(0, len(addresses), 50):
        chunk = addresses[i:i + 50]
        res = fetch(RPC, [{"jsonrpc": "2.0", "id": j, "method": "eth_call", "params": [{"to": a, "data": selector}, "latest"]}
                          for j, a in enumerate(chunk)], pace=0.36)
        out.update({chunk[r["id"]]: r.get("result") or "0x" for r in res})
    return out


def collect_onchain(raw):
    """Todos os mercados criados pelas fábricas na Ethereum, para medir o que o catálogo esconde."""
    dep = fetch(FACTORIES_URL)
    fac = {k: v for k, v in dep.items() if re.match(r"marketFactory", k, re.I) and isinstance(v, str) and len(v) == 42}
    listed, skip, total = [], 0, 1        # fábricas novas (V7) não estão no arquivo: pergunta a cada mercado listado
    while skip < total:
        page = fetch(f"{API}/v2/markets/all?chainId=1&limit=100&skip={skip}", pace=0.36)
        listed, skip, total = listed + [m["address"] for m in page["results"]], skip + 100, page["total"]
    for r in eth_calls(listed, "0xc45a0155").values():
        if len(r) == 66 and "0x" + r[-40:] not in {v.lower() for v in fac.values()}:
            fac["0x" + r[-40:]] = "0x" + r[-40:]
    last = int(fetch(RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []})["result"], 16)

    cache = raw / "logs"
    cache.mkdir(exist_ok=True)

    def logs(start):
        p = cache / f"{start}.json"
        if p.exists():
            return json.loads(p.read_text())
        q = {"jsonrpc": "2.0", "id": 1, "method": "eth_getLogs", "params": [
            {"fromBlock": hex(start), "toBlock": hex(min(start + SPAN - 1, last)), "address": list(fac.values())}]}
        for wait in (1, 2, 4, 8, None):
            try:
                res = fetch(LOGS_RPC, q, pace=0.7, timeout=8)["result"]      # erro do nó vira KeyError: nunca conta como faixa vazia
                if start + SPAN - 1 <= last:
                    p.write_text(json.dumps(res))
                return res
            except (KeyError, OSError) as e:
                if wait is None or getattr(e, "code", None) == 429:
                    raise
                time.sleep(wait)

    out, seen = {}, set()
    with cf.ThreadPoolExecutor(2) as ex:
        for x in (x for page in ex.map(logs, range(FIRST_BLOCK, last + 1, SPAN)) for x in page):
            t = x["topics"]              # CreateNewMarket: market e PT indexados, 2+ palavras em data
            if len(t) == 3 and len(x["data"]) >= 2 + 128:
                out["0x" + t[1][-40:].lower()] = "0x" + t[2][-40:].lower()
                seen.add(x["address"].lower())
    partial = [k for k, a in fac.items() if a.lower() not in seen]
    names = {}
    for p, r in eth_calls(sorted(set(out.values())), "0x95d89b41").items():
        b = bytes.fromhex(r[2:])
        names[p] = b[64:64 + int.from_bytes(b[32:64], "big")].decode("utf8", "replace") if len(b) > 64 else ""
    (raw / "onchain.json").write_text(json.dumps({"fabricas": fac, "sem_eventos": partial, "markets": {m: names.get(p, "") for m, p in out.items()}}))
    print("onchain: fábricas", len(fac), "sem eventos", partial, "mercados", len(out))


def collect_loans(raw):
    for k, u in LOANS.items():
        (raw / f"loan_{k}.json").write_text(json.dumps(fetch(u)["data"]))
    for k, i in MORPHO.items():
        q = ('query($i:String!){marketById(marketId:$i,chainId:1){historicalState{'
             'borrowApy(options:{startTimestamp:1704067200,interval:DAY}){x y}}}}')
        (raw / f"loan_{k}.json").write_text(json.dumps(fetch("https://api.morpho.org/graphql", {"query": q, "variables": {"i": i}})))
    print("empréstimos: ok")


def loan_dates(raw):
    out = {}
    for p in sorted(raw.glob("loan_*.json")):
        d, k = json.loads(p.read_text()), p.stem[5:]
        if isinstance(d, list):
            field = "apy" if k == "susde_yield" else "apyBaseBorrow"
            out[k] = {x["timestamp"][:10] for x in d if x.get(field) is not None}
        else:
            h = (((d.get("data") or {}).get("marketById") or {}).get("historicalState") or {}).get("borrowApy") or []
            out[k] = {datetime.fromtimestamp(x["x"], timezone.utc).date().isoformat() for x in h if x["y"] is not None}
    return out


def run_evaluate(folder):
    raw = folder / "raw"
    markets = json.loads((raw / "markets.json").read_text())
    ms, ethena = [], set()
    for m in markets:
        p = raw / f"h_{m['chainId']}_{m['address']}.json"
        rows = json.loads(p.read_text()) if p.exists() else []
        ms.append(summarize(m, rows))
        if re.search(r"s?USDe($|[^A-Za-z])", m["name"]) and m["chainId"] == 1:
            ethena |= {r["timestamp"][:10] for r in rows if r.get("impliedApy") is not None}
    chain = json.loads((raw / "onchain.json").read_text())
    known = {m["address"].lower() for m in markets if m["chainId"] == 1}
    missing = {a: n for a, n in chain["markets"].items() if a not in known}
    res = evaluate(ms, list(missing.values()))
    res["onchain_ethereum"] = {"criados": len(chain["markets"]), "ausentes_na_api": len(missing), "fabricas_sem_eventos": chain["sem_eventos"],
                               "na_api_e_nao_onchain": len(known - set(chain["markets"]))}
    res["erros_de_coleta"] = len(json.loads((raw / "errors.json").read_text()))
    res["emprestimos_so_existencia"] = {k: {"dias": len(d), "de": min(d, default=None), "ate": max(d, default=None),
                                            "dias_em_comum_com_PT_de_USDe": len(d & ethena)} for k, d in loan_dates(raw).items()}
    (folder / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    (folder / "markets-summary.json").write_text(json.dumps(ms, ensure_ascii=False) + "\n")
    files = sorted(p for p in folder.rglob("*.json") if p.name != "manifest.json")
    (folder / "manifest.json").write_text(json.dumps({str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, indent=0) + "\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


def main():
    folder = Path(sys.argv[2])
    (folder / "raw").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "evaluate":
        return run_evaluate(folder)
    if sys.argv[1] == "onchain":
        return collect_onchain(folder / "raw")
    with cf.ThreadPoolExecutor(3) as ex:
        jobs = [ex.submit(f, folder / "raw") for f in (collect_pendle, collect_onchain, collect_loans)]
    for j in jobs:
        j.result()


if __name__ == "__main__":
    main()
