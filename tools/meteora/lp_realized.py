"""LP só com SOL na Meteora (D-041). Só leitura pública, sem conta nem chave.

Uso: python3 -m tools.meteora.lp_realized pilot|blocks|wallets|report PASTA
Passo 2: `blocks` lê os blocos sorteados; `wallets`, em paralelo, lê as carteiras na ordem do sorteio; `report` aplica a regra.
Plano: maelstrom-docs/plans/2026-12-28-meteora-lp-realizado.md
"""
from __future__ import annotations

import gzip
import json
import random
import statistics as st
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

RPC, API = "https://api.mainnet-beta.solana.com", "https://dlmm.datapi.meteora.ag"
DLMM = "LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo"
SOL = "So11111111111111111111111111111111111111112"
SEED = 20261228
START, END = (int(datetime(2026, m, 1, tzinfo=timezone.utc).timestamp()) for m in (10, 12))
PILOT_CAPS = {"rpc": 150, "api": 100}
FULL = {"blocks": 10_000, "bytes": 15e9, "hours": 10, "api": 20_000}
MAX_POOLS, MIN_WALLETS, MIN_COINS, MIN_GROUP, BOOT = 40, 200, 100, 30, 10_000
NOV = int(datetime(2026, 11, 1, tzinfo=timezone.utc).timestamp())
WALLETS, MIN_FEE_PCT, MIN_SOL = 400, 1.0, 1.0
EXCLUDED = {"USDC", "USDT", "USDS", "PYUSD", "USD1", "USDE", "USDG", "FDUSD", "EURC", "USDY", "JUPUSD", "CASH", "BTC", "WBTC", "CBBTC",
            "ZBTC", "TBTC", "LBTC", "XBTC", "ETH", "WETH", "MSOL", "JITOSOL", "BSOL", "JUPSOL", "INF", "BNSOL", "HSOL", "JSOL", "BBSOL",
            "STSOL", "DSOL", "VSOL", "LAINESOL", "PSOL", "FWDSOL", "DFDVSOL", "KYSOL", "EZSOL"}
