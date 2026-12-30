"""Porta de tamanho da Liquity V2 (D-051). Só leitura pública da Ethereum, até 20 consultas.

Uso: python3 -m tools.liquity.gate collect|report|bound PASTA
Plano: maelstrom-docs/plans/2026-12-30-liquity-porta-tamanho.md
"""
from __future__ import annotations

import json
import math
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from Crypto.Hash import keccak

NODES = ["https://rpc.mevblocker.io", "https://eth.drpc.org"]     # o segundo só se o primeiro não tiver histórico
LOGS = "https://eth.blockscout.com/api?module=logs&action=getLogs&fromBlock={}&toBlock={}&address={}&topic0={}"
MULTI, BOLD = "ca11bde05977b3631167028862be2a173976ca11", "6440f144b7e50d6a8439336510312d2f54beb01d"
# contracts/addresses/1.json do repositório oficial liquity/bold: (ActivePool, StabilityPool, TroveManager)
BRANCHES = {
    "WETH": ("eb5a8c825582965f1d84606e078620a84ab16afe", "5721cbbd64fc7ae3ef44a0a3f9a790a9264cf9bf", "7bcb64b2c9206a5b699ed43363f6f98d4776cf5a"),
    "wstETH": ("531a8f99c70d6a56a7cee02d6b4281650d7919a0", "9502b7c397e9aa22fe9db7ef7daf21cd2aebe56b", "a2895d6a3bf110561dfe4b71ca539d84e1928b22"),
    "rETH": ("9074d72cc82dad1e13e454755aa8f144c479532f", "d442e41019b7f5c4dd78f50dc03726c446148695", "b2b2abeb5c357a234363ff5d180912d319e3e19e")}
ACTIVE = ("aggWeightedDebtSum()", "aggRecordedDebt()", "shutdownTime()")
POOL = ("getTotalBoldDeposits()", "P()", "currentScale()", "scaleToB(uint256)", "scaleToS(uint256)")
MAX_CALLS, STEP, POINTS, GOAL, SPLIT, YEAR = 20, 108_000, 13, 1_000_000, .75, 365 * 86400
Row = dict[str, Any]


def sha(text: str) -> str:
    return keccak.new(digest_bits=256, data=text.encode()).hexdigest()


LIQUIDATION = "0x" + sha("Liquidation(" + ",".join(["uint256"] * 10) + ")")


def http(root: Path, url: str, body: Row | None = None) -> Row:
    """Uma consulta, contada antes de sair. Recusa do servidor encerra tudo."""
    log = root / "calls.txt"
    if log.exists() and len(log.read_text().splitlines()) >= MAX_CALLS:
        raise SystemExit("PAROU: teto de 20 consultas")
    if (root / "BLOQUEIO.txt").exists():
        raise SystemExit("PAROU antes: " + (root / "BLOQUEIO.txt").read_text())
    with log.open("a") as f:
        f.write(f"{int(time.time())} {url.split('/')[2]} {body['method'] if body else 'getLogs'}\n")
    time.sleep(10)          # o nó público deixou de responder com 1 s entre consultas
    try:
        req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "User-Agent": "research-client/1"})
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            (root / "BLOQUEIO.txt").write_text(f"HTTP {e.code} em {url.split('/')[2]}\n")
        raise SystemExit(f"PAROU: HTTP {e.code} em {url.split('/')[2]}") from None


def word(n: int) -> str:
    return f"{n:064x}"


def plan() -> list[tuple[str, str]]:
    """Leituras de cada foto, na ordem em que voltam."""
    calls = [(MULTI, "getCurrentBlockTimestamp()"), (BOLD, "totalSupply()")]
    for active, pool, _ in BRANCHES.values():
        calls += [(active, s) for s in ACTIVE] + [(pool, s) for s in POOL]
    return calls


