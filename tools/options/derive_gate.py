"""Porta de tamanho e preço da venda de volatilidade na Derive (D-058). Só leitura pública; não calcula retorno.

Uso: python3 -m tools.options.derive_gate size|photo|report PASTA
Plano: maelstrom-docs/plans/2026-12-31-opcoes-derive-porta.md
"""
from __future__ import annotations

import asyncio
import gzip
import json
import math
import random
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import websockets

Row = dict[str, Any]
API, WS, DERIBIT = "https://api.derive.xyz/v3", "wss://api.derive.xyz/v3/ws", "https://www.deribit.com/api/v2"
CAP, PHOTO_CALLS, PHOTOS, GAP = 150, 18, 3, 1800
MONTHS = [(2026, m) for m in range(6, 12)]                       # junho a novembro: os 6 últimos meses completos
BIG, SMALL, SELL, DROP = 20e6, 10e6, 500_000, .02               # prêmio por mês; nocional por dia; pontos abaixo da referência
FAIR, UNFAIR = 1.0, 2.75                                         # pontos de vol pior que a Deribit
DAYS, NEAR, STRIKES = (20, 40), 30, 3


class Stop(SystemExit):
    pass


class Net:
    """Uma consulta por segundo, com teto e memória em disco. Bloqueio encerra tudo."""

    def __init__(self, root: Path):
        root.mkdir(parents=True, exist_ok=True)
        self.root, self.log, self.block, self.next = root, root / "calls.txt", root / "BLOQUEIO.txt", 0.0
        self.total = len(self.log.read_text().splitlines()) if self.log.exists() else 0

    def halt(self, why: str) -> None:
        self.block.write_text(why + "\n")
        raise Stop("PAROU: " + why)

    def spend(self, label: str, n: int = 1) -> None:
        if self.block.exists():
            raise Stop("PAROU antes: " + self.block.read_text())
        if self.total + n > CAP:
            raise Stop("PAROU: teto de consultas")
        self.total += n
        with self.log.open("a") as f:
            f.write(f"{int(time.time())} {label}\n" * n)
        time.sleep(max(0.0, self.next - time.time()))
        self.next = time.time() + n

    def keep(self, kind: str, value: Any) -> None:
        with (self.root / "raw.jsonl.gz").open("ab") as f:
            f.write(gzip.compress((json.dumps([time.time(), kind, value]) + "\n").encode()))

    def http(self, url: str, body: Row | None = None) -> Any:
        """Resultado, ou None se falhou. Só bloqueio para tudo."""
        label = "/".join(url.split("?")[0].split("/")[-1:])
        self.spend(label)
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json", "User-Agent": "research-client/1"})
            with urllib.request.urlopen(req, timeout=60) as f:
                got = json.loads(f.read())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429):
                self.halt(f"HTTP {e.code} em {url.split('/')[2]}")
            got = {"error": {"code": e.code, "message": e.read()[:300].decode(errors="replace")}}
        except (OSError, ValueError) as e:
            got = {"error": {"code": 0, "message": str(e)[:200]}}
        self.keep(label, {"ask": body or url, "got": got})
        if got.get("error"):
            if "rate limit" in str(got["error"]).lower():
                self.halt("limite de uso em " + url.split("/")[2])
            print("falhou:", label, str(got["error"])[:300], flush=True)
            return None
        return got.get("result", got)

    def books(self, names: list[str]) -> dict[str, Row]:
        """Livro de cada opção, até 100 níveis, pelo canal público. Cada canal conta como uma consulta."""
        self.spend("orderbook", len(names))
        channels = {f"orderbook.{n}.1.100": n for n in names}

        async def run() -> dict[str, Row]:
            out: dict[str, Row] = {}
            async with websockets.connect(WS, open_timeout=20, max_size=2 ** 24, user_agent_header="research-client/1") as ws:
                await ws.send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "subscribe", "params": {"channels": list(channels)}}))
                end = time.time() + 20
                while len(out) < len(names) and time.time() < end:
                    try:
                        m = json.loads(await asyncio.wait_for(ws.recv(), max(.1, end - time.time())))
                    except asyncio.TimeoutError:
                        break
                    if m.get("error"):
                        print("falhou: orderbook", str(m["error"])[:300], flush=True)
                        break
                    p = m.get("params") or {}
                    if p.get("channel") in channels:
                        out[channels[p["channel"]]] = p["data"]
            return out

        try:
            got = asyncio.run(run())
        except websockets.exceptions.InvalidStatus as e:
            if e.response.status_code in (401, 403, 429):
                self.halt(f"HTTP {e.response.status_code} em api.derive.xyz")
            got = {}
        except (OSError, websockets.exceptions.WebSocketException) as e:
            print("falhou: orderbook", str(e)[:200], flush=True)
            got = {}
        self.keep("orderbook", got)
        return got


