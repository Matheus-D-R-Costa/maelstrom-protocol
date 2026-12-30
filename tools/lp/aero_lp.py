"""LPs da Aero Slipstream que recebem AERO (D-054): acesso, piloto e coleta por fotos do estado. Só leitura pública.

Uso: python3 -m tools.lp.aero_lp stage0|pilot|main|report PASTA
Plano: maelstrom-docs/plans/2026-12-30-aero-slipstream-lp-realizado.md
"""
from __future__ import annotations

import bisect
import gzip
import json
import math
import random
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterable
from datetime import datetime
from functools import cache
from pathlib import Path
from typing import Any
from urllib.parse import quote
from zoneinfo import ZoneInfo

from Crypto.Hash import keccak

from tools.aero.gate import MULTICALL, addr, bundle, data, digest, num, unbundle
from tools.lp import aero_math as am
from tools.lp.gate import volatile

NODE, STOCKS, COINS = "https://mainnet.base.org", "https://api.coinbase.com/v1/tokenized-stocks?page_size=500", "https://coins.llama.fi/prices/historical"
CAPS, TOTAL = {"stage0": 40, "pilot": 1534, "main": 25000}, 25000
DAY, HOUR, MONTH = 86400, 3600, 30 * 86400
CLOCK = [(0, 1686789347), (53178127, 1793145601)]            # (bloco, horário): 2 s por bloco até novembro; o piloto acrescenta a mudança
START, STOP = 1793145600, 1795910400                         # 28/10 e 29/11/2026 00:00 UTC (28/11 incluído)
MINUTE, DAYS, NEW_YORK = 60, 62, ZoneInfo("America/New_York")
WINDOW, STEP, AFTER = 20, 2, (5, 10, 20, 40, 80, 160, 320, 640, 1280, 2400, 3600)     # momento de 20 s, foto a cada 2 s e fotos depois dele
TRIAL, MOMENTS, FINE, HIDDEN, SMALL = 12, (240, 180, 120, 90, 60), (1, 2, 5, 10), .10, .01
D050 = [datetime(2027, 1, d, h, m, tzinfo=ZoneInfo("America/Sao_Paulo")).timestamp() for d, h, m in ((2, 14, 0), *((d, h, m) for d in (4, 5, 6) for h, m in ((11, 30), (15, 30), (22, 0))))]
PER_POOL = 3                                                         # posições por pool na conferência do AERO
NEXT_ID, STAKER, GAS = 14, 12, 1_000_000                             # posições de memória dos contratos; gás suposto por movimento
SEED, MIN_USD = 20261230, 100
NPM, FACTORY = "0x4857db576ee0e45f10525ec59527bfd10beec60b", "0x9cb220581b91b0c83223012fe69688b92ad07a76"
REGISTRY, ZERO = "0x8453000000000000000000000000000000000002", "0x" + "0" * 40
USDC, WETH = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913", "0x4200000000000000000000000000000000000006"
AERO, BTC = "0x3f5bf3edac59d650d8fdf9657a71f2f904a3a4ee", "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf"
STABLE = {USDC, "0xd9aaec86b65d86f6a7b5b1b0c42ffa531710b6ca", "0xfde4c96c8593536e31f229ea8f37b2ada2699bb2",
          "0x50c5725949a6f0c72e6c4a641f24049a917db0cb", "0x820c137fa70c8691f0e44dc420a5e53c168921dc"}
REFS, SPACINGS = (WETH, BTC, AERO), (1, 10, 50, 100, 200, 2000)
FRESH = ["0x" + digest(f"endereco novo {i}")[-20:].hex() for i in range(3)]
SCOPES = ("TRANSFER_SENDER_POLICY", "TRANSFER_RECEIVER_POLICY", "TRANSFER_EXECUTOR_POLICY", "SEIZE_EXEMPT_POLICY")
Row = dict[str, Any]


class Stop(SystemExit):
    pass


class Node:
    """Uma consulta por vez, com teto e memória em disco. Bloqueio encerra tudo; falha comum tem até 3 tentativas."""

    caps, total_cap = CAPS, TOTAL

    def __init__(self, root: Path, part: str):
        root.mkdir(parents=True, exist_ok=True)
        self.root, self.part, self.next = root, part, 0.0
        self.log, self.stop, self.store = root / "calls.txt", root / "BLOQUEIO.txt", root / "raw.jsonl.gz"
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        self.total, self.mine = len(lines), sum(x.split()[1] == part for x in lines)
        self.seen: dict[str, Any] = {}
        if self.store.exists():
            with gzip.open(self.store, "rt") as f:
                for line in f:
                    k, v = json.loads(line)
                    self.seen[k] = v

    def halt(self, why: str) -> None:
        self.stop.write_text(why + "\n")
        raise Stop("PAROU: " + why)

    def http(self, url: str, body: Any, label: str) -> Any:
        if self.stop.exists():
            raise Stop("PAROU antes: " + self.stop.read_text())
        if self.total >= self.total_cap or self.mine >= self.caps[self.part]:
            raise Stop(f"PAROU: teto de consultas em {self.part}")
        if any(b - 1800 <= time.time() <= b + 9600 for b in D050):
            raise Stop("PAUSA: bloco da D-050; rode de novo depois, e a coleta continua do disco")
        self.total, self.mine = self.total + 1, self.mine + 1
        time.sleep(max(0.0, self.next - time.time()))
        self.next = time.time() + .6
        code: Any = "erro"
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
                "Content-Type": "application/json", "Accept-Encoding": "gzip", "User-Agent": "research-client/1"})
            with urllib.request.urlopen(req, timeout=60) as f:
                code, raw = f.status, f.read()
                return json.loads(gzip.decompress(raw) if f.headers.get("Content-Encoding") == "gzip" else raw)
        except urllib.error.HTTPError as e:
            code = e.code
            if code in (401, 403, 429):
                self.halt(f"HTTP {code} em {url.split('/')[2]}")
            try:
                return json.loads(e.read())                 # erro do próprio nó, com motivo
            except (OSError, ValueError):
                return None
        except (OSError, ValueError):
            return None
        finally:
            with self.log.open("a") as f:
                f.write(f"{int(time.time())} {self.part} {code} {label}\n")

    def keep(self, key: str, value: Any) -> Any:
        self.seen[key] = value
        with self.store.open("ab") as f:
            f.write(gzip.compress((json.dumps([key, value]) + "\n").encode()))
        return value

    def rpc(self, method: str, params: list[Any], tries: int = 3) -> Any:
        """Resultado, ou None se o nó recusou o pedido ou falhou 3 vezes."""
        key = digest(json.dumps([method, params])).hex()
        if key in self.seen:
            return self.seen[key]
        for k in range(tries):
            r = self.http(NODE, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, method)
            error = (r or {}).get("error")
            if error:
                if error.get("code") in (-32005, -32016) or "rate limit" in str(error.get("message", "")).lower():
                    self.halt("limite de uso do nó público")
                self.error = str(error)[:300]
                return None
            if r is not None and "result" in r:
                return self.keep(key, r["result"])
            time.sleep(0 if k == tries - 1 else 20)
        self.error = "sem resposta"
        return None

    def many(self, calls: list[tuple[str, str, tuple[int | str, ...]]], block: int | str = "latest", size: int = 400) -> list[bytes | None]:
        out: list[bytes | None] = []
        tag = hex(block) if isinstance(block, int) else block
        for i in range(0, len(calls), size):
            got = self.rpc("eth_call", [{"to": MULTICALL, "data": "0x" + bundle(calls[i:i + size]).hex()}, tag])
            out += unbundle(bytes.fromhex(got[2:])) if got else [None] * len(calls[i:i + size])
        return out


