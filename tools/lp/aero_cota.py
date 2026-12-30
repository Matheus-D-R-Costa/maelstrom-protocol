"""Cota dos vaults do Beefy e resultado do pool inteiro na Aero (D-055). Só leitura pública.

Uso: python3 -m tools.lp.aero_cota stage0|photos|report PASTA
Plano: maelstrom-docs/plans/2026-12-30-aero-cota-e-pool.md
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

from Crypto.Hash import keccak

from tools.aero.gate import MULTICALL, addr, data, num
from tools.lp import aero_lp as lp
from tools.lp.aero_math import Q96

Row = dict[str, Any]
START, WEEKS, STEP, WEEK = 1793577600, 8, 6 * 3600, 7 * 86400          # segundas, de 02/11 a 28/12/2026 00:00 UTC
STOP = START + WEEKS * WEEK
CLOCK = [(0, 1686789347), (53178127, 1793145601), (53556127, 1793901601), (76560122, 1798502400)]       # medido na D-054
CUT, LEVEL, SELL, TOP = .01, .975, .003, 3                          # 1% por 30 dias; venda do AERO no teto
MIN_VAULTS, MIN_POOLS, MIN_WEEKS, MAX_FAILED = 15, 8, 6, .05
MIN_USD, MIN_MOO, MIN_POOL_USD = 1000, 100, 50_000
GROUPS, INCOMES = ("ações", "criptos"), ("aero", "fees")


class Node(lp.Node):
    caps, total_cap = {"stage0": 150, "photos": 2350}, 2500


class Offline(lp.Offline):
    caps, total_cap = Node.caps, Node.total_cap


# --- Estatística ---
@cache
def student(df: int, level: float = LEVEL) -> float:
    """Valor crítico bicaudal da t de Student: com x = √df·tan(a), a área vira a integral de cos(a)^(df-1)."""
    c = 2 * math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(math.pi)
    area = lambda a: c * a / 600 * sum((1 if k in (0, 200) else 4 if k % 2 else 2) * math.cos(a * k / 200) ** (df - 1) for k in range(201))
    low, high = 0.0, math.pi / 2
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if area(mid) < level else (low, mid)
    return math.sqrt(df) * math.tan(high)


def estimate(rows: list[Row], top: str, base: str, by: tuple[str, ...]) -> tuple[float, float]:
    """Razão das somas e meia-largura: a maior entre cada agrupamento sozinho e os dois juntos, com t de Student pelo menor número de grupos."""
    total = sum(r[base] for r in rows)
    if not rows or total <= 0:
        return 0.0, math.inf
    rate = sum(r[top] for r in rows) / total

    def spread(names: tuple[str, ...]) -> tuple[float, int]:
        part: dict[Any, float] = {}
        for r in rows:
            key = tuple(r[k] for k in names)
            part[key] = part.get(key, 0.0) + r[top] - rate * r[base]
        g = len(part)
        return (g / (g - 1) * sum(x * x for x in part.values()) / total ** 2 if g > 1 else math.inf), g

    alone = [spread((k,)) for k in by]
    if any(g < 2 for _, g in alone):
        return rate, math.inf
    half = max(student(g - 1) * math.sqrt(v) for v, g in alone)
    if len(by) == 2:                                       # um vault pode ser bom sempre e uma semana ruim para todos: os dois efeitos se somam
        half = max(half, student(min(g for _, g in alone) - 1) * math.sqrt(max(0.0, sum(v for v, _ in alone) - spread(by)[0])))
    return rate, half


def precision(rows: list[Row], failed: int) -> Row:
    """Só a meia-largura e o tamanho da amostra. Não devolve média nem sinal: roda antes de qualquer resultado."""
    _, half = estimate(rows, "gross", "days", ("vault", "week"))
    out = {"vaults": len({r["vault"] for r in rows}), "weeks": len({r["week"] for r in rows}), "pieces": len(rows), "failed": failed, "half_width_30d": None if math.isinf(half) else round(30 * half, 5)}
    ok = out["vaults"] >= MIN_VAULTS and out["weeks"] >= MIN_WEEKS and failed <= MAX_FAILED * (len(rows) + failed)
    return out | {"enough": ok}


def ceiling(rows: list[Row]) -> Row:
    """Receita menos perda, em fração da perda, para AERO e para taxas. Só NÃO COBRE se as duas ficam inteiras abaixo de zero."""
    out: Row = {"pools": len({r["pool"] for r in rows}), "weeks": len({r["week"] for r in rows})}
    for k in INCOMES:
        rate, half = estimate([r | {"net": r[k] - r["loss"]} for r in rows if r[k] is not None], "net", "loss", ("pool", "week"))
        out[k] = {"income_over_loss": 1 + rate, "interval": [1 + rate - half, 1 + rate + half]}
    enough = out["pools"] >= MIN_POOLS and out["weeks"] >= MIN_WEEKS
    return out | {"verdict": "INSUFICIENTE" if not enough else "NÃO COBRE" if all(out[k]["interval"][1] < 1 for k in INCOMES) else "COBRE OU NÃO DÁ PARA NEGAR"}


def judge(rows: list[Row], failed: int, roof: str) -> Row:
    """Veredito de um grupo. PARAR usa a cota com a taxa do Beefy devolvida; SEGUE usa a cota líquida."""
    size = precision(rows, failed)
    if roof == "NÃO COBRE":
        return size | {"verdict": "PARAR", "why": "nem AERO nem taxas cobrem a perda no pool inteiro"}
    if not size["enough"]:
        return size | {"verdict": "INCONCLUSIVO", "why": "amostra abaixo do mínimo"}
    month = lambda x, k, w="days": 30 * estimate(x, k, w, ("vault", "week"))[0]
    (net, half), (gross, wide) = (tuple(30 * v for v in estimate(rows, k, "days", ("vault", "week"))) for k in ("net", "gross"))
    gain: dict[str, float] = {}
    for r in rows:
        gain[r["vault"]] = gain.get(r["vault"], 0.0) + r["net"]
    best = set(sorted(gain, key=lambda v: -gain[v])[:TOP])
    weighted = month([r | {"net": r["net"] * r["usd"], "days": r["days"] * r["usd"]} for r in rows], "net")
    out = size | {"net": net, "net_interval": [net - half, net + half], "gross": gross, "gross_interval": [gross - wide, gross + wide], "dollars": month(rows, "dollars"), "by_size": weighted,
                  "without_top3": month([r for r in rows if r["vault"] not in best], "net")}
    if gross + wide < CUT:
        return out | {"verdict": "PARAR", "why": "intervalo inteiro abaixo de 1%, mesmo devolvendo a taxa do Beefy"}
    if net >= CUT and net - half > 0 and min(out["dollars"], weighted, out["without_top3"]) > 0:
        return out | {"verdict": "SEGUE", "why": "passou em todas"}
    return out | {"verdict": "INCONCLUSIVO", "why": "entre os cortes"}


# --- Preços e pools ---
class Prices(lp.Prices):
    """Igual à D-054, mas o AERO é a mediana de vários pools no mesmo bloco. `pick` troca a mediana pelo menor ou pelo maior."""

    quotes: set[str] = set()
    pick: Callable[[list[float]], float] = staticmethod(statistics.median)

    def aero(self, block: int) -> list[float]:
        out = []
        for pool, p in self.pools.items():
            other = p["token1"] if p["token0"] == lp.AERO else p["token0"]
            if lp.AERO in (p["token0"], p["token1"]) and other in (lp.USDC, lp.WETH, lp.BTC) and pool in self.quotes and (block, pool) in self.sqrt:
                raw = self.sqrt[block, pool] ** 2
                out.append((raw if p["token0"] == lp.AERO else 1 / raw) * 10.0 ** (18 - self.tokens[other]["decimals"]) * self.ref(block, other))
        return out

    def ref(self, block: int, token: str) -> float:
        if token != lp.AERO:
            return super().ref(block, token)
        seen = self.aero(block)
        if len(seen) < 3:
            raise KeyError("menos de 3 pools de AERO")
        return self.pick(seen)


def begin(n: lp.Node) -> tuple[Prices, Row]:
    """Relógio, referências de preço e os pools de AERO usados na mediana, escolhidos no começo do período."""
    lp.CLOCK[:] = CLOCK
    refs = lp.references(n, lp.block_at(START))
    if len(refs) < 3:
        raise lp.Stop("PAROU: faltam pools de referência")
    px = Prices(n, refs, {}, {})
    keys = [(*sorted((lp.AERO, t)), s) for t in (lp.USDC, lp.WETH, lp.BTC) for s in lp.SPACINGS]
    got = n.many([(lp.FACTORY, "getPool(address,address,int24)", k) for k in keys], lp.block_at(START))
    live = [k for k, b in zip(keys, got) if b and addr(b) != lp.ZERO]
    lp.describe(n, px, live, lp.block_at(STOP))
    need = sorted({lp.USDC, lp.WETH, lp.BTC, lp.AERO} - set(px.tokens))
    seen = n.many([(t, "decimals()", ()) for t in need] + [(t, "symbol()", ()) for t in need], lp.block_at(STOP)) if need else []
    px.tokens |= {t: {"decimals": num(seen[i], 0), "symbol": lp.string(seen[len(need) + i])} for i, t in enumerate(need)}
    anchor = [next(t for t in (lp.USDC, lp.WETH, lp.BTC) if t in k[:2]) for k in live]
    look(n, px, lp.block_at(START), [])
    held = n.many([(t, "balanceOf(address)", (px.by_key[k],)) for t, k in zip(anchor, live)], lp.block_at(START))
    usd = {px.by_key[k]: num(h, 0) / 10 ** px.tokens[t]["decimals"] * px.ref(lp.block_at(START), t) for t, k, h in zip(anchor, live, held) if h}
    px.quotes = set(sorted(usd, key=lambda p: -usd[p])[:5])
    return px, {"quotes": {p: round(usd[p]) for p in px.quotes}, "refs": refs}


def look(n: lp.Node, px: Prices, block: int, pools: list[str]) -> dict[str, Row]:
    """Preço, liquidez e acumuladores de cada pool no fim do bloco. O AERO inclui o que o gauge reconhece e o pool ainda não gravou."""
    every = sorted({*pools, *px.quotes, *px.refs.values()})
    calls: list[Any] = [(p, "slot0()", ()) for p in every]
    for p in pools:
        g, v = px.pools[p]["gauge"], px.pools[p]["voter"]
        calls += [(p, "liquidity()", ()), (p, "stakedLiquidity()", ()), (p, "feeGrowthGlobal0X128()", ()), (p, "feeGrowthGlobal1X128()", ()), (p, "rewardGrowthGlobalX128()", ()),
                  (g, "lastCumulativeRewardShare()", ()), (v, "projectedCumulativeRewardShare(address)", (g,))]
    got = n.many(calls, block)
    for p, b in zip(every, got):
        if b and num(b, 0):
            px.sqrt[block, p] = num(b, 0) / Q96
    out: dict[str, Row] = {}
    for k, p in enumerate(pools):
        seven = got[len(every) + 7 * k:len(every) + 7 * k + 7]
        if (block, p) not in px.sqrt or None in seven[:4]:
            continue
        liquid, staked, f0, f1 = (num(b, 0) for b in seven[:4])
        out[p] = {"s": px.sqrt[block, p], "L": liquid, "f0": f0, "f1": f1, "aero": None}
        if None not in seven[4:]:
            grown, last, now = (num(b, 0) for b in seven[4:])
            out[p]["aero"] = (grown + (max(0, now - last) * 2 ** 128 // staked if staked else 0)) % 2 ** 256
    return out


def up(a: int, b: int) -> int | None:
    """Quanto um acumulador andou, com volta em 2^256; None se recuou."""
    d = (b - a) % 2 ** 256
    return None if d >> 255 else d


def piece(px: Prices, pool: str, t0: int, t1: int, a: Row, b: Row) -> Row | None:
    """Uma unidade de liquidez parada entre duas fotos: perda contra segurar, AERO e taxas, em dólares do fim do trecho."""
    end, p = lp.block_at(t1), px.pools[pool]
    f0, f1 = up(a["f0"], b["f0"]), up(a["f1"], b["f1"])
    if f0 is None or f1 is None:
        return None
    r = {"loss": px.value(pool, end, 0.0, (b["s"] - a["s"]) ** 2 / a["s"]), "fees": px.value(pool, end, f0 / 2 ** 128, f1 / 2 ** 128), "aero": None}
    if p["gauge"] == lp.ZERO:
        r["aero"] = 0.0
    elif a["aero"] is not None and b["aero"] is not None and up(a["aero"], b["aero"]) is not None:
        r["aero"] = up(a["aero"], b["aero"]) / 2 ** 128 / 1e18 * (1 - p["referral"]) * (1 - SELL) * px.ref(end, lp.AERO)
    return r


def universe(n: lp.Node, px: Prices, fixed: Row, week: int) -> dict[str, str]:
    """Pools voláteis vivos na segunda-feira, com pelo menos US$ 50 mil: nada do que aconteceu depois entra na escolha."""
    block = lp.block_at(START + week * WEEK)
    size = n.many([(lp.FACTORY, "allPoolsLength()", ())], block)[0]
    if not size:
        raise lp.Stop("PAROU: lista de pools não foi lida")
    pools = [addr(b) for b in n.many([(lp.FACTORY, "allPools(uint256)", (i,)) for i in range(num(size, 0))], lp.block_at(STOP)) if b]
    got = n.many([(p, s, ()) for p in pools for s in ("token0()", "token1()", "tickSpacing()")], lp.block_at(STOP))
    keys = {p: (addr(got[3 * i]), addr(got[3 * i + 1]), lp.signed(got[3 * i + 2], 0)) for i, p in enumerate(pools) if None not in got[3 * i:3 * i + 3]}
    anchors = {p: next((t for t in (*sorted(lp.STABLE), lp.WETH, lp.BTC, lp.AERO) if t in k[:2]), None) for p, k in keys.items()}
    rich = [p for p in keys if anchors[p]]
    held = n.many([(anchors[p], "balanceOf(address)", (p,)) for p in rich], block)
    look(n, px, block, [])
    need = sorted({anchors[p] for p in rich} - set(px.tokens))
    if need:
        dec = n.many([(t, s, ()) for t in need for s in ("decimals()", "symbol()")], lp.block_at(STOP))
        px.tokens |= {t: {"decimals": num(dec[2 * i], 0), "symbol": lp.string(dec[2 * i + 1])} for i, t in enumerate(need) if dec[2 * i]}
    big = [p for p, h in zip(rich, held) if h and anchors[p] in px.tokens and 2 * num(h, 0) / 10 ** px.tokens[anchors[p]]["decimals"] * px.ref(block, anchors[p]) >= MIN_POOL_USD]
    lp.describe(n, px, [keys[p] for p in big], lp.block_at(STOP))
    passed = lp.cleared(n, fixed, {t for p in big for t in keys[p][:2]})
    named = {p: lp.group(px.pools[p], px.tokens, set(fixed["official"]), passed) for p in big if p in px.pools}
    return {p: g for p, g in named.items() if g}


# --- Cotas ---
def shares(n: lp.Node, vaults: list[Row], block: int) -> list[Row | None]:
    """Tokens por cota (moo), valor total e posições de cada vault no fim do bloco."""
    calls = [c for v in vaults for c in ((v["cow"], "balances()", ()), (v["cow"], "totalSupply()", ()), (v["moo"], "getPricePerFullShare()", ()), (v["moo"], "totalSupply()", ()), (v["cow"], "strategy()", ()))]
    got = n.many(calls, block, 100)
    out: list[Row | None] = []
    for i in range(len(vaults)):
        bal, supply, price, moo, strategy = got[5 * i:5 * i + 5]
        if None in (bal, supply, price, moo, strategy) or not num(supply, 0) or not num(price, 0):
            out.append(None)
            continue
        each = num(price, 0) / 1e18 / num(supply, 0)
        out.append({"x": num(bal, 0) * each, "y": num(bal, 1) * each, "all": (num(bal, 0), num(bal, 1)), "moo": num(moo, 0) / 1e18, "strategy": addr(strategy), "supply": num(supply, 0), "price": num(price, 0) / 1e18})
    return out


def positions(n: lp.Node, vaults: list[Row], state: list[Row | None], block: int) -> list[Row | None]:
    """Liquidez das duas posições de cada vault e se elas estão no gauge. Aceita os dois formatos do código auditado: NFT ou direto no pool."""
    alive = [i for i, s in enumerate(state) if s]
    got = n.many([(state[i]["strategy"], s, ()) for i in alive for s in ("positionMain()", "positionAlt()")], block, 100)
    calls, where = [], []
    for k, b in enumerate(got):
        i = alive[k // 2]
        if b and len(b) == 96:
            if num(b, 0):
                calls += [(lp.NPM, "positions(uint256)", (num(b, 0),)), (lp.NPM, "ownerOf(uint256)", (num(b, 0),))]
                where += [(i, 7), (i, "owner")]
        elif b and len(b) == 64:
            raw = bytes.fromhex(state[i]["strategy"][2:]) + b"".join((lp.signed(b, j) % 2 ** 24).to_bytes(3, "big") for j in (0, 1))
            calls.append((vaults[i]["pool"], "positions(bytes32)", ("0x" + keccak.new(digest_bits=256, data=raw).hexdigest(),)))
            where.append((i, 0))
    out: list[Row | None] = [{"L": 0, "holders": []} if s and None not in got[2 * alive.index(i):2 * alive.index(i) + 2] else None for i, s in enumerate(state)]
    for (i, slot), b in zip(where, n.many(calls, block, 100) if calls else []):
        if out[i] is None or b is None:
            out[i] = None
        elif slot == "owner":
            out[i]["holders"].append(addr(b))
        else:
            out[i]["L"] += num(b, slot)
    return out


def fee_rates(n: lp.Node, vaults: list[Row], state: list[Row | None], block: int) -> list[float | None]:
    """Taxa total do Beefy sobre a colheita, em `AllFees((total, ..., texto, ativo), depósito, saque)`, somando a camada da posição e a da cota que reinveste."""
    alive = [i for i, s in enumerate(state) if s]
    upper = n.many([(vaults[i]["moo"], "strategy()", ()) for i in alive], block)
    got = n.many([(a, "getAllFees()", ()) for i, u in zip(alive, upper) for a in (state[i]["strategy"], addr(u) if u else lp.ZERO)], block)
    out: list[float | None] = [None] * len(vaults)
    for k, i in enumerate(alive):
        two = [num(b, 1 + num(b, 1) // 32) / 1e18 if b and num(b, 0) == 32 else None for b in got[2 * k:2 * k + 2]]
        if None not in two and all(0 <= x < .5 for x in two):
            out[i] = 1 - (1 - two[0]) * (1 - two[1])
    return out


# --- Coleta ---
def collect(n: lp.Node, fixed: Row) -> Row:
    """Mesmo caminho na coleta e no relatório; no relatório, tudo vem do disco."""
    px, info = begin(n)
    vaults = fixed["vaults"]
    weekly = [universe(n, px, fixed, w) for w in range(WEEKS)]
    lp.describe(n, px, pool_keys(n, vaults), lp.block_at(STOP))
    passed = lp.cleared(n, fixed, {t for v in vaults if v["pool"] in px.pools for t in (px.pools[v["pool"]]["token0"], px.pools[v["pool"]]["token1"])})
    for v in vaults:
        v["group"] = lp.group(px.pools[v["pool"]], px.tokens, set(fixed["official"]), passed) if v["pool"] in px.pools else None
    vaults = [v for v in vaults if v["group"]]
    print("pools por semana", [len(w) for w in weekly], "vaults", len(vaults), n.total, flush=True)
    photos, cotas, spots = {}, {}, {}
    own = {v["pool"] for v in vaults}
    for t in range(START, STOP + 1, STEP):
        week = min(WEEKS - 1, (t - START) // WEEK)
        need = {*weekly[week], *(weekly[week - 1] if week and (t - START) % WEEK == 0 else ()), *own}
        photos[t] = look(n, px, lp.block_at(t), sorted(need))
        if (t - START) % 86400 == 0:
            cotas[t] = shares(n, vaults, lp.block_at(t))
            spots[t] = positions(n, vaults, cotas[t], lp.block_at(t))
    fees = [fee_rates(n, vaults, cotas[START + w * WEEK], lp.block_at(START + w * WEEK)) for w in range(WEEKS)]
    return {"px": px, "info": info, "vaults": vaults, "weekly": weekly, "photos": photos, "cotas": cotas, "spots": spots, "fees": fees}


def pool_keys(n: lp.Node, vaults: list[Row]) -> list[tuple[str, str, int]]:
    got = n.many([(v["pool"], s, ()) for v in vaults for s in ("token0()", "token1()", "tickSpacing()")], lp.block_at(STOP))
    return [(addr(got[3 * i]), addr(got[3 * i + 1]), lp.signed(got[3 * i + 2], 0)) for i in range(len(vaults)) if None not in got[3 * i:3 * i + 3]]


def pool_rows(d: Row) -> list[Row]:
    """Um trecho de 6 horas por pool, com peso constante: a liquidez ativa mediana do pool no período."""
    px, seen, out = d["px"], {}, []
    for shot in d["photos"].values():
        for p, r in shot.items():
            seen.setdefault(p, []).append(r["L"])
    size = {p: statistics.median(x) for p, x in seen.items()}
    for w, members in enumerate(d["weekly"]):
        for t in range(START + w * WEEK, START + (w + 1) * WEEK, STEP):
            for p, g in members.items():
                a, b = d["photos"][t].get(p), d["photos"][t + STEP].get(p)
                try:
                    r = piece(px, p, t, t + STEP, a, b) if a and b else None
                except KeyError:
                    r = None
                if r:
                    out.append({"pool": p, "group": g, "week": w, "when": lp.session(t)} | {k: None if r[k] is None else r[k] * size[p] for k in ("loss", *INCOMES)})
    paid = {(r["pool"], r["week"]) for r in out if r["aero"]}
    return [r if (r["pool"], r["week"]) in paid else r | {"aero": None} for r in out]      # semana sem AERO nenhum não julga o AERO


def cota_rows(d: Row) -> tuple[list[Row], dict[str, int], Row]:
    """Uma semana por vault: cota no fim contra segurar os tokens que ela tinha no começo."""
    px, rows, failed, skipped = d["px"], [], {g: 0 for g in GROUPS}, {"small": 0, "not_born": 0}
    for w in range(WEEKS):
        t0, t1 = START + w * WEEK, START + (w + 1) * WEEK
        for i, v in enumerate(d["vaults"]):
            a, b = d["cotas"][t0][i], d["cotas"][t1][i]
            if not a:
                skipped["not_born"] += 1
                continue
            try:
                b0, b1 = lp.block_at(t0), lp.block_at(t1)
                usd, each = px.value(v["pool"], b0, *a["all"]), px.value(v["pool"], b0, a["x"], a["y"])
                if usd < MIN_USD or a["moo"] * each * 1e18 < MIN_MOO:
                    skipped["small"] += 1
                    continue
                if not b or d["fees"][w][i] is None:
                    raise KeyError("cota ou taxa não lida")
                end, hold = px.value(v["pool"], b1, b["x"], b["y"]), px.value(v["pool"], b1, a["x"], a["y"])
                back = given_back(d, i, w, usd)
                rows.append({"vault": v["id"], "group": v["group"], "pool": v["pool"], "week": w, "days": 7.0, "usd": usd, "net": math.log(end / hold), "gross": math.log(end / hold + back), "dollars": math.log(end / each),      # composto: subir e voltar soma zero
                            
                             "income": "AERO" if in_gauge(d, i, t0) else "taxas"})
            except KeyError:
                failed[v["group"]] += 1
    return rows, failed, skipped


def in_gauge(d: Row, i: int, t: int) -> bool:
    s = d["spots"][t][i]
    return bool(s and d["px"].pools[d["vaults"][i]["pool"]]["gauge"] in s["holders"])


def given_back(d: Row, i: int, w: int, usd: float) -> float:
    """Taxa do Beefy devolvida, por cima: supõe a posição sempre na faixa, com a maior liquidez das duas pontas de cada dia."""
    px, pool, total = d["px"], d["vaults"][i]["pool"], 0.0
    for t in range(START + w * WEEK, START + (w + 1) * WEEK, 86400):
        a, b, x, y = d["spots"][t][i], d["spots"][t + 86400][i], d["photos"][t].get(pool), d["photos"][t + 86400].get(pool)
        r = piece(px, pool, t, t + 86400, x, y) if a and b and x and y else None
        income = r["aero" if in_gauge(d, i, t) else "fees"] if r else None
        if income is None:
            raise KeyError("receita não lida")
        total += max(a["L"], b["L"]) * income
    return total * d["fees"][w][i] / usd


# --- Etapas ---
def stage0(n: Node, fixed: Row) -> Row:
    """O instrumento funciona? Nada aqui compara cota com segurar."""
    px, info = begin(n)
    drift = [round(lp.stamp(n, lp.block_at(t)) - t, 1) for t in (START, START + 4 * WEEK, STOP)]
    vaults, block = fixed["vaults"], lp.block_at(STOP)
    lp.describe(n, px, pool_keys(n, vaults), block)
    state = shares(n, vaults, block)
    spots, fees = positions(n, vaults, state, block), fee_rates(n, vaults, state, block)
    wants = n.many([(v["cow"], "wants()", ()) for v in vaults], block)
    paired = sum(bool(b and v["pool"] in px.pools and (addr(b), addr(b, 1)) == (px.pools[v["pool"]]["token0"], px.pools[v["pool"]]["token1"])) for v, b in zip(vaults, wants))
    full = sum(bool(s and p and f is not None) for s, p, f in zip(state, spots, fees))
    staked = [bool(p and v["pool"] in px.pools and px.pools[v["pool"]]["gauge"] in p["holders"]) for v, p in zip(vaults, spots)]
    first_week = universe(n, px, fixed, 0)
    seen = look(n, px, block, sorted(first_week))
    out = info | {"drift_seconds": drift, "vaults": len(vaults), "paired": paired, "readable": full, "redeem": redeem(n, vaults, state, block), "fees_seen": sorted({round(f, 5) for f in fees if f is not None}),
                  "earning": {"AERO": sum(staked), "taxas": len(vaults) - sum(staked), "label_agrees": sum(s == (v["label"] == "AERO") for s, v in zip(staked, vaults))},
                  "aero_quotes": len(px.aero(block)), "aero_spread": round(max(px.aero(block)) / min(px.aero(block)) - 1, 5), "pools_first_week": {g: sum(x == g for x in first_week.values()) for g in GROUPS}, "pools_readable": sum(p in seen for p in first_week)}
    bad = {"relógio": max(map(abs, drift)) > 2, "tokens trocados": paired < len(vaults), "leitura dos vaults": full < (1 - MAX_FAILED) * len(vaults), "resgate": out["redeem"][1] < 8 or out["redeem"][0] < out["redeem"][1],
           "preço do AERO": len(px.aero(block)) < 3, "leitura dos pools": out["pools_readable"] < (1 - MAX_FAILED) * len(first_week) or not first_week}
    return out | {"fails": [k for k, v in bad.items() if v]}


def redeem(n: Node, vaults: list[Row], state: list[Row | None], block: int) -> list[int]:
    """Simula o resgate de 1% das cotas, sem gravar nada, e compara com o valor declarado: [certos, comparáveis]."""
    good = tried = 0
    for v, s in zip(vaults, state):
        if tried == 10:
            break
        held = n.many([(v["cow"], "balanceOf(address)", (v["pays"],)), (v["cow"], "wants()", ())], block) if s else [None, None]
        part = num(held[0], 0) // 100 if held[0] else 0
        if not part or not held[1]:
            continue
        ask = lambda to, sig, args: {"from": v["pays"], "to": to, "data": "0x" + data(sig, args).hex()}
        read = [ask(addr(held[1], k), "balanceOf(address)", (v["pays"],)) for k in (0, 1)]
        got = n.rpc("eth_simulateV1", [{"blockStateCalls": [{"calls": [*read, ask(v["cow"], "withdraw(uint256,uint256,uint256)", (part, 0, 0)), *read]}]}, hex(block)])
        if not got:
            continue
        calls = got[0]["calls"]
        tried += 1
        if any(c.get("status") != "0x1" for c in calls):
            continue
        real = [int(calls[3 + k]["returnData"], 16) - int(calls[k]["returnData"], 16) for k in (0, 1)]
        want = [x * part / s["supply"] for x in s["all"]]
        good += all(b * .995 - 1e4 <= a <= b * 1.02 + 1e4 for a, b in zip(real, want))      # o resgate colhe taxas pendentes, por isso pode vir um pouco mais
    return [good, tried]


def blind(d: Row) -> Row:
    """O que se pode ver antes do resultado: tamanho da amostra e precisão."""
    rows, failed, skipped = cota_rows(d)
    return {"groups": {g: precision([r for r in rows if r["group"] == g], failed[g]) for g in GROUPS}, "skipped": skipped}


def report(d: Row) -> Row:
    out: Row = {}
    for name, pick in (("mediana", statistics.median), ("menor", min), ("maior", max)):
        d["px"].pick = pick
        pools, (rows, failed, skipped) = pool_rows(d), cota_rows(d)
        out[name] = {}
        for g in GROUPS:
            roof, mine = ceiling([r for r in pools if r["group"] == g]), [r for r in rows if r["group"] == g]
            out[name][g] = {"pool": roof, "cota": judge(mine, failed[g], roof["verdict"])}
            if name == "mediana":
                out[name][g] |= {"by_income": {k: part(mine, "income", k) for k in ("AERO", "taxas")}, "by_when": {k: ceiling([r for r in pools if r["group"] == g and r["when"] == k]) for k in ("pregão", "noite", "fim de semana")}}
        if name == "mediana":
            out["skipped"], out["rows"], out["pool_pieces"] = skipped, rows, len(pools)
    out["verdict"] = {}
    for g in GROUPS:
        three = {out[k][g]["cota"]["verdict"] for k in ("mediana", "menor", "maior")}
        out["verdict"][g] = three.pop() if len(three) == 1 else "INCONCLUSIVO"      # o preço do AERO não pode decidir
    return out


def part(rows: list[Row], key: str, value: str) -> Row:
    mine = [r for r in rows if r[key] == value]
    net, half = estimate(mine, "net", "days", ("vault", "week"))
    return {"vaults": len({r["vault"] for r in mine}), "net": 30 * net if mine else None, "half_width": None if math.isinf(half) else 30 * half}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    fixed = json.loads((root / "vaults.json").read_text())
    show = lambda name, out: ((root / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n"), print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=1)))
    if mode == "stage0":
        n = Node(root, mode)
        n.seen["official"] = fixed["official"]
        show("stage0", stage0(n, fixed))
        return
    if json.loads((root / "stage0.json").read_text())["fails"]:
        raise lp.Stop("PAROU: a Etapa 0 não passou")
    n = Node(root, mode) if mode == "photos" else Offline(root, "photos")
    n.seen["official"] = fixed["official"]
    d = collect(n, fixed)
    if mode == "photos":
        show("precision", blind(d) | {"calls": n.total})
        return
    show("report", report(d) | {"missing_reads": n.missing})


if __name__ == "__main__":
    main()
