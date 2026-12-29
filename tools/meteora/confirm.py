"""LP só com SOL na Meteora: confirmação em dezembro, com custo de rede medido (D-043). Só leitura pública, sem conta nem chave.

Uso: python3 -m tools.meteora.confirm validate|revalidate PASTA_DO_PASSO_2 PASTA_DE_SAIDA
     python3 -m tools.meteora.confirm blocks|wallets|costs PASTA      (wallets em paralelo com blocks; costs depois dos dois)
     python3 -m tools.meteora.confirm verdict PASTA_DO_PASSO_2 PASTA
Plano: maelstrom-docs/plans/2026-12-29-meteora-confirmacao-dezembro.md
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

from tools.meteora import lp_realized as lp
from tools.meteora.exit_cost import NET_SOL, SALE, excess, record

SEED, BLOCKS, RPC_CAP, API_CAP, API_COSTS, BYTES = 20261229, 15_000, 18_000, 22_000, 1_000, 20e9
START, END = (int(datetime(2026, 12, d, tzinfo=timezone.utc).timestamp()) for d in (1, 22))
MIN_NEW, MIN_MEASURED, HARD, TOP, CHECK_TXS, CHECK_BLOCKS = 100, .9, .05, 20, 20, 10
SYSTEM = "11111111111111111111111111111111"
TIPS = {"96gYZGLnJYVFmbjzopPSU6QiEV5fGqZNyN9nmNhvrZU5", "HFqU5x63VTqvQss8hp11i4wVV8bD44PvwucfZ2bU7gRe", "Cw8CFyM9FkoMi7K7Crf6HNQqf4uEMzpKw6QNghXLvLkY",
        "ADaUMid9yfUytqMBgopwjb2DTLSokTSzL1zt6iGPaS49", "DfXygSm4jCyNCybVYYK6DwvWqjKee8pbDmJGcLWNDXjh", "ADuUkR4vqLUMWXxW9gh6D6L8pMSawimctcNZ5pGwDcEt",
        "DttWaMuVvTiduZRnguLF7jNxTgiMBZ1hyAumKUiL2KRL", "3AVi9Tg9Uo68tJfuvoKvqKNWKkC5wPdSSdeBnizKZ6jT"}   # docs.jito.wtf, getTipAccounts
# Onde fica o endereço da posição em cada evento do DLMM (IDL oficial).
POSITION_AT = {bytes.fromhex(h): at for h, at in {"908efc549d352579": 48, "1f5e7d5ae3343dba": 80, "74f461e8671f983a": 80, "4b7a9a308c4a7ba3": 48,
                                                  "e8abf2613a4d232d": 48, "006d75b33d5bc7c8": 48, "ffc4106b1cca3580": 16}.items()}
Row = dict[str, Any]
By = dict[str, list[Row]]
_events, _compact = lp.events, lp.compact


# --- Custo de rede de uma transação ---
def tx_cost(tx: Row) -> Row:
    """Taxa, gorjeta e rent de contas novas do DLMM que não são posições, em SOL."""
    meta, msg = tx["meta"], tx["transaction"]["message"]
    extra = meta.get("loadedAddresses") or {}
    keys = msg["accountKeys"] + extra.get("writable", []) + extra.get("readonly", [])
    inner = [ix for g in meta.get("innerInstructions") or [] for ix in g["instructions"]]
    tip, made, found = 0, set(), {}
    for ix in msg["instructions"] + inner:
        program = keys[ix["programIdIndex"]]
        if program == lp.DLMM:
            d = lp.b58decode(ix["data"])
            if d[:8] == lp.TAG and d[8:16] in POSITION_AT:
                at = POSITION_AT[d[8:16]]
                found[lp.b58encode(d[at:at + 32])] = None
        elif program == SYSTEM:
            d, to = lp.b58decode(ix["data"]), ix["accounts"]
            kind = int.from_bytes(d[:4], "little")
            if kind in (2, 11) and keys[to[-1]] in TIPS:            # Transfer, TransferWithSeed
                tip += int.from_bytes(d[4:12], "little")
            elif kind in (0, 1, 3) and lp.b58encode(d[-32:]) == lp.DLMM:   # CreateAccount, Assign, CreateAccountWithSeed: o dono vem no fim
                made.add(to[0] if kind == 1 else to[1])
    kept = {keys[i]: (meta["postBalances"][i] - meta["preBalances"][i]) / 1e9 for i in made}
    return {"sig": tx["transaction"]["signatures"][0], "signatures": len(tx["transaction"]["signatures"]), "fee": meta["fee"] / 1e9, "tip": tip / 1e9,
            "rent": sum(max(0.0, v) for k, v in kept.items() if k not in found), "positions": list(found), "created": kept}


def events_with_cost(block: Row) -> Iterator[Row]:
    """Como `events`, com o custo da transação em cada criação: a de abertura já vem no bloco."""
    for tx in block.get("transactions") or []:
        for e in _events({"transactions": [tx]}):
            yield e | {"tx": tx_cost(tx)} if e["kind"] == "create" else e


def full(pool: Row, pos: Row, factor: float) -> Row:
    """Linha do Passo 2 mais o que voltou em memecoin e a taxa base."""
    n = record({"tokenX": pool["token_x"]["address"], "tokenY": pool["token_y"]["address"]}, pos, "")
    return _compact(pool, pos, factor) | {"meme": n["withdraw_meme_sol"] + n["fees_meme_sol"] + n["left_meme_sol"], "excess": excess(n),
                                          "base_fee": pool["pool_config"]["base_fee_pct"]}


def configure() -> None:
    """O sorteio e a leitura são os do Passo 2; mudam as datas, a semente, os tetos e o que é gravado."""
    lp.SEED, lp.START, lp.END, lp.FULL = SEED, START, END, lp.FULL | {"blocks": BLOCKS, "bytes": BYTES}
    lp.events, lp.compact = events_with_cost, full


# --- Coleta ---
def fetch_tx(c: lp.Client, sig: str) -> Row | None:
    for k in range(3):
        r = c.rpc("getTransaction", [sig, {"encoding": "json", "maxSupportedTransactionVersion": 1, "commitment": "finalized"}])
        if r.get("result"):
            return tx_cost(r["result"])
        time.sleep(5 * k)
    return None


def history(c: lp.Client, position: str) -> dict[str, list[str]] | None:
    """Assinatura → tipos de evento da posição. None se a API falhar."""
    try:
        d = c.get(f"/positions/{position}/historical")
    except LookupError:
        return None
    out: dict[str, list[str]] = {}
    for e in (d or {}).get("events", []):
        out.setdefault(e["signature"], []).append(e["eventType"])
    return out


def collect_costs(c: lp.Client, root: Path) -> None:
    path, opened = root / "costs.jsonl", {e["position"]: e["tx"] for e in lp.creations(lp.read_rows(root / "blocks.jsonl"))}
    done = {r["position"] for r in lp.read_rows(path)}
    with path.open("a") as f:
        for r in lp.read_rows(root / "draws.jsonl"):
            if r["status"] != "elegível" or r["position"] in done:
                continue
            kinds, first = history(c, r["position"]), opened[r["position"]]
            txs = [first] + [fetch_tx(c, s) for s in kinds or {} if s != first["sig"]]
            f.write(json.dumps({"position": r["position"], "owner": r["owner"], "kinds": kinds, "txs": txs}) + "\n")
            f.flush()


def validate(old: Path, new: Path) -> Row:
    """Até 20 transações de outubro e novembro: a leitura do custo funciona em dados reais?"""
    new.mkdir(parents=True, exist_ok=True)
    c = lp.Client(new, {"rpc": 3 * CHECK_TXS, "api": 60})
    todo = sorted(r["position"] for r in lp.read_rows(old / "draws.jsonl") if r["status"] == "elegível")
    random.Random(SEED).shuffle(todo)
    rows: list[Row] = []
    for p in todo[:20]:
        kinds = history(c, p)
        if kinds is None or sum(len(r["txs"]) for r in rows) + len(kinds) > CHECK_TXS:
            continue
        rows.append({"position": p, "kinds": kinds, "txs": [fetch_tx(c, s) for s in kinds]})
    txs = [(r["position"], t) for r in rows for t in r["txs"]]
    checks = {"tem_amostra": len(txs) >= 10, "todas_lidas": all(t for _, t in txs), "posicao_reconhecida": all(t and p in t["positions"] for p, t in txs),
              "saque_presente": all(closing(r["kinds"]) for r in rows), "criacao_reconhecida": all(any(t and p in t["created"] for t in r["txs"]) for r in rows for p in [r["position"]]),
              "taxa_minima": all(t and t["fee"] >= 5e-6 * t["signatures"] for _, t in txs)}
    return {"validation": "PASSOU" if all(checks.values()) else "PARAR E AVISAR", "checks": checks, "calls": c.n, "rows": rows}


def revalidate(old: Path, new: Path) -> Row:
    """10 blocos antigos já sorteados, incluindo os das criações que faltaram: a abertura lida do bloco traz transação e custo?"""
    good = {r["position"] for r in lp.read_rows(old / "draws.jsonl") if r["status"] == "elegível"}
    want = {b["slot"]: [e["position"] for e in b["creates"] if e["position"] in good] for b in lp.read_rows(old / "blocks.jsonl") if b.get("creates")}
    before = json.loads((new / "validation.json").read_text())["rows"]
    missed = {r["position"] for r in before if not any(r["position"] in t["created"] for t in r["txs"])}
    slots = sorted(s for s in want if want[s])
    random.Random(SEED).shuffle(slots)
    slots.sort(key=lambda s: not missed & set(want[s]))
    c, rows = lp.Client(new, {"rpc": 3 * CHECK_TXS + CHECK_BLOCKS, "api": 60}), []
    for s in slots[:CHECK_BLOCKS]:
        block = c.rpc("getBlock", [s, {"encoding": "json", "transactionDetails": "full", "rewards": False, "maxSupportedTransactionVersion": 1}]).get("result") or {}
        got = {e["position"]: e["tx"] for e in events_with_cost(block) if e["kind"] == "create"}
        rows.append({"slot": s, "eligible": want[s], "creations": got})
    ok = all(p in r["creations"] and r["creations"][p]["sig"] and r["creations"][p]["fee"] > 0 and p in r["creations"][p]["created"] for r in rows for p in r["eligible"])
    return {"validation": "PASSOU" if ok and len(rows) == CHECK_BLOCKS else "PARAR E AVISAR", "eligible": sum(len(r["eligible"]) for r in rows),
            "creations": sum(len(r["creations"]) for r in rows), "with_rent": sum(t["rent"] > 0 for r in rows for t in r["creations"].values()), "rows": rows}


# --- Veredito ---
def closing(kinds: dict[str, list[str]] | None) -> list[str]:
    return [s for s, ks in (kinds or {}).items() if any("remove" in k.lower() for k in ks)]


def network(rows: list[Row], known: dict[str, Row]) -> tuple[dict[str, float], Row]:
    """Custo médio por posição de cada carteira. Incompletos recebem a média; a média geral nunca fica abaixo de 0,005 SOL."""
    exits = [t["fee"] + t["tip"] for r in rows for t in r["txs"] if t and t["sig"] in closing(r["kinds"])]
    sale_tx = st.mean(exits) if exits else 0.0
    sold = {i: p["meme"] > .01 * p["dep"] for i, p in known.items()}
    share = [sold[r["position"]] for r in rows if r["position"] in sold]
    typical = st.mean(share) if share else 1.0
    cost: dict[str, float] = {}
    for r in rows:
        still_open = r["position"] in known and known[r["position"]]["closed"] is None
        if all(r["txs"]) and r["kinds"] and (still_open or closing(r["kinds"])):
            cost[r["position"]] = sum((t["fee"] + t["tip"] + t["rent"]) / max(1, len(t["positions"])) for t in r["txs"]) + sale_tx * sold.get(r["position"], typical)
    mean = st.mean(cost.values()) if cost else NET_SOL
    lift = max(0.0, NET_SOL - mean)
    by: dict[str, list[float]] = {}
    for r in rows:
        by.setdefault(r["owner"], []).append(cost.get(r["position"], mean) + lift)
    part = lambda k: sum(t[k] / max(1, len(t["positions"])) for r in rows if r["position"] in cost for t in r["txs"]) / max(1, len(cost))
    sizes = {k: [cost[i] for i in cost if i in known and lo <= known[i]["dep"] < hi] for k, (lo, hi) in {"1-5": (1, 5), "5-20": (5, 20), ">=20": (20, float("inf"))}.items()}
    return {o: st.mean(v) for o, v in by.items()}, {
        "draws": len(rows), "measured": len(cost), "share_measured": len(cost) / max(1, len(rows)), "mean": mean, "used_mean": mean + lift,
        "median": st.median(cost.values()) if cost else None, "max": max(cost.values(), default=None), "fee": part("fee"), "tip": part("tip"), "rent": part("rent"),
        "sale_tx": sale_tx, "by_deposit": {k: {"n": len(v), "mean": st.mean(v) if v else None} for k, v in sizes.items()}}


def net(by: By, cost: Callable[[str], float], keep: Callable[[Row], bool] = lambda p: True, sale: Callable[[Row], float] = lambda p: SALE) -> Row:
    kept = {o: [p for p in ps if keep(p)] for o, ps in by.items()}
    r = lp.ratio({o: [p | {"pnl": p["pnl"] - cost(o) - sale(p) * p["meme"]} for p in ps] for o, ps in kept.items()})
    if r["wallets"]:
        flat = [p for ps in kept.values() for p in ps]
        r["f_meme"] = sum(p["w"] * p["meme"] for p in flat) / sum(p["w"] * p["dep"] for p in flat)
    return r | {"status": "amostra insuficiente" if r["wallets"] < lp.MIN_GROUP else "no azul" if r["ci95"][0] > 0 else "não está no azul"}


def rule(everyone: Row, new: Row) -> str:
    if everyone["return"] <= 0:
        return "PARAR"
    return "CONFIRMADO" if everyone["ci95"][0] > 0 and new["wallets"] and new["return"] > 0 else "INCONCLUSIVO"


def judge(by: By, costs: list[Row], seen: set[str]) -> Row:
    allp = [p for ps in by.values() for p in ps]
    own, spent = network(costs, {p["id"]: p for p in allp})
    mine, flat = lambda o: own.get(o, spent["used_mean"]), lambda o: spent["used_mean"]
    new = {o: ps for o, ps in by.items() if o not in seen}
    low = lambda x: {o: [p | {"pnl": p["pnl"] - p["excess"], "meme": p["meme"] - p["excess"]} for p in ps] for o, ps in x.items()}
    main, fresh, main_low = net(by, mine), net(new, mine), net(low(by), mine)
    coins, hard = len({p["coin"] for p in allp}), net(by, mine, sale=lambda p: HARD if p["meme"] > .5 * p["dep"] else SALE)
    result = rule(main, fresh)
    locks = {"1_amostra": len(by) >= lp.MIN_WALLETS and coins >= lp.MIN_COINS and len(new) >= MIN_NEW, "2_custo_de_rede": spent["share_measured"] >= MIN_MEASURED,
             "3_preco": result == rule(main_low, net(low(new), mine))}
    final = result if all(locks.values()) else "INCONCLUSIVO"
    gain = {o: sum(p["w"] * (p["pnl"] - mine(o) - SALE * p["meme"]) for p in ps) for o, ps in by.items()}
    top = set(sorted(gain, key=lambda o: -gain[o])[:TOP])
    dep = sum(p["w"] * p["dep"] for p in allp)
    cuts = {"dep_>=20": lambda p: p["dep"] >= 20, "dep_1-5": lambda p: p["dep"] < 5, "depth_>40": lambda p: p["depth"] is not None and p["depth"] > .4,
            "depth_15_40": lambda p: p["depth"] is not None and .15 <= p["depth"] <= .4, "fee_>=2": lambda p: p["base_fee"] >= 2, "fee_>=5": lambda p: p["base_fee"] >= 5}
    return {"verdict": final, "title": final + (", sensível ao custo de venda" if final == "CONFIRMADO" and hard["ci95"][0] <= 0 else ""), "locks": locks,
            "main": main, "new_wallets": fresh, "seen_wallets": net({o: ps for o, ps in by.items() if o in seen}, mine), "main_with_price_limited": main_low, "coins": coins,
            "gross_return": lp.ratio(by)["return"], "hard_sale": hard, "network": spent, "cuts": {k: net(by, flat, f) for k, f in cuts.items()},
            "without_top20": net({o: ps for o, ps in by.items() if o not in top}, mine), "top20_share_of_gain": sum(gain[o] for o in top) / sum(gain.values()),
            "price_too_high_deposits": sum(p["w"] * p["dep"] for p in allp if p["excess"] > 0) / dep,
            "still_open": sum(p["closed"] is None for p in allp)}


def final(old: Path, root: Path) -> Row:
    rows = lp.read_rows(root / "draws.jsonl")
    seen = {r["owner"] for r in lp.read_rows(old / "draws.jsonl") if "wallet" in r}
    count = lambda s: sum(r["status"] == s for r in rows)
    return judge(lp.weighted(rows), lp.read_rows(root / "costs.jsonl"), seen) | {"sample": {
        "blocks": len(lp.read_rows(root / "blocks.jsonl")), "draws_read": len(rows), "eligible": count("elegível"), "ineligible": count("inelegível"),
        "not_found": count("não achada"), "failed": count("falha")}}


def main(argv: list[str]) -> None:
    pairs = {"validate": ("validation", validate), "revalidate": ("revalidation", revalidate), "verdict": ("result", final)}
    if argv and argv[0] in pairs and len(argv) == 3:
        name, job = pairs[argv[0]]
        new = Path(argv[2])
        r = job(Path(argv[1]), new)
        text = json.dumps(r, indent=1, ensure_ascii=False)
        (new / f"{name}.json").write_text(text + "\n")
        return print(text)
    if len(argv) != 2 or argv[0] not in ("blocks", "wallets", "costs"):
        raise SystemExit(__doc__)
    configure()
    root = Path(argv[1])
    root.mkdir(parents=True, exist_ok=True)
    if argv[0] == "blocks":
        try:
            lp.collect_blocks(lp.Client(root, {"rpc": RPC_CAP}), root, BLOCKS)
        except lp.Blocked as e:
            if "teto de tráfego" not in str(e):
                raise
        (root / "blocks.done").write_text("fim\n")
    elif argv[0] == "wallets":
        lp.collect_wallets(lp.Client(root, {"api": API_CAP - API_COSTS}), root)
    else:
        collect_costs(lp.Client(root, {"rpc": RPC_CAP, "api": API_CAP}), root)


if __name__ == "__main__":
    main(sys.argv[1:])