# --- Contas ---
def black(f: float, k: float, t: float, v: float, call: bool) -> float:
    """Preço de Black-76, sem desconto."""
    if v <= 0 or t <= 0:
        return max(0.0, f - k if call else k - f)
    n = lambda x: .5 * math.erfc(-x / math.sqrt(2))
    d = (math.log(f / k) + v * v * t / 2) / (v * math.sqrt(t))
    c = f * n(d) - k * n(d - v * math.sqrt(t))
    return c if call else c - f + k


def implied(price: float, f: float, k: float, t: float, call: bool) -> float | None:
    if not black(f, k, t, 0, call) < price < black(f, k, t, 5, call):
        return None
    low, high = 0.0, 5.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if black(f, k, t, mid, call) < price else (low, mid)
    return high


def parse(name: str) -> tuple[float, float, bool]:
    """Vencimento às 8h UTC, preço de exercício e tipo, a partir de BTC-20270129-70000-C."""
    _, day, strike, kind = name.split("-")
    return datetime.strptime(day, "%Y%m%d").replace(hour=8, tzinfo=timezone.utc).timestamp(), float(strike.replace("_", ".")), kind == "C"


def deribit_name(name: str) -> str:
    asset, day, strike, kind = name.split("-")
    d = datetime.strptime(day, "%Y%m%d")
    return f"{asset}-{d.day}{d.strftime('%b%y').upper()}-{strike}-{kind}"


# --- Item 1: prêmio por mês ---
def windows(year: int, month: int) -> list[tuple[int, int]]:
    """A Derive só aceita 30 dias por pedido: cada mês vira duas metades."""
    at = lambda m, d: int(datetime(year, m, d, tzinfo=timezone.utc).timestamp() * 1000)
    return [(at(month, 1), at(month, 16) - 1), (at(month, 16), at(month + 1, 1) - 1)]


def tidy(trades: list[Row]) -> Row:
    """Prêmio de uma página, contado uma vez por negócio: só o lado de quem tomou a oferta."""
    taker = [t for t in trades if t["liquidity_role"] == "taker"]
    paid = lambda x: sum(float(t["trade_price"]) * float(t["trade_amount"]) for t in x)
    return {"rows": len(trades), "taker_rows": len(taker), "premium": paid(taker), "block": paid([t for t in taker if t.get("rfq_id") or t.get("block_trade_id")]),
            "notional": sum(float(t["index_price"]) * float(t["trade_amount"]) for t in taker)}


def size(n: Net) -> Row:
    halves, budget = [], CAP - n.total - PHOTOS * PHOTO_CALLS - 6
    ask = lambda w, page: n.http(API + "/public/get_trade_history", {"currency": "BTC", "instrument_type": "option", "from_timestamp": w[0], "to_timestamp": w[1], "page": page, "page_size": 1000})
    for ym in MONTHS:
        for w in windows(*ym):
            got = ask(w, 1)
            if got is None:
                got = ask(w, 1)
            halves.append({"month": "%d-%02d" % ym, "window": w, "count": got and got["pagination"]["count"], "num": got and got["pagination"]["num_pages"], "pages": {1: tidy(got["trades"])} if got and got["trades"] else {}})
    budget -= 12
    rng = random.Random(58)
    while budget > 0:                                            # sorteia páginas sempre na metade com menor fração lida
        open_ = [h for h in halves if h["num"] and len(h["pages"]) + len(h.get("lost", [])) < h["num"]]
        if not open_:
            break
        h = min(open_, key=lambda h: len(h["pages"]) / h["num"])
        page = rng.choice([p for p in range(1, h["num"] + 1) if p not in h["pages"] and p not in h.get("lost", [])])
        got, budget = ask(h["window"], page), budget - 1
        if got and got["trades"]:
            h["pages"][page] = tidy(got["trades"])
        else:
            h.setdefault("lost", []).append(page)
    vaults = n.http(API + "/public/get_vaults", {"page": 1, "page_size": 1000}) or {"vaults": []}
    keep = [{"name": v["name"], "nav_usd": v["nav_usd"] and round(float(v["nav_usd"])), "whitelist_only": v["whitelist_only"], "closed": v["protocol"]["closed"], "protocol_fee_share_bps": v["protocol"]["protocol_fee_share_bps"],
             **{k: v["protocol"]["config"][k] for k in ("cooldown_sec", "management_fee_bps", "performance_fee_bps", "max_slippage_bps")}} for v in vaults["vaults"]]
    return {"halves": halves, "vaults": sorted(keep, key=lambda v: -(v["nav_usd"] or 0))}