def topic(v: int) -> str:
    return "0x" + v.to_bytes(32, "big").hex()


def signed(b: bytes, i: int) -> int:
    return int.from_bytes(b[32 * i:32 * i + 32], "big", signed=True)


def between(x: float, i: int) -> float:
    """Interpola no relógio lido da rede; fora dele, segue o ritmo do trecho mais próximo."""
    k = min(max(bisect.bisect_right([c[i] for c in CLOCK], x), 1), len(CLOCK) - 1)
    (a, b), (c, d) = CLOCK[k - 1], CLOCK[k]
    return b + (x - a) * (d - b) / (c - a) if i == 0 else a + (x - b) * (c - a) / (d - b)


def block_at(ts: float) -> int:
    return int(between(ts, 1) + 1e-6)


def when(block: int) -> float:
    return between(block, 0)


def later(block: int, seconds: float) -> int:
    return block_at(when(block) + seconds)


def stamp(n: Node, block: int) -> int:
    got = n.many([(MULTICALL, "getCurrentBlockTimestamp()", ())], block)[0]
    if not got:
        raise Stop("PAROU: horário de um bloco não foi lido")
    return num(got, 0)


def set_clock(n: Node) -> list[int]:
    """Acha a mudança de ritmo entre o começo e o fim do período e devolve os erros, em segundos, em 8 blocos de teste."""
    first = CLOCK[-1][0]
    a, b = (first, stamp(n, first)), (55856525, 0)
    b = (b[0], stamp(n, b[0]))
    pace = [stamp(n, x + 5000) - stamp(n, x) for x in (a[0], b[0] - 5000)]
    fast, slow = pace[1] / 5000, pace[0] / 5000
    cut = round((b[1] - a[1] - fast * (b[0] - a[0])) / (slow - fast)) if slow != fast else 0
    turn = (a[0] + cut, a[1] + slow * cut)
    end = int(turn[0] + (STOP + MONTH - turn[1]) / fast)
    CLOCK[:] = [CLOCK[0], a, turn, (end, turn[1] + fast * (end - turn[0]))]
    tests = [turn[0] - 1000, turn[0] + 1000, *(int(turn[0] + (end - turn[0]) * k / 6) for k in range(1, 7))]
    return [round(stamp(n, x) - when(x), 1) for x in tests]


# --- Etapa 0 ---
def policy_ok(policy: int, children: list[int] | None = None) -> bool:
    """Só passa regra que apenas bloqueia nomes da lista. Tipo no byte mais alto; bit 63 inverte."""
    if policy >> 63:
        return False
    kind = policy >> 56
    return kind == 0 or (kind == 3 and bool(children) and all(policy_ok(c) and c >> 56 == 0 for c in children or []))


def access(row: Row) -> list[str]:
    """Motivos de reprovação; vazio se passou."""
    bad = [f"regra {s}" for s, (p, kids) in row["policies"].items() if s != "SEIZE_EXEMPT_POLICY" and (p is None or not policy_ok(p, kids))]
    if not row["authorized"] or not all(row["authorized"]):
        bad.append("endereço não autorizado")
    if row["paused"] is not False:
        bad.append("pausa ativa ou não lida")
    if row["transfer"] is not True:
        bad.append("transferência simulada falhou")
    return bad


def official(n: Node) -> set[str]:
    """Endereços de todas as ações da Coinbase, página por página."""
    if "official" not in n.seen:
        found: list[str] = []
        page: Any = n.seen.get("stocks") or n.http(STOCKS, None, "lista de ações")
        for _ in range(10):
            if not page or not page.get("tokens"):
                raise Stop("PAROU: lista oficial de ações ausente ou incompleta")
            found += [t["contract_address"].lower() for t in page["tokens"]]
            if not page.get("next_page_token"):
                break
            page = n.http(f"{STOCKS}&page_token={quote(page['next_page_token'], safe='')}", None, "lista de ações")
        else:
            raise Stop("PAROU: lista oficial de ações longa demais")
        n.keep("official", sorted(set(found)))
    return set(n.seen["official"])


def simulate(n: Node, moves: list[tuple[str, str]]) -> list[bool]:
    """Cada pool envia 1 unidade do token a um endereço novo, sem gravar nada."""
    calls = [{"from": pool, "to": token, "data": "0x" + data("transfer(address,uint256)", (FRESH[0], 1)).hex()} for token, pool in moves]
    got = n.rpc("eth_simulateV1", [{"blockStateCalls": [{"calls": calls}]}, "latest"])
    if got:
        return [x.get("status") == "0x1" for x in got[0]["calls"]]
    left = CAPS["stage0"] - n.mine - 1
    return [n.rpc("eth_call", [c, "latest"]) == topic(1) if i < left else False for i, c in enumerate(calls)]


