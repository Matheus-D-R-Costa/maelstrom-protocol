"""Gestor de alocação na Aero: Etapa 2 (D-049), teto com previsão perfeita e regra simples de 48 horas. Só leitura pública.

Uso: python3 -m tools.aero.ceiling collect|report PASTA_DE_SAIDA
`collect` grava pools.jsonl e extra.json e pode ser retomado; `report` aplica a regra e grava stage2.json, sem consultas.
Plano: maelstrom-docs/plans/2026-12-30-aero-gestor-de-alocacao.md
"""
from __future__ import annotations

import bisect
import heapq
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.aero.gate import (AERO, CHAINS, COINS, DAY, DIFFER, ESCROW, LEAF, OLD_AERO, START, WEEKLY, WINDOWS, Blocked, Call, Client,
                             addr, cover, gauges, num)

SPAN, END = 2 * DAY, START + WINDOWS * 2 * DAY
FEE, KEEP, TOP, STEPS = .10, 1.035, 5, 400
GROUP = 500 // (WINDOWS + 1)            # a API aceita até 500 preços por pedido
MIN_WINDOWS, MIN_VOTES, MIN_COVER, TRUST = 24, 1e6, .90, .9
Piece = tuple[float, float, dict[int, float]]   # dólares, votos do pool, votos de cada opção oficial
Row = dict[str, Any]


# --- Coleta ---
def signed(x: int) -> int:
    return x - (1 << 256) if x >> 255 else x


def must(values: list[bytes | None]) -> list[bytes]:
    if any(v is None for v in values):
        raise Blocked("PAROU: leitura individual recusada")
    return values  # type: ignore[return-value]


def collect_chain(c: Client, chain: str, ids: list[int], out: Path, done: set[str]) -> None:
    rows = [r for r in gauges(c, chain) if r["rewards"] not in done]
    ends = must(c.many(chain, [(r["rewards"], "getPriorSupplyIndex(uint256)", (t,)) for r in rows for t in (START - SPAN, END)]))
    users = must(c.many(chain, [(r["rewards"], "userRewardCheckpointIndex(uint256)", (i,)) for r in rows for i in ids]))
    counts = must(c.many(chain, [(r["rewards"], "incentiveCount()", ()) for r in rows]))
    group: list[tuple[Row, int, int, list[int], int]] = []
    for k, r in enumerate(rows):
        first, last = max(1, num(ends[2 * k], 0)), min(r["points"], num(ends[2 * k + 1], 0) + 1)
        group.append((r, first, last, [num(x, 0) for x in users[k * len(ids):(k + 1) * len(ids)]], num(counts[k], 0)))
        if k + 1 == len(rows) or sum(2 * (g[2] - g[1] + 1) for g in group) >= 5000:
            save(c, chain, ids, group, out)
            group = []


def save(c: Client, chain: str, ids: list[int], group: list[tuple[Row, int, int, list[int], int]], out: Path) -> None:
    calls: list[Call] = []
    for r, first, last, points, programs in group:
        w = r["rewards"]
        calls += [(w, sig, (i,)) for i in range(first, last + 1) for sig in ("feeRewardPerVotingPowerAt(uint256)", "globalRewardPointHistory(uint256)")]
        calls += [(w, "userRewardPointHistory(uint256,uint256)", (t, k)) for t, n in zip(ids, points) for k in range(1, n + 1)]
        calls += [(w, "incentive(uint256)", (k,)) for k in range(1, programs + 1)]
    got = iter(must(c.many(chain, calls)))
    with out.open("a") as f:
        for r, first, last, points, programs in group:
            history = []
            for _ in range(first, last + 1):
                a, p = next(got), next(got)
                history.append([num(p, 2), num(a, 0), num(a, 1), signed(num(p, 0)), signed(num(p, 1)), num(p, 3)])
            votes = {}
            for t, n in zip(ids, points):
                mine = [next(got) for _ in range(n)]
                votes[t] = [[num(p, 2), signed(num(p, 0)), signed(num(p, 1)), num(p, 3)] for p in mine]
            bribes = [next(got) for _ in range(programs)]
            f.write(json.dumps({"chain": chain, "rewards": r["rewards"], "gauge": r["gauge"], "tokens": r["tokens"], "points": history,
                                "votes": {t: v for t, v in votes.items() if v},
                                "programs": [[addr(p), num(p, 2), num(p, 3), num(p, 4)] for p in bribes]}) + "\n")


