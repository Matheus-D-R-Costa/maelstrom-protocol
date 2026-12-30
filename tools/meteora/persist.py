"""LP só com SOL na Meteora: carteira ou regra? (D-044, Etapa 1). Só dados em disco, zero consultas.

Uso: python3 -m tools.meteora.persist PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DE_DEZEMBRO SAIDA.json
Plano: maelstrom-docs/plans/2026-12-30-meteora-copia-ou-regra.md
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Hashable

from tools.meteora.exit_cost import NET_SOL, SALE, join
from tools.meteora.lp_realized import NOV, read_rows, weighted

SEED, BOOT, BOOT_CELLS = 20261230, 10_000, 2_000
CUT_DEC = int(datetime(2026, 12, 11, tzinfo=timezone.utc).timestamp())
MIN_PAST, MIN_MINUTES, MIN_GROUP, SHARE = 10, 10, 30, .8
COPY, COPY_NET, COPY_DEP = .10, .002, 20
Row = dict[str, Any]
By = dict[str, list[Row]]
Key = Callable[[Row], Hashable]


def own(p: Row) -> float:
    """Resultado líquido da própria carteira, com os custos da D-043."""
    return p["pnl"] - NET_SOL - SALE * p["meme"]


def copied(p: Row, size: float, net: float) -> float:
    """Resultado de uma cópia sem atraso de `size` × depósito, se a carteira copiada fosse o único outro LP da faixa."""
    return size * (p["pnl"] - p["fees"] + p["fees"] / (1 + size) - SALE * p["meme"]) - net


def band(v: float, edges: tuple[float, ...]) -> int:
    return sum(v >= e for e in edges)


def shape(p: Row) -> tuple[int, int]:
    """Profundidade (<15%, 15–40%, >40%) e taxa base (1–2%, 2–5%, ≥5%): o que um robô escolhe."""
    d = p["depth"] or 0.0
    return (d >= .15) + (d > .4), band(p["base_fee"] or 0.0, (2, 5))


def params(p: Row) -> tuple[int, ...]:
    return *shape(p), band(p["dep"], (5, 20))


def coin_day(p: Row) -> tuple[str, int]:
    return p["coin"], p["opened"] // 86400


# --- Passado e futuro ---
def split(by: By, cut: int, fits: Callable[[float], bool]) -> tuple[By, By]:
    """Posições futuras de quem ganhava e de quem perdia. Classificação só com posições abertas e fechadas antes do corte."""
    good: By = {}
    bad: By = {}
    for o, ps in by.items():
        past, future = [p for p in ps if p["closed"] and p["closed"] < cut], [p for p in ps if p["opened"] >= cut]
        if len(past) < MIN_PAST or not future or not fits(st.median(p["closed"] - p["opened"] for p in past) / 60):
            continue
        (good if sum(p["w"] * own(p) for p in past) > 0 else bad)[o] = future
    return good, bad


def sums(ps: list[Row], value: Callable[[Row], float] = own, size: float = 1.0) -> tuple[float, float]:
    return sum(p["w"] * value(p) for p in ps), sum(p["w"] * size * p["dep"] for p in ps)


def ratio(s: list[tuple[float, float]]) -> float:
    return sum(a for a, _ in s) / sum(b for _, b in s)


def interval(v: list[float]) -> list[float]:
    v = sorted(v)
    return [v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]]


def mean(by: By, value: Callable[[Row], float] = own, size: float = 1.0) -> Row:
    s = [sums(ps, value, size) for ps in by.values() if ps]
    if not s:
        return {"wallets": 0, "positions": 0, "return": None, "ci95": None}
    rng = random.Random(SEED)
    return {"wallets": len(s), "positions": sum(map(len, by.values())), "return": ratio(s), "ci95": interval([ratio(rng.choices(s, k=len(s))) for _ in range(BOOT)])}


def persistence(good: By, bad: By) -> Row:
    """Pergunta 1. A fração exige ganhadoras acima de zero e acima das perdedoras na mesma reamostragem."""
    out: Row = {"winners": mean(good), "losers": mean(bad)}
    if not good or not bad:
        return out | {"difference": None, "ci95": None, "share": None}
    g, b, rng = [sums(ps) for ps in good.values()], [sums(ps) for ps in bad.values()], random.Random(SEED)
    boot = [(ratio(rng.choices(g, k=len(g))), ratio(rng.choices(b, k=len(b)))) for _ in range(BOOT)]
    return out | {"difference": ratio(g) - ratio(b), "ci95": interval([x - y for x, y in boot]), "share": sum(x > 0 and x > y for x, y in boot) / BOOT}


# --- Pergunta 2 ---
def copy(groups: list[By], least: float, size: float = COPY, net: float = COPY_NET) -> Row:
    """Ganhadoras das duas divisões; a carteira que aparece nas duas conta uma vez na reamostragem."""
    both: By = {}
    for g in groups:
        for o, ps in g.items():
            both.setdefault(o, []).extend(p for p in ps if p["dep"] >= least)
    both = {o: ps for o, ps in both.items() if ps}
    r = mean(both, lambda p: copied(p, size, net), size)
    if r["wallets"]:
        flat = [p for ps in both.values() for p in ps]
        fees = sum(p["w"] * size * p["fees"] / (1 + size) for p in flat) / sum(p["w"] * size * p["dep"] for p in flat)
        r |= {"own_return": ratio([sums(ps) for ps in both.values()]), "fees_left": fees, "fees_we_can_lose_to_delay": r["return"] / fees}
    return r | {"enough": r["wallets"] >= MIN_GROUP}


# --- Pergunta 3 ---
def by_cell(good: By, bad: By, key: Key) -> Row:
    """Diferença dentro de cada célula, com o peso dos depósitos das ganhadoras. `raw` usa as mesmas posições, sem separar."""
    def table(by: By) -> list[dict[Hashable, list[float]]]:
        out = []
        for ps in by.values():
            t: dict[Hashable, list[float]] = {}
            for p in ps:
                c = t.setdefault(key(p), [0.0, 0.0])
                c[0] += p["w"] * own(p)
                c[1] += p["w"] * p["dep"]
            out.append(t)
        return out

    def add(ts: list[dict[Hashable, list[float]]]) -> dict[Hashable, list[float]]:
        out: dict[Hashable, list[float]] = {}
        for t in ts:
            for k, (a, b) in t.items():
                c = out.setdefault(k, [0.0, 0.0])
                c[0] += a
                c[1] += b
        return out

    def gap(g: dict[Hashable, list[float]], b: dict[Hashable, list[float]]) -> tuple[float, float, float] | None:
        same = [k for k in g if k in b]
        if not same:
            return None
        dep = sum(g[k][1] for k in same)
        win = sum(g[k][0] for k in same) / dep
        return win - sum(g[k][1] * b[k][0] / b[k][1] for k in same) / dep, win - ratio([tuple(b[k]) for k in same]), dep / sum(v[1] for v in g.values())

    tg, tb, rng = table(good), table(bad), random.Random(SEED)
    now = gap(add(tg), add(tb))
    if not now:
        return {"matched": None}
    boot = [x[0] for _ in range(BOOT_CELLS) if (x := gap(add(rng.choices(tg, k=len(tg))), add(rng.choices(tb, k=len(tb)))))]
    return {"matched": now[0], "ci95": interval(boot), "raw": now[1], "winners_deposits_covered": now[2]}


def robot(old: By, new: By) -> Row:
    """A melhor das 9 combinações de outubro e novembro, aplicada em dezembro."""
    pick = lambda by, c: {o: k for o, ps in by.items() if (k := [p for p in ps if shape(p) == c])}
    cells = {(d, f): mean(pick(old, (d, f))) for d in range(3) for f in range(3)}
    fit = {c: r for c, r in cells.items() if r["wallets"] >= MIN_GROUP}
    best = max(fit, key=lambda c: fit[c]["ci95"][0]) if fit else None
    name = lambda c: f"profundidade {('<15%', '15-40%', '>40%')[c[0]]}, taxa {('1-2%', '2-5%', '>=5%')[c[1]]}"
    return {"chosen": best and name(best), "choice": {name(c): r for c, r in cells.items()}, "december": best and mean(pick(new, best)), "december_everyone": mean(new)}


# --- Regra ---
def rule(b: Row, a: Row, c: Row) -> str:
    if min(b["winners"]["wallets"], b["losers"]["wallets"]) < MIN_GROUP:
        return "INCONCLUSIVO"
    if b["winners"]["return"] <= 0 or b["difference"] <= 0 or (c["enough"] and c["return"] <= 0):
        return "PARAR a cópia"
    return "VALE COLETAR" if b["share"] >= SHARE and (a["difference"] or 0) > 0 and c["enough"] else "INCONCLUSIVO"


def judge(old: By, new: By) -> Row:
    halves = {"B": (new, CUT_DEC), "A": (old, NOV)}
    cut = lambda fits: {k: split(by, at, fits) for k, (by, at) in halves.items()}
    groups = cut(lambda m: m >= MIN_MINUTES)
    q1 = {k: persistence(*g) for k, g in groups.items()}
    winners = [g[0] for g in groups.values()]
    main = copy(winners, COPY_DEP)
    others = {f">={n} min": lambda m, n=n: m >= n for n in (5, 30, 60)} | {"<10 min": lambda m: m < MIN_MINUTES}
    return {"verdict": rule(q1["B"], q1["A"], main), "persistence": q1, "copy": main,
            "copy_info": {"5%": copy(winners, COPY_DEP, .05), "25%": copy(winners, COPY_DEP, .25), "network_0.005": copy(winners, COPY_DEP, net=NET_SOL), "dep_>=10": copy(winners, 10)},
            "persistence_info": {n: {k: persistence(*g) for k, g in cut(f).items()} for n, f in others.items()},
            "wallet_or_rule": {k: {"params": by_cell(*g, params), "coin_day": by_cell(*g, coin_day), "coin_day_params": by_cell(*g, lambda p: coin_day(p) + params(p))} for k, g in groups.items()},
            "robot": robot(old, new)}


def load(step2: Path, sale: Path, december: Path) -> tuple[By, By]:
    fresh = {p["id"]: p for r in read_rows(sale / "positions.jsonl") for p in r.get("positions", [])}
    old, lost = join(weighted(read_rows(step2 / "draws.jsonl")), fresh, {r["pool"]: r.get("base_fee_pct") for r in read_rows(sale / "pools.jsonl")})
    new = weighted(read_rows(december / "draws.jsonl"))
    if lost or any(p["base_fee"] is None for by in (old, new) for ps in by.values() for p in ps):
        raise SystemExit("PAROU: posição sem memecoin ou sem taxa base")
    return old, new


def main(argv: list[str]) -> None:
    if len(argv) != 4:
        raise SystemExit(__doc__)
    text = json.dumps(judge(*load(*map(Path, argv[:3]))), indent=1, ensure_ascii=False)
    Path(argv[3]).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
