"""Porta do Vault de market making na Polymarket (D-036). Só leitura pública.

Uso: python3 -m tools.polymarket.maker_gate collect|analyze PASTA [BRUTOS_D025]
Plano: maelstrom-docs/plans/2026-12-24-polymarket-maker-porta.md
"""
from __future__ import annotations

import calendar
import gzip
import json
import random
import re
import statistics as st
import sys
import time
import urllib.error
import urllib.request
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path

BASE = "https://clob.polymarket.com"
SNAPS, EVERY, MAX_CALLS, PILOT_CALLS = 6, 4 * 3600, 1500, 18
USD = {"0x2791bca1f2de4661ed88a30c99a7a9449aa84174", "0xc011a7e12a19f7b1f670d46f03b03f3342e82dfb"}  # USDC.e e pUSD
# Ordem de prioridade: um mercado com várias etiquetas fica na primeira.
TAGS = ("crypto", "sports", "esports", "finance", "geopolitics", "politics", "economy", "pop-culture", "tech", "weather")
FLOOR, TARGET, MIN_YIELD = 10_000, 33_000, .20
GAME = re.compile(r"\bvs\.? |O/U|^Spread|win on 20\d\d-|end in a draw|Both Teams", re.I)
CRYPTO = re.compile(r"bitcoin|ethereum|solana|\bxrp\b|\bbtc\b|\beth\b|dogecoin|\bbnb\b|hyperliquid|crypto", re.I)


# --- Coleta ---
class Client:
    def __init__(self, root: Path):
        self.log = root / "raw/calls.txt"
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.n = PILOT_CALLS + (len(self.log.read_text().splitlines()) if self.log.exists() else 0)

    def get(self, path: str, body=None):
        for attempt in range(3):
            if self.n >= MAX_CALLS:
                raise SystemExit("PAROU: teto de consultas")
            self.n += 1
            time.sleep(.6)
            code = "erro"
            try:
                r = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None,
                                           headers={"User-Agent": "Mozilla/5.0 research-client", "Content-Type": "application/json"})
                with urllib.request.urlopen(r, timeout=60) as f:
                    code = f.status
                    return json.load(f)
            except urllib.error.HTTPError as e:
                code = e.code
                if code < 500:
                    raise SystemExit(f"PAROU: HTTP {code} em {path[:60]}")
            except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
                pass
            finally:
                with self.log.open("a") as f:
                    f.write(f"{int(time.time())} {code} {path[:90]}\n")
            time.sleep(20 * (attempt + 1))
        raise RuntimeError(f"sem resposta: {path[:60]}")

    def pages(self, path: str, stop=lambda d: False) -> list[dict]:
        out, cur = [], ""
        while cur != "LTE=":
            d = self.get(path + ("&" if "?" in path else "?") + (f"next_cursor={cur}" if cur else ""))
            out += d["data"]
            cur = d["next_cursor"]
            if stop(d["data"]):
                break
        return out


def snapshot(c: Client) -> dict:
    t = int(time.time())
    pool = {}
    for path in ("/rewards/markets/current", "/rewards/markets/current?sponsored=true"):
        for m in c.pages(path):
            assert all(x["asset_address"].lower() in USD for x in m["rewards_config"]), "ativo de recompensa desconhecido"
            pool[m["condition_id"]] = {"rate": m.get("total_daily_rate", 0), "native": m.get("native_daily_rate", 0),
                                       "v": m["rewards_max_spread"], "min": m["rewards_min_size"]}
    empty = lambda d: any(not m["rewards_config"] for m in d)
    q = "/rewards/markets/multi?page_size=500&order_by=rate_per_day&position=DESC"
    for m in c.pages(q, empty):
        if m["condition_id"] in pool:
            pool[m["condition_id"]] |= {"q": m["question"], "tok": m["tokens"][0]["token_id"], "end": m["end_date"],
                                        "vol": m["volume_24hr"], "comp": m["market_competitiveness"]}
    for tag in reversed(TAGS):
        for m in c.pages(q + f"&tag_slug={tag}", empty):
            if m["condition_id"] in pool:
                pool[m["condition_id"]]["cat"] = tag
    want = [k for k, m in pool.items() if m.get("tok") and m.get("cat") != "crypto" and m["rate"] > 0]
    by = {pool[k]["tok"]: k for k in want}
    toks = list(by)
    for i in range(0, len(toks), 500):
        for b in c.get("/books", [{"token_id": x} for x in toks[i:i + 500]]):
            m = pool[by[b["asset_id"]]]
            bids = sorted(((float(x["price"]), float(x["size"])) for x in b["bids"]), reverse=True)
            asks = sorted((float(x["price"]), float(x["size"])) for x in b["asks"])
            near = lambda side: [x for x in side if abs(x[0] - side[0][0]) <= .15]  # v nunca passa de poucos centavos
            m["bids"], m["asks"], m["tick"] = near(bids), near(asks), float(b["tick_size"])
    return {"t": t, "markets": pool}


