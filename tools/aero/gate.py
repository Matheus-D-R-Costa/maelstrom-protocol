"""Gestor de alocação na Aero: Etapas 0, 1 e piloto da 2 (D-049). Só leitura pública, sem conta nem chave.

Uso: python3 -m tools.aero.gate stage0|stage1|pilot PASTA_DE_SAIDA [CLONE_DO_CODIGO]
Cada etapa exige SEGUE na anterior. O piloto não calcula margem: só diz se o passado é reconstruível e quanto custaria.
Plano: maelstrom-docs/plans/2026-12-30-aero-gestor-de-alocacao.md
"""
from __future__ import annotations

import gzip
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

from Crypto.Hash import keccak

START, DAY = 1793577600, 86400          # 02/11/2026 00:00 UTC, segunda-feira
WEEKS, WINDOWS = 8, 28                  # até 28/12 00:00 UTC
WEEKLY = 200_000 * 12 / 52              # US$ 20 mil por mês com 10% de taxa
SHARE, DIFFER, COVER, FRESH, BATCH = .05, .20, .90, 12 * 3600, 500
CAPS = {"stage0": 60, "stage1": 40, "pilot": 200, "stage2": 2900}
MULTICALL = "0xcA11bde05977b3631167028862bE2a173976CA11"
LEAF = "0x382409fad8503FbCdbB27A4211551fa03e884078"
VOTER, ESCROW = "0x49d7d4f17Ec56Ef8fA04E464AF5D1A4942CC31e6", "0xBF7977E1521e9a3032bf7243Ee4712f311f13915"
RELAYS = "0x0dfBE7b949EAE4b826E33146F1df4C0c60c78f99"
CORE = {VOTER: "voter/Voter.sol", ESCROW: "core/VotingEscrow.sol", LEAF: "voter/LeafVoter.sol"}
CHAINS = {  # nome na DefiLlama: (número, RPC público, FactoryRegistry)
    "base": (8453, "https://mainnet.base.org", "0x7b2A2c12dC5Ea2a31455952a05031C3E4BB28F3E"),
    "optimism": (10, "https://mainnet.optimism.io", "0xb6F9705A631CC1C0E8570FFde48882C95E2Df408"),
    "arbitrum": (42161, "https://arb1.arbitrum.io/rpc", "0x9E635b2c689fC52201DF7eF1C9FA607c2F58f666"),
    "ethereum": (1, "https://ethereum-rpc.publicnode.com", "0xdd1705e23762F4D6e44D8C31BD8Ea80c54612239"),
    "ink": (57073, "https://rpc-gel.inkonchain.com", "0xdd1705e23762F4D6e44D8C31BD8Ea80c54612239"),
    "robinhood": (4663, "https://rpc.mainnet.chain.robinhood.com", "0xdd1705e23762F4D6e44D8C31BD8Ea80c54612239"),
    "arc": (5042, "https://rpc.mainnet.arc.io", "0xCe44907DC45D3BFa3f5f6035B0e6E8B22D780A42"),
    "elysium": (99901, "https://rpc.elysium.kinetiq.xyz", "0xdd1705e23762F4D6e44D8C31BD8Ea80c54612239"),
}
NEW, OLD = ("aero-v2", "aero-lite"), ("aerodrome", "aerodrome-slipstream", "velodrome-v2", "velodrome-slipstream")
LLAMA, COINS = "https://api.llama.fi", "https://coins.llama.fi/prices/historical"
OLD_AERO = "base:0x940181a94a35a4569e4529a3cdfb74e38fd98631"
AERO = {"0x3f5bf3edac59d650d8fdf9657a71f2f904a3a4ee", "0x6cdda0e730744dc6ff67654b35350adad05ecee7",
        "0xbdeaea5205d16f34cb40038052d91235d87b4c54", "0x436a085b2751cb87db270ffa66f8d698f87bec82",
        "0x9e148c5716b5aadcfd3b71ceae9ee7a9e22c29e2", "0x20077cc0d5e385a0fe9c91bbc7dc744f51559307"}
Row = dict[str, Any]
Call = tuple[str, str, tuple[int | str, ...]]


