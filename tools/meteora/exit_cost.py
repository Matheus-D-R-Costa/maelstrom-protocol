"""LP só com SOL na Meteora: custo de vender a memecoin (D-042). Só leitura pública, sem conta nem chave.

Uso: python3 -m tools.meteora.exit_cost offline PASTA_DO_PASSO_2 SAIDA.json   (Parte 1, zero consultas)
     python3 -m tools.meteora.exit_cost collect|verdict PASTA_DO_PASSO_2 PASTA_DE_SAIDA   (Parte 2)
Plano: maelstrom-docs/plans/2026-12-29-meteora-custo-de-venda.md
"""
from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from tools.meteora.lp_realized import (MIN_COINS, MIN_GROUP, MIN_WALLETS, NOV, SOL, Client, compact, group, positions, ratio, read_rows,
                                       verdict, weighted, wmedian)

NET_SOL, FLAT, JUMP, MAX_JUMP, TOP = .005, 1e-4, .01, .05, 20
SIZES = {"1-5": (1, 5), "5-20": (5, 20), "20-50": (20, 50), "50-200": (50, 200), ">200": (200, float("inf"))}
FEES = {"1% a <2%": (1, 2), "2% a <5%": (2, 5), ">=5%": (5, float("inf"))}
SALE, CAP, SAME, MAX_LOST, SLACK = .01, 19_000, .01, .02, 1.05
By = dict[str, list[dict[str, Any]]]


def price(p: dict[str, Any]) -> float:
    """Parte de preço do resultado, em fração do depósito."""
    return (p["pnl"] - p["fees"]) / p["dep"]


def meme_cap(p: dict[str, Any]) -> float:
    """Teto, em SOL, da memecoin do depósito que voltou: depósito menos a perda; sem perda, zero."""
    return p["dep"] * (1 + price(p)) if price(p) < -FLAT else 0.0


def cut(by: By, keep: Any, sale: float = 0.0) -> dict[str, Any]:
    """Retorno líquido de rede e, na Parte 2, da venda da memecoin."""
    kept = {o: [p for p in ps if keep(p)] for o, ps in by.items()}
    r = ratio({o: [p | {"pnl": p["pnl"] - NET_SOL - (sale * p["meme"] if sale else 0)} for p in ps] for o, ps in kept.items()})
    if sale and r["wallets"]:
        flat = [p for ps in kept.values() for p in ps]
        r["f_meme"] = sum(p["w"] * p["meme"] for p in flat) / sum(p["w"] * p["dep"] for p in flat)
    enough = r["wallets"] >= MIN_GROUP
    return r | {"status": "amostra insuficiente" if not enough else "no azul" if r["ci95"][0] > 0 else "não está no azul"}


def top_october(by: By) -> list[str]:
    """As 20 carteiras com maior ganho estimado nas posições abertas e fechadas em outubro."""
    gain = {o: sum(p["f"] * p["pnl"] for p in ps if p["closed"] and p["closed"] < NOV) for o, ps in by.items()}
    return sorted((o for o in gain if gain[o] > 0), key=lambda o: -gain[o])[:TOP]


def profile(ps: list[dict[str, Any]]) -> dict[str, Any]:
    """Uma carteira em novembro, corrigida pelo corte de 40 pools."""
    med = lambda f, rows: wmedian([(f(p), p["f"]) for p in rows]) if rows else None
    n, dep = sum(p["f"] for p in ps), sum(p["f"] * p["dep"] for p in ps)
    gain = sum(p["f"] * (p["pnl"] - NET_SOL) for p in ps)
    return {"positions_month": n, "median_dep": med(lambda p: p["dep"], ps),
            "median_minutes": med(lambda p: (p["closed"] - p["opened"]) / 60, [p for p in ps if p["closed"]]),
            "median_depth": med(lambda p: p["depth"], [p for p in ps if p["depth"] is not None]),
            "sol_month": gain, "return": gain / dep if dep else None}


def offline(by: By) -> dict[str, Any]:
    allp = [p for ps in by.values() for p in ps]
    w, dep = sum(p["w"] for p in allp), sum(p["w"] * p["dep"] for p in allp)
    share = lambda f: {"positions": sum(p["w"] for p in allp if f(p)) / w, "deposits": sum(p["w"] * p["dep"] for p in allp if f(p)) / dep}
    g2 = {o: [p for p in ps if p["opened"] >= NOV] for o, ps in by.items() if group(ps) == "G2"}
    size = lambda b: {k: cut(b, lambda p: lo <= p["dep"] < hi) for k, (lo, hi) in SIZES.items()}
    top = top_october(by)
    late = {o: [p for p in by[o] if p["opened"] >= NOV] for o in top}
    jump = share(lambda p: price(p) > JUMP)
    net, cap = cut(by, lambda p: True), sum(p["w"] * meme_cap(p) for p in allp) / dep
    return {"stop": jump["deposits"] > MAX_JUMP, "price_gain_over_1pct": jump, "price_gain_over_flat": share(lambda p: price(p) > FLAT),
            "price_loss": share(lambda p: price(p) < 0), "price_loss_over_flat": share(lambda p: price(p) < -FLAT),
            "f_meme_cap_without_fees": cap, "network_only": net, "return_if_f_meme_at_cap": {f"{c:.1%}": net["return"] - c * cap for c in (.005, .01, .02)},
            "size_all": size(by), "size_G2_november": size(g2),
            "top20_october_in_november": cut(late, lambda p: True) | {"status": "descritivo"},
            "top20_profiles": [{"wallet": o[:6], **profile(late[o])} for o in top]}


