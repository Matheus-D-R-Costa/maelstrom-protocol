"""LPs da Aero Slipstream que recebem AERO (D-054): acesso, piloto e coleta. Só leitura pública, 1 consulta por segundo.

Uso: python3 -m tools.lp.aero_lp stage0|pilot|main|report PASTA
Plano: maelstrom-docs/plans/2026-12-30-aero-slipstream-lp-realizado.md
"""
from __future__ import annotations

import bisect
import gzip
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import quote

from tools.aero.gate import MULTICALL, addr, bundle, data, digest, num, unbundle
from tools.lp import aero_math as am
from tools.lp.gate import volatile

NODE, STOCKS, COINS = "https://mainnet.base.org", "https://api.coinbase.com/v1/tokenized-stocks?page_size=500", "https://coins.llama.fi/prices/historical"
CAPS, TOTAL, SIZE = {"stage0": 40, "pilot": 400, "main": 25000}, 25000, 450
DAY, HOUR, MONTH = 86400, 3600, 30 * 86400
CLOCK = [(0, 1686789347), (53178127, 1793145601)]            # (bloco, horário): 2 s por bloco até novembro; o piloto acrescenta a mudança
START, STOP = 1793145600, 1795910400                         # 28/10 e 29/11/2026 00:00 UTC (28/11 incluído)
STEPS = (100_000, 50_000, 20_000, 10_000, 5_000, 2_000)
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
SIG = {k: "0x" + digest(v).hex() for k, v in {
    "mint": "Transfer(address,address,uint256)", "in": "IncreaseLiquidity(uint256,uint128,uint256,uint256,int24,int24)",
    "out": "DecreaseLiquidity(uint256,uint128,uint256,uint256)", "collect": "Collect(uint256,address,uint256,uint256)",
    "stake": "Deposit(address,address,uint256,uint128)", "unstake": "Withdraw(address,address,uint256,uint128)",
    "claim": "EmissionsClaimed(address,uint256,address,uint256)", "defer": "EmissionsDeferred(address,uint256,uint256)"}.items()}
KIND = {v: k for k, v in SIG.items()}
Row = dict[str, Any]


class Stop(SystemExit):
    pass


class Node:
    """Uma consulta por vez, com teto e memória em disco. Bloqueio encerra tudo; falha comum tem até 3 tentativas."""

    def __init__(self, root: Path, part: str):
        root.mkdir(parents=True, exist_ok=True)
        self.root, self.part, self.next = root, part, 0.0
        self.log, self.stop, self.store = root / "calls.txt", root / "BLOQUEIO.txt", root / "raw.jsonl"
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        self.total, self.mine = len(lines), sum(x.split()[1] == part for x in lines)
        self.seen: dict[str, Any] = {}
        if self.store.exists():
            for line in self.store.read_text().splitlines():
                k, v = json.loads(line)
                self.seen[k] = v

    def halt(self, why: str) -> None:
        self.stop.write_text(why + "\n")
        raise Stop("PAROU: " + why)

    def http(self, url: str, body: Any, label: str) -> Any:
        if self.stop.exists():
            raise Stop("PAROU antes: " + self.stop.read_text())
        if self.total >= TOTAL or self.mine >= CAPS[self.part]:
            raise Stop(f"PAROU: teto de consultas em {self.part}")
        self.total, self.mine = self.total + 1, self.mine + 1
        time.sleep(max(0.0, self.next - time.time()))
        self.next = time.time() + 1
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
        with self.store.open("a") as f:
            f.write(json.dumps([key, value]) + "\n")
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

    def many(self, calls: list[tuple[str, str, tuple[int | str, ...]]], block: int | str = "latest") -> list[bytes | None]:
        out: list[bytes | None] = []
        tag = hex(block) if isinstance(block, int) else block
        for i in range(0, len(calls), 400):
            got = self.rpc("eth_call", [{"to": MULTICALL, "data": "0x" + bundle(calls[i:i + 400]).hex()}, tag])
            out += unbundle(bytes.fromhex(got[2:])) if got else [None] * len(calls[i:i + 400])
        return out

    def logs(self, first: int, last: int, topics: list[Any], address: str | None = None) -> list[Row] | None:
        got = self.rpc("eth_getLogs", [{"fromBlock": hex(first), "toBlock": hex(last), "topics": topics} | ({"address": address} if address else {})])
        if got is None and last - first >= 1000 and self.error != "sem resposta":      # trecho recusado: tenta as metades
            half = (first + last) // 2
            parts = [self.logs(first, half, topics, address), self.logs(half + 1, last, topics, address)]
            return None if None in parts else parts[0] + parts[1]
        return None if got is None else [{"block": int(x["blockNumber"], 16), "index": int(x["logIndex"], 16), "tx": x["transactionHash"], "address": x["address"].lower(),
                                          "kind": KIND.get(x["topics"][0]), "topics": x["topics"], "data": bytes.fromhex(x["data"][2:])} for x in got]


