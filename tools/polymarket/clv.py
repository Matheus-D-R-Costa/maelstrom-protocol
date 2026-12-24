"""Teste de CLV pré-registrado (D-035), 100% offline.

Uso: python3 -m tools.polymarket.clv structure|run PASTA_BRUTOS [PASTA_SAIDA]
`structure` só conta amostra; `run` calcula o resultado uma única vez.
Plano: maelstrom-docs/plans/2026-12-24-polymarket-clv.md
"""
from __future__ import annotations

import json
import random
import re
import statistics as st
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path

CUT, MID = 1780272000, 1788220800  # 2026-06-01 e 2026-09-01, 00:00 UTC
FEE, SEED, REPS = 0.05, 20261224, 2000
GAME = re.compile(r"\bvs\.? |O/U|^Spread|win on 20\d\d-|end in a draw|Both Teams", re.I)
ESPORT = re.compile(r"^(LoL|Counter-Strike|CS2|Dota|Valorant|Call of Duty|Rainbow|Overwatch|Mobile Legends|Honor of Kings)", re.I)
SOCCER = re.compile(r"win on 20\d\d-|end in a draw|Both Teams|\bFC\b|\bCF\b", re.I)


def category(q: str) -> str:
    return "e-sports" if ESPORT.search(q) else "futebol" if SOCCER.search(q) else "outros"


class Book:
    """Compras taker por lado; preço justo = meio entre um lado e 1 menos o outro."""

    def __init__(self, rows: list[dict]):
        self.l: dict[str, list[tuple[int, str, float]]] = defaultdict(list)
        for x in rows:
            self.l[x["token_id"]].append((x["timestamp"], x["proxy_wallet"], x["price"]))
        self.ts = {k: [a[0] for a in v] for k, v in self.l.items()}
        ks = list(self.l)
        self.other = {ks[0]: ks[1], ks[1]: ks[0]} if len(ks) == 2 else {}

    def last(self, tok: str, t: int, skip: str | None) -> float | None:
        i = bisect_right(self.ts[tok], t) - 1
        while i >= 0 and self.l[tok][i][1] == skip:
            i -= 1
        return self.l[tok][i][2] if i >= 0 and t - self.ts[tok][i] <= 1800 else None

    def fair(self, tok: str, t: int, skip: str | None = None) -> float | None:
        a, b = self.last(tok, t, skip), self.last(self.other[tok], t, skip)
        return None if a is None or b is None else (a + 1 - b) / 2

    def follower(self, tok: str, t: int, w: str, delay: int, limit: int) -> tuple[int, float] | None:
        for i in range(bisect_left(self.ts[tok], t + delay), len(self.l[tok])):
            a, who, p = self.l[tok][i]
            if a > min(t + delay + 1800, limit):
                return None
            if who != w:
                return a, p
        return None


def fee(p: float) -> float:
    return FEE * p * (1 - p)


def measure(b: Book, tok: str, t: int, w: str, delay: int, limit: int, horizon) -> dict | None:
    f = b.follower(tok, t, w, delay, limit)
    if not f:
        return None
    end, now = b.fair(tok, horizon(f[0]), w), b.fair(tok, f[0], w)
    if end is None:
        return None
    return {"net": end - f[1] - fee(f[1]), "gross": None if now is None else end - now, "paid": end - f[1], "pf": f[1]}