# --- Codificação ---
def digest(text: str) -> bytes:
    return keccak.new(digest_bits=256, data=text.encode()).digest()


def word(v: int | str) -> bytes:
    return (int(v, 16) if isinstance(v, str) else v).to_bytes(32, "big")


def data(sig: str, args: tuple[int | str, ...] = ()) -> bytes:
    """Chamada com argumentos de tamanho fixo (números, endereços, bytes32)."""
    return digest(sig)[:4] + b"".join(map(word, args))


def bundle(calls: list[Call]) -> bytes:
    """Multicall3.aggregate3, aceitando falha individual."""
    heads, tails, at = [], [], 32 * len(calls)
    for to, sig, args in calls:
        d = data(sig, args)
        body = word(to) + word(1) + word(96) + word(len(d)) + d + b"\0" * (-len(d) % 32)
        heads.append(word(at))
        tails.append(body)
        at += len(body)
    return digest("aggregate3((address,bool,bytes)[])")[:4] + word(32) + word(len(calls)) + b"".join(heads + tails)


def num(b: bytes, i: int) -> int:
    return int.from_bytes(b[32 * i:32 * i + 32], "big")


def unbundle(b: bytes) -> list[bytes | None]:
    """Resposta de cada chamada; None se falhou ou veio vazia."""
    out: list[bytes | None] = []
    for k in range(num(b, 1)):
        at = 64 + num(b, 2 + k)
        n = int.from_bytes(b[at + 64:at + 96], "big")
        out.append(b[at + 96:at + 96 + n] if b[at + 31] and n else None)
    return out


def addr(b: bytes, i: int = 0) -> str:
    return "0x" + b[32 * i + 12:32 * i + 32].hex()


def addrs(b: bytes | None) -> list[str]:
    return [addr(b, 2 + k) for k in range(num(b, 1))] if b else []


def text(b: bytes, base: int, i: int) -> str:
    at = base + int.from_bytes(b[base + 32 * i:base + 32 * i + 32], "big")
    return b[at + 32:at + 32 + int.from_bytes(b[at:at + 32], "big")].decode(errors="replace")


# --- Consultas ---
class Blocked(SystemExit):
    pass