def topic(v: int | str) -> str:
    return "0x" + (int(v, 16) if isinstance(v, str) else v).to_bytes(32, "big").hex()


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
        self.sqrt: dict[tuple[int, str], float] = {}

    def load(self, block: int, pools: Iterable[str]) -> None:
        need = sorted({*pools, *self.refs.values()})
        for p, b in zip(need, self.n.many([(p, "slot0()", ()) for p in need], block)):
            if b and num(b, 0):
                self.sqrt[block, p] = num(b, 0) / am.Q96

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


def describe(n: Node, gauges: list[str], block: int) -> tuple[Row, Row]:
    """Pools legítimos por trás dos gauges, e os tokens deles."""
    pools = [addr(b) if b else ZERO for b in n.many([(g, "pool()", ()) for g in gauges], block)]
    sigs = ("token0()", "token1()", "gauge()", "tickSpacing()")
    got = n.many([(p, s, ()) for p in pools for s in sigs] + [(FACTORY, "isPool(address)", (p,)) for p in pools], block)
    out = {}
    for i, (g, p) in enumerate(zip(gauges, pools)):
        r, real = got[4 * i:4 * i + 4], got[4 * len(pools) + i]
        if all(r) and real and num(real, 0) and addr(r[2]) == g:
            out[p] = {"gauge": g, "token0": addr(r[0]), "token1": addr(r[1]), "spacing": signed(r[3], 0)}
    tokens = sorted({p[k] for p in out.values() for k in ("token0", "token1")} | {*REFS, USDC})
    got = n.many([(t, "decimals()", ()) for t in tokens] + [(t, "symbol()", ()) for t in tokens], block)
    return out, {t: {"decimals": num(got[i], 0), "symbol": string(got[len(tokens) + i])} for i, t in enumerate(tokens) if got[i]}


def group(pool: Row, tokens: Row, stocks: set[str], passed: set[str]) -> str | None:
    pair = {pool["token0"], pool["token1"]}
    if not pair & ({*REFS} | STABLE) or not pair <= set(tokens):
        return None
    if pair & stocks:
        return "ações" if pair & stocks <= passed else None
    return "criptos" if volatile([tokens[t]["symbol"] for t in pair]) else None


def event(x: Row) -> Row:
    k, d = x["kind"], x["data"]
    out = {"block": x["block"], "index": x["index"], "tx": x["tx"], "kind": k}
    if k in ("in", "out"):
        out |= {"id": int(x["topics"][1], 16), "liquidity": num(d, 0), "a0": num(d, 1), "a1": num(d, 2)}
        return out | ({"low": signed(d, 3), "high": signed(d, 4)} if k == "in" else {})
    if k == "collect":
        return out | {"id": int(x["topics"][1], 16), "a0": num(d, 1), "a1": num(d, 2)}
    if k in ("stake", "unstake"):
        return out | {"id": int(x["topics"][3], 16), "caller": addr(bytes.fromhex(x["topics"][1][2:])), "owner": addr(bytes.fromhex(x["topics"][2][2:])), "gauge": x["address"]}
    return out | {"kind": "aero", "id": int(x["topics"][2], 16), "amount": num(d, 0) / 1e18, "gauge": x["address"]}


FILTERS = (([SIG["in"], SIG["out"], SIG["collect"]], 1, NPM), ([SIG["claim"], SIG["defer"]], 2, None), ([SIG["stake"], SIG["unstake"]], 3, None))