def series(c: Client, tokens: set[tuple[str, str]]) -> Row:
    """Preço no meio de cada janela. Confiança baixa ou preço ausente vale zero."""
    key = lambda n, t: OLD_AERO if t in AERO else f"{n}:{t}"
    keys, coins = sorted({key(*x) for x in tokens}), {}
    for i in range(0, len(keys), GROUP):
        url = f"{COINS.removesuffix('/prices/historical')}/chart/{','.join(keys[i:i + GROUP])}?start={START - DAY}&span={WINDOWS + 1}&period=2d&searchWidth=12h"
        got = c.send(url, None, "séries de preço")
        if not got or "coins" not in got:
            raise Blocked("PAROU: preços indisponíveis; rode collect de novo")
        coins |= got["coins"]
    out = {}
    for n, t in tokens:
        x = coins.get(key(n, t)) or {}
        if x.get("confidence", 0) >= TRUST and x.get("prices"):
            out[f"{n}:{t}"] = {"decimals": x.get("decimals", 18), "prices": [[p["timestamp"], p["price"]] for p in x["prices"]]}
    return out


def read(root: Path) -> list[Row]:
    f = root / "pools.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def collect(root: Path) -> None:
    c = Client(root, "stage2")
    one, relays = json.loads((root / "stage1.json").read_text()), json.loads((root / "stage0.json").read_text())["relays"]
    named = {r["token_id"]: r["name"] for r in relays if "Maxi" in r["name"] or "Internal" in r["name"]}
    need, done = cover(one["chains"]), {r["rewards"] for r in read(root)}
    for chain in need:
        collect_chain(c, chain, list(named), root / "pools.jsonl", done)
        print(chain, c.n, flush=True)
    tokens = {(r["chain"], t) for r in read(root) for t in r["tokens"] + [p[0] for p in r["programs"] if p[3] > START - SPAN and p[2] < END]}
    maxi = [t for t, n in named.items() if "Maxi" in n]
    times = [START + SPAN * w for w in range(WINDOWS + 1)]
    power = must(c.many("base", [(ESCROW, "balanceOfNFTAt(uint256,uint256)", (t, x)) for t in maxi for x in times]))
    limit = {n: num(must(c.many(n, [(LEAF, "maxGauges()", ())]))[0], 0) for n in need}
    (root / "extra.json").write_text(json.dumps({"names": named, "prices": series(c, tokens), "tokens": len(tokens), "max_gauges": limit,
        "power": {t: [num(x, 0) / 1e18 for x in power[k * len(times):(k + 1) * len(times)]] for k, t in enumerate(maxi)}, "requests": c.n}))


# --- Conta ---
def slot(t: int) -> int:
    """Janela do instante; a borda pertence à janela que termina nela."""
    return (t - 1 - START) // SPAN


def split(a: int, b: int) -> list[tuple[int, int]]:
    """Segundos de [a, b] em cada janela."""
    out = []
    while a < b:
        w = (a - START) // SPAN
        stop = min(b, START + (w + 1) * SPAN)
        out.append((w, stop - a))
        a = stop
    return out


class Prices:
    def __init__(self, table: Row):
        self.table = table

    def value(self, chain: str, token: str, w: int, amount: float) -> float:
        x = self.table.get(f"{chain}:{token}")
        if not x:
            return 0.0
        middle = START + w * SPAN + DAY
        t, p = min(x["prices"], key=lambda q: abs(q[0] - middle))
        return amount / 10 ** x["decimals"] * p if abs(t - middle) <= SPAN else 0.0