def collect(root: Path) -> None:
    c, raw = Client(root), root / "raw"
    done = sorted(raw.glob("snap_*.json.gz"))
    while len(done) < SNAPS:
        if done:
            wait = int(done[-1].name[5:15]) + EVERY - time.time()
            if wait > 0:
                time.sleep(wait)
        s = snapshot(c)
        with gzip.open(raw / f"snap_{s['t']}.json.gz", "wt") as f:
            json.dump(s, f)
        done = sorted(raw.glob("snap_*.json.gz"))
        print(f"retrato {len(done)}/{SNAPS} mercados {len(s['markets'])} consultas {c.n}", flush=True)


# --- Etapas 2 e 3 ---
def pool_stats(s: dict) -> dict:
    ms = [m for m in s["markets"].values() if m.get("cat") != "crypto"]
    cat = defaultdict(float)
    for m in s["markets"].values():
        cat[m.get("cat", "outros")] += m["rate"]
    rates = sorted((m["rate"] for m in ms), reverse=True)
    return {"pool": sum(rates), "native": sum(m["native"] for m in ms), "markets": len(ms), "top10_share": sum(rates[:10]) / max(sum(rates), 1e-9),
            "unnamed_pool": sum(m["rate"] for m in ms if not m.get("tok")), "categories": dict(cat)}


def score(v: float, s: float) -> float:
    return ((v - s) / v) ** 2 if 0 <= s < v else 0.0


def rivals(a: float, b: float, wide: bool) -> tuple[float, float]:
    """(favorável, conservadora): menor e maior soma possível dos pontos dos rivais."""
    lo, hi = min(a, b), max(a, b)
    return (max((a + b) / 4, hi / 3), (2 * lo + hi) / 3) if wide else (lo, lo)


def market_terms(m: dict, now: float) -> dict | None:
    """Parâmetros do Vault neste mercado; None se um jogo já começou."""
    if m.get("cat") in ("sports", "esports") or GAME.search(m.get("q", "")):
        end = m.get("end")
        if end and calendar.timegm(time.strptime(end[:19].replace("T", " "), "%Y-%m-%d %H:%M:%S")) <= now:
            return None
    v, size = m["v"] / 100, max(m["min"], 1)
    bids, asks = m.get("bids") or [], m.get("asks") or []
    qb, qa = [x for x in bids if x[1] >= m["min"]], [x for x in asks if x[1] >= m["min"]]
    base = {"rate": m["rate"], "min": size, "cat": m.get("cat", "outros"), "v": m["v"]}
    if v <= 0:
        return None
    if not qb or not qa:  # sem meio definido: a conta favorável supõe zero rivais
        return base | {"S": .25, "fav": 0.0, "cons": None, "cap": 0.0, "dist": None}
    mid = (qb[0][0] + qa[0][0]) / 2
    pts = lambda side: sum(score(v, abs(mid - p)) * n for p, n in side if abs(mid - p) < v)
    wide = .1 <= mid <= .9
    dist = min((qa[0][0] - qb[0][0]) / 2, v / 2)
    cap = sum(p * n for p, n in bids if mid - p < v) + sum((1 - p) * n for p, n in asks if p - mid < v)
    return base | {"S": score(v, dist), "fav": rivals(pts(qb), pts(qa), wide)[0], "cons": rivals(pts(bids), pts(asks), wide)[1], "cap": cap, "dist": dist}