def stage0(n: Node, listed: list[Row]) -> Row:
    """`listed`: pools da Aero com AERO na lista já baixada na D-053."""
    names = official(n)
    rows = [(t.lower(), [x.lower() for x in p["underlyingTokens"]], int(re.search(r"CL(\d+)", p["poolMeta"])[1])) for p in listed for t in p["underlyingTokens"] if t.lower() in names]
    pools = [addr(b) if b else ZERO for b in n.many([(FACTORY, "getPool(address,address,int24)", (*sorted(ts), s)) for _, ts, s in rows])]
    first = {t: p for (t, _, _), p in zip(reversed(rows), reversed(pools)) if p != ZERO}
    tokens = sorted(first)
    k = len(SCOPES)
    got = n.many([(t, "policyId(bytes32)", ("0x" + digest(s).hex(),)) for t in tokens for s in SCOPES] + [(t, "isPaused(uint8)", (0,)) for t in tokens]
                 + [(first[t], "gauge()", ()) for t in tokens] + [(t, "symbol()", ()) for t in tokens])
    ids = [num(b, 0) if b else None for b in got[:k * len(tokens)]]
    kids = {p: [num(b, 2 + i) for i in range(num(b, 1))] if b else None for p, b in
            ((p, n.many([(REGISTRY, "compositePolicyChildIds(uint64)", (p,))])[0]) for p in sorted({p for p in ids if p and (p >> 56) & 127 >= 2}))}
    m = len(tokens)
    paused, gauges, symbols = (got[k * m + i * m:k * m + (i + 1) * m] for i in range(3))
    asks = [(REGISTRY, "isAuthorized(uint64,address)", (ids[k * i + j] or 0, a)) for i, t in enumerate(tokens) for j in range(3)
            for a in (*FRESH, first[t], addr(gauges[i]) if gauges[i] else ZERO, NPM)]
    allowed = n.many(asks)
    admins = sorted({p for p in ids if p})
    who = dict(zip(admins, n.many([(REGISTRY, "policyAdmin(uint64)", (p,)) for p in admins])))
    moved = simulate(n, [(t, first[t]) for t in tokens])
    out = {}
    for i, t in enumerate(tokens):
        row = {"symbol": string(symbols[i]), "pool": first[t], "policies": {s: (ids[k * i + j], kids.get(ids[k * i + j])) for j, s in enumerate(SCOPES)},
               "authorized": [bool(b and num(b, 0)) for b in allowed[18 * i:18 * i + 18]], "paused": bool(num(paused[i], 0)) if paused[i] else None, "transfer": moved[i],
               "admins": sorted({addr(who[p]) for p in ids[k * i:k * i + k] if p and who.get(p)})}
        out[t] = row | {"fails": access(row)}
    return {"listed": len(names), "stocks": out, "pass": [t for t in tokens if not out[t]["fails"]]}


def cleared(n: Node, zero: Row, tokens: Iterable[str]) -> set[str]:
    """Ações aprovadas na Etapa 0, mais as que surgirem na amostra com exatamente as mesmas regras de transferência e sem pausa."""
    passed, scopes = set(zero["pass"]), SCOPES[:3]
    known = {tuple(zero["stocks"][t]["policies"][s][0] for s in scopes) for t in passed}
    new = sorted((set(tokens) & official(n)) - set(zero["stocks"]))
    got = n.many([(t, "policyId(bytes32)", ("0x" + digest(s).hex(),)) for t in new for s in scopes] + [(t, "isPaused(uint8)", (0,)) for t in new]) if new else []
    for i, t in enumerate(new):
        ids, paused = got[3 * i:3 * i + 3], got[3 * len(new) + i]
        if all(ids) and tuple(num(b, 0) for b in ids) in known and paused and not num(paused, 0):
            passed.add(t)
    return passed


def string(b: bytes | None) -> str:
    return b[64:64 + num(b, 1)].decode(errors="replace") if b and len(b) >= 64 else ""


# --- Leituras comuns ---
def references(n: Node, block: int) -> Row:
    """Para WETH, cbBTC e AERO: o pool com mais USDC no começo do período."""
    keys = [(t, s) for t in REFS for s in SPACINGS]
    pools = [addr(b) if b else ZERO for b in n.many([(FACTORY, "getPool(address,address,int24)", (*sorted((t, USDC)), s)) for t, s in keys], block)]
    held = n.many([(USDC, "balanceOf(address)", (p,)) for p in pools], block)
    best: Row = {}
    for (t, _), p, h in zip(keys, pools, held):
        if p != ZERO and h and num(h, 0) > best.get(t, (0, ""))[0]:
            best[t] = (num(h, 0), p)
    return {t: p for t, (_, p) in best.items()}


class Prices:
    """Preço de cada pool no fim do bloco, uma consulta por bloco."""

    def __init__(self, n: Node, refs: Row, pools: Row, tokens: Row):
        self.n, self.refs, self.pools, self.tokens = n, refs, pools, tokens
        self.by_key: dict[tuple[str, str, int], str] = {}
        self.sqrt: dict[tuple[int, str], float] = {}
        self.base: dict[int, int] = {}

    def ref(self, block: int, token: str) -> float:
        if token in STABLE:
            return 1.0
        raw = self.sqrt[block, self.refs[token]] ** 2         # token1 por token0, em unidades cruas
        scale = 10.0 ** (self.tokens[token]["decimals"] - 6)
        return raw * scale if token < USDC else scale / raw

    def value(self, pool: str, block: int, a0: float, a1: float) -> float:
        """Dólares pelo preço do próprio pool, ancorado no token com referência."""
        p = self.pools[pool]
        raw = self.sqrt[block, pool] ** 2
        for known in (STABLE, {WETH}, {BTC}, {AERO}):
            for i, t in enumerate((p["token0"], p["token1"])):
                if t in known:
                    total = a0 * raw + a1 if i else a0 + a1 / raw
                    return total / 10 ** self.tokens[t]["decimals"] * self.ref(block, t)
        raise KeyError("par sem preço")


def describe(n: Node, px: Prices, keys: Iterable[tuple[str, str, int]], block: int) -> None:
    """Acrescenta pools novos (token0, token1, espaçamento), com gauge e comissão, e os tokens deles."""
    new = sorted(set(keys) - set(px.by_key))
    if not new:
        return
    pools = [addr(b) if b else ZERO for b in n.many([(FACTORY, "getPool(address,address,int24)", k) for k in new], block)]
    gauges = [addr(b) if b else ZERO for b in n.many([(p, "gauge()", ()) for p in pools], block)]
    voters = [addr(b) if b else ZERO for b in n.many([(g, "voter()", ()) for g in gauges], block)]
    makers = [addr(b) if b else ZERO for b in n.many([(g, "gaugeFactory()", ()) for g in gauges], block)]
    share = n.many([(m, "referralConfig(address)", (g,)) for m, g in zip(makers, gauges)], block)
    for k, p, g, v, r in zip(new, pools, gauges, voters, share):
        px.by_key[k] = p
        px.pools[p] = {"gauge": g, "voter": v, "token0": k[0], "token1": k[1], "spacing": k[2], "referral": num(r, 1) / 1e6 if r else 0.0}
    tokens = sorted({t for k in new for t in k[:2]} - set(px.tokens))
    got = n.many([(t, "decimals()", ()) for t in tokens] + [(t, "symbol()", ()) for t in tokens], block)
    px.tokens |= {t: {"decimals": num(got[i], 0), "symbol": string(got[len(tokens) + i])} for i, t in enumerate(tokens) if got[i]}