def pieces(row: Row, price: Prices) -> tuple[dict[int, list[Piece]], dict[int, dict[int, float]]]:
    """Renda do pool por janela, registro a registro, e votos médios por janela. A chave -1 nos votos é o total do pool."""
    points = [p for p in row["points"]]
    if points and points[-1][0] < END:
        points.append([END, points[-1][1], points[-1][2], 0, 0, 0])
    stamps = {t: [u[0] for u in v] for t, v in row["votes"].items()}
    income: dict[int, list[Piece]] = defaultdict(list)
    votes: dict[int, dict[int, float]] = defaultdict(lambda: defaultdict(float))
    for p, q in zip(points, points[1:]):
        if q[0] <= p[0]:
            continue
        total = (max(0, p[3] - p[4] * (q[0] - p[0])) + p[5]) / 1e18
        ours = {}
        for t, v in row["votes"].items():
            k = bisect.bisect_right(stamps[t], p[0]) - 1
            if k >= 0:
                b = min(total, (max(0, v[k][1] - v[k][2] * (q[0] - v[k][0])) + v[k][3]) / 1e18)
                if b:
                    ours[int(t)] = b
        usd: dict[int, float] = defaultdict(float)
        for k in (0, 1):
            if q[1 + k] > p[1 + k]:
                usd[slot(q[0])] += price.value(row["chain"], row["tokens"][k], slot(q[0]), (q[1 + k] - p[1 + k]) * total / 1e6)
        for token, rate, start, end in row["programs"]:
            for w, seconds in split(max(start, p[0]), min(end, q[0])):
                usd[w] += price.value(row["chain"], token, w, rate * seconds / 1e18)
        for w, x in usd.items():
            if x > 0 and -1 <= w < WINDOWS:
                income[w].append((x, total, ours))
        for w, seconds in split(p[0], q[0]):
            if -1 <= w < WINDOWS:
                votes[w][-1] += total * seconds / SPAN
                for t, b in ours.items():
                    votes[w][t] += b * seconds / SPAN
    return dict(income), {w: dict(v) for w, v in votes.items()}


def earn(items: list[Piece], v: float) -> float:
    """Nossa renda com v votos a mais no pool: a nossa entrada dilui todos, inclusive nós."""
    return sum(x * v / (s + v) for x, s, _ in items) if v else 0.0


def best(pools: dict[str, list[Piece]], size: float) -> dict[str, float]:
    """Melhor divisão dos votos em 400 partes. A renda de cada pool tem retorno decrescente, então ir à melhor parte seguinte é ótimo."""
    part = size / STEPS
    alloc: dict[str, float] = defaultdict(float)
    heap = [(-earn(x, part), n, earn(x, part)) for n, x in pools.items() if x]
    heapq.heapify(heap)
    for _ in range(STEPS if heap else 0):
        _, n, now = heapq.heappop(heap)
        alloc[n] += part
        after = earn(pools[n], alloc[n] + part)
        heapq.heappush(heap, (now - after, n, after))
    return dict(alloc)


def official(windows: dict[int, dict[str, list[Piece]]], votes: dict[int, dict[str, dict[int, float]]], ids: list[int], w: int, out: set[str]) -> tuple[float, float]:
    """Renda e votos médios de um grupo de opções na janela."""
    gain = sum(x * b.get(i, 0.0) / s for n, items in windows.get(w, {}).items() if n not in out for x, s, b in items if s for i in ids)
    return gain, sum(v.get(i, 0.0) for n, v in votes.get(w, {}).items() if n not in out for i in ids)


def margin(ours: dict[int, float], size: float, theirs: dict[int, tuple[float, float]]) -> float:
    """Quanto rendemos a mais por voto, somando as janelas válidas."""
    return sum(ours[w] / size for w in theirs) / sum(g / v for g, v in theirs.values()) - 1


def verdict(top: float, top_without: float, simple: float, windows: int, covered: float, ratio: float, fee: float = 0.0) -> tuple[str, str]:
    need = KEEP * (1 - fee) / (1 - FEE) - 1
    if windows < MIN_WINDOWS or covered < MIN_COVER:
        return "INCONCLUSIVO", "dados insuficientes"
    if abs(ratio - 1) > DIFFER:
        return "INCONCLUSIVO", "renda medida difere da DefiLlama em mais de 20%"
    if top < need or top_without < need:
        return "PARAR", "o teto não alcança a exigência" if top < need else "o teto depende dos 5 melhores pools"
    if simple <= 0:
        return "INCONCLUSIVO", "o teto alcança, mas a regra simples não supera o oficial"
    return "SEGUE", "o teto alcança e a regra simples supera o oficial"