def market(m: dict, rows: list[dict]) -> tuple[str, list[dict], dict] | None:
    """(tipo, entradas, dados do mercado). Tipo 'g' = jogo limpo; 'n' = fora de jogos."""
    rows = sorted(rows, key=lambda x: x["timestamp"])
    end, game = m["end"], bool(GAME.search(m["question"]))
    b = Book(rows)
    if not b.other:
        return None
    if game and not (2700 <= rows[-1]["timestamp"] - end <= 21600 and all(b.last(k, end, None) is not None for k in b.l)):
        return None
    limit = end - 3600 if game else rows[-1]["timestamp"]
    first, stake, sides = {}, Counter(), defaultdict(set)
    for x in rows:
        t, w = x["timestamp"], x["proxy_wallet"]
        if t + (300 if game else 0) > limit:
            continue
        stake[w] += x["price"] * x["size"]
        sides[w].add(x["token_id"])
        if .1 <= x["price"] <= .9 and w not in first:
            first[w] = (t, x["token_id"], x["price"])
    out = []
    for w, (t, tok, p) in first.items():
        e = {"w": w, "m": m["condition"], "tok": tok, "start": end, "t": t, "p": p, "stake": stake[w],
             "two": len(sides[w]) > 1, "cat": category(m["question"])}
        if game:
            hz = lambda _t: end
            e["d5"] = measure(b, tok, t, w, 300, limit, hz)
            e["d1"] = measure(b, tok, t, w, 60, limit, hz)
            e["g2"] = measure(b, tok, t, w, 300, end - 7200, hz)
            a, c = b.fair(tok, t, w), b.fair(tok, end, w)
            e["own"] = None if a is None or c is None else c - p
            e["impact"] = e["d5"]["pf"] - p if e["d5"] else None
        else:
            e["h1"] = measure(b, tok, t, w, 300, limit, lambda f: f + 3600)
            e["h6"] = measure(b, tok, t, w, 300, limit, lambda f: f + 21600)
        out.append(e)
    info = {"start": end, "m": m["condition"]}
    if game:
        tok = min(b.l)
        a, c = b.fair(tok, end - 3600), b.fair(tok, end)
        info |= {"tok": tok, "move": None if a is None or c is None else c - a}
    return ("g" if game else "n"), out, info


def _job(markets: dict, p: Path):
    rows = json.loads(p.read_text()).get("rows")
    return market(markets[p.stem], rows) if rows and p.stem in markets else None


def load(root: Path):
    markets = {m["condition"]: m for f in sorted((root / "markets/teste").glob("*.json"))
               for m in json.loads(f.read_text())["markets"]}
    files = sorted((root / "follower").glob("*.json"))
    need = {p.stem for p in files}
    with Pool(4) as pool:
        res = [r for r in pool.imap(partial(_job, {k: v for k, v in markets.items() if k in need}), files, 20) if r]
    games = [r for r in res if r[0] == "g"]
    return [e for r in games for e in r[1]], [r[2] for r in games], [e for r in res if r[0] == "n" for e in r[1]]


def split(es: list[dict], key: str) -> tuple[list[dict], list[dict]]:
    es = [e for e in es if e.get(key)]
    return [e for e in es if e["start"] < CUT], [e for e in es if e["start"] >= CUT and e["t"] >= CUT]


def eligible(a: list[dict]) -> dict[str, list[dict]]:
    by = defaultdict(list)
    for e in a:
        by[e["w"]].append(e)
    return {w: v for w, v in by.items() if len({e["start"] for e in v}) >= 5
            and sum(e["two"] for e in v) / len(v) <= .3 and st.median(e["stake"] for e in v) >= 5}


def scores(by: dict[str, list[dict]], value) -> tuple[dict[str, float], dict]:
    """Média por horário de início e, depois, encolhimento n/(n+k) para a média geral."""
    obs = {}
    for w, v in by.items():
        g = defaultdict(list)
        for e in v:
            if value(e) is not None:
                g[e["start"]].append(value(e))
        if g:
            obs[w] = [st.fmean(x) for x in g.values()]
    n, groups = sum(map(len, obs.values())), len(obs)
    mu = sum(map(sum, obs.values())) / n
    means = {w: st.fmean(x) for w, x in obs.items()}
    within = sum((y - means[w]) ** 2 for w, x in obs.items() for y in x) / (n - groups)
    msb = sum(len(x) * (means[w] - mu) ** 2 for w, x in obs.items()) / (groups - 1)
    between = (msb - within) / ((n - sum(len(x) ** 2 for x in obs.values()) / n) / (groups - 1))
    k = within / between if between > 0 else 50.0
    return ({w: mu + (means[w] - mu) * len(x) / (len(x) + k) for w, x in obs.items()},
            {"k": k, "mean": mu, "sd_within": within ** .5, "var_between": between, "wallets": groups})