def group(pool: Row, tokens: Row, stocks: set[str], passed: set[str]) -> str | None:
    pair = {pool["token0"], pool["token1"]}
    if not pair & ({*REFS} | STABLE) or not pair <= set(tokens):
        return None
    if pair & stocks:
        return "ações" if pair & stocks <= passed else None
    return "criptos" if volatile([tokens[t]["symbol"] for t in pair]) else None


# --- Fotos ---
def next_id(n: Node, block: int) -> int:
    got = n.rpc("eth_getStorageAt", [NPM, hex(NEXT_ID), hex(block)])
    if not got:
        raise Stop("PAROU: contador de NFTs não foi lido")
    return int(got, 16) % 2 ** 176


def look(n: Node, px: Prices, second: int, ids: list[int], known: dict[int, Row]) -> dict[int, Row]:
    """Situação dos NFTs em um instante. Para os já conhecidos, também os preços e o AERO acumulado na faixa, como o gauge calcula."""
    block = block_at(second)
    old = [i for i in ids if i in known]
    mine = sorted({known[i]["pool"] for i in old})
    pools = sorted({*mine, *px.refs.values()})
    calls: list[Any] = [(p, "slot0()", ()) for p in pools] + [(MULTICALL, "getBasefee()", ())]
    for p in mine:
        g = px.pools[p]["gauge"]
        calls += [(p, "stakedLiquidity()", ()), (g, "lastCumulativeRewardShare()", ()), (px.pools[p]["voter"], "projectedCumulativeRewardShare(address)", (g,))]
    for i in ids:
        calls += [(NPM, "positions(uint256)", (i,)), (NPM, "ownerOf(uint256)", (i,))]
    calls += [(known[i]["pool"], "getRewardGrowthInside(int24,int24,uint256)", (known[i]["low"] % 2 ** 256, known[i]["high"] % 2 ** 256, 0)) for i in old]
    got = n.many(calls, block)
    if not got[len(pools)]:
        raise Stop("PAROU: uma foto ficou sem resposta")
    px.base[block] = num(got[len(pools)], 0)
    tick, waiting, start = {}, {}, len(pools) + 1
    for p, b in zip(pools, got):
        if b and num(b, 0):
            px.sqrt[block, p], tick[p] = num(b, 0) / am.Q96, signed(b, 1)
    for k, p in enumerate(mine):
        three = got[start + 3 * k:start + 3 * k + 3]
        if all(three) and p in tick:                       # AERO que o gauge já reconhece e o pool ainda não gravou
            staked, last, now = (num(b, 0) for b in three)
            waiting[p] = max(0, now - last) * 2 ** 128 // staked if staked else 0
    start, out = start + 3 * len(mine), {}
    growth = dict(zip(old, got[start + 2 * len(ids):]))
    for k, i in enumerate(ids):
        p, o = got[start + 2 * k:start + 2 * k + 2]
        out[i] = {"L": 0} if not p or not o else {"L": num(p, 7), "low": signed(p, 5), "high": signed(p, 6), "key": (addr(p, 2), addr(p, 3), signed(p, 4)), "holder": addr(o)}
        if growth.get(i) and known[i]["pool"] in waiting:
            pool = known[i]["pool"]
            out[i]["growth"] = (num(growth[i], 0) + (waiting[pool] if known[i]["low"] <= tick[pool] < known[i]["high"] else 0)) % 2 ** 256
    return out


def in_gauge(px: Prices, r: Row) -> bool:
    pool = px.by_key.get(r["key"]) if r["L"] else None
    return bool(pool and pool != ZERO and px.pools[pool]["gauge"] == r["holder"])


def session(second: float) -> str:
    """Pregão de Nova York, noite de dia útil (com o feriado de 26/11) ou fim de semana, do fechamento de sexta à abertura de segunda."""
    d = datetime.fromtimestamp(second, NEW_YORK)
    minute, day, date = d.hour * 60 + d.minute, d.weekday(), (d.month, d.day)
    close = 780 if date == (11, 27) else 960
    if day > 4 or day == 4 and minute >= close or day == 0 and minute < 570:
        return "fim de semana"
    return "pregão" if 570 <= minute < close and date != (11, 26) else "noite"


@cache
def order() -> list[int]:
    """Todos os momentos do período, sorteados dentro de cada tipo e intercalados: qualquer começo da lista respeita a parte de cada tipo no período."""
    rng, kinds = random.Random(SEED), {}
    for t in range(START, STOP, WINDOW):
        kinds.setdefault(session(t), []).append(t)
    ranked = []
    for name in sorted(kinds):
        rng.shuffle(kinds[name])
        ranked += [((k + .5) / len(kinds[name]), name, t) for k, t in enumerate(kinds[name])]
    return [t for _, _, t in sorted(ranked)]