def monthly(halves: list[Row]) -> list[Row]:
    """Prêmio estimado de cada mês e faixa de 95%, sorteando de novo as páginas lidas. Mês lido inteiro não tem incerteza."""
    rng, out = random.Random(1), []
    for month in dict.fromkeys(h["month"] for h in halves):
        mine = [h for h in halves if h["month"] == month]
        if any(not h["pages"] or not h["num"] for h in mine):
            out.append({"month": month, "premium": None})
            continue

        def total(pick: bool, key: str = "premium") -> float:
            s = 0.0
            for h in mine:
                got = list(h["pages"].values())
                seen = [rng.choice(got) for _ in got] if pick and len(got) < h["num"] else got
                s += sum(p[key] for p in seen) * (h["count"] / sum(p["rows"] for p in seen) if len(got) < h["num"] else 1)
            return s

        few = any(len(h["pages"]) < min(3, h["num"]) for h in mine)
        draws = sorted(total(True) for _ in range(2000))
        best = total(False)
        out.append({"month": month, "premium": best, "low": 0.0 if few else draws[49], "high": math.inf if few else draws[1949], "block_share": total(False, "block") / best if best else None,
                    "notional": total(False, "notional"), "read": sum(len(h["pages"]) for h in mine) / sum(h["num"] for h in mine)})
    return out


def judge_size(months: list[Row]) -> str:
    """SEGUE e PARAR precisam valer no lado desfavorável da faixa de cada mês."""
    if len(months) < 6 or any(m["premium"] is None for m in months):
        return "INCONCLUSIVO"
    low, high = [m["low"] for m in months], sorted(m["high"] for m in months)
    if statistics.median(low) >= BIG:
        return "SEGUE"
    return "PARAR" if statistics.median(high) < SMALL or statistics.mean(high[:-1]) < SMALL else "INCONCLUSIVO"


# --- Itens 2 e 3: fotos ---
def pick_expiries(names: list[str], now: float) -> list[str]:
    days = {n.split("-")[1]: (parse(n)[0] - now) / 86400 for n in names}
    return sorted(sorted((d for d in days if DAYS[0] <= days[d] <= DAYS[1]), key=lambda d: abs(days[d] - NEAR))[:2])


def pick_strikes(tickers: dict[str, Row]) -> list[list[str]]:
    """Pares de compra e venda nos preços de exercício mais próximos do preço futuro; o primeiro é o do dinheiro."""
    priced = {n: t for n, t in tickers.items() if t.get("option_pricing")}
    pairs = [(n, n[:-1] + "P") for n in priced if n.endswith("-C") and n[:-1] + "P" in priced]
    return [list(p) for p in sorted(pairs, key=lambda p: abs(parse(p[0])[1] - float(priced[p[0]]["option_pricing"]["f"])))[:STRIKES]]


def sellable(name: str, ticker: Row, book: Row, now: float) -> float:
    """Nocional que o livro compra até 2 pontos de vol abaixo da referência."""
    o, (end, strike, call) = ticker["option_pricing"], parse(name)
    floor = float(o["df"]) * black(float(o["f"]), strike, (end - now) / 31_536_000, float(o["i"]) - DROP, call)
    return sum(float(q) for p, q in book["bids"] if float(p) >= floor) * float(ticker["I"])


