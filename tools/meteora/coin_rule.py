"""LP só com SOL na Meteora: escolha da moeda, Etapa 1 (D-045). Outubro e novembro propõem no máximo uma regra.

Uso: python3 -m tools.meteora.coin_rule collect|cuts|propose PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DA_ETAPA_1
`collect` lê a API da Meteora; `cuts` grava os cortes sem ler retorno; `propose` aplica a regra.
Plano: maelstrom-docs/plans/2026-12-30-meteora-escolha-de-moeda.md
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from typing import Any, Callable

from tools.meteora.coin import CANDLES, CAP_STAGE1, HOUR, SHARE, STEP, candles, features, load
from tools.meteora.exit_cost import NET_SOL, SALE, join
from tools.meteora.lp_realized import SOL, Client, creations, read_rows, weighted

SEED, BOOT, TOP, MIN_WALLETS, MIN_COINS = 20261231, 10_000, 5, 30, 50
OURS, NEED, DAYS = .10, 340, 61
DILUTION = {"worst": 1 - 1 / (1 + OURS), "moderate": .03, "none": 0.0}   # `worst` é a regra: seríamos 10% ao lado de um único LP
VARS, TIERS = ("age", "volume", "move"), ("baixa", "média", "alta")
Row = dict[str, Any]


# --- Coleta ---
def batches(times: list[int]) -> list[list[int]]:
    """Entradas agrupadas em respostas de até 100 velas, com a hora anterior de cada uma dentro."""
    out: list[list[int]] = []
    for t in sorted(times):
        if out and t <= out[-1][0] - HOUR + CANDLES * STEP:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def read_pool(c: Client, pool: str, positions: list[Row]) -> Row:
    """Variáveis de cada posição. Resposta que falta deixa a variável vazia e conta contra a trava de 90%."""
    empty = {"age": None, "volume": None, "move": None}
    try:
        info = c.get(f"/pools/{pool}")
    except LookupError:
        info = None
    if not info:
        return {"pool": pool, "failed": True, "positions": {p["id"]: empty for p in positions}}
    created, inverted, by_time, failed = info["created_at"] // 1000, info["token_x"]["address"] == SOL, {}, 0
    for times in batches([p["opened"] for p in positions]):
        start = times[0] // STEP * STEP - HOUR
        try:
            rows = candles(c, pool, "5m", start, start + (CANDLES - 1) * STEP)
        except LookupError:
            rows = []
        failed += not rows
        by_time |= {t: features(created, rows, t, inverted) for t in times}
    return {"pool": pool, "created": created, "failed": failed, "positions": {p["id"]: by_time[p["opened"]] for p in positions}}


def collect(entries: dict[str, list[Row]], c: Client, root: Path) -> None:
    done = {r["pool"] for r in read_rows(root / "features.jsonl")}
    with (root / "features.jsonl").open("a") as f:
        for pool in sorted(set(entries) - done):
            f.write(json.dumps(read_pool(c, pool, entries[pool])) + "\n")
            f.flush()


# --- Cortes, sem retorno ---
def thirds(pairs: list[tuple[float, float]]) -> list[float]:
    """Dois cortes que deixam um terço do peso em cada faixa. Valor igual ao corte fica na faixa de baixo."""
    total, acc, out = sum(w for _, w in pairs), 0.0, []
    for v, w in sorted(pairs):
        acc += w
        while len(out) < 2 and acc >= total * (len(out) + 1) / 3 - 1e-9:
            out.append(v)
    return out


def cuts(rows: list[Row]) -> Row:
    dep = sum(p["w"] * p["dep"] for p in rows)
    return {v: {"cuts": thirds([(p[v], p["w"]) for p in rows if p[v] is not None]), "covered_deposits": sum(p["w"] * p["dep"] for p in rows if p[v] is not None) / dep} for v in VARS}


def tier(value: float, edges: list[float]) -> int:
    return sum(value > e for e in edges)


# --- Regra ---
def net(p: Row, dilution: float) -> float:
    return p["pnl"] - dilution * p["fees"] - NET_SOL - SALE * p["meme"]


def grouped(rows: list[Row], key: str, dilution: float) -> list[tuple[float, float]]:
    """(ganho, depósito) por carteira ou por moeda, do maior ganho para o menor."""
    t: dict[str, list[float]] = {}
    for p in rows:
        g = t.setdefault(p[key], [0.0, 0.0])
        g[0] += p["w"] * net(p, dilution)
        g[1] += p["w"] * p["dep"]
    return sorted(((a, b) for a, b in t.values()), reverse=True)


def ratio(s: list[tuple[float, float]]) -> float | None:
    return sum(a for a, _ in s) / sum(b for _, b in s) if s else None


def interval(s: list[tuple[float, float]]) -> list[float]:
    rng = random.Random(SEED)
    v = sorted(ratio(rng.choices(s, k=len(s))) for _ in range(BOOT))
    return [v[int(.025 * BOOT)], v[int(.975 * BOOT) - 1]]


def candidate(inside: list[Row], outside: list[Row], monthly: float, weight: float) -> Row:
    """`monthly`: posições elegíveis por mês no mercado; `weight`: peso total da amostra."""
    worst = DILUTION["worst"]
    wallets, coins = grouped(inside, "owner", worst), grouped(inside, "coin", worst)
    ours = {k: OURS * monthly * sum(p["w"] * net(p, d) for p in inside) / weight for k, d in DILUTION.items()}
    returns = {k: ratio(grouped(inside, "owner", d)) for k, d in DILUTION.items()}
    r = {"wallets": len(wallets), "coins": len(coins), "positions": len(inside), "return": returns["worst"], "ci_wallets": interval(wallets), "ci_coins": interval(coins),
         "advantage": returns["worst"] - ratio(grouped(outside, "owner", worst)), "without_top5_wallets": ratio(wallets[TOP:]), "without_top5_coins": ratio(coins[TOP:]),
         "ours_sol_month": ours, "returns": returns}
    r["low"] = min(r["ci_wallets"][0], r["ci_coins"][0])
    positive = lambda v: v is not None and v > 0
    r["checks"] = {"amostra": len(wallets) >= MIN_WALLETS and len(coins) >= MIN_COINS, "retorno": positive(r["return"]), "vantagem": positive(r["advantage"]),
                   "sem_5_carteiras": positive(r["without_top5_wallets"]), "sem_5_moedas": positive(r["without_top5_coins"]), "tamanho": ours["worst"] >= NEED}
    return r


def propose(rows: list[Row], frozen: Row, monthly: float) -> Row:
    weight, table = sum(p["w"] for p in rows), {}
    for v in VARS:
        known = [p for p in rows if p[v] is not None]
        for k, name in enumerate(TIERS):
            inside = [p for p in known if tier(p[v], frozen[v]["cuts"]) == k]
            outside = [p for p in known if tier(p[v], frozen[v]["cuts"]) != k]
            if not inside or not outside:   # empates podem esvaziar uma faixa
                continue
            r = candidate(inside, outside, monthly, weight)
            r["checks"]["cobertura"] = frozen[v]["covered_deposits"] >= SHARE
            table[f"{v} {name}"] = r | {"serves": all(r["checks"].values())}
    fit = [k for k, r in table.items() if r["serves"]]
    market = {k: {"return": ratio(grouped(rows, "owner", d)), "ours_sol_month": OURS * monthly * sum(p["w"] * net(p, d) for p in rows) / weight} for k, d in DILUTION.items()}
    return {"verdict": "PROPÕE UMA REGRA" if fit else "PARAR", "chosen": max(fit, key=lambda k: table[k]["low"]) if fit else None, "market": market, "monthly_positions": monthly, "candidates": table}


# --- Dados ---
def sample(step2: Path, sale: Path, root: Path) -> list[Row]:
    known = {i: f for r in read_rows(root / "features.jsonl") for i, f in r["positions"].items()}
    fresh = {p["id"]: p for r in read_rows(sale / "positions.jsonl") for p in r.get("positions", [])}
    by, lost = join(weighted(read_rows(step2 / "draws.jsonl")), fresh, {})
    if lost or any(p["id"] not in known for ps in by.values() for p in ps):
        raise SystemExit("PAROU: posição sem memecoin ou coleta incompleta")
    return [p | known[p["id"]] | {"owner": o} for o, ps in by.items() for p in ps]


def market(step2: Path) -> float:
    """Posições elegíveis por mês, projetadas dos blocos sorteados para todos os slots do período."""
    blocks, draws, s = read_rows(step2 / "blocks.jsonl"), read_rows(step2 / "draws.jsonl"), json.loads((step2 / "slots.json").read_text())
    eligible = sum(r["status"] == "elegível" for r in draws) * len(creations(blocks)) / len(draws)
    return eligible / len(blocks) * (s["last"] - s["first"]) * 30 / DAYS


def save(path: Path, r: Row) -> None:
    text = json.dumps(r, indent=1, ensure_ascii=False)
    path.write_text(text + "\n")
    print(text)


def main(argv: list[str]) -> None:
    if len(argv) != 4 or argv[0] not in ("collect", "cuts", "propose"):
        raise SystemExit(__doc__)
    step2, sale, root = map(Path, argv[1:])
    root.mkdir(parents=True, exist_ok=True)
    if argv[0] == "collect":
        return collect(load(step2, sale), Client(root, {"api": CAP_STAGE1}), root)
    rows = sample(step2, sale, root)
    if argv[0] == "cuts":
        return save(root / "cuts.json", cuts(rows))
    save(root / "result.json", propose(rows, json.loads((root / "cuts.json").read_text()), market(step2)))


if __name__ == "__main__":
    main(sys.argv[1:])
