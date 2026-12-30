"""LP na Meteora com short em perpétuo: existe tamanho? (D-047). Só leitura pública, sem conta nem chave. Não mede lucro.

Uso: python3 -m tools.meteora.perp_size collect|report PASTA_DO_PASSO_2 PASTA_DE_SAIDA
`collect` grava perps.json, pools.jsonl e history.jsonl; `report` aplica a regra e grava result.json, sem consultas.
Plano: maelstrom-docs/plans/2026-12-30-meteora-short-porta-de-tamanho.md
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.parse import quote

from tools.meteora.coin_rule import DAYS, market
from tools.meteora.lp_realized import NOV, Blocked, Client, read_rows, weighted

DEC = NOV + 30 * 86400
WSOL, USDC = "So11111111111111111111111111111111111111112", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
HL = "https://api.hyperliquid.xyz/info"
CAPS, MAX_PAGES, MAX_POOLS, MIN_TVL = {"hl": 2, "api": 440}, 40, 400, 10_000
NEED, SHARE, OI_LIMIT, KEEP, SOL_USD = 20_000, .10, .05, .25, 58.79
NEAR, COVER, BTC_OI = .03, .95, (5e8, 2e10)
ALIAS = {"CBBTC": "BTC", "WBTC": "BTC", "WETH": "ETH"}
Row = dict[str, Any]


# --- Perpétuo e moeda ---
def perps(raw: list[Any]) -> dict[str, Row]:
    """Perpétuos ativos: preço de referência, posições abertas e volume do dia, em dólares."""
    out = {}
    for u, c in zip(raw[0]["universe"], raw[1]):
        price = float(c["markPx"] or 0)
        if not u.get("isDelisted") and price > 0:
            out[u["name"]] = {"price": price, "oi": float(c["openInterest"]) * price, "volume": float(c["dayNtlVlm"])}
    return out


def match(token: Row, table: dict[str, Row]) -> tuple[str | None, str]:
    """Perpétuo do token e motivo. O símbolo ignora maiúsculas e um $ inicial; o preço separa as cópias."""
    if token["address"] == WSOL:
        return ("SOL", "ok") if "SOL" in table else (None, "sem perpétuo")
    symbol = (token["symbol"] or "").strip().removeprefix("$").upper()
    symbol = ALIAS.get(symbol, symbol)
    if symbol == "SOL":
        return None, "cópia de SOL"
    found = [(n, 1000 if n[0] == "k" and n[1:] == symbol else 1) for n in table if n.upper() == symbol or n[0] == "k" and n[1:] == symbol]
    if not found:
        return None, "sem perpétuo"
    if not token.get("is_verified"):
        return None, "não verificado"
    for n, units in found:
        if token.get("price") and abs(token["price"] * units / table[n]["price"] - 1) <= NEAR:
            return n, "ok"
    return None, "preço diferente"


def place(pool: Row, table: dict[str, Row]) -> tuple[str, str] | None:
    """Grupo e ativo do pool: B é SOL/USDC, C é TOKEN/USDC, D é TOKEN/SOL."""
    x, y = pool["token_x"], pool["token_y"]
    mints = {x["address"], y["address"]}
    if mints == {WSOL, USDC}:
        return "B", "SOL"
    for quote_mint, group in ((USDC, "C"), (WSOL, "D")):
        if quote_mint in mints:
            asset = match(y if x["address"] == quote_mint else x, table)[0]
            return (group, asset) if asset else None
    return None


# --- Conta ---
def shares(tvl: dict[str, float], table: dict[str, Row], two_legs: bool) -> dict[str, float]:
    """Nossa fatia por ativo: 10%, menor se o short passar de 5% das posições abertas. No D, o SOL também precisa caber."""
    out = {a: min(SHARE, OI_LIMIT * table[a]["oi"] / v) if v else 0.0 for a, v in tvl.items()}
    sol = sum(out[a] * v for a, v in tvl.items())
    if two_legs and sol:
        k = min(1.0, OI_LIMIT * table["SOL"]["oi"] / sol)
        out = {a: s * k for a, s in out.items()}
    return out


def needed(income: float) -> float | None:
    return NEED / income if income > 0 else None


def rule(fraction: float | None, checked: bool = True) -> str:
    return "INCONCLUSIVO" if not checked else "CABE" if fraction is not None and fraction <= KEEP else "PARAR"


def measure(pools: list[Row], table: dict[str, Row], two_legs: bool, field: str = "net") -> Row:
    tvl: dict[str, float] = {}
    for p in pools:
        tvl[p["asset"]] = tvl.get(p["asset"], 0.0) + p["tvl"]
    share = shares(tvl, table, two_legs)
    income, liquidity = sum(share[p["asset"]] * p[field] for p in pools), sum(share[a] * v for a, v in tvl.items())
    return {"income": income, "liquidity": liquidity, "share": share, "tvl": tvl, "needed": needed(income)}


def group(pools: list[Row], table: dict[str, Row], two_legs: bool, units_ok: bool) -> Row:
    if not pools:
        return {"verdict": rule(None, units_ok), "pools": 0}
    total = sum(p["tvl"] for p in pools)
    covered = sum(p["tvl"] for p in pools if p["read"]) / total
    m, gross = measure(pools, table, two_legs), measure(pools, table, two_legs, "gross")
    same = rule(m["needed"]) == rule(gross["needed"])
    by: dict[str, Row] = {}
    for p in pools:
        a = by.setdefault(p["asset"], {"fees": 0.0, "pools": 0})
        a["fees"] += p["net"]
        a["pools"] += 1
    for a, r in by.items():
        r |= {"tvl": m["tvl"][a], "share": m["share"][a], "oi": table[a]["oi"], "perp_volume": table[a]["volume"], "income": m["share"][a] * r["fees"]}
    asset, pool = max(by, key=lambda a: by[a]["income"]), max(pools, key=lambda p: m["share"][p["asset"]] * p["net"])
    capital = m["liquidity"] * 4 / 3
    return {"verdict": rule(m["needed"], units_ok and covered >= COVER and same), "needed": m["needed"], "needed_if_fees_are_net": gross["needed"], "coverage": covered,
            "pools": len(pools), "assets": len(by), "tvl": total, "fees_november": sum(p["net"] for p in pools), "income": m["income"], "liquidity": m["liquidity"], "capital": capital, "monthly_return_needed": NEED / capital if capital else None,
            "without_top_asset": {"asset": asset, "needed": measure([p for p in pools if p["asset"] != asset], table, two_legs)["needed"]}, "without_top_pool": {"pool": pool["address"], "needed": measure([p for p in pools if p is not pool], table, two_legs)["needed"]},
            "last_24h_over_november_day": sum(p["fees_24h"] for p in pools) / (sum(p["net"] for p in pools) / 30) if any(p["net"] for p in pools) else None, "by_asset": dict(sorted(by.items(), key=lambda kv: -kv[1]["income"]))}


def old_sample(rows: list[Row], monthly: float, mints: dict[str, str]) -> Row:
    """Grupo A: taxas de novembro da amostra em disco, só das moedas com perpétuo. Projeção para o mercado inteiro."""
    scale = monthly * (DAYS / 30) / sum(p["w"] for p in rows) * SOL_USD
    nov = [p for p in rows if p["opened"] >= NOV]
    total = scale * sum(p["w"] * p["fees"] for p in nov)
    by: dict[str, float] = {}
    for p in nov:
        if p["coin"] in mints:
            by[mints[p["coin"]]] = by.get(mints[p["coin"]], 0.0) + scale * p["w"] * p["fees"]
    fees, dep = sum(by.values()), sum(p["w"] * p["dep"] for p in nov)
    n = needed(SHARE * fees)
    return {"verdict": rule(n), "needed": n, "fees_november": fees, "fees_all_coins": total, "fees_share": fees / total, "deposits_share": sum(p["w"] * p["dep"] for p in nov if p["coin"] in mints) / dep,
            "income": SHARE * fees, "coins": len({p["coin"] for p in nov}), "coins_with_perp": len(by), "usdc_deposits_share": sum(p["w"] * p["dep"] for p in nov if p["coin"] == USDC) / dep, "by_asset": dict(sorted(by.items(), key=lambda kv: -kv[1]))}


# --- Coleta ---
def slim(p: Row) -> Row:
    token = lambda t: {k: t.get(k) for k in ("address", "symbol", "is_verified", "price")}
    return {"address": p["address"], "name": p["name"], "created": p["created_at"] // (1000 if p["created_at"] > 1e12 else 1), "tvl": p["tvl"], "token_x": token(p["token_x"]), "token_y": token(p["token_y"]),
            "bin_step": p["pool_config"]["bin_step"], "base_fee_pct": p["pool_config"]["base_fee_pct"], "fees_24h": p["fees"]["24h"] - p["protocol_fees"]["24h"]}


def listing(c: Client) -> list[Row]:
    out, page = {}, 1
    while True:
        d = c.get(f"/pools?page={page}&page_size=1000&sort_by=tvl:desc&filter_by=" + quote(f"tvl>={MIN_TVL} && is_blacklisted=false"))
        if d is None:
            raise Blocked("PAROU: a lista de pools recusou o pedido")
        out |= {p["address"]: slim(p) for p in d["data"]}
        if page >= d["pages"]:
            return list(out.values())
        page += 1
        if page > MAX_PAGES:
            raise Blocked(f"PAROU: mais de {MAX_PAGES} páginas de pools")


def november(c: Client, address: str) -> Row:
    """Taxas de novembro. Sem resposta, o pool conta como não lido."""
    try:
        d = c.get(f"/pools/{address}/volume/history?timeframe=24h&start_time={NOV}&end_time={DEC - 1}")
    except LookupError:
        d = None
    days = [x for x in (d or {}).get("data") or [] if NOV <= x["timestamp"] < DEC]
    return {"address": address, "read": d is not None, "days": len(days), "volume": sum(x["volume"] for x in days), "gross": sum(x["fees"] for x in days), "protocol": sum(x["protocol_fees"] for x in days)}


def dump(path: Path, rows: list[Row]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def collect(c: Client, root: Path) -> None:
    code, raw = c._send("hl", HL, {"type": "metaAndAssetCtxs"}, "metaAndAssetCtxs")
    if code != 200:
        raise Blocked(f"PAROU: Hyperliquid respondeu {code}")
    table = perps(raw)
    (root / "perps.json").write_text(json.dumps(table, indent=1) + "\n")
    pools = listing(c)
    dump(root / "pools.jsonl", pools)
    mine = [p for p in pools if place(p, table)]
    print(f"{len(table)} perpétuos, {len(pools)} pools, {len(mine)} ligados a um perpétuo")
    if not any(place(p, table)[0] == "B" for p in mine):
        raise Blocked("PAROU: nenhum pool SOL/USDC na lista; endereço ou filtro errado")
    if len(mine) > MAX_POOLS:
        raise Blocked(f"PAROU: {len(mine)} pools passam do teto de {MAX_POOLS}")
    late = [{"address": p["address"], "read": True, "days": 0, "volume": 0.0, "gross": 0.0, "protocol": 0.0} for p in mine if p["created"] >= DEC]
    with ThreadPoolExecutor(4) as ex:
        done = list(ex.map(lambda p: november(c, p["address"]), [p for p in mine if p["created"] < DEC]))
    dump(root / "history.jsonl", late + done)


def report(step2: Path, root: Path) -> Row:
    table = json.loads((root / "perps.json").read_text())
    pools, past = read_rows(root / "pools.jsonl"), {r["address"]: r for r in read_rows(root / "history.jsonl")}
    units_ok = BTC_OI[0] <= table["BTC"]["oi"] <= BTC_OI[1]
    groups: dict[str, list[Row]] = {"B": [], "C": [], "D": []}
    mints, refused = {}, {}
    for p in pools:
        for t in (p["token_x"], p["token_y"]):
            asset, why = match(t, table)
            if asset and t["address"] != WSOL:
                mints[t["address"]] = asset
            elif why in ("preço diferente", "não verificado"):
                refused[t["address"]] = {"symbol": t["symbol"], "price": t["price"], "why": why}
        if at := place(p, table):
            h = past[p["address"]]
            groups[at[0]].append(p | {"asset": at[1], "read": h["read"], "gross": h["gross"], "net": h["gross"] - h["protocol"]})
    rows = [p for ps in weighted(read_rows(step2 / "draws.jsonl")).values() for p in ps]
    result: Row = {"A": old_sample(rows, market(step2), mints)} | {k: group(v, table, k == "D", units_ok) for k, v in groups.items()}
    read = [h for h in past.values() if h["gross"] > 0]
    return {"verdicts": {k: r["verdict"] for k, r in result.items()}, "groups": result, "checks": {"btc_open_interest": table["BTC"]["oi"], "units_ok": units_ok, "protocol_over_fees": sum(h["protocol"] for h in read) / sum(h["gross"] for h in read) if read else None, "unread": sum(not h["read"] for h in past.values()),
            "pools_listed": len(pools), "perps": len(table)}, "matched": {m: a for m, a in sorted(mints.items(), key=lambda kv: kv[1])}, "refused": refused}


def main(argv: list[str]) -> None:
    if len(argv) != 3 or argv[0] not in ("collect", "report"):
        raise SystemExit(__doc__)
    step2, root = map(Path, argv[1:])
    root.mkdir(parents=True, exist_ok=True)
    if argv[0] == "collect":
        return collect(Client(root, CAPS), root)
    (root / "result.json").write_text(json.dumps(report(step2, root), indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