def top(s: dict[str, float]) -> set[str]:
    return set(sorted(s, key=lambda w: (-s[w], w))[:len(s) // 5])


def weighted(es: list[dict]) -> list[float]:
    c = Counter((e["m"], e["tok"]) for e in es)
    return [1 / c[e["m"], e["tok"]] for e in es]


def mean(es: list[dict], value) -> float | None:
    es = [e for e in es if value(e) is not None]
    w = weighted(es)
    return sum(a * value(e) for a, e in zip(w, es)) / sum(w) if es else None


def interval(es: list[dict], value, reps: int = REPS) -> list[float]:
    """O mais largo entre reamostrar por horário de início e por carteira."""
    es, best = [e for e in es if value(e) is not None], None
    w = weighted(es)
    for key in ("start", "w"):
        g = defaultdict(lambda: [0.0, 0.0])
        for a, e in zip(w, es):
            g[e[key]][0] += a * value(e)
            g[e[key]][1] += a
        v, rng, r = list(g.values()), random.Random(SEED), []
        for _ in range(reps):
            s = rng.choices(v, k=len(v))
            r.append(sum(x[0] for x in s) / sum(x[1] for x in s))
        r.sort()
        c = [r[int(.025 * reps)], r[int(.975 * reps) - 1]]
        if best is None or c[1] - c[0] > best[1] - best[0]:
            best = c
    return best


def summary(es: list[dict], key: str = "d5") -> dict:
    es = [e for e in es if e.get(key)]
    out = {"entries": len(es), "wallets": len({e["w"] for e in es}), "sides": len({(e["m"], e["tok"]) for e in es}),
           "starts": len({e["start"] for e in es})}
    for f in ("net", "gross") if es else ():
        v = lambda e: e[key][f]
        if any(v(e) is not None for e in es):
            out[f] = {"mean": mean(es, v), "ci": interval(es, v)}
    return out


def verdict(s: dict, p_random: float, random_mean: float, halves: list[float | None], share: float | None) -> str:
    if s["entries"] < 150 or s["sides"] < 100 or s["starts"] < 60:
        return "INCONCLUSIVO"
    m = s["net"]["mean"]
    if m <= 0 or m <= random_mean:
        return "PARAR"
    ok = m >= .005 and s["net"]["ci"][0] > 0 and p_random < .05 and all(h is not None and h > 0 for h in halves) and share <= .25
    return "PASSAR" if ok else "INCONCLUSIVO"


def pick(b: list[dict], ws) -> list[dict]:
    return [e for e in b if e["w"] in ws]


def old_wallets(root: Path) -> set[str]:
    from tools.polymarket import informed_wallets as iw
    g = iw.select_groups(root, iw.load_markets(root))
    return {(x["wallet"] if isinstance(x, dict) else x) for k in ("informed", "control") for x in g[k]}


def analyze(games: list[dict], info: list[dict], others: list[dict], old: set[str], draws: int = 1000) -> dict:
    a, b = split(games, "d5")
    el, gross, net = eligible(a), lambda e: e["d5"]["gross"], lambda e: e["d5"]["net"]
    s, fit = scores(el, gross)
    sel = top(s)
    chosen = pick(b, sel)
    main = summary(chosen)
    rng, pool, bw = random.Random(SEED), sorted(s), defaultdict(list)
    for e in b:
        bw[e["w"]].append(e)
    rand = sorted(mean([e for w in rng.sample(pool, len(sel)) for e in bw.get(w, [])], net) for _ in range(draws))
    halves = [mean([e for e in chosen if e["start"] < MID], net), mean([e for e in chosen if e["start"] >= MID], net)]
    gain = defaultdict(float)
    for w, e in zip(weighted(chosen), chosen):
        gain[e["start"]] += w * net(e)
    total = sum(gain.values())
    share = max(gain.values()) / total if total > 0 else None
    p = sum(r >= main["net"]["mean"] for r in rand) / draws
    out = {"verdict": verdict(main, p, st.fmean(rand), halves, share), "eligible": len(s), "selected": len(sel), "fit": fit,
           "main": main, "random": {"mean": st.fmean(rand), "p95": rand[int(.95 * draws)], "p": p}, "halves": halves, "top_start_share": share,
           "all_eligible": summary(pick(b, s)), "formation_selected": summary(pick(a, sel))}
    # --- Só descritivo ---
    size = {}
    for name, keep in (("5-100", lambda v: v < 100), (">=100", lambda v: v >= 100)):
        ss, _ = scores({w: v for w, v in el.items() if keep(st.median(e["stake"] for e in v))}, gross)
        size[name] = pick(b, top(ss))
    diff, starts = [], sorted({e["start"] for v in size.values() for e in v})
    parts = [defaultdict(lambda: [0.0, 0.0]) for _ in size]
    for g, es in zip(parts, size.values()):
        for w, e in zip(weighted(es), es):
            g[e["start"]][0] += w * net(e)
            g[e["start"]][1] += w
    for _ in range(REPS):
        d = rng.choices(starts, k=len(starts))
        m = [(sum(g[x][0] for x in d), sum(g[x][1] for x in d)) for g in parts]
        if all(x[1] for x in m):
            diff.append(m[0][0] / m[0][1] - m[1][0] / m[1][1])
    diff.sort()
    out["size"] = {k: summary(v) for k, v in size.items()} | {"diff_ci": [diff[int(.025 * len(diff))], diff[int(.975 * len(diff)) - 1]]}
    so, _ = scores(el, lambda e: e["own"])
    own = top(so)
    out["self_impact"] = {"overlap": len(own & sel), "selected_by_own": summary(pick(b, own)),
                          "own_clv_mean": mean(pick(b, own), lambda e: e["own"]),
                          "price_move_selected": mean(chosen, lambda e: e["impact"]), "price_move_by_own": mean(pick(b, own), lambda e: e["impact"])}
    flow, tok = Counter(), {i["m"]: i["tok"] for i in info}
    for e in b:
        if e["w"] in s:
            flow[e["m"]] += (s[e["w"]] - fit["mean"]) * (1 if e["tok"] == tok[e["m"]] else -1)
    xy = [(flow[i["m"]], i["move"]) for i in info if i["m"] in flow and i["move"] is not None]
    out["flow"] = {"markets": len(xy), "corr": st.correlation(*zip(*xy)) if len(xy) > 2 and len(set(x for x, _ in xy)) > 1 and len(set(y for _, y in xy)) > 1 else None}
    allb = [e for e in games if e["start"] >= CUT and e["t"] >= CUT and e["w"] in sel]
    s1, _ = scores({w: v for w, v in el.items() if not any(e["two"] for e in v)}, gross)
    out["sensitivity"] = {"delay_1min": summary(allb, "d1"), "gap_2h": summary(allb, "g2"), "never_two_sided": summary(pick(b, top(s1))),
                          "without_d025": summary([e for e in chosen if e["w"] not in old])}
    out["category"] = {c: summary([e for e in chosen if e["cat"] == c]) for c in sorted({e["cat"] for e in chosen})}
    out["non_games"] = {}
    for h in ("h1", "h6"):
        x, y = split(others, h)
        z = eligible(x)
        if len(z) >= 10:
            sn, _ = scores(z, lambda e: e[h]["gross"])
            out["non_games"][h] = {"eligible": len(sn), "selected": summary(pick(y, top(sn)), h), "all_eligible": summary(pick(y, sn), h)}
        else:
            out["non_games"][h] = {"eligible": len(z)}
    return out


def structure(games: list[dict], info: list[dict]) -> dict:
    a, b = split(games, "d5")
    el = eligible(a)
    flat = [e for v in el.values() for e in v]
    miss = {w for w, v in el.items() if len({e["start"] for e in v if e["d5"]["gross"] is not None}) < 5}
    return {"markets": len(info), "formation": sum(i["start"] < CUT for i in info), "eligible": len(el),
            "eligible_entries": len(flat), "with_fair_at_follower": sum(e["d5"]["gross"] is not None for e in flat) / len(flat),
            "wallets_below_5_with_fair": len(miss), "test_entries_eligible": len(pick(b, el))}


def main(argv: list[str]) -> None:
    root = Path(argv[1])
    games, info, others = load(root)
    if argv[0] == "structure":
        print(json.dumps(structure(games, info), indent=1))
    elif argv[0] == "run":
        out = Path(argv[2])
        if (out / "result.json").exists():
            raise SystemExit("resultado já existe: o plano prevê uma única execução")
        res = {"structure": structure(games, info)} | analyze(games, info, others, old_wallets(root))
        out.mkdir(parents=True, exist_ok=True)
        (out / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
        print(json.dumps(res, indent=1, ensure_ascii=False))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
