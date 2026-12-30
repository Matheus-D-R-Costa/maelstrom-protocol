"""LP só com SOL na Meteora: a mecânica explica o ganho? (D-046). Só dados em disco, zero consultas.

Uso: python3 -m tools.meteora.mechanics coverage|october|november PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DE_SAIDA
`coverage` não calcula retorno; `october` grava a escolha; `november` só testa o que outubro escolheu.
Plano: maelstrom-docs/plans/2026-12-30-meteora-mecanica.md
"""
from __future__ import annotations

import json
import math
import random
import statistics as st
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Hashable

from tools.meteora.coin_rule import DAYS, DILUTION, MIN_COINS, MIN_WALLETS, NEED, OURS, SEED, TOP, market
from tools.meteora.exit_cost import NET_SOL, SALE, join
from tools.meteora.lp_realized import NOV, read_rows, weighted

BOOT, BOOT_DIAG, GAP, MOVED, SURE = 10_000, 2_000, 300, .01, .9
MIN_SEEN, HABIT, MIN_PAST, COVER, REPEAT, LOW_NET = 3, .6, 5, .5, .8, .002
MONTH_DAYS = {"october": 31, "november": 30}
SHAPES, STATES = ("Spot", "Bid-Ask"), ("primeira entrada", "após subida", "após queda")
Row = dict[str, Any]


# --- Formato ---
def exponent(p: Row) -> float | None:
    """Expoente a em: fração do SOL convertida = (fração da faixa percorrida)^a. Spot dá 1; Bid-Ask, 2."""
    if not p["closed"] or min(p["withdraw_meme_amount"], p["withdraw_meme_sol"], p["lo"]) <= 0:
        return None
    r = math.log(p["hi"] / p["lo"])
    if r < .05:
        return None
    z = math.log(p["hi"] * p["withdraw_meme_amount"] / p["withdraw_meme_sol"]) / r
    done = 1 - p["withdraw_sol"] / p["dep"]
    if .2 <= z <= .85 and 0 < done < 1:
        return math.log(done) / math.log(z)
    paid = p["dep"] * done / p["withdraw_meme_amount"]
    if z <= .85 or done <= .98 or not p["lo"] < paid < p["hi"]:
        return None
    ys = [(i + .5) / 400 * r for i in range(400)]                      # atravessou tudo: usa o preço médio de compra
    mean = lambda w: math.log(sum(w) / sum(a * math.exp(y) for a, y in zip(w, ys)))
    spot, bid, curve, now = mean([1.0] * 400), mean(ys), mean([r - y for y in ys]), math.log(paid / p["hi"])
    return 1 + (spot - now) / (spot - bid) if now <= spot else 1 - .5 * (now - spot) / (curve - spot)


def shape(p: Row) -> str | None:
    a = exponent(p)
    if a is None:
        return None
    return "Spot" if .8 <= a <= 1.25 else "Bid-Ask" if 1.6 <= a <= 2.5 else "Curve" if a < .7 else "sem rótulo"


def habits(rows: list[Row]) -> dict[str, str]:
    """Formato da carteira, só com posições fechadas em outubro."""
    seen: dict[str, Counter[str]] = {}
    for p in rows:
        if p["closed"] and p["closed"] < NOV and (s := shape(p)):
            seen.setdefault(p["owner"], Counter())[s] += 1
    return {o: s for o, c in seen.items() for s, n in c.items() if s in SHAPES and c.total() >= MIN_SEEN and n >= HABIT * c.total()}


# --- Situação e cadeia ---
def by_pool(rows: list[Row]) -> list[list[Row]]:
    out: dict[tuple[str, str], list[Row]] = {}
    for p in rows:
        out.setdefault((p["owner"], p["pool"]), []).append(p)
    return [sorted(v, key=lambda p: (p["opened"], p["id"])) for v in out.values()]