class Client:
    """Uma consulta por vez, com teto por etapa. Qualquer bloqueio encerra tudo."""

    def __init__(self, root: Path, part: str):
        self.log, self.part, self.next = root / "calls.txt", part, 0.0
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        if any(x.split()[2] in ("401", "403", "429") for x in lines):
            raise Blocked("PAROU: bloqueio anterior registrado")
        self.n = sum(x.split()[1] == part for x in lines)

    def send(self, url: str, body: Any, label: str) -> Any:
        if self.n >= CAPS[self.part]:
            raise Blocked(f"PAROU: teto de {CAPS[self.part]} consultas em {self.part}")
        self.n += 1
        time.sleep(max(0.0, self.next - time.time()))
        self.next = time.time() + .6
        code: Any = "erro"
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
                "Content-Type": "application/json", "Accept-Encoding": "gzip", "User-Agent": "research-client/1"})
            with urllib.request.urlopen(req, timeout=90) as f:
                code, raw = f.status, f.read()
                return json.loads(gzip.decompress(raw) if f.headers.get("Content-Encoding") == "gzip" else raw)
        except urllib.error.HTTPError as e:
            code = e.code
            if code in (401, 403, 429):
                raise Blocked(f"PAROU: HTTP {code} em {label}") from None
            return None
        except (OSError, ValueError):
            return None
        finally:
            with self.log.open("a") as f:
                f.write(f"{int(time.time())} {self.part} {code} {label}\n")

    def call(self, chain: str, to: str, payload: bytes, sender: str | None = None) -> bytes | None:
        """eth_call no bloco atual. None se o nó recusou o pedido."""
        tx = {"to": to, "data": "0x" + payload.hex()} | ({"from": sender} if sender else {})
        r = self.send(CHAINS[chain][1], {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [tx, "latest"]}, f"eth_call {chain}")
        error = (r or {}).get("error") or {}
        if error.get("code") in (-32005, -32016) or "rate limit" in str(error.get("message", "")).lower():
            raise Blocked(f"PAROU: limite do RPC em {chain}")
        got = (r or {}).get("result")
        return bytes.fromhex(got[2:]) if got is not None else None

    def many(self, chain: str, calls: list[Call]) -> list[bytes | None]:
        """Lotes de até 500 leituras. Lote recusado é dividido ao meio, até 25."""
        out: list[bytes | None] = []
        queue = [calls[i:i + BATCH] for i in range(0, len(calls), BATCH)]
        while queue:
            part = queue.pop(0)
            got = self.call(chain, MULTICALL, bundle(part))
            if got:
                out += unbundle(got)
            elif len(part) > 25:
                queue[:0] = [part[:len(part) // 2], part[len(part) // 2:]]
            else:
                raise Blocked(f"PAROU: {chain} recusou um lote de {len(part)} leituras")
        return out

    def ask(self, chain: str, to: str, sig: str, *args: int | str) -> bytes | None:
        return self.many(chain, [(to, sig, args)])[0]


# --- Etapa 0 ---
def same_code(remote: Row, clone: dict[str, str]) -> Row:
    """Compara os arquivos V3 verificados com o repositório público, ignorando espaços."""
    flat = lambda s: "".join(s.split())
    ours = {p.split("V3/src/", 1)[1]: v["content"] for p, v in remote.items() if "V3/src/" in p}
    return {"files": len(ours), "different": sorted(p for p, s in ours.items() if flat(s) != flat(clone.get(p, "")))}


def stage0_verdict(code: dict[str, Row], operator_on: bool, transfers: list[bool]) -> tuple[str, str]:
    checked = all(c["files"] and main not in c["different"] for main, c in code.items())
    if not checked:
        return "INCONCLUSIVO", "código em uso não confirmado"
    if transfers and all(transfers):
        return "SEGUE", "escrow imutável viável" + (" e operador ligado" if operator_on else "; operador desligado")
    if operator_on:
        return "SEGUE", "só o operador"
    return "PARAR", "nem escrow nem operador"


def relay_row(address: str, config: bytes, rakes: bytes, backing: bytes, cap: bytes) -> Row:
    return {"relay": address, "token_id": num(config, 1), "name": text(config, 32, 6), "protocol_fee": num(rakes, 0) / 1e6,
            "allocator_fee": num(rakes, 1) / 1e6, "max_fee": num(cap, 0) / 1e6, "aero": num(backing, 0) / 1e18}


def stage0(c: Client, clone_dir: Path) -> Row:
    src = clone_dir / "V3/src"
    clone = {str(p.relative_to(src)): p.read_text() for p in src.rglob("*.sol")}
    code = {}
    for address, main in CORE.items():
        r = c.send(f"https://sourcify.dev/server/v2/contract/8453/{address}?fields=sources", None, f"sourcify {main}") or {}
        code[main] = same_code(r.get("sources") or {}, clone) | {"match": r.get("match")}
    factories = addrs(c.ask("base", RELAYS, "relayFactories()"))
    lens = c.many("base", [(f, "allRelaysLength()", ()) for f in factories])
    lists = c.many("base", [(f, "allRelays(uint256,uint256)", (0, num(n, 0))) for f, n in zip(factories, lens) if n and num(n, 0)])
    relays = [a for x in lists for a in addrs(x)]
    sigs = ("relayConfig()", "rakes()", "totalBacking()", "MAX_RAKE_PIPS()")
    got = c.many("base", [(r, s, ()) for r in relays for s in sigs]) if relays else []
    rows = [relay_row(r, *got[4 * i:4 * i + 4]) for i, r in enumerate(relays) if all(got[4 * i:4 * i + 4])]  # type: ignore[arg-type]
    role = "0x" + digest("RELAY_DEPLOYER_ROLE").hex()
    basic = c.many("base", [(LEAF, "localVotingEnabled()", ()), (LEAF, "allocationCooldown()", ()), (ESCROW, "totalSupply()", ()),
                            (ESCROW, "supply()", ()), (VOTER, "getRoleMemberCount(bytes32)", (role,))])
    flag, cooldown, count, supply, deployers = [num(x, 0) if x else None for x in basic]
    ids = c.many("base", [(ESCROW, "tokenByIndex(uint256)", ((count or 0) * k // 12,)) for k in range(1, 12)])
    tokens = [num(x, 0) for x in ids if x]
    owners = c.many("base", [(ESCROW, "ownerOf(uint256)", (t,)) for t in tokens])
    people = [(t, addr(o)) for t, o in zip(tokens, owners) if o and addr(o) not in relays][:3]
    # Simulação: o dono passa o NFT a um contrato. Nada é enviado à rede. Sucesso devolve resposta vazia.
    transfers = [c.call("base", ESCROW, data("transferFrom(address,address,uint256)", (o, MULTICALL, t)), o) is not None for t, o in people]
    verdict, why = stage0_verdict(code, bool(flag), transfers)
    return {"verdict": verdict, "why": why, "code": code, "operator_enabled": flag, "cooldown_hours": (cooldown or 0) / 3600,
            "stakes": count, "aero_staked": supply and supply / 1e18, "relay_deployers": deployers, "relays": rows,
            "relays_unread": len(relays) - len(rows), "transfers": transfers}


# --- Renda de um conjunto de pools ---
def gauges(c: Client, chain: str) -> list[Row]:
    """Pools com gauge na rede, seus contratos de renda e tokens."""
    registry = CHAINS[chain][2]
    factories = addrs(c.ask(chain, registry, "gaugeFactories()"))
    found = [g for x in c.many(chain, [(registry, "factoryToGauges(address)", (f,)) for f in factories]) for g in addrs(x)]
    rewards = c.many(chain, [(registry, "gaugeToRewards(address)", (g,)) for g in found])
    rows = [{"gauge": g, "rewards": addr(r)} for g, r in zip(found, rewards) if r and num(r, 0)]
    sigs = ("token0()", "token1()", "globalCheckpointIndex()")
    got = c.many(chain, [(r["rewards"], s, ()) for r in rows for s in sigs])
    for i, r in enumerate(rows):
        a, b, n = got[3 * i:3 * i + 3]
        r |= {"tokens": [addr(a) if a else "", addr(b) if b else ""], "points": num(n, 0) if n else 0}
    return [r for r in rows if r["points"]]


def history(c: Client, chain: str, rows: list[Row], times: list[int]) -> None:
    """Acumulador de taxa por voto, votos e idade do registro em cada instante."""
    pairs = [(r, t) for r in rows for t in times]
    idx = c.many(chain, [(r["rewards"], "getPriorSupplyIndex(uint256)", (t,)) for r, t in pairs])
    sup = c.many(chain, [(r["rewards"], "supplyAt(uint256)", (t,)) for r, t in pairs])
    at = [num(x, 0) if x else 0 for x in idx]
    acc = c.many(chain, [(r["rewards"], "feeRewardPerVotingPowerAt(uint256)", (i,)) for (r, _), i in zip(pairs, at)])
    pts = c.many(chain, [(r["rewards"], "globalRewardPointHistory(uint256)", (i,)) for (r, _), i in zip(pairs, at)])
    for (r, t), i, s, a, p in zip(pairs, at, sup, acc, pts):
        r.setdefault("at", {})[t] = {"votes": num(s, 0) if s and i else 0, "fee": [num(a, 0), num(a, 1)] if a and i else [0, 0],
                                     "age": t - num(p, 2) if p and i else None}


def fees(row: Row, t0: int, t1: int) -> list[float]:
    """Taxas pagas aos votantes entre dois instantes, em unidades de cada token. Usa `exact` se os votos mudaram muito."""
    if (t0, t1) in row.get("exact", {}):
        return row["exact"][t0, t1]
    a, b = row["at"][t0], row["at"][t1]
    votes = (a["votes"] + b["votes"]) / 2 if a["votes"] and b["votes"] else max(a["votes"], b["votes"])
    return [max(0, b["fee"][k] - a["fee"][k]) * votes / 1e24 for k in (0, 1)]


def exact(points: list[tuple[bytes, bytes]]) -> list[float]:
    """Soma registro a registro: o que o acumulador subiu vezes os votos que existiam até ali."""
    signed = lambda x: x - (1 << 256) if x >> 255 else x
    out = [0.0, 0.0]
    for (acc, p), (acc2, p2) in zip(points, points[1:]):
        votes = max(0, signed(num(p, 0)) - signed(num(p, 1)) * (num(p2, 2) - num(p, 2))) + num(p, 3)
        for k in (0, 1):
            out[k] += (num(acc2, k) - num(acc, k)) * votes / 1e24
    return out


def refine(c: Client, chain: str, rows: list[Row], spans: list[tuple[int, int]]) -> int:
    """Conta exata onde os votos mudaram mais de duas vezes no período: com poucos votos no meio, a média explode."""
    todo = []
    for r in rows:
        for a, b in spans:
            low, high = sorted((r["at"][a]["votes"], r["at"][b]["votes"]))
            if high > 2 * low:
                todo.append((r, a, b))
    ends = c.many(chain, [(r["rewards"], "getPriorSupplyIndex(uint256)", (t,)) for r, a, b in todo for t in (a, b)])
    ranges = [range(num(x, 0) if x else 0, (num(y, 0) if y else 0) + 1) for x, y in zip(ends[::2], ends[1::2])]
    got = iter(c.many(chain, [(r["rewards"], sig, (i,)) for (r, _, _), n in zip(todo, ranges) for i in n
                              for sig in ("feeRewardPerVotingPowerAt(uint256)", "globalRewardPointHistory(uint256)")]))
    for (r, a, b), n in zip(todo, ranges):
        r.setdefault("exact", {})[a, b] = exact([(next(got) or b"", next(got) or b"") for _ in n])
    return len(todo)


def streamed(program: bytes, t0: int, t1: int) -> tuple[str, float]:
    """Incentivo pago no período: ritmo por segundo vezes os segundos dentro dele."""
    seconds = max(0, min(t1, num(program, 4)) - max(t0, num(program, 3)))
    return addr(program), num(program, 2) * seconds / 1e18


def prices(c: Client, chain: str, tokens: set[str], ts: int) -> dict[str, tuple[float, int]]:
    """Preço e casas decimais pela DefiLlama. AERO novo usa o preço do antigo, como faz a própria DefiLlama."""
    key = lambda t: OLD_AERO if t in AERO else f"{chain}:{t}"
    keys, coins = sorted({key(t) for t in tokens if t}), {}
    for i in range(0, len(keys), 80):
        coins |= ((c.send(f"{COINS}/{ts}/{','.join(keys[i:i + 80])}?searchWidth=12h", None, f"preços {chain}") or {}).get("coins") or {})
    return {t: (coins[key(t)]["price"], coins[key(t)].get("decimals", 18)) for t in tokens
            if t and key(t) in coins and coins[key(t)].get("confidence", 1) >= .5}


def usd(amounts: list[tuple[str, float]], price: dict[str, tuple[float, int]]) -> float:
    return sum(v / 10 ** price[t][1] * price[t][0] for t, v in amounts if t in price)


# --- Etapa 1 ---
def pick(listing: list[Row], modules: tuple[str, ...]) -> dict[str, str]:
    """Nome na API de cada adaptador, pelo caminho do código que o gera."""
    out = {}
    for p in listing:
        for m in modules:
            if f"/{m}/" in (p.get("methodologyURL") or "") or p.get("module") == m:
                out[m] = p.get("slug") or p["name"].lower().replace(" ", "-")
    return out


def days(summary: Row) -> dict[int, dict[str, float]]:
    """Renda por dia e rede."""
    return {int(t): {n.lower().replace("op mainnet", "optimism").split()[0]: sum(v.values()) for n, v in by.items()}
            for t, by in summary.get("totalDataChartBreakdown") or []}


def weekly(series: list[dict[int, dict[str, float]]], chain: str | None = None) -> tuple[list[float], int]:
    """Oito semanas de segunda a domingo e quantos dias faltam em alguma série."""
    out, missing = [], 0
    for w in range(WEEKS):
        total = 0.0
        for d in range(7):
            t = START + (7 * w + d) * DAY
            missing += any(t not in s for s in series)
            total += sum(v for s in series for n, v in s.get(t, {}).items() if chain in (None, n))
        out.append(total)
    return out, missing


def stage1_verdict(median: float, missing: int, ratio: float | None) -> tuple[str, str]:
    need = WEEKLY / SHARE
    if missing:
        return "INCONCLUSIVO", f"faltam {missing} dias"
    word_ = "SEGUE" if median >= need else "PARAR"
    if ratio is not None and abs(ratio - 1) > DIFFER and (median * ratio >= need) != (median >= need):
        return "INCONCLUSIVO", "as duas fontes levam a vereditos diferentes"
    return word_, "sem conferência on-chain" if ratio is None else "conferido"


def onchain_week(c: Client, chain: str, t0: int) -> Row:
    """Renda de uma semana refeita direto dos contratos, sem usar as quantias da DefiLlama."""
    times = [t0 + d * DAY for d in range(8)]
    rows = gauges(c, chain)
    history(c, chain, rows, times)
    live = [r for r in rows if any(r["at"][t]["votes"] for t in times)]
    paid = [(r["tokens"][k], v) for r in live for a, b in zip(times, times[1:]) for k, v in enumerate(fees(r, a, b))]
    counts = c.many(chain, [(r["rewards"], "incentiveCount()", ()) for r in live])
    calls: list[Call] = [(r["rewards"], "incentive(uint256)", (k,)) for r, n in zip(live, counts) if n for k in range(1, num(n, 0) + 1)]
    bribes = [x for p in c.many(chain, calls) if p for x in [streamed(p, times[0], times[-1])] if x[1]]
    used = {t for t, v in paid + bribes if v}
    price = prices(c, chain, used, t0 + 7 * DAY // 2)
    return {"gauges": len(rows), "with_votes": len(live), "programs": len(calls), "fees": usd(paid, price),
            "incentives": usd(bribes, price), "tokens": len(used), "without_price": len(used - set(price))}


def stage1(c: Client) -> Row:
    flags = "excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true&dataType=dailyHoldersRevenue"
    listing = (c.send(f"{LLAMA}/overview/fees?{flags}", None, "lista") or {}).get("protocols") or []
    names = pick(listing, NEW + OLD)
    if not all(m in names for m in NEW):
        raise Blocked(f"PAROU: adaptador não encontrado; achei {names}")
    series = {m: days(c.send(f"{LLAMA}/summary/fees/{n}?dataType=dailyHoldersRevenue", None, n) or {}) for m, n in names.items()}
    new = [series[m] for m in NEW]
    weeks, missing = weekly(new)
    median = statistics.median(weeks)
    chains = {n: sum(weekly(new, n)[0]) for n in {n for s in new for v in s.values() for n in v}}
    last = START + 7 * (WEEKS - 1) * DAY
    base = weekly(new, "base")[0][-1]
    try:
        check: Row = onchain_week(c, "base", last)
    except Blocked as e:
        if "teto" not in str(e):
            raise
        check = {"stopped": str(e)}
    ratio = (check["fees"] + check["incentives"]) / base if base and "fees" in check else None
    verdict, why = stage1_verdict(median, missing, ratio)
    return {"verdict": verdict, "why": why, "median": median, "need": WEEKLY / SHARE, "weeks": weeks, "missing_days": missing,
            "our_share": WEEKLY / median if median else None, "chains": dict(sorted(chains.items(), key=lambda x: -x[1])),
            "modules": {m: weekly([series[m]])[0] for m in series}, "base_last_week": base, "onchain": check, "ratio": ratio}


# --- Piloto da Etapa 2 ---
def cover(chains: dict[str, float]) -> list[str]:
    """Menor grupo de redes, da maior para a menor, com 90% da renda."""
    total, out, got = sum(chains.values()), [], 0.0
    for n, v in sorted(chains.items(), key=lambda x: -x[1]):
        if got >= COVER * total:
            break
        out.append(n)
        got += v
    return out


def pilot_verdict(fresh: float, traced: float, unread: list[str]) -> tuple[str, str]:
    bad = ([f"redes sem leitura: {', '.join(unread)}"] if unread else []) \
        + ([f"registros recentes em só {fresh:.0%} da renda"] if fresh < COVER else []) \
        + ([f"votos do Autopilot refeitos em {traced:.0%}"] if abs(traced - 1) > 1 - COVER else [])
    return ("NÃO RECONSTRUÍVEL", "; ".join(bad)) if bad else ("RECONSTRUÍVEL", "renda e votos passados lidos")


def pilot(c: Client, one: Row, relays: list[Row]) -> Row:
    need, now = cover(one["chains"]), int(time.time()) - 300
    unread = [n for n in need if n not in CHAINS]
    windows = [START + 2 * DAY * w for w in (0, WINDOWS // 2, WINDOWS - 1)]
    times = sorted({t for w in windows for t in (w, w + 2 * DAY)})
    ids = [r["token_id"] for r in relays]
    out: Row = {}
    good = total = 0.0
    seen = dict.fromkeys(ids, 0)
    for chain in [n for n in need if n in CHAINS]:
        before = c.n
        rows = gauges(c, chain)
        history(c, chain, rows, times)
        rows = [r for r in rows if any(r["at"][t]["votes"] for t in times)]
        refine(c, chain, rows, [(w, w + 2 * DAY) for w in windows])
        amounts = {(i, w): list(zip(r["tokens"], fees(r, w, w + 2 * DAY))) for i, r in enumerate(rows) for w in windows}
        price = prices(c, chain, {t for a in amounts.values() for t, v in a if v}, windows[1])
        for (i, w), a in amounts.items():
            value = usd(a, price)
            ages = [rows[i]["at"][t]["age"] for t in (w, w + 2 * DAY)]
            total += value
            good += value if all(x is not None and x <= FRESH for x in ages) else 0
        used = c.many(chain, [(r["rewards"], "userRewardCheckpointIndex(uint256)", (t,)) for r in rows for t in ids])
        pairs = [(r, t) for (r, t), n in zip([(r, t) for r in rows for t in ids], used) if n and num(n, 0)]
        votes = c.many(chain, [(r["rewards"], "balanceOfNFTAt(uint256,uint256)", (t, now)) for r, t in pairs])
        for (_, t), v in zip(pairs, votes):
            seen[t] += num(v, 0) if v else 0
        reads = 2 * sum(r["points"] for r in rows) + len(pairs) * WINDOWS   # todos os registros, sem incentivos
        out[chain] = {"gauges": len(rows), "relay_pairs": len(pairs), "calls": c.n - before, "full_calls": -(-reads // BATCH)}
    numbers = [CHAINS[n][0] for n in need if n in CHAINS]
    root = c.many("base", [(VOTER, "allocationChainAmounts(uint256,uint256)", (t, n)) for t in ids for n in numbers])
    expected = sum(num(x, 0) for x in root if x)
    fresh, traced = good / total if total else 0.0, sum(seen.values()) / expected if expected else 0.0
    verdict, why = pilot_verdict(fresh, traced, unread)
    return {"verdict": verdict, "why": why, "chains": out, "fresh_income": fresh, "relay_votes_traced": traced,
            "full_calls": sum(x["full_calls"] for x in out.values()), "calls": c.n}


def main() -> None:
    part, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    load: Callable[[str], Row] = lambda n: json.loads((root / f"{n}.json").read_text())
    for previous in {"stage0": (), "stage1": ("stage0",), "pilot": ("stage0", "stage1")}[part]:
        if load(previous)["verdict"] != "SEGUE":
            raise Blocked(f"PAROU: {previous} não deu SEGUE")
    c = Client(root, part)
    result = stage0(c, Path(sys.argv[3])) if part == "stage0" else stage1(c) if part == "stage1" else \
        pilot(c, load("stage1"), load("stage0")["relays"])
    (root / f"{part}.json").write_text(json.dumps(result | {"requests": c.n}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
