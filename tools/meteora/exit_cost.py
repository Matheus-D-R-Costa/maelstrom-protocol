"""LP só com SOL na Meteora: custo de vender a memecoin (D-042). Parte 1: só lê o `draws.jsonl` salvo, zero consultas.

Uso: python3 -m tools.meteora.exit_cost offline PASTA_DO_PASSO_2 SAIDA.json
Plano: maelstrom-docs/plans/2026-12-29-meteora-custo-de-venda.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from tools.meteora.lp_realized import MIN_GROUP, NOV, group, ratio, read_rows, weighted, wmedian

NET_SOL, FLAT, JUMP, MAX_JUMP, TOP = .005, 1e-4, .01, .05, 20
SIZES = {"1-5": (1, 5), "5-20": (5, 20), "20-50": (20, 50), "50-200": (50, 200), ">200": (200, float("inf"))}
By = dict[str, list[dict[str, Any]]]


def price(p: dict[str, Any]) -> float:
    """Parte de preço do resultado, em fração do depósito."""
    return (p["pnl"] - p["fees"]) / p["dep"]


def meme_cap(p: dict[str, Any]) -> float:
    """Teto, em SOL, da memecoin do depósito que voltou: depósito menos a perda; sem perda, zero."""
    return p["dep"] * (1 + price(p)) if price(p) < -FLAT else 0.0


def cut(by: By, keep: Any) -> dict[str, Any]:
    r = ratio({o: [p | {"pnl": p["pnl"] - NET_SOL} for p in ps if keep(p)] for o, ps in by.items()})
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


def main(argv: list[str]) -> None:
    if len(argv) != 3 or argv[0] != "offline":
        raise SystemExit(__doc__)
    text = json.dumps(offline(weighted(read_rows(Path(argv[1]) / "draws.jsonl"))), indent=1, ensure_ascii=False)
    Path(argv[2]).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