def follow(n: Node, ids: list[int], first: int, last: int, filters: Iterable[int] = (0, 1, 2)) -> list[Row] | None:
    """Tudo que aconteceu com esses NFTs num trecho de blocos."""
    out: list[Row] = []
    for k in filters:
        sigs, at, where = FILTERS[k]
        got = n.logs(first, last, [sigs, *[None] * (at - 1), [topic(i) for i in ids]], where)
        if got is None:
            return None
        out += [event(x) for x in got]
    return out


def minted(n: Node, first: int, last: int) -> list[tuple[int, int]] | None:
    got = n.logs(first, last, [SIG["mint"], topic(0)], NPM)
    return None if got is None else [(int(x["topics"][3], 16), x["block"]) for x in got]


def first_id(n: Node, block: int) -> tuple[int, int]:
    for k in range(5):
        got = minted(n, block + 100 * k, block + 100 * k + 99)
        if got:
            return min(got)
    raise Stop("PAROU: nenhuma criação de posição em 500 blocos")


# --- Piloto ---
def matches(receipt: Row) -> bool:
    """O AERO dos eventos aparece como transferência de mesmo valor, por gauge e destino."""
    claims: dict[tuple[str, str], int] = {}
    sent = []
    for x in receipt["logs"]:
        t, d = x["topics"], bytes.fromhex(x["data"][2:])
        if t and t[0] == SIG["claim"]:
            key = (x["address"].lower(), t[3])
            claims[key] = claims.get(key, 0) + num(d, 0)
        elif t and t[0] == SIG["mint"] and x["address"].lower() == AERO:
            sent.append((t[2], num(d, 0)))
    return bool(claims) and all((to, v) in sent for (_, to), v in claims.items())


def probe(n: Node, first: int, last: int, k: int, ids: list[int]) -> bool:
    """O nó aceita este tamanho de trecho, sem dividir?"""
    sigs, at, where = FILTERS[k]
    return n.rpc("eth_getLogs", [{"fromBlock": hex(first), "toBlock": hex(last), "topics": [sigs, *[None] * (at - 1), [topic(i) for i in ids]]} | ({"address": where} if where else {})]) is not None