def situations(rows: list[Row], gap: int = GAP) -> dict[str, str]:
    """Situação de cada posição, só com o que a carteira já tinha feito no pool."""
    out = {}
    for ps in by_pool(rows):
        for i, p in enumerate(ps):
            before = [q for q in ps[:i] if q["closed"] and p["opened"] - gap <= q["closed"] <= p["opened"]]
            if before:
                top = p["hi"] / max(before, key=lambda q: q["closed"])["hi"]
                out[p["id"]] = "após subida" if top > 1 + MOVED else "após queda" if top < 1 - MOVED else "mesma faixa"
            else:
                out[p["id"]] = "outra aberta" if any(not q["closed"] or q["closed"] > p["opened"] for q in ps[:i]) else "primeira entrada"
    return out


def peak(ps: list[Row]) -> float:
    """Maior depósito simultâneo. No mesmo segundo, o fechamento vem antes."""
    now = most = 0.0
    for _, _, d in sorted([(p["opened"], 1, p["dep"]) for p in ps] + [(p["closed"], 0, -p["dep"]) for p in ps if p["closed"]]):
        now += d
        most = max(most, now)
    return most


def item(ps: list[Row], base: float) -> Row:
    """Unidade de conta: uma perna ou uma cadeia. `base` divide o ganho."""
    total = lambda k: sum(p[k] for p in ps)
    end = max(p["closed"] or p["opened"] for p in ps)
    return {"owner": ps[0]["owner"], "coin": ps[0]["coin"], "w": ps[0]["w"], "opened": ps[0]["opened"], "pnl": total("pnl"), "fees": total("fees"), "meme": total("meme"), "dep": total("dep"),
            "legs": len(ps), "base": base, "days": max(end - ps[0]["opened"], 60) / 86400}


def leg(p: Row) -> Row:
    return item([p], p["dep"])


def chains(rows: list[Row], gap: int = GAP) -> list[Row]:
    out = []
    for ps in by_pool(rows):
        now, end = [ps[0]], ps[0]["closed"] or math.inf
        for p in ps[1:]:
            if p["opened"] > end + gap:
                out.append(item(now, peak(now)))
                now, end = [], 0
            now.append(p)
            end = max(end, p["closed"] or math.inf)
        out.append(item(now, peak(now)))
    return out


# --- Contas ---
def net(x: Row, d: float, fee: float = NET_SOL) -> float:
    return x["pnl"] - d * x["fees"] - fee * x["legs"] - SALE * x["meme"]


def ratio(xs: list[Row], d: float, fee: float = NET_SOL, base: str = "base") -> float | None:
    b = sum(x["w"] * x[base] for x in xs)
    return sum(x["w"] * net(x, d, fee) for x in xs) / b if b else None


def without_top(xs: list[Row], key: str, d: float) -> float | None:
    gain: dict[str, float] = {}
    for x in xs:
        gain[x[key]] = gain.get(x[key], 0.0) + x["w"] * net(x, d)
    top = set(sorted(gain, key=lambda k: -gain[k])[:TOP])
    return ratio([x for x in xs if x[key] not in top], d)