def encode(calls: list[tuple[str, str]]) -> str:
    """aggregate3((address,bool,bytes)[]), sem tolerar falha."""
    items = []
    for target, sig in calls:
        data = sha(sig)[:8] + (word(0) if "uint256" in sig else "")
        size = len(data) // 2
        items.append(word(int(target, 16)) + word(0) + word(96) + word(size) + data.ljust((size + 31) // 32 * 64, "0"))
    heads, at = "", 32 * len(items)
    for i in items:
        heads += word(at)
        at += len(i) // 2
    return "0x" + sha("aggregate3((address,bool,bytes)[])")[:8] + word(32) + word(len(items)) + heads + "".join(items)


def decode(raw: str, count: int) -> list[int]:
    b = bytes.fromhex(raw[2:])
    n = lambda at: int.from_bytes(b[at:at + 32], "big")
    if len(b) < 64 or n(32) != count:
        raise ValueError("resposta incompleta")
    out = []
    for i in range(count):
        at = 64 + n(64 + 32 * i)
        if n(at) != 1 or n(at + 64) != 32:
            raise ValueError(f"leitura {i} falhou")
        out.append(n(at + 96))
    return out


def shape(block: int, v: list[int]) -> Row:
    out: Row = {"block": block, "time": v[0], "supply": v[1] / 1e18}
    for i, name in enumerate(BRANCHES):
        w, debt, shut, dep, p, scale, b, s = v[2 + 8 * i:10 + 8 * i]
        out[name] = {"yearly": 0.0 if shut else w / 1e36, "debt": debt / 1e18, "shut": shut, "deposits": dep / 1e18, "P": p, "scale": scale, "B": b, "S": s}
    return out


def collect(root: Path) -> None:
    path = root / "raw.json"
    raw = json.loads(path.read_text()) if path.exists() else {"node": 0, "head": None, "points": [], "logs": {}}
    save = lambda: path.write_text(json.dumps(raw, indent=1) + "\n")

    def rpc(method: str, params: list[Any]) -> Row:
        return http(root, NODES[raw["node"]], {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if raw["head"] is None:
        raw["head"] = int(rpc("eth_blockNumber", [])["result"], 16) - 100
        save()

    def photo(i: int) -> None:
        block = raw["head"] - STEP * (POINTS - 1 - i)
        while all(p["block"] != block for p in raw["points"]):
            r = rpc("eth_call", [{"to": "0x" + MULTI, "data": encode(plan())}, hex(block)])
            if "result" in r:
                raw["points"] = sorted(raw["points"] + [shape(block, decode(r["result"], len(plan())))], key=lambda p: p["block"])
            elif raw["points"] or raw["node"] + 1 >= len(NODES):
                raise SystemExit(f"PAROU: sem histórico gratuito: {str(r.get('error'))[:200]}")
            else:
                raw["node"] += 1
            save()
    for i in range(POINTS - 1, -1, -2):            # limites dos meses primeiro, do fim para o começo; fotos do meio por último
        photo(i)
    for name, (_, _, manager) in BRANCHES.items():
        if name not in raw["logs"]:
            r = http(root, LOGS.format(raw["points"][0]["block"] + 1, raw["head"], "0x" + manager, LIQUIDATION))
            if not isinstance(r.get("result"), list) or len(r["result"]) >= 1000:
                raise SystemExit(f"PAROU: registros incompletos em {name}: {str(r)[:200]}")
            raw["logs"][name] = r["result"]
            save()
    for i in range(1, POINTS, 2):
        photo(i)


def gain(log: Row) -> tuple[int, float, float]:
    """Bloco, dívida absorvida pelo pool e ganho bruto positivo ao preço do oráculo."""
    v = [int(log["data"][2 + 64 * i:66 + 64 * i], 16) for i in range(10)]
    return int(log["blockNumber"], 16), v[0] / 1e18, max(0.0, v[4] * v[9] / 1e36 - v[0] / 1e18)


def verdict(months: list[float]) -> str:
    average = sum(months) / len(months)
    without_best = (sum(months) - max(months)) / (len(months) - 1)
    return "SEGUE" if average >= GOAL and without_best >= GOAL else "PARAR"


def report(raw: Row) -> Row:
    pts = raw["points"]
    if len(pts) != POINTS or set(raw["logs"]) != set(BRANCHES):
        return {"verdict": "INCONCLUSIVO"}
    if any(p[n]["scale"] for p in pts for n in BRANCHES):
        return {"verdict": "INCONCLUSIVO", "why": "contador do pool mudou de escala"}
    months = []
    for k in range(0, POINTS - 1, 2):
        rate = counter = received = 0.0
        for a, b in zip(pts[k:k + 2], pts[k + 1:k + 3]):
            for n in BRANCHES:
                x, y = a[n], b[n]
                share = (x["deposits"] / x["P"] + y["deposits"] / y["P"]) / 2
                rate += SPLIT * (x["yearly"] + y["yearly"]) / 2 * (b["time"] - a["time"]) / YEAR
                counter += (y["B"] - x["B"]) * share
        first, last = pts[k], pts[k + 2]
        hits = [gain(l) for logs in raw["logs"].values() for l in logs if first["block"] < int(l["blockNumber"], 16) <= last["block"]]
        received = sum(h[2] for h in hits)
        scale = 30 * 86400 / (last["time"] - first["time"])
        months.append({"from": first["time"], "to": last["time"], "interest_by_rate": rate * scale, "interest_by_counter": counter * scale,
                       "liquidated_debt": sum(h[1] for h in hits) * scale, "liquidation_gain": received * scale,
                       "liquidations": len(hits), "total": (max(rate, counter) + received) * scale})
    totals = [m["total"] for m in months]
    debt = [sum(p[n]["debt"] for n in BRANCHES) for p in pts]
    return {"verdict": verdict(totals), "month_average": sum(totals) / len(totals), "without_best": (sum(totals) - max(totals)) / (len(totals) - 1),
            "supply": [p["supply"] for p in pts], "deposits": [sum(p[n]["deposits"] for n in BRANCHES) for p in pts],
            "average_rate": [sum(p[n]["yearly"] for n in BRANCHES) / d if d else 0 for p, d in zip(pts, debt)],
            "days": (pts[-1]["time"] - pts[0]["time"]) / 86400, "months": months}


def bound(pts: list[Row]) -> Row:
    """Diagnóstico escrito depois da coleta parcial; não muda o veredito. Fotos 0 a 6 e a final."""
    a, b = pts[6], pts[7]
    fall = {n: math.log(a[n]["P"] / b[n]["P"]) for n in BRANCHES}                 # dívida absorvida ≤ depósito máximo × fall
    absorbed = sum(fall[n] * max(p[n]["deposits"] for p in pts) for n in BRANCHES)
    first = sum((y[n]["B"] - x[n]["B"]) * max(x[n]["deposits"] / x[n]["P"], y[n]["deposits"] / y[n]["P"]) for x, y in zip(pts[:6], pts[1:7]) for n in BRANCHES)
    rate = max(sum(p[n]["yearly"] for n in BRANCHES) / sum(p[n]["debt"] for n in BRANCHES) for p in pts)
    second = SPLIT * rate * max(p["supply"] for p in pts) * (b["time"] - a["time"]) / YEAR
    needed = (6 * GOAL - first - second) / .05                                    # multa de 5% paga ao pool
    return {"first_half_interest": first, "first_half_without_liquidation": all(pts[0][n]["S"] == a[n]["S"] for n in BRANCHES), "second_half_interest": second,
            "absorbed_debt": absorbed, "month_average_estimate": (first + second + .05 * absorbed) / 6, "absorbed_debt_needed": needed,
            "deposits_needed": needed / sum(fall.values()), "largest_weth_deposit_seen": max(p["WETH"]["deposits"] for p in pts)}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    if mode == "collect":
        collect(root)
        return
    raw = json.loads((root / "raw.json").read_text())
    result = report(raw) if mode == "report" else bound(raw["points"])
    (root / f"{mode}.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