def allocate(terms: list[dict], key: str, capital: float) -> dict:
    """Maximiza a recompensa diária: taxa × S·x ÷ (S·x + rivais), com teto de 5% do capital por mercado."""
    ms = [(t["rate"], t["S"], t[key], t["min"], t["cat"]) for t in terms if t[key] is not None and t["S"] > 0 and t["min"] <= capital * .05]
    top = capital * .05
    pay = lambda r, s, c, x: r * s * x / (s * x + c) if x else 0.0

    def size(lam, r, s, c, m):
        x = ((r * c / (s * lam)) ** .5 - c / s) if c > 0 else 0.0
        if x >= m:
            return min(x, top)
        return m if pay(r, s, c, m) / m >= lam else 0.0

    lo, hi = 1e-12, 1e6
    for _ in range(200):
        lam = (lo * hi) ** .5
        if sum(size(lam, *m[:4]) for m in ms) > capital:
            lo = lam
        else:
            hi = lam
    xs = [size(hi, *m[:4]) for m in ms]
    day, cats = 0.0, defaultdict(float)
    for x, m in zip(xs, ms):
        p = pay(*m[:3], x)
        day += p
        cats[m[4]] += p
    return {"day": day, "yield": day * 365 / capital, "used": sum(xs), "markets": sum(x > 0 for x in xs), "categories": dict(cats)}


def analyze_snapshot(s: dict) -> dict:
    ms = [m for m in s["markets"].values() if m.get("cat") != "crypto" and m["rate"] > 0]
    terms = [t for m in ms if (t := market_terms(m, s["t"]))]
    booked = [t for t in terms if t["cons"] is not None]
    cap = sum(t["cap"] for t in booked)
    out = {"t": s["t"], "pool": pool_stats(s), "quotable_pool": sum(t["rate"] for t in terms), "no_two_sided_pool": sum(t["rate"] for t in terms if t["cons"] is None),
           "eligible_capital": cap, "existing_yield": sum(t["rate"] for t in booked) * 365 / cap if cap else None,
           "median_distance": st.median(t["dist"] for t in booked) if booked else None}
    for name, k in (("100k", 1e5), ("1M", 1e6), ("6M", 6e6)):
        out[name] = {"fav": allocate(terms, "fav", k), "cons": allocate(terms, "cons", k)}
    return out


def gates(pool: float, fav: float, cons: float) -> tuple[str, str]:
    two = "PARAR" if pool < FLOOR else "PASSAR" if pool >= TARGET else "INCONCLUSIVO"
    three = "PARAR" if fav < MIN_YIELD else "PASSAR" if cons >= MIN_YIELD else "INCONCLUSIVO"
    return two, three


# --- Etapa 4: saltos nos dados de D-025 ---
def runs(rows: list[dict], end: int | None, dist: float) -> dict | None:
    """Perda de ordens atropeladas, por par de cotas; preços no espaço do primeiro token."""
    rows = sorted((r for r in rows if end is None or r["timestamp"] <= end), key=lambda r: r["timestamp"])
    if len(rows) < 2 or rows[-1]["timestamp"] == rows[0]["timestamp"]:
        return None
    a = min(r["token_id"] for r in rows)
    ts, px, fair, last = [], [], [], {}
    for r in rows:
        side = r["token_id"] == a
        p = r["price"] if side else 1 - r["price"]
        last[side] = (r["timestamp"], p)
        o = last.get(not side)
        ts.append(r["timestamp"])
        px.append(p)
        fair.append((p + o[1]) / 2 if o and r["timestamp"] - o[0] <= 1800 else p)
    loss, hits, free = 0.0, 0, {1: 0, -1: 0}
    jumps, jfree = {.05: 0, .10: 0}, {.05: 0, .10: 0}
    for i, t in enumerate(ts):
        k = bisect_right(ts, t - t % 60 - 1) - 1
        if k < 0:
            continue
        for sign in (1, -1):  # +1: vendemos acima do meio; -1: compramos abaixo
            quote = fair[k] + sign * dist
            if 0 < quote < 1 and t >= free[sign] and sign * (px[i] - quote) >= .01 - 1e-9:
                later = fair[bisect_right(ts, t + 1800) - 1]
                loss += sign * (later - quote)
                hits += 1
                free[sign] = t + 1800
        b = bisect_right(ts, t - 300) - 1
        for lim in jumps:
            if b >= 0 and t >= jfree[lim] and abs(fair[i] - fair[b]) >= lim - 1e-9:
                jumps[lim] += 1
                jfree[lim] = t + 300
    return {"loss": loss, "days": (ts[-1] - ts[0]) / 86400, "hits": hits, "j5": jumps[.05], "j10": jumps[.10]}