def report(rows: list[Row], extra: Row, one: Row, fee: float) -> Row:
    price = Prices(extra["prices"])
    windows: dict[int, dict[str, list[Piece]]] = defaultdict(dict)
    votes: dict[int, dict[str, dict[int, float]]] = defaultdict(dict)
    chains: dict[str, float] = defaultdict(float)
    for r in rows:
        name = f"{r['chain']}:{r['gauge']}"
        income, held = pieces(r, price)
        for w, items in income.items():
            windows[w][name] = items
            chains[r["chain"]] += sum(x for x, s, _ in items if s) if w >= 0 else 0
        for w, v in held.items():
            votes[w][name] = v
    period = range(WINDOWS)
    total = sum(chains.values())
    everyone = statistics.mean(sum(v.get(-1, 0.0) for v in votes[w].values()) for w in period)
    size = WEEKLY / (total / 8) * everyone
    maxi = [int(t) for t, n in extra["names"].items() if "Maxi" in n]
    internal = [int(t) for t, n in extra["names"].items() if "Internal" in n]

    def compare(out: set[str]) -> tuple[Row, dict[str, float]]:
        pick = {w: {n: x for n, x in windows[w].items() if n not in out} for w in range(-1, WINDOWS)}
        theirs = {w: x for w in period for x in [official(windows, votes, maxi, w, out)] if x[1] >= MIN_VOTES and x[0] > 0}
        top, simple, by, used = {}, {}, defaultdict(float), []
        for w in period:
            a, b = best(pick[w], size), best(pick[w - 1], size)
            for n, v in a.items():
                by[n] += earn(pick[w][n], v)
            top[w] = sum(earn(pick[w][n], v) for n, v in a.items())
            simple[w] = sum(earn(pick[w].get(n, []), v) for n, v in b.items())
            used.append(len(a))
        if not theirs:
            return {"windows": 0, "ceiling": 0.0, "simple": 0.0}, by
        rate = {w: g / v for w, (g, v) in theirs.items()}
        return {"windows": len(theirs), "ceiling": margin(top, size, theirs), "simple": margin(simple, size, theirs),
                "ceiling_wins": sum(top[w] / size > rate[w] * 1.15 for w in rate), "simple_wins": sum(simple[w] / size > rate[w] for w in rate),
                "pools_used": statistics.median(used), "official_per_million_week": statistics.mean(rate.values()) * 1e6 * 3.5,
                "by_window": [[w, round(top[w] / size * 1e6, 2), round(simple[w] / size * 1e6, 2), round(rate[w] * 1e6, 2)] for w in rate]}, by

    full, by = compare(set())
    leaders = sorted(by, key=lambda n: -by[n])[:TOP]
    without = compare(set(leaders))[0]
    other: Row = {}
    groups = {"internal": internal} | {extra["names"][str(t)]: [t] for t in maxi}
    base = statistics.mean(r[3] for r in full["by_window"]) if full["windows"] else 0.0
    for label, ids in groups.items():
        x = [official(windows, votes, ids, w, set()) for w in period]
        good = [g / v * 1e6 for g, v in x if v >= MIN_VOTES]
        other[label] = {"windows": len(good), "against_maxi": statistics.mean(good) / base - 1 if good and base else None}
    average = statistics.mean(sum(x for i in windows[w].values() for x, s, _ in i if s) / sum(v.get(-1, 0.0) for v in votes[w].values()) * 1e6 for w in period)
    reference = sum(one["chains"][n] for n in chains)
    covered, ratio = reference / sum(one["chains"].values()), total / reference
    held = sum(v.get(i, 0.0) for w in period for v in votes[w].values() for i in maxi) / WINDOWS
    power = sum(statistics.mean(x) for x in extra["power"].values())
    word, why = verdict(full["ceiling"], without["ceiling"], full["simple"], full["windows"], covered, ratio, fee)
    return {"verdict": word, "why": why, "need": KEEP * (1 - fee) / (1 - FEE) - 1, "full": full, "without_top": without, "top_pools": leaders,
            "top_share": sum(by[n] for n in leaders) / sum(by.values()) if by else None, "our_votes": size, "all_votes": everyone,
            "average_voter_against_maxi": average / base - 1 if base else None, "others": other, "income": dict(chains), "against_defillama": ratio,
            "by_chain_against_defillama": {n: v / one["chains"][n] for n, v in chains.items()}, "covered": covered,
            "maxi_votes_over_power": held / power if power else None, "max_gauges": extra["max_gauges"], "pools": len(rows),
            "priced_tokens": [len(extra["prices"]), extra["tokens"]], "requests": extra["requests"]}


def main() -> None:
    root = Path(sys.argv[2])
    if sys.argv[1] == "collect":
        collect(root)
        return
    load = lambda n: json.loads((root / n).read_text())
    fee = max(r["protocol_fee"] + r["allocator_fee"] for r in load("stage0.json")["relays"] if "Maxi" in r["name"])
    result = report(read(root), load("extra.json"), load("stage1.json"), fee)
    (root / "stage2.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