def moment(n: Node, px: Prices, t0: int, zero: Row, tally: Row) -> tuple[list[Row], list[int]]:
    """Todas as posições nascidas em 20 segundos: as elegíveis, com fotos da primeira hora, e as que nenhuma foto viu."""
    t1 = t0 + WINDOW
    ids = list(range(next_id(n, block_at(t0)), next_id(n, block_at(t1))))
    known, began, gone, mine, done = {}, {}, {}, {}, set()
    count = lambda k, v=1: tally.update({k: tally.get(k, 0) + v})
    for t in [*range(t0 + STEP, t1 + 1, STEP), *(t1 + x for x in AFTER)]:
        ask = [i for i in ids if i not in gone and (t <= t1 or i in began) and (t <= t1 + 80 or i not in done)]
        if not ask:
            continue
        old, got = {i: known[i] for i in ask if i in known}, look(n, px, t, ask, known)
        describe(n, px, {r["key"] for r in got.values() if r["L"]}, block_at(STOP))
        for i, r in got.items():
            if r["L"]:
                began.setdefault(i, t)
                if px.by_key[r["key"]] != ZERO:
                    known.setdefault(i, {"pool": px.by_key[r["key"]], "low": r["low"], "high": r["high"]})
            elif i in began:
                gone[i] = t
            if i in mine and i not in done:
                mine[i]["photos"][t] = r
                if not alive(px, mine[i], r):
                    done.add(i)
        fresh = [i for i, r in got.items() if i not in mine and i not in done and in_gauge(px, r)]
        if not fresh:
            continue
        again = [i for i in fresh if i not in old]
        got |= look(n, px, t, again, known) if again else {}
        passed = cleared(n, zero, {x for i in fresh for x in got[i]["key"][:2]})
        for i in fresh:
            count("staked")
            p = known[i] | {"id": i, "moment": t0, "when": session(t0), "start": t, "photos": {t: got[i]}}
            p["group"] = group(px.pools[p["pool"]], px.tokens, official(n), passed)
            try:
                p["usd"] = px.value(p["pool"], block_at(t), *am.amounts(got[i]["L"], p["low"], p["high"], px.sqrt[block_at(t), p["pool"]])) if p["group"] else 0.0
            except KeyError:
                count("no_price")
                done.add(i)
                continue
            if p["group"] and p["usd"] >= MIN_USD:
                mine[i] = p
            else:
                count("small" if p["group"] else "other_group")
                done.add(i)
    hidden = [i for i in ids if i not in began]
    count("moments")
    count("born", len(ids))
    count("hidden", len(hidden))
    count("up_to_1_min", sum(gone[i] - began[i] <= MINUTE for i in gone))
    return list(mine.values()), hidden


def blink(n: Node, px: Prices, t0: int, i: int) -> str:
    """Vida de uma posição que nenhuma foto viu: acha o bloco em que nasceu e olha se ela ainda existe no fim dele."""
    low, high = block_at(t0), block_at(t0 + WINDOW)
    while high - low > 1:
        mid = (low + high) // 2
        low, high = (low, mid) if next_id(n, mid) > i else (mid, high)
    p, o = n.many([(NPM, "positions(uint256)", (i,)), (NPM, "ownerOf(uint256)", (i,))], high)
    if not p or not o or not num(p, 7):
        return "nasceu e morreu no mesmo bloco"
    key = (addr(p, 2), addr(p, 3), signed(p, 4))
    describe(n, px, {key}, block_at(STOP))
    return "menos de 2 s, no gauge" if in_gauge(px, {"L": 1, "key": key, "holder": addr(o)}) else "menos de 2 s, fora do gauge"


def alive(px: Prices, p: Row, r: Row) -> bool:
    return bool(r["L"]) and px.pools[p["pool"]]["gauge"] == r["holder"]


def daily(n: Node, px: Prices, chosen: list[Row]) -> None:
    """Uma foto por dia até sair do gauge ou completar 30 dias."""
    for d in range(1, DAYS + 1):
        t = START + DAY * d
        now = [p for p in chosen if p["start"] < t <= p["start"] + MONTH and alive(px, p, p["photos"][max(p["photos"])])]
        if now:
            got = look(n, px, t, [p["id"] for p in now], {p["id"]: p for p in now})
            for p in now:
                p["photos"][t] = got[p["id"]]


def changes(px: Prices, p: Row) -> list[tuple[int, int]]:
    """Pares de fotos vizinhas entre os quais a posição saiu ou mudou de tamanho em 1% ou mais."""
    out, times = [], sorted(p["photos"])
    for a, b in zip(times, times[1:]):
        x, y = p["photos"][a], p["photos"][b]
        if not alive(px, p, y):
            return out + [(a, b)]
        if abs(y["L"] - x["L"]) >= SMALL * x["L"]:
            out.append((a, b))
    return out