def pilot(n: Node, zero: Row) -> Row:
    drift = set_clock(n)
    out: Row = {"clock": CLOCK, "drift_seconds": drift}
    if max(map(abs, drift)) > 2:
        return out | {"fails": ["relógio dos blocos"]}
    lo, hi, end = block_at(START), block_at(STOP), block_at(STOP + MONTH)
    dates = [block_at(START + (STOP + MONTH - 60 - START) * k / 5) for k in range(6)]
    refs = references(n, lo)
    archive = [all(n.many([(p, "slot0()", ()) for p in refs.values()], b)) for b in dates]
    out |= {"refs": refs, "archive": archive}
    if len(refs) < 3 or not all(archive):
        return out | {"fails": ["estado antigo"], "node_error": getattr(n, "error", None)}
    a, b = first_id(n, lo)[0], first_id(n, hi)[0]
    rng, windows, found, drawn = random.Random(SEED + 1), [], 0, 0
    for w in [lo] + sorted(rng.sample(range(later(lo, DAY), hi - 3000), 7)):
        got = minted(n, w, w + 1799 if w == lo else later(w, 600)) or []
        ids = {i for i, _ in got}
        if ids:
            pick = rng.sample(range(min(ids), max(ids) + 1), min(6, max(ids) - min(ids) + 1))
            drawn, found = drawn + len(pick), found + sum(i in ids for i in pick)
        windows.append(sorted(got))
    many = sorted(rng.sample(range(a, b), min(800, b - a)))
    step = next((s for s in STEPS if probe(n, lo, lo + s - 1, 0, many) and probe(n, end - s, end - 1, 1, many)), 0)
    out |= {"first_id": a, "last_id": b, "drawn": drawn, "found": found, "step": step}
    if not step:
        return out | {"fails": ["busca de eventos"], "node_error": n.error}
    stakes, birth = [], {i: bl for w in windows for i, bl in w}
    for w in windows:
        if w:
            stakes += follow(n, [i for i, _ in w][:1000], w[0][1], later(w[-1][1], HOUR), (2,)) or []
    staked = {e["id"]: e for e in sorted(stakes, key=lambda e: -e["block"]) if e["kind"] == "stake" and e["block"] <= later(birth[e["id"]], HOUR)}
    pools, tokens = describe(n, sorted({e["gauge"] for e in staked.values()}), hi)
    by_gauge = {p["gauge"]: p for p in pools.values()}
    stocks, passed = official(n), cleared(n, zero, tokens)
    kind = {i: group(by_gauge[e["gauge"]], tokens, stocks, passed) for i, e in staked.items() if e["gauge"] in by_gauge}
    share = {g: sum(k == g for k in kind.values()) / max(1, len(birth)) for g in ("ações", "criptos")}
    ids = [i for i, _ in windows[0] if kind.get(i)][:200]
    week, trail = later(lo, 7 * DAY), []
    for k in range(lo, week, step):
        trail += follow(n, ids, k, min(k + step, week) - 1, (0, 1)) or []
    net = {i: sum(((e["kind"] == "in") - (e["kind"] == "out")) * e["liquidity"] for e in trail if e["id"] == i and e["kind"] in ("in", "out")) for i in ids}
    held = n.many([(NPM, "positions(uint256)", (i,)) for i in ids[:20]], week - 1)
    out["liquidity_ok"] = sum((num(b, 7) if b else 0) == net[i] for i, b in zip(ids[:20], held))
    claims = list(dict.fromkeys(e["tx"] for e in trail if e["kind"] == "aero"))[:10]
    out["claims_ok"] = sum(matches(r) for r in (n.rpc("eth_getTransactionReceipt", [t]) for t in claims) if r)
    px, near = Prices(n, refs, pools, tokens), []
    for b in dates[:5]:
        px.load(b, [])
        got = (n.http(f"{COINS}/{int(when(b))}/base:{AERO},base:{WETH}", None, "preço") or {}).get("coins", {})
        near += [abs(px.ref(b, t) / got[f"base:{t}"]["price"] - 1) if f"base:{t}" in got else 9 for t in (AERO, WETH)]
    out["price_gap"] = [round(x, 5) for x in near]
    early = later(lo, 2 * DAY)

    def each(key: str) -> float:                              # 7 dias vistos, mais 23 no ritmo dos dias 3 a 7
        every, start = {(e["id"], e[key]) for e in trail}, {(e["id"], e[key]) for e in trail if e["block"] < early}
        return (len(every) + (len(every) - len(start)) * 23 / 5) / max(1, len(ids))

    out |= {"windows_minted": len(birth), "staked": len(staked), "share": share, "followed": len(ids), "blocks_each": each("block"), "txs_each": each("tx")}
    return out | plan(out, n.total)