# --- Parte 2: coleta ---
def pairs(rows: list[dict[str, Any]], log: list[str]) -> list[tuple[str, str]]:
    """(carteira, pool) lidos no Passo 2. O registro cortou o endereço; cada prefixo tem de apontar para uma só carteira sorteada."""
    wallets, owners, out = {r["owner"] for r in rows if "wallet" in r}, {r["owner"] for r in rows}, {}
    known: dict[str, list[str]] = {}
    for line in log:
        m = re.match(r"\S+ api \S+ /positions/(\w+)/pnl\?user=(\w+)", line)
        if not m:
            continue
        if m[2] not in known:
            known[m[2]] = [o for o in owners if o.startswith(m[2])]
            if len(known[m[2]]) > 1:
                raise SystemExit(f"PAROU: prefixo {m[2]} aponta para mais de uma carteira")
        if known[m[2]] and known[m[2]][0] in wallets:
            out[known[m[2]][0], m[1]] = None
    return list(out)


def record(page: dict[str, Any], pos: dict[str, Any], pool: str) -> dict[str, Any]:
    """O que voltou em SOL e em memecoin, com a faixa em SOL por memecoin."""
    sol, meme = ("tokenX", "tokenY") if page["tokenX"] == SOL else ("tokenY", "tokenX")
    u, val = pos.get("unrealizedPnl") or {}, lambda d, k, f="amountSol": float((d.get(k) or {}).get(f) or 0)
    lo, hi = float(pos["minPrice"]), float(pos["maxPrice"])
    if sol == "tokenX":
        lo, hi = 1 / hi, 1 / lo
    got, fees, side = pos["allTimeWithdrawals"], pos["allTimeFees"], "T" + meme[1:]
    now = compact({"token_x": {"address": page["tokenX"]}, "token_y": {"address": page["tokenY"]}}, pos, 1.0)
    return {"id": pos["positionAddress"], "pool": pool, "dep": now["dep"], "pnl": now["pnl"], "lo": lo, "hi": hi,
            "withdraw_sol": val(got, sol), "withdraw_meme_sol": val(got, meme), "withdraw_meme_amount": val(got, meme, "amount"),
            "fees_sol": val(fees, sol), "fees_meme_sol": val(fees, meme),
            "left_meme_sol": 0.0 if pos["isClosed"] else val(u, f"balance{side}") + val(u, f"unclaimedFee{side}")}


def collect(old: Path, new: Path) -> None:
    rows = read_rows(old / "draws.jsonl")
    todo = pairs(rows, (old / "calls.txt").read_text().splitlines())
    saved = {r["owner"]: {p["id"]: p["opened"] for p in r["wallet"]["positions"]} for r in rows if "wallet" in r}
    new.mkdir(parents=True, exist_ok=True)
    c, path, fees = Client(new, {"api": CAP}), new / "positions.jsonl", new / "pools.jsonl"

    def one(pair: tuple[str, str]) -> dict[str, Any]:
        owner, pool = pair
        ids = saved[owner]
        try:
            return {"owner": owner, "pool": pool, "positions": [record(d, p, pool) for d, p in positions(c, pool, owner, min(ids.values()))
                                                                  if p["positionAddress"] in ids]}
        except LookupError:
            return {"owner": owner, "pool": pool, "failed": True}

    def fee(pool: str) -> dict[str, Any]:
        try:
            d = c.get(f"/pools/{pool}")
            return {"pool": pool, "base_fee_pct": d["pool_config"]["base_fee_pct"] if d else None}
        except LookupError:
            return {"pool": pool, "failed": True}

    def run(job: Any, items: list[Any], out: Path) -> None:
        with ThreadPoolExecutor(4) as ex, out.open("a") as f:
            for row in ex.map(job, items):
                f.write(json.dumps(row) + "\n")
                f.flush()

    done = {(r["owner"], r["pool"]) for r in read_rows(path) if "positions" in r}
    run(one, [x for x in todo if x not in done], path)
    need = dict.fromkeys(p["pool"] for r in read_rows(path) for p in r.get("positions", []))
    have = {r["pool"] for r in read_rows(fees) if "failed" not in r}
    run(fee, [p for p in need if p not in have], fees)


