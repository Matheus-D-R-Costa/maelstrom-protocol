"""LP só com SOL na Meteora: entrar quando o pool acabou de pagar muito? (D-048). Só dados em disco, zero consultas.

Uso: python3 -m tools.meteora.recent_fee october|november PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DA_ETAPA1_DA_MOEDA PASTA_DE_SAIDA
`november` só roda se outubro tiver escolhido a candidata. Contas e veredito são os da D-046 (mechanics.py).
Plano: maelstrom-docs/plans/2026-12-30-meteora-taxa-dinamica.md
"""
from __future__ import annotations

import json
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path
from typing import Any, Callable

from tools.meteora.coin_rule import DAYS, DILUTION, OURS, market
from tools.meteora.lp_realized import read_rows
from tools.meteora.mechanics import MONTH_DAYS, leg, load, month, net, paired, ratio, serves, study, verdict

CUT, WINDOW, MEASURED = .00614, 3600, .7      # taxa por SOL e por hora; corte publicado no plano
BASES, MOVES = ((1, 2), (2, 5)), ("baixa", "média", "alta")
Row = dict[str, Any]


def recent(rows: list[Row], window: int = WINDOW, others: bool = False) -> dict[str, float]:
    """Taxa por SOL e por hora das posições fechadas no mesmo pool até `window` segundos antes de cada entrada."""
    by: dict[str, list[Row]] = {}
    for p in rows:
        if p["closed"]:
            by.setdefault(p["pool"], []).append(p)
    for ps in by.values():
        ps.sort(key=lambda p: p["closed"])
    ends, out = {k: [p["closed"] for p in ps] for k, ps in by.items()}, {}
    for p in rows:
        t = ends.get(p["pool"], [])
        past = [q for q in by.get(p["pool"], [])[bisect_left(t, p["opened"] - window):bisect_right(t, p["opened"])] if q["id"] != p["id"] and not (others and q["owner"] == p["owner"])]
        if past:
            out[p["id"]] = sum(q["fees"] for q in past) / sum(q["dep"] * max(q["closed"] - q["opened"], 60) / 3600 for q in past)
    return out


def middle(rows: list[Row], signal: dict[str, float]) -> float:
    """Valor que divide ao meio os depósitos com medida."""
    v = sorted((signal[p["id"]], p["w"] * p["dep"]) for p in rows if p["id"] in signal)
    half, total = sum(w for _, w in v) / 2, 0.0
    for x, w in v:
        total += w
        if total >= half:
            return x
    raise ValueError("sem medida")


def split(rows: list[Row], signal: dict[str, float], cut: float) -> tuple[list[Row], list[Row]]:
    """Metade alta e metade baixa. Quem não tem medida fica fora das duas."""
    known = [p for p in rows if p["id"] in signal]
    return [leg(p) for p in known if signal[p["id"]] >= cut], [leg(p) for p in known if signal[p["id"]] < cut]


def brief(high: list[Row], low: list[Row], size: Callable[[list[Row], float], float]) -> Row:
    d = DILUTION["moderate"]
    if not high or not low:
        return {"high": len(high), "low": len(low)}
    return {"high": len(high), "low": len(low), "return": ratio(high, d), "return_low": ratio(low, d), "paired": paired(high, low, lambda x: net(x, d), lambda x: x["base"]), "ours": size(high, d)}


def measure(rows: list[Row], name: str, monthly: float, extra: dict[str, Row], moves: list[float], levels: tuple[str, ...]) -> Row:
    """`extra` traz taxa base e movimento de preço por posição, só para os informativos."""
    scale = OURS * monthly * DAYS / MONTH_DAYS[name] / sum(p["w"] for p in rows)
    size = lambda xs, d: scale * sum(x["w"] * net(x, d) for x in xs)
    now, signal = month(rows, name), recent(rows)
    dep = lambda ps: sum(p["w"] * p["dep"] for p in ps)
    result = study(*split(now, signal, CUT), size, levels) | {"measured": dep([p for p in now if p["id"] in signal]) / dep(now)}
    part = lambda ok: brief(*split([p for p in now if ok(extra[p["id"]])], signal, CUT), size)
    half = recent(rows, WINDOW // 2)
    band = lambda m: MOVES[(m >= moves[0]) + (m >= moves[1])]
    info = {"low_half": brief(*reversed(split(now, signal, CUT)), size), "only_others": brief(*split(now, recent(rows, others=True), CUT), size), "30_minutes": brief(*split(now, half, middle(month(rows, "october"), half)), size)}
    info |= {f"base {a}-{b}%": part(lambda e: a <= e["base_fee"] < b) for a, b in BASES}
    info |= {f"movimento {m}": part(lambda e: e["move"] is not None and band(e["move"]) == m) for m in MOVES}
    return {"candidate": result, "informative": info}


def october(r: Row) -> Row:
    c = r["candidate"]
    return {"chosen": c["measured"] >= MEASURED and serves(c)} | r


def november(r: Row) -> Row:
    return {"verdict": verdict(r["candidate"], r["candidate"]["measured"] >= MEASURED)} | r


def main(argv: list[str]) -> None:
    if len(argv) != 5 or argv[0] not in MONTH_DAYS:
        raise SystemExit(__doc__)
    name = argv[0]
    step2, sale, coin, root = map(Path, argv[1:])
    root.mkdir(parents=True, exist_ok=True)
    if name == "november" and not json.loads((root / "october.json").read_text())["chosen"]:
        raise SystemExit("PAROU: outubro não escolheu a candidata")
    rows = load(step2, sale)
    base = {r["pool"]: r["base_fee_pct"] for r in read_rows(sale / "pools.jsonl")}
    move = {i: f["move"] for r in read_rows(coin / "features.jsonl") for i, f in r["positions"].items()}
    extra = {p["id"]: {"base_fee": base[p["pool"]], "move": move.get(p["id"])} for p in rows}
    moves = json.loads((coin / "cuts.json").read_text())["move"]["cuts"]
    r = (october if name == "october" else november)(measure(rows, name, market(step2), extra, moves, ("moderate",) if name == "october" else ("worst", "moderate")))
    text = json.dumps(r, indent=1, ensure_ascii=False)
    (root / f"{name}.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
