"""Porta de tamanho e preço da venda de volatilidade na Derive (D-058). Só leitura pública; não calcula retorno.

Uso: python3 -m tools.options.derive_gate repeat|report PASTA   (a coleta de 31/12 usou a versão do commit ec35979)
Plano: maelstrom-docs/plans/2026-12-31-opcoes-derive-porta.md
"""
from __future__ import annotations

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

Row = dict[str, Any]
API, DERIBIT = "https://api.derive.xyz/v3", "https://www.deribit.com/api/v2"
CAP, PHOTOS, GAP = 226, 3, 1800                                  # 122 já usadas + 104 aprovadas para a repetição
BIG, SMALL, SELL = 20e6, 10e6, 500_000                         # prêmio por mês; nocional por dia
FAIR, UNFAIR = 1.0, 2.75                                         # pontos de vol pior que a Deribit
EXPIRY, STRIKES = 20270129, 3                                    # vencimento mensal, listado nas duas bolsas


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
def tidy(trades: list[Row]) -> Row:
    """Prêmio de uma página, contado uma vez por negócio: só o lado de quem tomou a oferta."""
    taker = [t for t in trades if t["liquidity_role"] == "taker"]
    paid = lambda x: sum(float(t["trade_price"]) * float(t["trade_amount"]) for t in x)
    return {"rows": len(trades), "taker_rows": len(taker), "premium": paid(taker), "block": paid([t for t in taker if t.get("rfq_id") or t.get("block_trade_id")]),
            "notional": sum(float(t["index_price"]) * float(t["trade_amount"]) for t in taker)}


def census(n: Net, s: Row) -> Row:
    """Lê as páginas que faltam. Se o total de uma metade mudou, as páginas antigas não servem mais: PARA."""
    for h in s["halves"]:
        for page in (p for p in range(1, h["num"] + 1) if str(p) not in h["pages"]):
            ask = {"currency": "BTC", "instrument_type": "option", "from_timestamp": h["window"][0], "to_timestamp": h["window"][1], "page": page, "page_size": 1000}
            got = n.http(API + "/public/get_trade_history", ask) or n.http(API + "/public/get_trade_history", ask)
            if got and got["pagination"]["count"] != h["count"]:
                raise Stop("PAROU: o histórico mudou de tamanho")
            if got and got["trades"]:
                h["pages"][str(page)] = tidy(got["trades"])
    return s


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


# --- Item 3: fotos ---
def pick_strikes(tickers: dict[str, Row]) -> list[list[str]]:
    """Pares de compra e venda nos preços de exercício mais próximos do preço futuro; o primeiro é o do dinheiro."""
    priced = {n: t for n, t in tickers.items() if t.get("option_pricing")}
    pairs = [(n, n[:-1] + "P") for n in priced if n.endswith("-C") and n[:-1] + "P" in priced]
    return [list(p) for p in sorted(pairs, key=lambda p: abs(parse(p[0])[1] - float(priced[p[0]]["option_pricing"]["f"])))[:STRIKES]]


def photo(n: Net) -> Row:
    out: Row = {"at": time.time(), "pairs": []}
    tickers = (n.http(API + "/public/get_tickers", {"instrument_type": "option", "currency": "BTC", "expiry_date": EXPIRY}) or {}).get("tickers", {})
    for name in [x for pair in pick_strikes(tickers) for x in pair]:
        t, (end, strike, call) = tickers[name], parse(name)
        years, o = (end - time.time()) / 31_536_000, t["option_pricing"]
        rival = n.http(f"{DERIBIT}/public/get_order_book?instrument_name={deribit_name(name)}&depth=1")
        mine = implied(float(t["b"]) / float(o["df"]), float(o["f"]), strike, years, call) if float(t["b"] or 0) > 0 else None
        f = rival and rival.get("underlying_price")
        theirs = implied(rival["best_bid_price"] * f, f, strike, years, call) if f and rival.get("best_bid_price") else None
        out["pairs"].append({"name": name, "derive": mine, "deribit": theirs})
    return out


def judge_price(photos: list[Row]) -> tuple[str, float | None]:
    pairs = [x for p in photos for x in p["pairs"] if x["deribit"] is not None]
    gaps = [100 * (x["deribit"] - x["derive"]) if x["derive"] is not None else math.inf for x in pairs]      # sem comprador na Derive conta como pior caso
    if len(photos) < PHOTOS or len(gaps) < 8:
        return "INCONCLUSIVO", None
    gap = statistics.median(gaps)
    return "SEGUE" if gap <= FAIR else "PARAR" if gap > UNFAIR else "INCONCLUSIVO", gap


def report(s: Row, first: list[Row], again: list[Row]) -> Row:
    """O item 2 usa as fotos de 31/12, que já decidiram; o item 3 usa só a repetição."""
    months = monthly(s["halves"])
    price, gap = judge_price(again)
    depth = "SEGUE" if len(first) == PHOTOS and all(p["usd"] >= SELL for p in first) else "INCONCLUSIVO"
    items = {"1. tamanho": judge_size(months), "2. venda": depth, "3. preço": price}
    return {"items": items, "months": months, "gap_points": gap, "sellable_usd": [p["usd"] for p in first], "stop": "PARAR" in items.values()}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    save = lambda name, out: (root / name).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    load = lambda what: [json.loads(p.read_text()) for p in sorted(root.glob(what))]
    if mode == "report":
        out = report(load("size-full.json")[0], load("photo-*.json"), load("repeat-*.json"))
        save("report-2.json", out)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    if mode != "repeat":
        raise Stop("modo desconhecido")
    n = Net(root)
    for k in range(1, PHOTOS + 1):
        began = time.time()
        out = photo(n)
        save(f"repeat-{k}.json", out)
        print(k, n.total, out["pairs"], flush=True)
        if k == 1:                                                # a leitura do histórico cabe no intervalo entre as fotos
            save("size-full.json", census(n, load("size.json")[0]))
        if k < PHOTOS:
            time.sleep(max(0.0, began + GAP - time.time()))


if __name__ == "__main__":
    main()