def photo(n: Net, names: list[str] | None = None) -> Row:
    now = time.time()
    if names is None:
        names, page = [], 1
        while page <= 3:
            got = n.http(API + "/public/get_all_instruments", {"expired": False, "instrument_type": "option", "currency": "BTC", "page": page, "page_size": 1000})
            names += [i["instrument_name"] for i in got["instruments"]] if got else []
            if not got or page >= got["pagination"]["num_pages"]:
                break
            page += 1
    out: Row = {"at": now, "expiries": pick_expiries(names, now), "options": [], "pairs": []}
    for day in out["expiries"]:
        got = n.http(API + "/public/get_tickers", {"instrument_type": "option", "currency": "BTC", "expiry_date": int(day)})
        tickers = (got or {}).get("tickers", {})
        strikes = pick_strikes(tickers)
        for name in strikes[0] if strikes else []:
            t, (end, strike, call) = tickers[name], parse(name)
            years, o = (end - time.time()) / 31_536_000, t["option_pricing"]
            rival = n.http(f"{DERIBIT}/public/get_order_book?instrument_name={deribit_name(name)}&depth=1")
            mine = implied(float(t["b"]) / float(o["df"]), float(o["f"]), strike, years, call) if float(t["b"] or 0) > 0 else None
            f = rival and rival.get("underlying_price")
            theirs = implied(rival["best_bid_price"] * f, f, strike, years, call) if f and rival.get("best_bid_price") else None
            out["pairs"].append({"name": name, "derive": mine, "deribit": theirs, "derive_mark": float(o["i"]), "deribit_mark": rival and rival.get("mark_iv") and rival["mark_iv"] / 100})
        flat = [x for s in strikes for x in s]
        books = n.books(flat) if flat else {}
        for name in flat:
            out["options"].append({"name": name, "mark_iv": float(tickers[name]["option_pricing"]["i"]), "usd": sellable(name, tickers[name], books[name], time.time()) if name in books else None})
    out["usd"] = sum(o["usd"] or 0 for o in out["options"])
    return out | {"names": names}


def judge_photos(photos: list[Row]) -> tuple[str, str, float | None]:
    """Hoje é véspera de Ano-Novo: falha nos itens 2 e 3 vira INCONCLUSIVO, com uma repetição em dia útil."""
    depth = "SEGUE" if len(photos) == PHOTOS and all(p["usd"] >= SELL for p in photos) else "INCONCLUSIVO"
    pairs = [x for p in photos for x in p["pairs"] if x["deribit"] is not None]
    gaps = [100 * (x["deribit"] - x["derive"]) if x["derive"] is not None else math.inf for x in pairs]      # sem comprador na Derive conta como pior caso
    if len(photos) < PHOTOS or len(gaps) < 8:
        return depth, "INCONCLUSIVO", None
    gap = statistics.median(gaps)
    return depth, "SEGUE" if gap <= FAIR else "FALHOU" if gap > UNFAIR else "INCONCLUSIVO", gap


def report(s: Row, photos: list[Row], holiday: bool = True) -> Row:
    months = monthly(s["halves"])
    depth, price, gap = judge_photos(photos)
    price = ("INCONCLUSIVO" if holiday else "PARAR") if price == "FALHOU" else price
    items = {"1. tamanho": judge_size(months), "2. venda": depth, "3. preço": price}
    return {"items": items, "months": months, "gap_points": gap, "sellable_usd": [p["usd"] for p in photos], "stop": "PARAR" in items.values()}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    save = lambda name, out: (root / name).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    if mode == "report":
        photos = [json.loads(p.read_text()) for p in sorted(root.glob("photo-*.json"))]
        out = report(json.loads((root / "size.json").read_text()), photos)
        save("report.json", out)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    n = Net(root)
    if mode == "size":
        out = size(n)
        save("size.json", out)
        print(n.total, json.dumps(monthly(out["halves"]), indent=1))
        return
    names = None
    for k in range(1, PHOTOS + 1):
        began = time.time()
        out = photo(n, names)
        names = out.pop("names")
        save(f"photo-{k}.json", out)
        print(k, n.total, round(out["usd"]), out["pairs"], flush=True)
        if k < PHOTOS:
            time.sleep(max(0.0, began + GAP - time.time()))


if __name__ == "__main__":
    main()