def plan(p: Row, used: int) -> Row:
    """Quantas posições cabem no teto, e as reprovações do piloto."""
    lo = block_at(START)
    fixed = 2 * -(-(block_at(STOP + HOUR) - lo) // p["step"]) + 2 * -(-(block_at(STOP + MONTH) - lo) // p["step"]) + 900
    room = TOTAL - used - fixed
    each = 4 + p["blocks_each"] + p["txs_each"]             # mais fim do prazo, saldo final e dono
    groups = [g for g, s in p["share"].items() if s > 0]
    size = min(SIZE, int(room * .9 / each / max(1, len(groups)))) if groups else 0
    ids = p["last_id"] - p["first_id"]
    draw = {g: size * 3 / p["share"][g] for g in groups}
    fails = [w for w, bad in {"sorteio": p["drawn"] < 40 or p["found"] < .95 * p["drawn"], "liquidez": p["liquidity_ok"] < 20, "AERO": p["claims_ok"] < 10,
                              "preço": max(p["price_gap"], default=9) > .01, "projeção": size < am.MIN_POSITIONS or any(am.MIN_POSITIONS > .8 * p["share"][g] * ids for g in groups)}.items() if bad]
    return {"fixed_calls": fixed, "calls_each": each, "per_group": size, "draw": min(ids, int(max(draw.values(), default=0))), "fails": fails}


# --- Coleta ---
def openings(n: Node, ids: list[int], step: int) -> tuple[dict[int, Row], dict[int, Row]]:
    """Criação e primeira entrada no gauge. Os números crescem com o tempo, então cada trecho só procura os próximos."""
    order, birth, stake, done = sorted(ids), {}, {}, 0
    finish_at = block_at(STOP + HOUR)
    for k in range(block_at(START), finish_at, step):
        last = min(k + step, finish_at) - 1
        while done < len(order):
            part = order[done:done + 800]
            got = follow(n, part, k, last, (0,))
            if got is None:
                raise Stop("PAROU: trecho de criação sem resposta")
            for e in sorted(got, key=lambda e: (e["block"], e["index"])):
                if e["kind"] == "in":
                    birth.setdefault(e["id"], e)
            new = bisect.bisect_right(order, max((i for i in part if i in birth), default=-1))
            full, done = new >= done + 800, max(done, new)
            if not full:
                break
        near = [i for i in order[max(0, done - 3000):done] if birth.get(i, {"block": 0})["block"] >= later(k, -HOUR)]
        for j in range(0, len(near), 800):
            got = follow(n, near[j:j + 800], k, last, (2,))
            if got is None:
                raise Stop("PAROU: trecho de gauge sem resposta")
            for e in sorted(got, key=lambda e: (e["block"], e["index"])):
                if e["kind"] == "stake" and e["block"] <= later(birth[e["id"]]["block"], HOUR):
                    stake.setdefault(e["id"], e)
    return birth, stake


def closing(n: Node, pos: Row, end: int, pool: str, sqrt: float) -> Row | None:
    """O que resta no NFT ao fim do prazo: tokens, taxas devidas e AERO acumulado."""
    i, g, o = pos["id"], pos["gauge"], pos["owner"]
    p, owner, earned, late = n.many([(NPM, "positions(uint256)", (i,)), (NPM, "ownerOf(uint256)", (i,)), (g, "earned(address,uint256[])", (o, 64, 1, i)), (g, "deferredEmissions(address)", (o,))], end)
    if p is None:
        return {"block": end, "a0": 0.0, "a1": 0.0, "aero": 0.0} if pos["liquidity"] == 0 else None
    if num(p, 7) != pos["liquidity"]:
        return None
    a0, a1 = am.amounts(num(p, 7), signed(p, 5), signed(p, 6), sqrt)
    owed = (num(p, 10), num(p, 11))
    if owner and addr(owner) != g and num(p, 7):                # fora do gauge: simula o saque das taxas
        most = 2 ** 128 - 1
        got = n.rpc("eth_call", [{"from": addr(owner), "to": NPM, "data": "0x" + data("collect((uint256,address,uint128,uint128))", (i, addr(owner), most, most)).hex()}, hex(end)])
        if not got:
            return None
        owed = (num(bytes.fromhex(got[2:]), 0), num(bytes.fromhex(got[2:]), 1))
    return {"block": end, "a0": a0 + owed[0], "a1": a1 + owed[1], "aero": max(0, num(earned, 0) - num(late, 0)) / 1e18 if earned and late else 0.0}


def main_run(n: Node, zero: Row, trial: Row) -> None:
    step, limit = trial["step"], trial["per_group"]
    order = random.Random(SEED).sample(range(trial["first_id"], trial["last_id"]), trial["draw"])
    birth, stake = openings(n, order, step)
    lo, hi = block_at(START), block_at(STOP)
    pools, tokens = describe(n, sorted({e["gauge"] for e in stake.values()}), hi)
    by_gauge = {p["gauge"]: a for a, p in pools.items()}
    stocks = official(n)
    passed = cleared(n, zero, tokens)
    px, chosen, count, small, blind = Prices(n, trial["refs"], pools, tokens), {}, {"ações": 0, "criptos": 0}, 0, 0
    for i in order:
        if i not in stake or stake[i]["gauge"] not in by_gauge or birth[i]["block"] >= hi:
            continue
        pool = by_gauge[stake[i]["gauge"]]
        g = group(pools[pool], tokens, stocks, passed)
        if g is None or count[g] >= limit:
            continue
        b = birth[i]
        px.load(b["block"], [pool])
        try:
            v = px.value(pool, b["block"], b["a0"], b["a1"])
        except KeyError:
            blind += 1
            continue
        if v < MIN_USD:
            small += 1
            continue
        count[g] += 1
        chosen[i] = {"id": i, "group": g, "pool": pool, "gauge": stake[i]["gauge"], "owner": stake[i]["owner"], "by_other": stake[i]["caller"] != stake[i]["owner"],
                     "low": b["low"], "high": b["high"], "birth": b["block"], "end": later(b["block"], MONTH), "usd": v, "events": []}
    print(json.dumps({"sorteadas": len(order), "criadas": len(birth), "no gauge": len(stake), "escolhidas": count, "pequenas": small, "sem preço": blind}, ensure_ascii=False), flush=True)
    stop = block_at(STOP + MONTH) + 1
    for k in range(lo, stop, step):
        last = min(k + step, stop) - 1
        live = [i for i, p in chosen.items() if p["birth"] <= last and p["end"] >= k]
        for j in range(0, len(live), 1000):
            got = follow(n, live[j:j + 1000], k, last, (0, 1))
            if got is None:
                raise Stop("PAROU: trecho de acompanhamento sem resposta")
            for e in got:
                if e["block"] <= chosen[e["id"]]["end"] and e.get("gauge", chosen[e["id"]]["gauge"]) == chosen[e["id"]]["gauge"]:
                    chosen[e["id"]]["events"].append(e)
    (n.root / "positions.json.gz").write_bytes(gzip.compress(json.dumps({"positions": list(chosen.values()), "pools": pools, "tokens": tokens, "refs": trial["refs"],
        "counts": {"drawn": len(order), "born": len(birth), "staked": len(stake), "small": small, "blind": blind}}).encode()))
    wanted: dict[int, set[str]] = {}
    for p in chosen.values():
        for b in [e["block"] for e in p["events"] if e["kind"] in ("in", "out", "collect", "aero")] + [p["end"]]:
            wanted.setdefault(b, set()).add(p["pool"])
    print("blocos com preço a ler:", len(wanted), flush=True)
    for b in sorted(wanted):
        px.load(b, wanted[b])
    for p in chosen.values():
        finish(n, p, px)
    owners = sorted({p["owner"] for p in chosen.values()})
    n.many([(o, s, ()) for o in owners for s in ("getThreshold()", "entryPoint()")], hi)
    for o in owners:
        n.rpc("eth_getCode", [o, hex(hi)])
    weekend(n, list(chosen.values()), px)
    txs = sorted({e["tx"] for p in chosen.values() for e in p["events"]})
    random.Random(SEED).shuffle(txs)
    room = TOTAL - n.total - 50
    print("transações:", len(txs), "cabem:", room, flush=True)
    for t in txs[:room]:
        n.rpc("eth_getTransactionReceipt", [t])


def finish(n: Node, p: Row, px: Prices) -> Row | None:
    end = p["end"]
    liquidity = sum((e["kind"] == "in") * e.get("liquidity", 0) - (e["kind"] == "out") * e.get("liquidity", 0) for e in p["events"])
    if (end, p["pool"]) not in px.sqrt:
        return None
    return closing(n, p | {"liquidity": liquidity}, end, p["pool"], px.sqrt[end, p["pool"]])


# --- Fim de semana (diagnóstico) ---
FRIDAYS = [1793390400 + 7 * DAY * k for k in range(8)]       # de 30/10 a 18/12; 16h em Nova York no horário de verão


def sessions() -> list[tuple[int, int]]:
    """(sexta no fechamento, segunda 10h30) em Nova York. Depois de 01/11 o horário atrasa 1 hora; em 27/11 fechou às 13h."""
    out = []
    for f in FRIDAYS:
        close = f + (0 if f == FRIDAYS[0] else 3600)
        monday = FRIDAYS[0] + (f - FRIDAYS[0]) + 3600 + int(66.5 * 3600)
        out.append((close - (3 * 3600 if f == FRIDAYS[4] else 0), monday))
    return out


def weekend(n: Node, positions: list[Row], px: Prices) -> Row:
    """Ganho contra segurar em cada trecho, para posições de ações sem mudança de liquidez no trecho."""
    marks = [t for pair in sessions() for t in pair]
    out = {"fim de semana": [0.0, 0.0, 0], "semana": [0.0, 0.0, 0]}
    stocks = [p for p in positions if p["group"] == "ações"]
    state: dict[tuple[int, int], tuple[Any, Any]] = {}
    for t in marks:
        b = block_at(t)
        live = [p for p in stocks if p["birth"] < b < p["end"]]
        if not live:
            continue
        for j in range(0, len(live), 130):
            part = live[j:j + 130]
            got = n.many([c for p in part for c in ((NPM, "positions(uint256)", (p["id"],)), (p["gauge"], "earned(address,uint256[])", (p["owner"], 64, 1, p["id"])), (p["gauge"], "deferredEmissions(address)", (p["owner"],)))], b)
            for i, p in enumerate(part):
                pos, earned, late = got[3 * i:3 * i + 3]
                state[p["id"], t] = (pos, (num(earned, 0) - num(late, 0)) / 1e18 if earned and late else None)
        for j in range(0, len({p["pool"] for p in live}), 300):
            px.load(b, sorted({p["pool"] for p in live})[j:j + 300])
    for k, (t0, t1) in enumerate(zip(marks, marks[1:])):
        b0, b1, name = block_at(t0), block_at(t1), "semana" if k % 2 else "fim de semana"
        for p in stocks:
            (p0, e0), (p1, e1) = state.get((p["id"], t0), (None, None)), state.get((p["id"], t1), (None, None))
            inside = [e for e in p["events"] if b0 < e["block"] <= b1]
            if p0 is None or p1 is None or e0 is None or e1 is None or not num(p0, 7) or any(e["kind"] in ("in", "out", "stake", "unstake") for e in inside):
                continue
            try:
                q0, q1 = (am.amounts(num(p0, 7), signed(p0, 5), signed(p0, 6), px.sqrt[b, p["pool"]]) for b in (b0, b1))
                gain = px.value(p["pool"], b1, *q1) - px.value(p["pool"], b1, *q0) + (e1 - e0 + sum(e["amount"] for e in inside if e["kind"] == "aero")) * px.ref(b1, AERO)
                size = px.value(p["pool"], b0, *q0)
            except KeyError:
                continue
            out[name] = [out[name][0] + gain, out[name][1] + size * (t1 - t0) / DAY, out[name][2] + 1]
    return {k: {"gain": g, "per_day": g / d if d else None, "usd_days": d, "pieces": c} for k, (g, d, c) in out.items()}


# --- Relatório, sem rede ---
class Offline(Node):
    def http(self, url: str, body: Any, label: str) -> Any:
        self.missing = getattr(self, "missing", 0) + 1
        return {"error": {"message": "não coletado"}}


def owner_kind(code: str | None, wallet: bool, by_other: bool) -> str:
    if code is None:
        return "não lido"
    if code in ("0x", "") or code.startswith("0xef0100"):
        return "ALM ou outro contrato" if by_other else "carteira comum"
    return "carteira-contrato" if wallet and not by_other else "ALM ou outro contrato"


def fee(receipt: Row) -> tuple[float, int]:
    """Custo em ETH e quantos NFTs a transação tocou."""
    paid = int(receipt["gasUsed"], 16) * int(receipt["effectiveGasPrice"], 16) + int(receipt.get("l1Fee") or "0x0", 16)
    ids = {x["topics"][1] for x in receipt["logs"] if x["address"].lower() == NPM and x["topics"] and KIND.get(x["topics"][0]) in ("in", "out", "collect")}
    return paid / 1e18, max(1, len(ids))


def report(root: Path) -> Row:
    n, d = Offline(root, "main"), json.loads(gzip.decompress((root / "positions.json.gz").read_bytes()))
    px, hi = Prices(n, d["refs"], d["pools"], d["tokens"]), block_at(STOP)
    wanted: dict[int, set[str]] = {}
    for p in d["positions"]:
        for b in [e["block"] for e in p["events"] if e["kind"] in ("in", "out", "collect", "aero")] + [p["end"]]:
            wanted.setdefault(b, set()).add(p["pool"])
        px.load(p["birth"], [p["pool"]])
    for b, ps in wanted.items():
        px.load(b, ps)
    owners = sorted({p["owner"] for p in d["positions"]})
    shape = n.many([(o, s, ()) for o in owners for s in ("getThreshold()", "entryPoint()")], hi)
    wallet = {o: bool(shape[2 * i] or shape[2 * i + 1]) for i, o in enumerate(owners)}
    code = {o: n.rpc("eth_getCode", [o, hex(hi)]) for o in owners}
    receipts = {t: r for t in {e["tx"] for p in d["positions"] for e in p["events"]} if (r := n.rpc("eth_getTransactionReceipt", [t]))}
    costs = {t: fee(r)[0] / fee(r)[1] for t, r in receipts.items()}
    typical = sum(costs.values()) / max(1, len(costs))
    rows, failed = [], {"ações": 0, "criptos": 0}
    for p in d["positions"]:
        try:
            end = finish(n, p, px)
            if end is None:
                raise KeyError("fim")
            gas = sum(costs.get(t, typical) for t in {e["tx"] for e in p["events"]}) * px.ref(p["birth"], WETH)
            r = am.account(p["events"], end, lambda b, x, y: px.value(p["pool"], b, x, y), lambda b: px.ref(b, AERO), when, gas)
        except KeyError:
            failed[p["group"]] += 1
            continue
        pair = {d["pools"][p["pool"]][k] for k in ("token0", "token1")}
        left = [e["block"] for e in p["events"] if e["kind"] == "out"]
        rows.append(r | {k: p[k] for k in ("id", "group", "pool", "owner")} | {"type": owner_kind(code[p["owner"]], wallet[p["owner"]], p["by_other"]), "with_aero": AERO in pair,
                    "name": "/".join(d["tokens"][d["pools"][p["pool"]][k]]["symbol"] for k in ("token0", "token1")), "width": 1.0001 ** (p["high"] - p["low"]) - 1,
                    "days": (when(max(left)) - when(p["birth"])) / DAY if left and end["a0"] + end["a1"] == 0 else 30.0})
    out: Row = {"counts": d["counts"], "gas_read": [len(costs), len({e["tx"] for p in d["positions"] for e in p["events"]})], "groups": {}, "weekend": weekend(n, d["positions"], px)}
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
            "by_type": {k: part([r for r in rows if r["type"] == k]) for k in sorted({r["type"] for r in rows})}, "with_aero": part([r for r in rows if r["with_aero"]]), "without_aero": part([r for r in rows if not r["with_aero"]]),
            "by_days": {k: part([r for r in rows if a <= r["days"] < b]) for k, a, b in (("<1", 0, 1), ("1-7", 1, 7), ("7-30", 7, 30), ("30", 30, 99))},
            "by_width": {k: part([r for r in rows if a <= r["width"] < b]) for k, a, b in (("<5%", 0, .05), ("5-20%", .05, .2), (">20%", .2, 1e99))}, "pairs": {k: part([r for r in rows if r["name"] == k]) for k in names[:15]}}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    if mode in ("main", "report"):
        CLOCK[:] = [tuple(x) for x in json.loads((root / "pilot.json").read_text())["clock"]]
    if mode == "report":
        out = report(root)
    else:
        n = Node(root, mode)
        if mode == "stage0":
            saved = json.loads(gzip.decompress((root.parent / "2026-12-30-primos-meteora/raw/yields.json.gz").read_bytes()))["data"]
            out = stage0(n, sorted((p for p in saved if p["project"] == "aero-slipstream" and p["chain"] == "Base" and p.get("apyReward")), key=lambda p: -p["tvlUsd"] * p["apyReward"]))
        else:
            zero = json.loads((root / "stage0.json").read_text())
            if mode == "pilot":
                out = pilot(n, zero)
            else:
                trial = json.loads((root / "pilot.json").read_text())
                if trial["fails"]:
                    raise Stop("PAROU: o piloto não passou")
                main_run(n, zero, trial)
                return
    (root / f"{mode}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