def refine(n: Node, px: Prices, chosen: list[Row], fine: int) -> None:
    """Divide ao meio cada trecho com mudança até a precisão combinada, em minutos."""
    gap = fine * MINUTE
    while True:
        ask: dict[int, list[Row]] = {}
        for p in chosen:
            for a, b in changes(px, p):
                if b - a > gap:
                    mid = START + ((a + b) // 2 - START) // gap * gap
                    ask.setdefault(mid if mid > a else a + gap, []).append(p)
        if not ask:
            return
        for t in sorted(ask):
            got = look(n, px, t, [p["id"] for p in ask[t]], {p["id"]: p for p in ask[t]})
            for p in ask[t]:
                p["photos"][t] = got[p["id"]]


def staker(n: Node, px: Prices, p: Row) -> str | None:
    """Dono da posição dentro do gauge, lido da memória do contrato."""
    slot = "0x" + keccak.new(digest_bits=256, data=p["id"].to_bytes(32, "big") + STAKER.to_bytes(32, "big")).hexdigest()
    got = n.rpc("eth_getStorageAt", [px.pools[p["pool"]]["gauge"], slot, hex(block_at(p["start"]))])
    return "0x" + got[-40:] if got and int(got, 16) else None


def earned(px: Prices, p: Row, a: Row, b: Row) -> float:
    """AERO acumulado entre duas fotos, já sem a comissão de indicação."""
    grown = (b["growth"] - a["growth"]) % 2 ** 256
    if grown >> 255:
        raise KeyError("acumulador recuou")
    return a["L"] * grown / 2 ** 128 / 1e18 * (1 - px.pools[p["pool"]]["referral"])


def history(px: Prices, p: Row) -> tuple[list[Row], Row, int]:
    """Transforma as fotos em movimentos para a conta. A saída vale o preço da primeira foto sem a posição."""
    times, pool = sorted(p["photos"]), p["pool"]
    size = lambda liquidity, t: dict(zip(("a0", "a1"), am.amounts(liquidity, p["low"], p["high"], px.sqrt[block_at(t), pool])))
    x, last = p["photos"][times[0]], [t for t in times if alive(px, p, p["photos"][t])][-1]
    kept = alive(px, p, p["photos"][times[-1]]) or block_at(last) - block_at(times[0]) >= 5       # sair em menos de 5 blocos perde tudo
    events, moves = [{"block": block_at(times[0]), "index": 0, "kind": "in", "liquidity": x["L"], **size(x["L"], times[0])}], 2
    for a, b in zip(times, times[1:]):
        x, y, block = p["photos"][a], p["photos"][b], block_at(b)
        if not alive(px, p, y):
            events += [{"block": block, "index": 1, "kind": "out", "liquidity": x["L"]}, {"block": block, "index": 2, "kind": "collect", **size(x["L"], b)}]
            return events, {"block": block, "a0": 0.0, "a1": 0.0, "aero": 0.0}, moves
        events.append({"block": block, "index": 0, "kind": "aero", "amount": earned(px, p, x, y) * kept})
        more = y["L"] - x["L"]
        moves += abs(more) >= SMALL * x["L"]
        if more > 0:
            events.append({"block": block, "index": 1, "kind": "in", "liquidity": more, **size(more, b)})
        elif more < 0:
            events += [{"block": block, "index": 1, "kind": "out", "liquidity": -more}, {"block": block, "index": 2, "kind": "collect", **size(-more, b)}]
    return events, {"block": block_at(times[-1]), **size(p["photos"][times[-1]]["L"], times[-1]), "aero": 0.0}, moves


# --- Piloto ---
def begin(n: Node) -> tuple[Prices, Row]:
    refs = references(n, block_at(START))
    px = Prices(n, refs, {}, {})
    if len(refs) == 3:
        got = n.many([(t, s, ()) for t in (*REFS, USDC) for s in ("decimals()", "symbol()")], block_at(STOP))
        px.tokens = {t: {"decimals": num(got[2 * i], 0), "symbol": string(got[2 * i + 1])} for i, t in enumerate((*REFS, USDC))}
    return px, refs


def pilot(n: Node, zero: Row) -> Row:
    drift = set_clock(n)
    out: Row = {"clock": CLOCK, "drift_seconds": drift}
    if max(map(abs, drift)) > 2:
        return out | {"fails": ["relógio dos blocos"]}
    px, refs = begin(n)
    top, hi = next_id(n, block_at(STOP)), block_at(STOP)
    near = n.many([(NPM, "ownerOf(uint256)", (top + k,)) for k in range(-200, 200)], hi)
    out |= {"refs": refs, "counter_ok": any(near[:200]) and not any(near[200:])}
    if len(refs) < 3 or not out["counter_ok"]:
        return out | {"fails": ["contador de NFTs"]}
    before, tally, chosen, unseen = n.mine, {}, [], []
    for t0 in order()[:TRIAL]:
        found, hidden = moment(n, px, t0, zero, tally)
        chosen += found
        unseen += [(t0, i) for i in hidden[::max(1, math.ceil(len(hidden) / 3))]]
    out |= {"moments": [[t, session(t)] for t in order()[:TRIAL]], "tally": tally, "found": {g: sum(p["group"] == g for p in chosen) for g in ("ações", "criptos")}, "calls_moment": (n.mine - before) / TRIAL}
    kinds = [blink(n, px, t0, i) for t0, i in unseen]
    out["unseen"] = {k: kinds.count(k) for k in sorted(set(kinds))}
    daily(n, px, chosen)
    gaps = [b - a for p in chosen for a, b in changes(px, p)]
    out["steps_moment"] = {f: sum(max(0, math.ceil(math.log2(g / f / MINUTE))) for g in gaps) / TRIAL for f in FINE}
    out["lives"] = {g: lives(px, [p for p in chosen if p["group"] == g]) for g in ("ações", "criptos")}
    test = chosen[:20]
    who = [staker(n, px, p) for p in test]
    ok = [n.many([(px.pools[p["pool"]]["gauge"], "stakedContains(address,uint256)", (w or ZERO, p["id"]))], block_at(p["start"]))[0] for p, w in zip(test[:10], who)]
    out["owners_ok"] = [sum(bool(b and num(b, 0)) for b in ok), sum(w is not None for w in who), len(test)]
    out["aero"] = same_aero(n, px, chosen)
    out["amounts"] = same_amounts(n, px, top)
    out["prices"] = []
    for k in range(5):
        day = START + 12 * DAY * k + DAY
        url = f"{COINS}/{day}/base:{AERO},base:{WETH}"
        got = n.seen.get(url) or n.keep(url, (n.http(url, None, "preço") or {}).get("coins", {}))
        for c in (AERO, WETH):
            x = got.get(f"base:{c}")
            if x and x.get("timestamp"):                   # mesma hora dos dois lados
                look(n, px, int(x["timestamp"]), [], {})
                out["prices"].append({"day": day, "token": px.tokens[c]["symbol"], "seconds_off": x["timestamp"] - day, "gap": px.ref(block_at(x["timestamp"]), c) / x["price"] - 1})
            else:
                out["prices"].append({"day": day, "token": px.tokens[c]["symbol"], "seconds_off": None, "gap": 9})
    return out | plan(out, n.total)


def lives(px: Prices, positions: list[Row]) -> Row:
    """Quantas saíram do gauge em cada prazo, pela primeira foto sem elas."""
    out = {k: 0 for k in ("até 10 s", "até 1 min", "até 5 min", "até 1 h", "até 1 dia", "mais de 1 dia")}
    for p in positions:
        end = max(p["photos"])
        life = end - p["start"] if not alive(px, p, p["photos"][end]) else MONTH
        out[next(k for k, x in zip(out, (10, MINUTE, 5 * MINUTE, HOUR, DAY, 1e12)) if life <= x)] += 1
    return out


def same_aero(n: Node, px: Prices, chosen: list[Row]) -> list[int]:
    """Compara o acumulador com o `earned` do gauge, da foto de 5 s até a última da primeira hora, sem saque no meio: [certas, comparáveis]."""
    good = tried = 0
    pools: dict[str, int] = {}
    pairs: dict[tuple[int, int], list[Row]] = {}
    for p in chosen:
        t1 = p["moment"] + WINDOW
        a, late = t1 + 5, [t1 + x for x in AFTER if x >= 320 and t1 + x in p["photos"] and alive(px, p, p["photos"][t1 + x])]
        if a in p["photos"] and late and pools.get(p["pool"], 0) < PER_POOL:
            pools[p["pool"]] = pools.get(p["pool"], 0) + 1
            pairs.setdefault((a, late[-1]), []).append(p)
    for (t0, t1), now in pairs.items():
        if tried >= 30:
            break
        asks = [c for p in now for g in [px.pools[p["pool"]]["gauge"]] for c in ((g, "earned(address,uint256[])", (staker(n, px, p) or ZERO, 64, 1, p["id"])), (g, "rewardGrowthInside(uint256)", (p["id"],)))]
        a, b = (n.many(asks, block_at(t)) for t in (t0, t1))
        for i, p in enumerate(now):
            e0, c0, e1, c1 = a[2 * i], a[2 * i + 1], b[2 * i], b[2 * i + 1]
            x, y = p["photos"][t0], p["photos"][t1]
            if None in (e0, c0, e1, c1) or c0 != c1 or x["L"] != y["L"] or "growth" not in x or "growth" not in y:
                continue
            real, mine = (num(e1, 0) - num(e0, 0)) / 1e18, earned(px, p, x, y)
            if real > 0 or mine > 0:
                tried, good = tried + 1, good + (abs(mine - real) <= .02 * real)
    return [good, tried]


def same_amounts(n: Node, px: Prices, top: int) -> list[int]:
    """Compara a fórmula de tokens com a retirada simulada pelo contrato, em posições fora do gauge."""
    t, good, tried, free = STOP, 0, 0, []
    for k in range(3):
        got = look(n, px, t, list(range(top - 180 * (k + 1), top - 180 * k)), {})
        describe(n, px, {r["key"] for r in got.values() if r["L"]}, block_at(STOP))
        free = (free + [(i, r) for i, r in got.items() if r["L"] and not in_gauge(px, r)])[:10]
        if len(free) == 10:
            break
    prices = n.many([(px.by_key[r["key"]], "slot0()", ()) for _, r in free], block_at(t))
    for (i, r), s in zip(free, prices):
        call = {"from": r["holder"], "to": NPM, "data": "0x" + data("decreaseLiquidity((uint256,uint128,uint256,uint256,uint256))", (i, r["L"], 0, 0, 2 ** 40)).hex()}
        real = n.rpc("eth_call", [call, hex(block_at(t))])
        if real and s:
            mine, real_ = am.amounts(r["L"], r["low"], r["high"], num(s, 0) / am.Q96), [num(bytes.fromhex(real[2:]), k) for k in (0, 1)]
            tried, good = tried + 1, good + all(abs(m - v) <= max(1e-4 * v, 1e4) for m, v in zip(mine, real_))
    return [good, tried]


def plan(p: Row, used: int) -> Row:
    """Saída mais precisa e, com ela, mais momentos que caibam no teto; e as reprovações do piloto."""
    people, best = sum(p["found"].values()) / TRIAL, {"count": 0, "fine": None, "calls": None}
    for fine, count in ((f, c) for f in FINE for c in MOMENTS):
        calls = count * (p["calls_moment"] + 2 * people + p["steps_moment"][fine]) + 500
        if used + calls <= TOTAL * .95 and max(p["found"].values()) / TRIAL * count >= am.MIN_POSITIONS * 1.15:
            best = {"count": count, "fine": fine, "calls": round(calls)}
            break
    t = p["tally"]
    bad = {"amostra do piloto": sum(p["found"].values()) < 20, "posições invisíveis": not t["born"] or t["hidden"] > HIDDEN * t["born"], "donos": p["owners_ok"][0] < 10 or p["owners_ok"][1] < p["owners_ok"][2],
           "AERO": p["aero"][1] < 10 or p["aero"][0] < .9 * p["aero"][1], "tokens": p["amounts"][1] < 5 or p["amounts"][0] < p["amounts"][1],
           "preço": len(p["prices"]) < 10 or max(abs(x["gap"]) for x in p["prices"]) > .01, "projeção": not best["count"]}
    return best | {"hidden_share": t["hidden"] / max(1, t["born"]), "expected": {g: round(c / TRIAL * best["count"]) for g, c in p["found"].items()}, "fails": [k for k, v in bad.items() if v]}


# --- Coleta ---
def collect(n: Node, zero: Row, trial: Row) -> tuple[Prices, list[Row], Row]:
    """Mesmo caminho na coleta e no relatório; no relatório, tudo vem do disco."""
    px, _ = begin(n)
    tally, chosen = {}, []
    for t0 in order()[:trial["count"]]:
        chosen += moment(n, px, t0, zero, tally)[0]
    print("escolhidas", len(chosen), tally, n.total, flush=True)
    daily(n, px, chosen)
    print("fotos diárias", n.total, flush=True)
    refine(n, px, chosen, trial["fine"])
    print("mudanças refinadas", n.total, flush=True)
    for p in chosen:
        p["owner"] = staker(n, px, p)
    owners = sorted({p["owner"] for p in chosen if p["owner"]})
    shape = n.many([(o, s, ()) for o in owners for s in ("getThreshold()", "entryPoint()")], block_at(STOP))
    kinds = {o: owner_kind(n.rpc("eth_getCode", [o, hex(block_at(STOP))]), bool(shape[2 * i] or shape[2 * i + 1])) for i, o in enumerate(owners)}
    for p in chosen:
        p["type"] = kinds.get(p["owner"], "não lido")
    return px, chosen, tally


# --- Fim de semana (diagnóstico) ---
FRIDAYS = [1793390400 + 7 * DAY * k for k in range(8)]       # de 30/10 a 18/12; 16h em Nova York no horário de verão


def sessions() -> list[tuple[int, int]]:
    """(sexta no fechamento, segunda 10h30) em Nova York. Depois de 01/11 o horário atrasa 1 hora; em 27/11 fechou às 13h."""
    out = []
    for f in FRIDAYS:
        close = f + (0 if f == FRIDAYS[0] else HOUR)
        out.append((close - (3 * HOUR if f == FRIDAYS[4] else 0), f + int(67.5 * HOUR)))
    return out


def weekend(n: Node, px: Prices, positions: list[Row]) -> Row:
    """Ganho contra segurar em cada trecho, para posições de ações com a mesma liquidez nas duas pontas."""
    marks, stocks = [t for pair in sessions() for t in pair], [p for p in positions if p["group"] == "ações"]
    out, state = {"fim de semana": [0.0, 0.0, 0], "semana": [0.0, 0.0, 0]}, {}
    for t in marks:
        now = [p for p in stocks if p["start"] < t < max(p["photos"])]
        if now:
            state[t] = look(n, px, t, [p["id"] for p in now], {p["id"]: p for p in now})
    for k, (t0, t1) in enumerate(zip(marks, marks[1:])):
        name = "semana" if k % 2 else "fim de semana"
        for p in stocks:
            a, b = state.get(t0, {}).get(p["id"]), state.get(t1, {}).get(p["id"])
            if not a or not b or "growth" not in a or "growth" not in b or not alive(px, p, a) or not alive(px, p, b) or a["L"] != b["L"]:
                continue
            q0, q1 = (am.amounts(a["L"], p["low"], p["high"], px.sqrt[block_at(t), p["pool"]]) for t in (t0, t1))
            end = block_at(t1)
            gain = px.value(p["pool"], end, *q1) - px.value(p["pool"], end, *q0) + earned(px, p, a, b) * px.ref(end, AERO)
            out[name] = [out[name][0] + gain, out[name][1] + px.value(p["pool"], block_at(t0), *q0) * (t1 - t0) / DAY, out[name][2] + 1]
    return {k: {"gain": g, "per_day": g / d if d else None, "usd_days": d, "pieces": c} for k, (g, d, c) in out.items()}


# --- Relatório, sem rede ---
class Offline(Node):
    missing = 0

    def http(self, url: str, body: Any, label: str) -> Any:
        self.missing += 1
        return {"error": {"message": "não coletado"}}


def owner_kind(code: str | None, wallet: bool) -> str:
    if code is None:
        return "não lido"
    if code in ("0x", "") or code.startswith("0xef0100"):
        return "carteira comum"
    return "carteira-contrato" if wallet else "ALM ou outro contrato"


def report(root: Path, zero: Row, trial: Row) -> Row:
    n = Offline(root, "main")
    px, chosen, tally = collect(n, zero, trial)
    rows, failed = [], {"ações": 0, "criptos": 0}
    for p in chosen:
        try:
            if not p["owner"]:
                raise KeyError("dono")
            events, end, moves = history(px, p)
            first = block_at(p["start"])
            gas = moves * GAS * px.base[first] / 1e18 * px.ref(first, WETH)
            r = am.account(events, end, lambda b, x, y: px.value(p["pool"], b, x, y), lambda b: px.ref(b, AERO), when, gas)
        except KeyError:
            failed[p["group"]] += 1
            continue
        pool = px.pools[p["pool"]]
        rows.append(r | {k: p[k] for k in ("id", "group", "pool", "owner", "type", "moment", "when")} | {"with_aero": AERO in (pool["token0"], pool["token1"]), "days": (when(end["block"]) - p["start"]) / DAY, "moves": moves,
                    "name": "/".join(px.tokens[pool[k]]["symbol"] for k in ("token0", "token1")), "width": 1.0001 ** (p["high"] - p["low"]) - 1})
    out: Row = {"tally": tally, "groups": {}, "weekend": weekend(n, px, chosen), "missing_reads": n.missing}
    for g in ("ações", "criptos"):
        mine = [r for r in rows if r["group"] == g]
        out["groups"][g] = am.judge(mine, failed[g]) | details(mine)
    (root / "rows.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    return out


def details(rows: list[Row]) -> Row:
    def part(x: list[Row]) -> Row:
        return {"n": len(x), "owners": len({r["owner"] for r in x}), "deposit": sum(r["deposit"] for r in x), "usd_days": sum(r["usd_days"] for r in x), "vs_hold_usd": sum(r["vs_hold"] for r in x), "vs_hold": am.rate(x), "dollars": am.rate(x, "dollars")}
    if not rows:
        return {}
    ranked = sorted(rows, key=lambda r: r["vs_hold"] / max(1e-9, r["deposit"]))
    gains: dict[str, float] = {}
    for r in rows:
        gains[r["owner"]] = gains.get(r["owner"], 0) + r["vs_hold"]
    won = sorted((v for v in gains.values() if v > 0), reverse=True)
    names = sorted({r["name"] for r in rows}, key=lambda k: -sum(r["usd_days"] for r in rows if r["name"] == k))
    return {"all": part(rows), "aero": am.rate(rows, "aero"), "price_and_fees": am.rate(rows, "price_and_fees"), "gas": am.rate(rows, "gas"), "positive": sum(r["vs_hold"] > 0 for r in rows) / len(rows),
            "positive_dollars": sum(r["dollars"] > 0 for r in rows) / len(rows), "median_on_deposit": ranked[len(ranked) // 2]["vs_hold"] / max(1e-9, ranked[len(ranked) // 2]["deposit"]),
            "median_days": sorted(r["days"] for r in rows)[len(rows) // 2], "top10_of_gains": sum(won[:10]) / sum(won) if won else None,
            "by_type": {k: part([r for r in rows if r["type"] == k]) for k in sorted({r["type"] for r in rows})}, "by_when": {k: part([r for r in rows if r["when"] == k]) for k in ("pregão", "noite", "fim de semana")}, "with_aero": part([r for r in rows if r["with_aero"]]), "without_aero": part([r for r in rows if not r["with_aero"]]),
            "by_days": {k: part([r for r in rows if a <= r["days"] < b]) for k, a, b in (("<1h", 0, 1 / 24), ("1h-1d", 1 / 24, 1), ("1-7", 1, 7), ("7-29", 7, 29), ("29-30", 29, 99))},
            "by_width": {k: part([r for r in rows if a <= r["width"] < b]) for k, a, b in (("<5%", 0, .05), ("5-20%", .05, .2), (">20%", .2, 1e99))}, "pairs": {k: part([r for r in rows if r["name"] == k]) for k in names[:15]}}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    read = lambda name: json.loads((root / f"{name}.json").read_text())
    if mode in ("main", "report"):
        zero, trial = read("stage0"), read("pilot")
        if trial["fails"]:
            raise Stop("PAROU: o piloto não passou")
        CLOCK[:] = [tuple(x) for x in trial["clock"]]
    if mode == "main":
        n = Node(root, mode)
        px, chosen, _ = collect(n, zero, trial)
        weekend(n, px, chosen)
        print("coleta completa:", n.total, "consultas")
        return
    if mode == "report":
        out = report(root, zero, trial)
    elif mode == "pilot":
        out = pilot(Node(root, mode), read("stage0"))
    else:
        saved = json.loads(gzip.decompress((root.parent / "2026-12-30-primos-meteora/raw/yields.json.gz").read_bytes()))["data"]
        out = stage0(Node(root, mode), sorted((p for p in saved if p["project"] == "aero-slipstream" and p["chain"] == "Base" and p.get("apyReward")), key=lambda p: -p["tvlUsd"] * p["apyReward"]))
    (root / f"{mode}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