def _jump_job(markets: dict, dist: float, p: Path):
    m, rows = markets.get(p.stem), json.loads(p.read_text()).get("rows")
    if not m or not rows or CRYPTO.search(m["question"]) or "crypto" in (m["fee_type"] or ""):
        return None
    game = bool(GAME.search(m["question"]))
    if game and not 2700 <= max(r["timestamp"] for r in rows) - m["end"] <= 21600:
        return None
    r = runs(rows, m["end"] if game else None, dist)
    return r and r | {"cat": "jogos" if game else "outros"}


def jumps(src: Path, dist: float) -> dict:
    markets = {m["condition"]: m for f in (src / "markets/teste").glob("*.json") for m in json.loads(f.read_text())["markets"]}
    files = sorted((src / "follower").glob("*.json"))
    markets = {p.stem: markets[p.stem] for p in files if p.stem in markets}
    with Pool(4) as pool:
        rs = [r for r in pool.imap(partial(_jump_job, markets, dist), files, 20) if r]
    return {k: jump_stats([r for r in rs if k == "total" or r["cat"] == k]) for k in ("total", "jogos", "outros")}


def jump_stats(rs: list[dict], reps: int = 2000) -> dict:
    ratio = lambda x: sum(r["loss"] for r in x) / sum(r["days"] for r in x)
    rng = random.Random(20261224)
    b = sorted(ratio(rng.choices(rs, k=len(rs))) for _ in range(reps))
    days = sum(r["days"] for r in rs)
    return {"markets": len(rs), "days": days, "loss_per_day": ratio(rs), "ci": [b[int(.025 * reps)], b[int(.975 * reps) - 1]],
            "hits_per_day": sum(r["hits"] for r in rs) / days, "jumps5_per_day": sum(r["j5"] for r in rs) / days, "jumps10_per_day": sum(r["j10"] for r in rs) / days}


def gate_four(reward_day: float, loss: float, top: float) -> str:
    if loss <= 0:
        return "INCONCLUSIVO"
    return "PARAR" if reward_day < 2 * loss else "PASSAR" if reward_day >= 2 * top else "INCONCLUSIVO"


def analyze(root: Path, src: Path) -> dict:
    snaps = []
    for p in sorted((root / "raw").glob("snap_*.json.gz")):
        with gzip.open(p, "rt") as f:
            snaps.append(analyze_snapshot(json.load(f)))
    med = lambda f: st.median(f(s) for s in snaps)
    pool, fav, cons = med(lambda s: s["pool"]["pool"]), med(lambda s: s["1M"]["fav"]["yield"]), med(lambda s: s["1M"]["cons"]["yield"])
    two, three = gates(pool, fav, cons)
    out = {"snapshots": len(snaps), "median": {"pool": pool, "yield_1M_fav": fav, "yield_1M_cons": cons}, "stage2": two, "stage3": three, "stage4": "não rodou"}
    if "PARAR" not in (two, three):
        dist = min(max(round(med(lambda s: s["median_distance"]) * 200) / 200, .005), .03)
        out["jumps"] = {"distance": dist} | jumps(src, dist)
        j = out["jumps"]["total"]
        out["stage4"] = gate_four(cons / 365, j["loss_per_day"], j["ci"][1])
    st_ = [two, three, out["stage4"]]
    out["verdict"] = "PARAR" if "PARAR" in st_ else "PASSAR" if st_ == ["PASSAR"] * 3 else "INCONCLUSIVO"
    return out | {"detail": snaps}


def main(argv: list[str]) -> None:
    root = Path(argv[1])
    if argv[0] == "collect":
        collect(root)
    elif argv[0] == "analyze":
        if len(list((root / "raw").glob("snap_*.json.gz"))) < SNAPS:
            raise SystemExit("faltam retratos")
        r = analyze(root, Path(argv[2]))
        (root / "result.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
        print(json.dumps({k: v for k, v in r.items() if k != "detail"}, indent=1, ensure_ascii=False))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