TAG = bytes.fromhex("e445a52e51cb9a1d")   # evento Anchor emitido por CPI
EVENTS = {bytes.fromhex(h): n for h, n in {"908efc549d352579": "create", "1f5e7d5ae3343dba": "add", "516ce3becdd00ac4": "swap",
                                           "2e7452d7941b544d": "swap", "f3258039c81e9fd8": "swap", "74f461e8671f983a": "remove"}.items()}
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(s: str) -> bytes:
    n = 0
    for ch in s:
        n = n * 58 + B58.index(ch)
    return b"\0" * (len(s) - len(s.lstrip("1"))) + n.to_bytes((n.bit_length() + 7) // 8, "big")


def b58encode(b: bytes) -> str:
    n, out = int.from_bytes(b, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + out


# --- Coleta ---
class Blocked(SystemExit):
    pass


class Client:
    def __init__(self, root: Path, caps: dict[str, int]):
        self.log, self.caps = root / "calls.txt", caps
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        self.n = {k: sum(x.split()[1] == k for x in lines) for k in caps}
        self.local, self.lock, self.stopped, self.next = threading.local(), threading.Lock(), "", {k: 0.0 for k in caps}
        self.cache_path = root / "api.json"
        self.cache = json.loads(self.cache_path.read_text()) if self.cache_path.exists() else {}

    def _send(self, kind: str, url: str, body: Any, label: str) -> tuple[int, Any]:
        with self.lock:
            if self.stopped:   # um bloqueio para todas as conexões
                raise Blocked(self.stopped)
            if self.n[kind] >= self.caps[kind]:
                raise Blocked(f"PAROU: teto de consultas {kind}")
            self.n[kind] += 1
            at = max(time.time(), self.next[kind])
            self.next[kind] = at + (1.0 if kind == "rpc" else .34)
        time.sleep(max(0.0, at - time.time()))
        if self.stopped:
            raise Blocked(self.stopped)
        code: Any = "erro"
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                         headers={"Content-Type": "application/json", "Accept-Encoding": "gzip", "User-Agent": "research-client/1"})
            with urllib.request.urlopen(req, timeout=90) as f:
                code, raw = f.status, f.read()
                self.local.bytes = len(raw)
                return code, json.loads(gzip.decompress(raw) if f.headers.get("Content-Encoding") == "gzip" else raw)
        except urllib.error.HTTPError as e:
            code = e.code
            if code in (401, 403, 429):
                self.stopped = f"PAROU: HTTP {code} em {label}"
                raise Blocked(self.stopped) from None
            return code, None
        except (OSError, ValueError):
            return 0, None
        finally:
            with self.lock, self.log.open("a") as f:
                f.write(f"{int(time.time())} {kind} {code} {label}\n")

    def rpc(self, method: str, params: list[Any]) -> dict[str, Any]:
        r = self._send("rpc", RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, f"{method} {str(params[:1])[:20]}")[1]
        if r and (r.get("error") or {}).get("code") == -32005:
            self.stopped = "PAROU: limite do RPC"
            raise Blocked(self.stopped)
        return r or {}

    def api(self, path: str) -> tuple[int, Any]:
        if path not in self.cache:
            code, data = self._send("api", API + path, None, path[:70])
            if not code:
                return code, None
            self.cache[path] = [code, data]
            self.cache_path.write_text(json.dumps(self.cache))
        return tuple(self.cache[path])

    def get(self, path: str) -> dict[str, Any] | None:
        """Sem cache (Passo 2). Falha passageira: até 3 tentativas. None se a API não tem o dado; LookupError se falhou."""
        for k in range(3):
            code, data = self._send("api", API + path, None, path[:70])
            if code == 200 and data is not None:
                return data
            if code in (400, 404):
                return None
            time.sleep(5 * (k + 1))
        raise LookupError(path)

    def left(self, kind: str) -> int:
        return self.caps[kind] - self.n[kind]

    def pools_asked(self) -> dict[str, bool]:
        """Pools já consultados, pelo registro: vale também para respostas de uma execução interrompida."""
        rows = [x.split() for x in self.log.read_text().splitlines()] if self.log.exists() else []
        return {r[3].removeprefix("/pools/"): r[2] == "200" for r in rows if r[1] == "api" and r[3].startswith("/pools/") and r[2] != "0"}


def slot_at(c: Client, target: int, hi: tuple[int, int]) -> int:
    """Slot com horário a menos de 10 minutos de `target`, por aproximações sucessivas."""
    (slot, t), rate = hi, 2.5
    for _ in range(12):
        if abs(t - target) <= 600:
            return slot
        new = slot + round((target - t) * rate)
        for k in range(4):
            got = c.rpc("getBlockTime", [new + k]).get("result")
            if got:
                break
        else:
            raise Blocked("PAROU: horário de bloco indisponível")
        if got != t:
            rate = (new + k - slot) / (got - t)
        slot, t = new + k, got
    raise Blocked("PAROU: não achei o slot do período")


def events(block: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Eventos do programa DLMM em transações que deram certo."""
    for tx in block.get("transactions") or []:
        meta, msg = tx["meta"], tx["transaction"]["message"]
        if meta.get("err"):
            continue
        extra = meta.get("loadedAddresses") or {}
        keys = msg["accountKeys"] + extra.get("writable", []) + extra.get("readonly", [])
        if DLMM not in keys:
            continue
        for group in meta.get("innerInstructions") or []:
            for ix in group["instructions"]:
                if keys[ix["programIdIndex"]] != DLMM:
                    continue
                d = b58decode(ix["data"])
                kind = EVENTS.get(d[8:16]) if d[:8] == TAG else None
                if not kind:
                    continue
                e = {"kind": kind, "pool": b58encode(d[16:48])}
                if kind == "create":
                    e |= {"position": b58encode(d[48:80]), "owner": b58encode(d[80:112])}
                yield e


# --- Regras do plano ---
def pool_ok(pool: dict[str, Any]) -> bool:
    x, y = pool["token_x"], pool["token_y"]
    if SOL not in (x["address"], y["address"]) or pool["pool_config"]["base_fee_pct"] < MIN_FEE_PCT:
        return False
    return (y if x["address"] == SOL else x)["symbol"].upper() not in EXCLUDED


def eligible(pool: dict[str, Any], pos: dict[str, Any]) -> bool:
    """Só SOL depositado. No DLMM isso já obriga a liquidez a ficar no preço de abertura ou abaixo dele."""
    if not pool_ok(pool):
        return False
    dep = pos["allTimeDeposits"]
    sol, other = ("tokenX", "tokenY") if pool["token_x"]["address"] == SOL else ("tokenY", "tokenX")
    return float(dep[other]["amount"]) == 0 and float(dep[sol]["amount"]) >= MIN_SOL


def draws(sampled: list[tuple[str, str]], eligible_by_owner: dict[str, set[str]]) -> dict[str, float]:
    """Peso por posição elegível. Só uma criação ELEGÍVEL dispara o sorteio da carteira; criação de outro tipo não conta.
    A chance de sortear a carteira é então proporcional às suas n posições elegíveis, e cada uma delas recebe 1/n."""
    out: dict[str, float] = {}
    for owner, position in sampled:
        mine = eligible_by_owner.get(owner, set())
        if position in mine:
            for p in mine:
                out[p] = out.get(p, 0.0) + 1 / len(mine)
    return out


def sol_sum(pair: dict[str, Any]) -> float:
    return sum(float(pair[k].get("amountSol") or 0) for k in ("tokenX", "tokenY"))


def pnl_gap(pos: dict[str, Any]) -> float | None:
    """|pnlSol da API - pnl refeito| ÷ depósito, tudo em SOL."""
    dep = sol_sum(pos["allTimeDeposits"])
    if pos.get("pnlSol") is None or dep <= 0:
        return None
    u = pos.get("unrealizedPnl") or {}
    left = sum(float((u.get(k) or {}).get("amountSol") or 0) for k in
               ("balanceTokenX", "balanceTokenY", "unclaimedFeeTokenX", "unclaimedFeeTokenY"))
    return abs(sol_sum(pos["allTimeWithdrawals"]) + sol_sum(pos["allTimeFees"]) + left - dep - float(pos["pnlSol"])) / dep


def project(blocks: int, wallets: int, mean_bytes: float, seconds: float) -> dict[str, Any]:
    """Blocos, tráfego e horas para achar 400 carteiras elegíveis. Otimista: ignora carteiras repetidas."""
    if not wallets:
        return {"blocks": None, "fits": False}
    need = WALLETS * blocks / wallets
    out = {"blocks": round(need), "gb": need * mean_bytes / 1e9, "hours": need * seconds / 3600}
    return out | {"fits": need <= FULL["blocks"] and out["gb"] * 1e9 <= FULL["bytes"] and out["hours"] <= FULL["hours"]}


def share_ok(good: int, total: int, minimum: int, share: float = .95) -> str:
    return "AMOSTRA INSUFICIENTE" if total < minimum else "OK" if good >= share * total else "FALHOU"


# --- Piloto ---
def collect_blocks(c: Client, root: Path, n: int, workers: int = 1) -> list[dict[str, Any]]:
    path, meta = root / "blocks.jsonl", root / "slots.json"
    if not meta.exists():
        now = c.rpc("getSlot", [{"commitment": "finalized"}]).get("result")
        if not now:
            raise Blocked("PAROU: RPC sem resposta")
        t = next((x for k in range(4) if (x := c.rpc("getBlockTime", [now - 50 + k]).get("result"))), None)
        last = slot_at(c, END, (now, t or int(time.time())))
        first = slot_at(c, START, (last, END))
        meta.write_text(json.dumps({"first": first, "last": last}))
    s = json.loads(meta.read_text())
    rng = random.Random(SEED)
    order = [rng.randrange(s["first"], s["last"]) for _ in range(n)]
    rows = [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
    opts = {"encoding": "json", "transactionDetails": "full", "rewards": False, "maxSupportedTransactionVersion": 1}

    def fetch(slot: int) -> dict[str, Any]:
        for k in range(3):
            t0 = time.time()
            r = c.rpc("getBlock", [slot, opts])
            if r:
                break
            time.sleep(5)
        err = (r.get("error") or {}).get("code") if r else "sem resposta"
        row = {"slot": slot, "error": err, "seconds": time.time() - t0, "bytes": c.local.bytes if r else 0}
        if r.get("result"):
            ev = list(events(r["result"]))
            row |= {"time": r["result"].get("blockTime"), "txs": len(r["result"]["transactions"]), "pools": sorted({e["pool"] for e in ev}),
                    "creates": [e for e in ev if e["kind"] == "create"]}
        return row

    used = sum(r["bytes"] for r in rows)
    with ThreadPoolExecutor(workers) as pool, path.open("a") as f:
        try:
            for row in pool.map(fetch, order[len(rows):]):   # devolve na ordem do sorteio
                rows.append(row)
                f.write(json.dumps(row) + "\n")
                f.flush()
                used += row["bytes"]
                if used > FULL["bytes"]:
                    c.stopped = "PAROU: teto de tráfego"
        except Blocked as e:
            print(e, file=sys.stderr)
            if "teto de consultas" not in str(e):
                raise
    return rows


def one_sided(pos: dict[str, Any]) -> bool:
    return 0 in (float(pos["allTimeDeposits"][k]["amount"]) for k in ("tokenX", "tokenY"))


def find_positions(c: Client, creates: list[dict[str, Any]]) -> tuple[list[tuple[dict[str, Any], dict[str, Any]]], list[int]]:
    """(criação, resultado na API) e o total de posições das carteiras cuja busca não coube nas consultas restantes.
    Todas recebem a primeira página; depois, as carteiras com menos páginas vão primeiro. Reserva 14 consultas para pools."""
    seen, todo = [], []
    page = lambda e, k: c.api(f"/positions/{e['pool']}/pnl?user={e['owner']}&status=all&page_size=100&page={k}")[1] or {}
    pick = lambda e, d: next((x for x in d.get("positions", []) if x["positionAddress"] == e["position"]), None)
    for e in creates:
        d = page(e, 1)
        if pos := pick(e, d):
            seen.append((e, pos))
        elif d.get("hasNext"):
            todo.append((d["totalCount"], e))
    waiting = []
    for total, e in sorted(todo, key=lambda x: x[0]):
        need = (total - 1) // 100
        if need > c.left("api") - 14:
            waiting.append(total)
            continue
        for k in range(2, need + 2):
            if pos := pick(e, page(e, k)):
                seen.append((e, pos))
                break
    return seen, waiting


def pilot(root: Path) -> dict[str, Any]:
    root.mkdir(parents=True, exist_ok=True)
    c = Client(root, PILOT_CAPS)
    rows = collect_blocks(c, root, PILOT_CAPS["rpc"])
    skipped = [r for r in rows if r["error"] in (-32007, -32009)]   # slot sem bloco: não é falta de dado
    good = [r for r in rows if "pools" in r and START <= (r["time"] or 0) < END]
    outside = sum("pools" in r for r in rows) - len(good)
    asked = len(rows) - len(skipped) - outside
    creates = list({e["position"]: e for r in good for e in r["creates"]}.values())
    random.Random(SEED).shuffle(creates)
    creates_used = creates[:25]
    others = sorted({p for r in good for p in r["pools"]} - {e["pool"] for e in creates_used})
    random.Random(SEED).shuffle(others)
    seen, waiting = find_positions(c, creates_used)
    pools: dict[str, Any] = {}
    for e, pos in seen:   # o pool só é preciso para quem depositou de um lado só
        if one_sided(pos) and (c.left("api") or f"/pools/{e['pool']}" in c.cache):
            pools[e["pool"]] = c.api(f"/pools/{e['pool']}")[1]
    for p in list(dict.fromkeys(e["pool"] for e in creates_used)) + others:
        if len(c.pools_asked()) >= 45 or not c.left("api"):
            break
        pools[p] = c.api(f"/pools/{p}")[1]
    found = len(seen)
    gaps = [g for _, pos in seen if (g := pnl_gap(pos)) is not None]
    elig = [e["owner"] for e, pos in seen if pools.get(e["pool"]) and eligible(pools[e["pool"]], pos)]
    asked_pools = c.pools_asked()
    checked_positions = len(creates_used) - len(waiting)
    # Só parte das criações é conferida; a taxa de elegíveis dela vale para todas.
    owners = len(set(elig)) * len(creates) / max(checked_positions, 1)
    alive = [p for p in pools.values() if p]
    proj = project(len(rows), owners, st.mean(r["bytes"] for r in good) if good else 0, st.mean(r["seconds"] for r in rows) if rows else 0)
    checked = gaps[:10]
    out = {"calls": c.n, "blocks": {"asked": len(rows), "skipped": len(skipped), "outside": outside, "available": len(good),
                                    "errors": sorted({str(r["error"]) for r in rows if r["error"]}),
                                    "mean_mb": st.mean(r["bytes"] for r in good) / 1e6 if good else None,
                                    "mean_seconds": st.mean(r["seconds"] for r in rows) if rows else None},
           "pools": {"asked": len(asked_pools), "found": sum(asked_pools.values()), "read": len(alive), "no_volume_24h": sum(p["volume"]["24h"] == 0 for p in alive), "tvl_under_100": sum(p["tvl"] < 100 for p in alive)},
           "positions": {"created": len(creates), "asked": checked_positions, "found": found, "one_sided": sum(one_sided(p) for _, p in seen),
                         "eligible_wallets": len(set(elig)), "one_sided_pool_not_read": sum(one_sided(p) and e["pool"] not in pools for e, p in seen),
                         "not_checked_too_many_pages": waiting},
           "pnl": {"checked": len(checked), "within_1pct": sum(g <= .01 for g in checked)}, "projection": proj,
           "checks": {"1_blocos": share_ok(len(good), asked, 1), "2_pools": share_ok(sum(asked_pools.values()), len(asked_pools), 40),
                      "3_posicoes": share_ok(found, checked_positions, 15), "4_pnl": share_ok(sum(g <= .01 for g in checked), len(checked), 10, .9),
                      "5_projecao": "OK" if proj["fits"] else "FALHOU"}}
    out["pilot"] = "PASSOU" if set(out["checks"].values()) == {"OK"} else "PARAR E REAVALIAR"
    return out


# --- Passo 2: carteiras ---
def positions(c: Client, pool: str, owner: str, since: int) -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
    """(página, posição), da mais nova para a mais velha, até `since`."""
    k = 1
    while d := c.get(f"/positions/{pool}/pnl?user={owner}&status=all&page_size=100&page={k}"):
        for p in d["positions"]:
            if p["createdAt"] < since:
                return
            yield d, p
        if not d["hasNext"]:
            return
        k += 1


def as_pool(item: dict[str, Any]) -> dict[str, Any]:
    """Item do portfólio no formato que `pool_ok` e `eligible` usam."""
    return {"token_x": {"address": item["tokenXMint"], "symbol": item["tokenX"]}, "token_y": {"address": item["tokenYMint"], "symbol": item["tokenY"]},
            "pool_config": {"base_fee_pct": float(str(item["baseFee"]).rstrip("%"))}}


def compact(pool: dict[str, Any], pos: dict[str, Any], factor: float) -> dict[str, Any]:
    """Resultado em SOL. Fechada: `pnlSol` da API. Aberta: refeito com o saldo atual e as taxas não sacadas, se a API os der."""
    u, dep = pos.get("unrealizedPnl") or {}, sol_sum(pos["allTimeDeposits"])
    val = lambda *ks: sum(float((u.get(k) or {}).get("amountSol") or 0) for k in ks)
    fees = sol_sum(pos["allTimeFees"]) + val("unclaimedFeeTokenX", "unclaimedFeeTokenY")
    pnl = float(pos["pnlSol"])
    if not pos["isClosed"] and u:
        pnl = sol_sum(pos["allTimeWithdrawals"]) + fees + val("balanceTokenX", "balanceTokenY") - dep
    x, y = pool["token_x"]["address"], pool["token_y"]["address"]
    hi = float(pos["maxPrice"])
    return {"id": pos["positionAddress"], "coin": y if x == SOL else x, "opened": pos["createdAt"], "closed": pos["closedAt"] if pos["isClosed"] else None,
            "dep": dep, "pnl": pnl, "fees": fees, "gap": pnl_gap(pos), "depth": 1 - float(pos["minPrice"]) / hi if hi else None, "f": factor}


def portfolio(c: Client, owner: str) -> dict[str, dict[str, Any]]:
    """Pools da carteira que podem ter posição elegível no período."""
    out: dict[str, dict[str, Any]] = {}
    days = int((time.time() - START) / 86400) + 2
    for path, is_open in ((f"/portfolio/open?user={owner}&page_size=50", True), (f"/portfolio?user={owner}&page_size=50&days_back={days}", False)):
        k = 1
        while d := c.get(f"{path}&page={k}"):
            for it in d["pools"]:
                side = "X" if it["tokenXMint"] == SOL else "Y"
                if pool_ok(as_pool(it)) and (is_open or float(it[f"totalDepositToken{side}"]) >= MIN_SOL):
                    out.setdefault(it["poolAddress"], as_pool(it))
            if not d["hasNext"]:
                break
            k += 1
    return out


def read_wallet(c: Client, owner: str, trigger_pool: str, pools: dict[str, dict[str, Any]], ex: ThreadPoolExecutor) -> dict[str, Any]:
    """Posições elegíveis da carteira. O pool do sorteio entra sempre; dos outros, até 39 sorteados, com fator que corrige o corte."""
    others = sorted(set(pools) - {trigger_pool})
    pick = random.Random(f"{SEED}{owner}").sample(others, min(len(others), MAX_POOLS - 1))
    factor = {trigger_pool: 1.0} | {p: len(others) / len(pick) for p in pick}
    one = lambda p: [compact(pools[p], x, factor[p]) for _, x in positions(c, p, owner, START) if x["createdAt"] < END and eligible(pools[p], x)]
    return {"pools": len(pools), "read": len(factor), "positions": [x for rows in ex.map(one, factor) for x in rows]}


def draw(c: Client, e: dict[str, Any], done: set[str], ex: ThreadPoolExecutor) -> dict[str, Any]:
    """Confere uma criação sorteada e, se elegível e de carteira nova, lê a carteira."""
    row = {"owner": e["owner"], "position": e["position"]}
    try:
        d, pos = next(((d, p) for d, p in positions(c, e["pool"], e["owner"], e["time"] - 3600) if p["positionAddress"] == e["position"]), (None, None))
        if not pos:
            return row | {"status": "não achada"}
        fake = {"token_x": {"address": d["tokenX"], "symbol": ""}, "token_y": {"address": d["tokenY"], "symbol": ""}, "pool_config": {"base_fee_pct": 100}}
        if not eligible(fake, pos):
            return row | {"status": "inelegível"}
        if e["owner"] in done:   # a carteira já foi lida; o pool do novo sorteio pode não estar entre os 40
            it = c.get(f"/pools/{e['pool']}")
            return row | {"status": "elegível" if it and pool_ok(it) else "inelegível"}
        pools = portfolio(c, e["owner"])
        if e["pool"] not in pools:
            it = c.get(f"/pools/{e['pool']}")
            if not it or not pool_ok(it):
                return row | {"status": "inelegível"}
            pools[e["pool"]] = it
        return row | {"status": "elegível", "wallet": read_wallet(c, e["owner"], e["pool"], pools, ex)}
    except LookupError as x:
        return row | {"status": "falha", "path": str(x)[:120]}


def read_rows(path: Path) -> list[dict[str, Any]]:
    """Só linhas completas: o outro processo pode estar escrevendo a última."""
    return [json.loads(x) for x in path.read_text().split("\n")[:-1]] if path.exists() else []


def creations(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for r in rows:
        if START <= (r.get("time") or 0) < END:
            for e in r["creates"]:
                out.setdefault(e["position"], e | {"time": r["time"]})
    return list(out.values())


def collect_wallets(c: Client, root: Path) -> None:
    """Na ordem do sorteio: se o teto acabar, o que foi lido continua sendo uma amostra aleatória."""
    path = root / "draws.jsonl"
    rows = read_rows(path)
    done = {r["owner"] for r in rows if "wallet" in r}
    with ThreadPoolExecutor(4) as ex, path.open("a") as f:
        while True:
            finished = (root / "blocks.done").exists()
            todo = creations(read_rows(root / "blocks.jsonl"))[len(rows):]
            for e in todo:
                row = draw(c, e, done, ex)
                rows.append(row)
                if "wallet" in row:
                    done.add(row["owner"])
                f.write(json.dumps(row) + "\n")
                f.flush()
            if finished and not todo:
                return
            time.sleep(20)


# --- Passo 2: leitura ---
def weighted(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Posições por carteira com peso w = sorteios × fator ÷ soma dos fatores."""
    n: dict[str, int] = {}
    for r in rows:
        if r["status"] == "elegível":
            n[r["owner"]] = n.get(r["owner"], 0) + 1
    out = {}
    for r in rows:
        if "wallet" in r and r["wallet"]["positions"]:
            ps = r["wallet"]["positions"]
            total = sum(p["f"] for p in ps)
            out[r["owner"]] = [p | {"w": n[r["owner"]] * p["f"] / total} for p in ps]
    return out


def ratio(by: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Soma ponderada do resultado ÷ depósitos; intervalo de 95% reamostrando carteiras."""
    s = [(sum(p["w"] * p["pnl"] for p in ps), sum(p["w"] * p["dep"] for p in ps)) for ps in by.values() if ps]
    if not s:
        return {"wallets": 0, "positions": 0, "return": None, "ci95": None}
    rng, boot = random.Random(SEED), []
    for _ in range(BOOT):
        d = rng.choices(s, k=len(s))
        boot.append(sum(a for a, _ in d) / sum(b for _, b in d))
    boot.sort()
    return {"wallets": len(s), "positions": sum(map(len, by.values())), "return": sum(a for a, _ in s) / sum(b for _, b in s),
            "ci95": [boot[int(.025 * BOOT)], boot[int(.975 * BOOT) - 1]]}


def verdict(main: dict[str, Any], coins: int) -> str:
    if main["wallets"] < MIN_WALLETS or coins < MIN_COINS:
        return "INCONCLUSIVO"
    return "PARAR" if main["return"] <= 0 else "SEGUE" if main["ci95"][0] > 0 else "INCONCLUSIVO"


def group(ps: list[dict[str, Any]]) -> str:
    """Classifica pela atividade de outubro: posições abertas e fechadas no mês."""
    past = [p for p in ps if p["opened"] < NOV and p["closed"] and p["closed"] < NOV]
    if sum(p["f"] for p in past) < 20 or st.median(p["closed"] - p["opened"] for p in past) > 86400:
        return "G3"
    return "G2" if sum(p["f"] * p["pnl"] for p in past) > 0 else "G1 sem ganho"


def wmedian(pairs: list[tuple[float, float]]) -> float:
    half, acc = sum(w for _, w in pairs) / 2, 0.0
    for v, w in sorted(pairs):
        acc += w
        if acc >= half:
            return v
    raise ValueError("vazio")


def report(root: Path) -> dict[str, Any]:
    rows, blocks = read_rows(root / "draws.jsonl"), read_rows(root / "blocks.jsonl")
    by = weighted(rows)
    allp = [p for ps in by.values() for p in ps]
    main, coins = ratio(by), len({p["coin"] for p in allp})
    keep = lambda f: {o: [p for p in ps if f(p)] for o, ps in by.items()}
    wsum = lambda k, ps=allp: sum(p["w"] * p[k] for p in ps)
    big = {p["id"] for p in sorted(allp, key=lambda p: -p["dep"])[:len(allp) // 100]}
    g = {o: group(ps) for o, ps in by.items()}
    nov = lambda names: ratio({o: [p for p in ps if p["opened"] >= NOV] for o, ps in by.items() if g[o] in names})
    groups = {"G1": nov({"G2", "G1 sem ganho"}), "G2": nov({"G2"}), "G3": nov({"G3"})}
    for r in groups.values():
        r["no_azul"] = bool(r["wallets"] >= MIN_GROUP and r["return"] > 0 and r["ci95"][0] > 0)
    dur = lambda lo, hi: keep(lambda p: p["closed"] and lo <= p["closed"] - p["opened"] < hi)
    count = lambda s: sum(r["status"] == s for r in rows)
    return {"verdict": verdict(main, coins), "main": main, "coins": coins,
            "sample": {"blocks": len(blocks), "blocks_without_data": sum("pools" not in r for r in blocks), "creations": len(creations(blocks)), "draws_read": len(rows),
                       "eligible_draws": count("elegível"), "ineligible": count("inelegível"), "not_found": count("não achada"), "failed": count("falha"),
                       "wallets_with_pool_cut": sum(r["wallet"]["pools"] > r["wallet"]["read"] for r in rows if "wallet" in r),
                       "still_open": sum(p["closed"] is None for p in allp), "gap_over_1pct": sum((p["gap"] or 0) > .01 for p in allp)},
            "split": {"fees": wsum("fees") / wsum("dep"), "price": (wsum("pnl") - wsum("fees")) / wsum("dep")},
            "median_position": wmedian([(p["pnl"] / p["dep"], p["w"]) for p in allp]),
            "positions_in_profit": sum(p["w"] for p in allp if p["pnl"] > 0) / sum(p["w"] for p in allp),
            "wallets_in_profit": sum(sum(p["w"] * p["pnl"] for p in ps) > 0 for ps in by.values()) / len(by),
            "without_largest_1pct": ratio(keep(lambda p: p["id"] not in big)),
            "depth_15_40": ratio(keep(lambda p: p["depth"] is not None and .15 <= p["depth"] <= .40)),
            "october": ratio(keep(lambda p: p["opened"] < NOV)), "november": ratio(keep(lambda p: p["opened"] >= NOV)),
            "groups_november": groups,
            "by_own_duration_CIRCULAR": {"<1h": ratio(dur(0, 3600)), "1-24h": ratio(dur(3600, 86400)), "1-7d": ratio(dur(86400, 7 * 86400)), ">7d": ratio(dur(7 * 86400, 1e12))}}


def main(argv: list[str]) -> None:
    if len(argv) != 2 or argv[0] not in ("pilot", "blocks", "wallets", "report"):
        raise SystemExit(__doc__)
    root = Path(argv[1])
    if argv[0] == "blocks":
        rows = collect_blocks(Client(root, {"rpc": FULL["blocks"]}), root, FULL["blocks"], workers=3)
        (root / "blocks.done").write_text(f"{len(rows)}\n")
    elif argv[0] == "wallets":
        collect_wallets(Client(root, {"api": FULL["api"]}), root)
    else:
        name, r = ("pilot", pilot(root)) if argv[0] == "pilot" else ("result", report(root))
        (root / f"{name}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
        print(json.dumps(r, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
