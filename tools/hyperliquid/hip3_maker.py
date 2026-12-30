"""Fornecer liquidez no HIP-3 Growth Mode: foto barata (D-050). Só leitura pública, sem conta, chave ou ordem.

Uso: python3 -m tools.hyperliquid.hip3_maker snapshot|record|report PASTA [BLOCO]
`snapshot` escolhe os 20 mercados; `record` grava um bloco ao vivo; `report` aplica a regra, sem consultas.
Plano: maelstrom-docs/plans/2026-12-30-hip3-growth-mode-foto.md
"""
from __future__ import annotations

import asyncio
import bisect
import gzip
import json
import random
import shutil
import sys
import time
import urllib.error
import urllib.request
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any

import websockets

INFO, LIVE = "https://api.hyperliquid.xyz/info", "wss://api.hyperliquid.xyz/ws"
MAX_CALLS, SHORT, MARKETS, DAYS, RETRIES = 80, 40, 20, 28, 3
GOAL, SHARE, TIER0, TIER3 = 20_000, .05, 1.5, .4      # taxas de maker em bp, antes do Growth Mode
TOP, MAIN, HORIZONS = 5, 60, (5, 60, 300)
HOURS, SEGMENT, DRAWS = 7200, 900, 5000
MIN_BLOCKS, MIN_COVER, MAX_LOST, SIDE_OK = 8, .90, .05, .90
MIN_FREE, MAX_SIZE = 5e9, 2e9
T = 1798909200                                       # sábado, 02/01/2027, 14:00 de Brasília
D = 86400
BLOCKS = {"sab-1400": T} | {f"{n}-{h}": T + k * D + s for n, k in (("seg", 2), ("ter", 3), ("qua", 4))
                            for h, s in (("1130", -9000), ("1530", 5400), ("2200", 28800))}
CHOOSE = [b for b in BLOCKS if b[:3] in ("sab", "seg")]
MEASURE = [b for b in BLOCKS if b[:3] in ("ter", "qua")]
Row = dict[str, Any]


class Blocked(SystemExit):
    pass


def stop(root: Path, why: str) -> Blocked:
    """Um bloqueio vale para sempre: nenhum bloco seguinte roda."""
    (root / "BLOQUEIO.txt").write_text(why + "\n")
    return Blocked("PAROU: " + why)


def guard(root: Path) -> None:
    if (root / "BLOQUEIO.txt").exists():
        raise Blocked("PAROU antes: " + (root / "BLOQUEIO.txt").read_text().strip())


# --- Parte 1: retrato ---
def ask(root: Path, body: Row) -> Any:
    guard(root)
    log = root / "calls.txt"
    if log.exists() and len(log.read_text().splitlines()) >= MAX_CALLS:
        raise Blocked("PAROU: teto de 80 consultas")
    time.sleep(1.2)
    code: Any = "erro"
    try:
        req = urllib.request.Request(INFO, json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "research-client/1"})
        with urllib.request.urlopen(req, timeout=30) as f:
            code = f.status
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        code = e.code
        if code in (401, 403, 429):
            raise stop(root, f"HTTP {code} na consulta {body['type']}") from None
        raise Blocked(f"PAROU: HTTP {code} em {body['type']}") from None
    finally:
        with log.open("a") as f:
            f.write(f"{int(time.time())} {code} {body['type']} {body.get('coin') or body.get('dex') or body.get('req', {}).get('coin', '')}\n")


def fee(base: float, scale: float) -> float:
    """Taxa do maker em Growth Mode, em bp, pela fórmula oficial."""
    return base * .1 * (1 + scale if scale < 1 else 2 * scale)


def markets(meta: list[Any]) -> list[Row]:
    out = []
    for u, c in zip(meta[0]["universe"], meta[1]):
        if u.get("isDelisted") or u.get("growthMode") != "enabled" or not c.get("impactPxs") or not c.get("midPx"):
            continue
        bid, ask_ = map(float, c["impactPxs"])
        scale = float(u.get("deployerFeeScale") or 0)
        out.append({"coin": u["name"], "scale": scale, "day": float(c["dayNtlVlm"]), "half": (ask_ - bid) / 2 / float(c["midPx"]) * 1e4,
                    "fee0": fee(TIER0, scale), "fee3": fee(TIER3, scale)})
    return out


def room(r: Row, volume: str) -> float:
    """Dólares por dia que sobrariam a todos os makers se o preço nunca andasse contra eles."""
    return r[volume] * max(0.0, r["half"] - r["fee0"]) / 1e4