# --- Parte 2: veredito ---
def excess(n: dict[str, Any]) -> float:
    """SOL a mais quando o preço implícito da memecoin sacada passa do limite da faixa, com 5% de tolerância."""
    edge = n["hi"] if n["withdraw_sol"] > 0 else n["lo"]
    over = n["withdraw_meme_sol"] - edge * n["withdraw_meme_amount"]
    return over if n["withdraw_meme_sol"] > SLACK * edge * n["withdraw_meme_amount"] else 0.0


def join(by: By, fresh: dict[str, dict[str, Any]], fees: dict[str, Any]) -> tuple[By, list[dict[str, Any]]]:
    """Posições de ontem com a memecoin relida, e as que sumiram ou vieram diferentes. O resultado é sempre o de ontem."""
    out, lost = {}, []
    for o, ps in by.items():
        out[o] = []
        for p in ps:
            n = fresh.get(p["id"])
            same = n and abs(n["dep"] - p["dep"]) <= SAME * p["dep"] and (p["closed"] is None or abs(n["pnl"] - p["pnl"]) <= SAME * p["dep"])
            if not same:
                lost.append(p)
                continue
            out[o].append(p | {"meme": n["withdraw_meme_sol"] + n["fees_meme_sol"] + n["left_meme_sol"], "fees_meme": n["fees_meme_sol"],
                               "excess": excess(n), "base_fee": fees.get(n["pool"])})
    return out, lost


def judge(by: By, lost: list[dict[str, Any]]) -> dict[str, Any]:
    allp = [p for ps in by.values() for p in ps]
    total = lambda f, ps: sum(p["w"] * f(p) for p in ps)
    share = {"weight": total(lambda p: 1, lost) / total(lambda p: 1, allp + lost), "deposits": total(lambda p: p["dep"], lost) / total(lambda p: p["dep"], allp + lost)}
    everything, coins = lambda p: True, len({p["coin"] for p in allp})
    main = cut(by, everything, SALE)
    fixed = cut({o: [p | {"pnl": p["pnl"] - p["excess"], "meme": p["meme"] - p["excess"]} for p in ps] for o, ps in by.items()}, everything, SALE)
    before, after = verdict(main, coins), verdict(fixed, coins)
    locks = {"1_amostra": main["wallets"] >= MIN_WALLETS and coins >= MIN_COINS, "2_mesmos_dados": max(share.values()) <= MAX_LOST, "3_preco": before == after}
    result = "INCONCLUSIVO" if not all(locks.values()) else "SEGUE líquido" if before == "SEGUE" else before
    g = {o: group(ps) for o, ps in by.items()}
    nov = lambda names: cut({o: ps for o, ps in by.items() if g[o] in names}, lambda p: p["opened"] >= NOV, SALE)
    span = lambda key, bands: {k: cut(by, lambda p: p[key] is not None and lo <= p[key] < hi, SALE) for k, (lo, hi) in bands.items()}
    dep = total(lambda p: p["dep"], allp)
    return {"verdict": result, "locks": locks, "main": main, "main_with_price_limited": fixed, "coins": coins, "lost": {"positions": len(lost)} | share,
            "price_too_high": {"positions": sum(p["excess"] > 0 for p in allp), "deposits": total(lambda p: p["dep"] * (p["excess"] > 0), allp) / dep},
            "gross_return": ratio(by)["return"], "f_meme_from_fees": total(lambda p: p["fees_meme"], allp) / dep,
            "scenarios": {f"{c:.1%}": cut(by, everything, c) for c in (.005, .02)},
            "groups_november": {"G1": nov({"G2", "G1 sem ganho"}), "G2": nov({"G2"}), "G3": nov({"G3"})},
            "depth_15_40": cut(by, lambda p: p["depth"] is not None and .15 <= p["depth"] <= .40, SALE),
            "size": span("dep", SIZES), "base_fee": span("base_fee", FEES), "base_fee_missing": sum(p["base_fee"] is None for p in allp)}


def final(old: Path, new: Path) -> dict[str, Any]:
    fresh = {p["id"]: p for r in read_rows(new / "positions.jsonl") for p in r.get("positions", [])}
    fees = {r["pool"]: r.get("base_fee_pct") for r in read_rows(new / "pools.jsonl")}
    return judge(*join(weighted(read_rows(old / "draws.jsonl")), fresh, fees))


def main(argv: list[str]) -> None:
    if len(argv) != 3 or argv[0] not in ("offline", "collect", "verdict"):
        raise SystemExit(__doc__)
    old, out = Path(argv[1]), Path(argv[2])
    if argv[0] == "collect":
        return collect(old, out)
    r, path = (offline(weighted(read_rows(old / "draws.jsonl"))), out) if argv[0] == "offline" else (final(old, out), out / "result.json")
    text = json.dumps(r, indent=1, ensure_ascii=False)
    path.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