def paired(inside: list[Row], outside: list[Row], value: Callable[[Row], float], base: Callable[[Row], float]) -> Row:
    """Diferença dentro da mesma moeda e do mesmo dia, com o peso da base de quem está dentro."""
    def cells(xs: list[Row]) -> dict[Hashable, list[float]]:
        t: dict[Hashable, list[float]] = {}
        for x in xs:
            c = t.setdefault((x["coin"], x["opened"] // 86400), [0.0, 0.0])
            c[0] += x["w"] * value(x)
            c[1] += x["w"] * base(x)
        return t
    a, b = cells(inside), cells(outside)
    same = [k for k in a if k in b]
    total = sum(a[k][1] for k in same)
    return {"difference": sum(a[k][0] - a[k][1] * b[k][0] / b[k][1] for k in same) / total if same else None, "covered": total / sum(v[1] for v in a.values()) if a else 0.0}


def resample(inside: list[Row], outside: list[Row], key: str, d: float) -> Row:
    """Sorteia carteiras ou moedas inteiras, com o que têm dentro e fora da candidata."""
    t: dict[str, list[float]] = {}
    for k, xs in ((0, inside), (2, outside)):
        for x in xs:
            c = t.setdefault(x[key], [0.0] * 4)
            c[k] += x["w"] * net(x, d)
            c[k + 1] += x["w"] * x["base"]
    units, rng, back, ahead = [tuple(c) for c in t.values()], random.Random(SEED), [], 0
    for _ in range(BOOT):
        a, b, c, e = map(sum, zip(*rng.choices(units, k=len(units))))
        if b and e:
            back.append(a / b)
            ahead += a / b > c / e
    back.sort()
    n = len(back)
    return {"ci95": [back[int(.025 * n)], back[int(.975 * n) - 1]], "ahead": ahead / n}


def study(inside: list[Row], outside: list[Row], size: Callable[[list[Row], float], float], levels: tuple[str, ...]) -> Row:
    out: Row = {"wallets": len({x["owner"] for x in inside}), "coins": len({x["coin"] for x in inside}), "items": len(inside), "legs": sum(x["legs"] for x in inside)}
    if not inside or not outside:
        return out | {"levels": {}}
    out |= {"all_dilutions": {k: {"return": ratio(inside, d), "ours": size(inside, d)} for k, d in DILUTION.items()}, "network_0.002": ratio(inside, DILUTION["moderate"], LOW_NET),
            "per_sol_day": sum(x["w"] * net(x, DILUTION["moderate"]) for x in inside) / sum(x["w"] * x["base"] * x["days"] for x in inside),
            "median_base": st.median(x["base"] for x in inside), "median_minutes": st.median(x["days"] for x in inside) * 1440, "levels": {}}
    for k in levels:
        d = DILUTION[k]
        w, c = resample(inside, outside, "owner", d), resample(inside, outside, "coin", d)
        out["levels"][k] = {"return": ratio(inside, d), "advantage": ratio(inside, d) - ratio(outside, d), "paired": paired(inside, outside, lambda x: net(x, d), lambda x: x["base"]), "wallets": w, "coins": c,
                            "low": min(w["ci95"][0], c["ci95"][0]), "without_top5_wallets": without_top(inside, "owner", d), "without_top5_coins": without_top(inside, "coin", d), "ours": size(inside, d)}
    return out


# --- Regra ---
def positive(*values: float | None) -> bool:
    return all(v is not None and v > 0 for v in values)


def sampled(r: Row) -> bool:
    return r["wallets"] >= MIN_WALLETS and r["coins"] >= MIN_COINS and bool(r["levels"])


def serves(r: Row) -> bool:
    """Outubro, com diluição de 3%."""
    if not sampled(r):
        return False
    x = r["levels"]["moderate"]
    return positive(x["return"], x["advantage"], x["without_top5_wallets"], x["without_top5_coins"]) and x["ours"] >= NEED


def holds(x: Row) -> bool:
    return positive(x["low"], x["without_top5_wallets"], x["without_top5_coins"], x["advantage"], x["paired"]["difference"]) and min(x["wallets"]["ahead"], x["coins"]["ahead"]) >= SURE and x["ours"] >= NEED


def verdict(r: Row, covered: bool = True) -> str:
    if not covered or not sampled(r):
        return "INCONCLUSIVO"
    x = r["levels"]["moderate"]
    if x["return"] <= 0 or x["advantage"] <= 0 or x["ours"] < NEED:
        return "PARAR"
    return "PASSA" if holds(r["levels"]["worst"]) else "SINAL, FALTA MEDIR A DILUIÇÃO" if holds(x) else "INCONCLUSIVO"


# --- Etapas ---
def month(xs: list[Row], name: str) -> list[Row]:
    return [x for x in xs if (x["opened"] >= NOV) == (name == "november")]


def coverage(rows: list[Row]) -> Row:
    """Sem retorno. A Hipótese 1 só é calculada se tudo passar."""
    habit, later = habits(rows), month(chains(rows), "november")
    deposits, repeat = sum(x["w"] * x["dep"] for x in later), {s: Counter() for s in SHAPES}
    for p in month(rows, "november"):
        if p["owner"] in habit and (s := shape(p)) and s != "sem rótulo":
            repeat[habit[p["owner"]]][s] += 1
    out: Row = {"measured": sum(shape(p) is not None for p in rows)}
    for s in SHAPES:
        xs = [x for x in later if habit.get(x["owner"]) == s]
        out[s] = {"wallets": len({x["owner"] for x in xs}), "coins": len({x["coin"] for x in xs}), "chains": len(xs), "repeat": repeat[s][s] / max(1, repeat[s].total())}
    out["deposits"] = sum(x["w"] * x["dep"] for x in later if x["owner"] in habit) / deposits
    return out | {"ok": out["deposits"] >= COVER and all(out[s]["wallets"] >= MIN_WALLETS and out[s]["coins"] >= MIN_COINS and out[s]["repeat"] >= REPEAT for s in SHAPES)}


def hypotheses(rows: list[Row], name: str, monthly: float, only: dict[str, str | None] | None = None, gap: int = GAP, levels: tuple[str, ...] = ("moderate",), shapes: bool = True) -> dict[str, dict[str, Row]]:
    """Tabela das candidatas do mês. `only` limita às escolhidas em outubro; `shapes` falso não calcula a Hipótese 1."""
    scale = OURS * monthly * DAYS / MONTH_DAYS[name] / sum(p["w"] for p in rows)            # soma da amostra → SOL por 30 dias
    state = situations(rows, gap)
    mine, legs = month(chains(rows, gap), name), [leg(p) | {"state": state[p["id"]]} for p in month(rows, name)]
    whole, habit = sum(x["w"] * x["dep"] for x in legs), habits(rows)
    want = lambda h, c: only is None or only.get(h) == c
    project = lambda xs, d: scale * whole * ratio(xs, d, base="dep")
    segment = lambda xs, d: scale * sum(x["w"] * net(x, d) for x in xs)
    known = [x | {"state": habit[x["owner"]]} for x in mine if x["owner"] in habit]
    pick = lambda xs, s: ([x for x in xs if x["state"] == s], [x for x in xs if x["state"] != s])
    return {"shape": {s: study(*pick(known, s), project, levels) for s in SHAPES if shapes and want("shape", s)}, "state": {s: study(*pick(legs, s), segment, levels) for s in STATES if want("state", s)}}


def october(rows: list[Row], monthly: float) -> Row:
    cover = coverage(rows)
    table = hypotheses(rows, "october", monthly, shapes=cover["ok"])
    chosen = {}
    for h, t in table.items():
        fit = [s for s, r in t.items() if serves(r)]
        chosen[h] = max(fit, key=lambda s: t[s]["levels"]["moderate"]["low"]) if fit else None
    return {"coverage": cover, "chosen": chosen, "table": table}


def diagnose(rows: list[Row]) -> Row:
    """Taxas e preço de quem vencia e de quem perdia em outubro, em novembro. Não muda veredito."""
    past: dict[str, list[Row]] = {}
    for p in rows:
        if p["closed"] and p["closed"] < NOV:
            past.setdefault(p["owner"], []).append(leg(p))
    won = {o: sum(x["w"] * net(x, 0) for x in xs) > 0 for o, xs in past.items() if len(xs) >= MIN_PAST}
    later = [leg(p) for p in month(rows, "november") if p["closed"] and p["owner"] in won]
    gain: dict[str, float] = {}
    for x in later:
        gain[x["owner"]] = gain.get(x["owner"], 0.0) + x["w"] * net(x, 0)
    side = lambda v: sorted((o for o in gain if won[o] == v), key=lambda o: -gain[o])
    extremes = set(side(True)[:TOP]) | set(side(False)[-TOP:])
    parts = {"fees": lambda x: x["fees"], "price": lambda x: x["pnl"] - x["fees"]}
    bases = {"deposit": lambda x: x["base"], "sol_hour": lambda x: x["base"] * x["days"] * 24}
    out: Row = {}
    for name, xs in (("everyone", later), ("without_extremes", [x for x in later if x["owner"] not in extremes])):
        a, b = [x for x in xs if won[x["owner"]]], [x for x in xs if not won[x["owner"]]]
        r: Row = {"winners": len({x["owner"] for x in a}), "losers": len({x["owner"] for x in b})}
        for k, v in parts.items():
            for n, u in bases.items():
                mean = lambda ys: sum(y["w"] * v(y) for y in ys) / sum(y["w"] * u(y) for y in ys)
                r[f"{k}_per_{n}"] = {"winners": mean(a), "losers": mean(b), "ci95": spread(a, b, v, u)} | paired(a, b, v, u)
        out[name] = r
    return out


def spread(a: list[Row], b: list[Row], value: Callable[[Row], float], base: Callable[[Row], float]) -> list[float]:
    """Intervalo da diferença simples, reamostrando carteiras dentro de cada grupo."""
    def units(xs: list[Row]) -> list[tuple[float, float]]:
        t: dict[str, list[float]] = {}
        for x in xs:
            c = t.setdefault(x["owner"], [0.0, 0.0])
            c[0] += x["w"] * value(x)
            c[1] += x["w"] * base(x)
        return [tuple(c) for c in t.values()]
    ua, ub, rng = units(a), units(b), random.Random(SEED)
    draw = lambda u: (lambda s: sum(x for x, _ in s) / sum(y for _, y in s))(rng.choices(u, k=len(u)))
    v = sorted(draw(ua) - draw(ub) for _ in range(BOOT_DIAG))
    return [v[int(.025 * BOOT_DIAG)], v[int(.975 * BOOT_DIAG) - 1]]


def network(rows: list[Row], name: str) -> Row:
    """Informativo: quanto a taxa de rede pesa por tamanho de cadeia, com diluição de 3%."""
    xs, d = month(chains(rows), name), DILUTION["moderate"]
    sizes = {"1": (1, 1), "2-5": (2, 5), ">=6": (6, math.inf)}
    return {k: {"chains": len(s), "at_0.005": ratio(s, d), "at_0.002": ratio(s, d, LOW_NET)} for k, (lo, hi) in sizes.items() if (s := [x for x in xs if lo <= x["legs"] <= hi])}


def november(rows: list[Row], monthly: float, chosen: dict[str, str | None], covered: bool) -> Row:
    table = hypotheses(rows, "november", monthly, chosen, levels=("worst", "moderate"))
    result = {}
    for h, s in chosen.items():
        result[h] = "INCONCLUSIVO" if h == "shape" and not covered else "PARAR" if s is None else verdict(table[h][s])
    info = {f"{g // 60} min": hypotheses(rows, "november", monthly, chosen, g, ()) for g in (60, 900)} if any(chosen.values()) else {}
    return {"verdicts": result, "chosen": chosen, "table": table, "other_gaps": info, "diagnosis": diagnose(rows), "network": network(rows, "november")}


def load(step2: Path, sale: Path) -> list[Row]:
    fresh = {p["id"]: p for r in read_rows(sale / "positions.jsonl") for p in r.get("positions", [])}
    by, lost = join(weighted(read_rows(step2 / "draws.jsonl")), fresh, {})
    if lost:
        raise SystemExit("PAROU: posição sem os dados da D-042")
    keep = ("pool", "lo", "hi", "withdraw_sol", "withdraw_meme_sol", "withdraw_meme_amount")
    return [p | {k: fresh[p["id"]][k] for k in keep} | {"owner": o} for o, ps in by.items() for p in ps]


def main(argv: list[str]) -> None:
    if len(argv) != 4 or argv[0] not in ("coverage", "october", "november"):
        raise SystemExit(__doc__)
    step2, sale, root = map(Path, argv[1:])
    root.mkdir(parents=True, exist_ok=True)
    rows = load(step2, sale)
    if argv[0] == "coverage":
        r = coverage(rows)
    elif argv[0] == "october":
        r = october(rows, market(step2)) | {"network": network(rows, "october")}
    else:
        past = json.loads((root / "october.json").read_text())
        r = november(rows, market(step2), past["chosen"], past["coverage"]["ok"])
    text = json.dumps(r, indent=1, ensure_ascii=False)
    (root / f"{argv[0]}.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