def daily(candles: list[Row], now: float) -> float:
    """Volume médio em dólares dos últimos 28 dias completos. Dia sem negócio conta zero."""
    today = int(now // D) * D * 1000
    return sum(float(c["v"]) * (float(c["o"]) + float(c["c"])) / 2 for c in candles if today - DAYS * D * 1000 <= c["t"] < today) / DAYS


def snapshot(root: Path) -> Row:
    now = time.time()
    names = [d["name"] for d in ask(root, {"type": "perpDexs"}) if d]
    everything = [m for n in names for m in markets(ask(root, {"type": "metaAndAssetCtxs", "dex": n}))]
    short = sorted(everything, key=lambda r: -room(r, "day"))[:SHORT]
    for r in short:
        r["volume"] = daily(ask(root, {"type": "candleSnapshot", "req": {
            "coin": r["coin"], "interval": "1d", "startTime": int(now - (DAYS + 1) * D) * 1000, "endTime": int(now) * 1000}}), now)
    chosen = sorted(short, key=lambda r: -room(r, "volume"))[:MARKETS]
    for r in chosen:
        b, a = [[(float(x["px"]), float(x["sz"])) for x in side[:1]] for side in ask(root, {"type": "l2Book", "coin": r["coin"]})["levels"]]
        r["top_half"] = (a[0][0] - b[0][0]) / (a[0][0] + b[0][0]) * 1e4 if a and b else None
    ceiling = sum(room(r, "volume") for r in chosen) * 30 * SHARE
    return {"verdict": "SEGUE" if ceiling >= GOAL else "PARAR", "ceiling_month": ceiling, "at": int(now), "growth_markets": len(everything),
            "growth_day_volume": sum(r["day"] for r in everything), "chosen": chosen, "rejected": [r for r in short if r not in chosen]}


# --- Parte 2: gravação ---
def compact(msg: Row) -> list[list[Any]]:
    """Linhas curtas: negócio [ms, moeda, 'T', agressor, preço, tamanho, comprador, vendedor, id]; topo [ms, moeda, 'B', compra, venda]."""
    d = msg.get("data")
    if msg.get("channel") == "trades":
        return [[x["time"], x["coin"], "T", x["side"], float(x["px"]), float(x["sz"]), *x["users"], x["tid"]] for x in d]  # type: ignore[union-attr]
    if msg.get("channel") == "bbo" and d["bbo"][0] and d["bbo"][1]:  # type: ignore[index]
        return [[d["time"], d["coin"], "B", float(d["bbo"][0]["px"]), float(d["bbo"][1]["px"])]]  # type: ignore[index]
    return [[d["time"], d["coin"], "B", None, None]] if msg.get("channel") == "bbo" else []  # type: ignore[index]


def room_on_disk(root: Path) -> bool:
    return shutil.disk_usage(root).free >= MIN_FREE and sum(f.stat().st_size for f in root.glob("live-*")) <= MAX_SIZE


async def record(root: Path, block: str, url: str = LIVE, seconds: float | None = None) -> None:
    """Grava até o fim do bloco e mais 5 minutos, para medir os últimos negócios. Cada conexão abre com 'ON' e fecha com 'OFF'."""
    guard(root)
    coins = [r["coin"] for r in json.loads((root / "snapshot.json").read_text())["chosen"]]
    start = BLOCKS[block] if seconds is None else time.time()
    end = start + (HOURS + max(HORIZONS) + 5 if seconds is None else seconds)
    if time.time() > end:
        raise Blocked("bloco já passou")
    await asyncio.sleep(max(0.0, start - time.time()))
    tries, checked = 0, 0.0
    with gzip.open(root / f"live-{block}.jsonl.gz", "at") as f:
        while time.time() < end:
            try:
                async with websockets.connect(url, open_timeout=20, ping_interval=None, max_size=None) as ws:
                    for c in coins:
                        for kind in ("bbo", "trades"):
                            await ws.send(json.dumps({"method": "subscribe", "subscription": {"type": kind, "coin": c}}))
                    f.write(json.dumps([int(time.time() * 1000), "", "ON"]) + "\n")
                    last, seen = time.time(), time.time()
                    while time.time() < end:
                        if time.time() - last > 30:
                            await ws.send('{"method":"ping"}')
                            last = time.time()
                        if time.time() - checked > 60:
                            checked = time.time()
                            f.flush()
                            if not room_on_disk(root):
                                raise stop(root, "limite de disco")
                        try:
                            raw = await asyncio.wait_for(ws.recv(), min(10, max(.1, end - time.time())))
                        except asyncio.TimeoutError:
                            if time.time() - seen > 60:
                                raise OSError("sem mensagens") from None
                            continue
                        seen = time.time()
                        msg = json.loads(raw)
                        if msg.get("channel") == "error":
                            raise stop(root, f"erro do servidor: {str(msg.get('data'))[:200]}")
                        for row in compact(msg):
                            f.write(json.dumps(row) + "\n")
            except websockets.exceptions.InvalidStatusCode as e:
                if e.status_code in (401, 403, 429):
                    raise stop(root, f"HTTP {e.status_code} na conexão ao vivo") from None
            except (OSError, asyncio.TimeoutError, websockets.exceptions.WebSocketException):
                pass
            finally:
                f.write(json.dumps([int(time.time() * 1000), "", "OFF"]) + "\n")
            if time.time() < end:
                tries += 1
                if tries > RETRIES:
                    raise Blocked("PAROU: mais de 3 reconexões no bloco")
                await asyncio.sleep(5 * tries)


# --- Conta ---
def rows(path: Path) -> list[list[Any]]:
    out = []
    try:
        with gzip.open(path, "rt") as f:
            for line in f:
                out.append(json.loads(line))
    except (EOFError, ValueError, zlib.error):   # gravação interrompida: usa o que ficou inteiro
        pass
    return out


def online(data: list[list[Any]], start: float) -> list[tuple[float, float]]:
    """Trechos com conexão, em ms, limitados ao bloco mais 5 minutos."""
    limit, out, since = (start + HOURS + max(HORIZONS)) * 1000, [], None
    last = start * 1000
    for r in data:
        if r[2] == "ON":
            since = max(r[0], start * 1000)
        elif r[2] == "OFF" and since is not None:
            out.append((since, min(r[0], limit)))
            since = None
        else:
            last = max(last, r[0])
    if since is not None:
        out.append((since, min(last, limit)))
    return [x for x in out if x[1] > x[0]]


def markouts(data: list[list[Any]], start: float) -> tuple[list[Row], float, list[int]]:
    """Margem bruta do maker em cada negócio, em bp; parte do bloco com conexão; e conferência do lado agressor [certos, total]."""
    spans = online(data, start)
    books: dict[str, tuple[list[int], list[float | None], list[float | None]]] = defaultdict(lambda: ([], [], []))
    for r in sorted((r for r in data if r[2] == "B"), key=lambda r: r[0]):
        t, b, a = books[r[1]]
        t.append(r[0])
        b.append(r[3])
        a.append(r[4])
    first, final = start * 1000, (start + HOURS) * 1000
    seen, out, side = set(), [], [0, 0]
    for r in data:
        if r[2] != "T" or not first <= r[0] < final or (r[0], r[1], r[8]) in seen or r[6] == r[7]:
            continue
        seen.add((r[0], r[1], r[8]))
        span = next((s for s in spans if s[0] <= r[0] <= s[1]), None)
        t, bids, asks = books[r[1]]
        k = bisect.bisect_left(t, r[0]) - 1      # topo imediatamente antes do negócio
        if span and k >= 0 and t[k] >= span[0] and bids[k] and asks[k] and r[4] != (bids[k] + asks[k]) / 2:  # type: ignore[operator]
            side[1] += 1
            side[0] += (r[4] > (bids[k] + asks[k]) / 2) == (r[3] == "B")  # type: ignore[operator]
        sign, maker = (-1, r[7]) if r[3] == "B" else (1, r[6])
        row = {"t": r[0], "coin": r[1], "maker": maker, "usd": r[4] * r[5]}
        for h in HORIZONS:
            at = r[0] + h * 1000
            k = bisect.bisect_right(t, at) - 1
            ok = span and at <= span[1] and k >= 0 and t[k] >= span[0] and bids[k] and asks[k]
            row[f"m{h}"] = sign * ((bids[k] + asks[k]) / 2 / r[4] - 1) * 1e4 if ok else None  # type: ignore[operator]
        out.append(row)
    covered = sum(max(0, min(b, final) - max(a, first)) for a, b in spans) / (HOURS * 1000)
    return out, covered, side


def leaders(trades: list[Row]) -> dict[str, set[str]]:
    """Os 5 maiores makers de cada mercado, por volume."""
    volume: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for r in trades:
        volume[r["coin"]][r["maker"]] += r["usd"]
    return {c: set(sorted(v, key=lambda m: -v[m])[:TOP]) for c, v in volume.items()}


def margins(trades: list[Row], h: int = MAIN) -> dict[str, float]:
    """Margem bruta por mercado, ponderada pelo valor de cada negócio."""
    total: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in trades:
        if r[f"m{h}"] is not None:
            total[r["coin"]][0] += r["usd"] * r[f"m{h}"]
            total[r["coin"]][1] += r["usd"]
    return {c: a / b for c, (a, b) in total.items() if b}


def income(gross: dict[str, float], chosen: list[str], table: dict[str, Row], key: str) -> float:
    """Dólares por mês com 5% do volume de cada mercado escolhido. Mercado sem medida vale zero."""
    return sum(SHARE * table[c]["volume"] * 30 * (gross[c] - table[c][key]) / 1e4 for c in chosen if c in gross)


def interval(trades: list[Row], chosen: list[str], table: dict[str, Row], key: str) -> tuple[float, float]:
    """Intervalo de 95% da renda, sorteando trechos de 15 minutos."""
    parts: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    for r in trades:
        if r["coin"] in chosen and r[f"m{MAIN}"] is not None:
            p = parts[int(r["t"] // (SEGMENT * 1000))][r["coin"]]
            p[0] += r["usd"] * r[f"m{MAIN}"]
            p[1] += r["usd"]
    pool, rng, out = list(parts.values()), random.Random(50), []
    for _ in range(DRAWS if pool else 0):
        total: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
        for p in rng.choices(pool, k=len(pool)):
            for c, (a, b) in p.items():
                total[c][0] += a
                total[c][1] += b
        out.append(income({c: a / b for c, (a, b) in total.items() if b}, chosen, table, key))
    out.sort()
    return (out[int(.025 * len(out))], out[int(.975 * len(out)) - 1]) if out else (0.0, 0.0)


def verdict(blocks: int, lost: float, side: float, low_fee: float, start_fee: float, floor: float) -> tuple[str, str]:
    if blocks < MIN_BLOCKS or lost > MAX_LOST or side < SIDE_OK:
        return "INCONCLUSIVO", "dados insuficientes"
    if low_fee < GOAL:
        return "PARAR", "não alcança a meta nem com a taxa da Faixa 3"
    if start_fee >= GOAL and floor > 0:
        return "SEGUE", "alcança a meta com a taxa da Faixa 0"
    return "INCONCLUSIVO", "alcança com a Faixa 3, mas não com segurança na Faixa 0"


def report(root: Path) -> Row:
    table = {r["coin"]: r for r in json.loads((root / "snapshot.json").read_text())["chosen"]}
    trades, cover, side = {}, {}, [0, 0]
    for b, start in BLOCKS.items():
        path = root / f"live-{b}.jsonl.gz"
        t, c, s = markouts(rows(path), start) if path.exists() else ([], 0.0, [0, 0])
        cover[b] = c
        if c >= MIN_COVER:
            trades[b] = t
            side = [side[0] + s[0], side[1] + s[1]]
    pick, test = [r for b in CHOOSE for r in trades.get(b, [])], [r for b in MEASURE for r in trades.get(b, [])]
    big_pick, big = leaders(pick), leaders(test)
    small_pick = [r for r in pick if r["maker"] not in big_pick[r["coin"]]]
    small = [r for r in test if r["maker"] not in big[r["coin"]]]
    before, after = margins(small_pick), margins(small)
    chosen = {k: sorted(c for c, m in before.items() if m > table[c][k]) for k in ("fee0", "fee3")}
    money = {k: income(after, chosen[k], table, k) for k in chosen}
    ranges = {k: interval(small, chosen[k], table, k) for k in chosen}
    lost = 1 - sum(cover[b] for b in trades) / len(trades) if trades else 1.0
    right = side[0] / side[1] if side[1] else 0.0
    if trades and not (pick and test):
        lost = 1.0
    word, why = verdict(len(trades), lost, right, money["fee3"], money["fee0"], ranges["fee0"][0])

    def average(group: list[Row], h: int = MAIN) -> float | None:
        good = [r for r in group if r[f"m{h}"] is not None]
        return sum(r["usd"] * r[f"m{h}"] for r in good) / sum(r["usd"] for r in good) if good else None
    volume = {c: sum(r["usd"] for r in test if r["coin"] == c) for c in table}
    largest = [r for r in test if r["maker"] in big[r["coin"]]]
    return {"verdict": word, "why": why, "month": money, "month_range_95": ranges, "chosen": chosen, "blocks": cover, "lost": lost, "side_agreement": right,
            "gross_bp": {f"{n}_{h}s": average(g, h) for n, g in (("small", small), ("largest", largest), ("all", test)) for h in HORIZONS},
            "small_by_block": {b: average([r for r in t if r["maker"] not in leaders(t)[r["coin"]]]) for b, t in trades.items()},
            "markets": {c: {"before": before.get(c), "after": after.get(c), "fee0": table[c]["fee0"], "volume_day": table[c]["volume"], "seen_usd": volume[c],
                            "top5_share": sum(r["usd"] for r in largest if r["coin"] == c) / volume[c] if volume[c] else None,
                            "makers": len({r["maker"] for r in test if r["coin"] == c})} for c in table}, "trades": [len(pick), len(test)]}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    if mode == "record":
        asyncio.run(record(root, sys.argv[3]))
        return
    result = snapshot(root) if mode == "snapshot" else report(root)
    (root / f"{mode}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
