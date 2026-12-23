"""Fator tamanho/diluição G1/G2 de 2023 a 2026 (SOMENTE LEITURA, gratuito, só POST /info) — D-019.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-23-hyperliquid-fator-tamanho.md.
Reusa as velas e o *funding* do momentum fora da amostra sem alterá-los; baixa só os dias de *funding* que faltam,
para a pasta própria deste teste.

    python3 -m tools.hyperliquid.size_factor estimate          # offline: moedas da faixa 31–70 e páginas faltantes
    python3 -m tools.hyperliquid.size_factor funding --pilot   # 2 moedas
    python3 -m tools.hyperliquid.size_factor funding                   # após um 429: --max-weight 750
    python3 -m tools.hyperliquid.size_factor manifest
    python3 -m tools.hyperliquid.size_factor analyze           # offline

Rodar só desta máquina local, com IPv4 distinto da OCI (v5b e v6 rodam lá).
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.hyperliquid.gate1_probe import _num
from tools.hyperliquid.momentum import metrics
from tools.hyperliquid.momentum_oos import (
    DAY_MS, FUNDING_PAGE, HOUR_MS, OUT as OOS, VOL_WINDOW, _client, _day_spans, _log_run, _safe, _span_days,
    fetch_days, load_prices, top_n, write_manifest,
)

MAJORS = {"BTC": 0.25, "ETH": 0.25}
SHORT_GROSS = 0.5
BAND = (30, 70)                      # posições 31 a 70 (índices 30..69) do ranking por volume de 30 dias
MIN_ELIGIBLE = 70
EVERY = 30
FUND_DAYS = 7
HOURLY_FROM_MS = 1_686_182_400_000  # 2023-06-08: antes disso a API guarda uma taxa de 8 h a cada 8 h (3 por dia)
FETCH_WEIGHT_PER_MINUTE = 960        # aprovado pelo fundador para esta coleta; após um 429, retomar com 750
G2_FLOOR = -0.20                     # *funding* médio anualizado abaixo disto sai da ponta vendida na G2
VOL_TARGET, VOL_DAYS = 0.021, 14
COSTS = {"base": (0.0025, 0.00195), "pess": (0.0060, 0.00545), "maker": (0.00075, 0.00075)}  # (altcoin, BTC/ETH)
YEARS = ("2023", "2024", "2025", "2026")
PASS_CAGR, PASS_SHARPE, PASS_DD, PASS_YEARS, PASS_SHARE = 0.15, 0.8, 0.35, 3, 0.30
STOP_CAGR, STOP_SHARPE = 0.10, 0.6
OUT = Path("maelstrom-docs/raw/processed/2026-12-23-hyperliquid-fator-tamanho")

Series = dict[str, list[float | None]]


# ----------------------------------------------------------------------------- universo

def ranking(px: Series, dvol: Series, i: int) -> list[str]:
    return top_n(px, dvol, i, len(px))


def band(rank: list[str]) -> list[str]:
    return [c for c in rank[BAND[0]:BAND[1]] if c not in MAJORS]


def first_day(px: Series, dvol: Series) -> int:
    n = len(next(iter(px.values())))
    return next(i for i in range(VOL_WINDOW - 1, n) if len(ranking(px, dvol, i)) >= MIN_ELIGIBLE)


def rebalances(start: int, n_days: int) -> list[int]:
    return list(range(start, n_days - 1, EVERY))


def _held_days(px: Series, c: str, r: int, end: int) -> list[int]:
    """Dias de posição (índices) depois da troca r até a próxima troca `end`, parando na primeira falta de preço."""
    out = []
    for k in range(r + 1, end + 1):
        if px[c][k] is None:
            break
        out.append(k)
    return out


def needs(days: list[int], px: Series, dvol: Series) -> dict[str, set[int]]:
    """Dias (ms) de *funding* exigidos: BTC/ETH sempre; vendidas da G1 nos dias de posição; faixa nos 7 dias até a troca."""
    start = first_day(px, dvol)
    reb = rebalances(start, len(days))
    need: dict[str, set[int]] = defaultdict(set)
    for c in MAJORS:
        need[c].update(days[k] for k in range(start + 1, len(days)))
    for n, r in enumerate(reb):
        end = reb[n + 1] if n + 1 < len(reb) else len(days) - 1
        for c in band(ranking(px, dvol, r)):
            need[c].update(days[k] for k in range(r - FUND_DAYS + 1, r + 1))
            need[c].update(days[k] for k in _held_days(px, c, r, end))
    return dict(need)


def _cache(root: Path, coin: str) -> dict[str, Any] | None:
    path = root / "funding" / f"{_safe(coin)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _covered(coin: str) -> set[int]:
    """Dias com *funding* completo em disco. No cache do momentum, o último dia de cada intervalo ficou sem a taxa
    da última hora (pedido terminava às 00:00 exatas), então não conta como coberto e é baixado de novo aqui."""
    days: set[int] = set()
    if (old := _cache(OOS, coin)):
        days |= _span_days([[a, b - DAY_MS] for a, b in old["spans"]])
    if (new := _cache(OUT, coin)):
        days |= _span_days(new["spans"])
    return days


def missing(need: dict[str, set[int]]) -> dict[str, set[int]]:
    return {c: m for c, ds in sorted(need.items()) if (m := ds - _covered(c))}


def pages(miss: dict[str, set[int]]) -> int:
    return sum(-(-((b - a) // HOUR_MS) // FUNDING_PAGE) for ds in miss.values() for a, b in _day_spans(ds))


def estimate() -> dict[str, Any]:
    days, px, dvol, meta = load_prices()
    need = needs(days, px, dvol)
    miss = missing(need)
    delisted = {c["name"] for c in meta["coins"] if c["delisted"]}
    band_coins = sorted(c for c in need if c not in MAJORS)
    out = {"start_day": days[first_day(px, dvol)], "band_coins": len(band_coins),
           "band_coins_delisted": sum(c in delisted for c in band_coins),
           "coins_needing_download": len(miss), "already_in_oos_cache": sum(1 for c in need if _cache(OOS, c)),
           "missing_days": sum(len(m) for m in miss.values()), "pages_est": pages(miss)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "estimate.json").write_text(json.dumps({**out, "missing": {c: len(m) for c, m in miss.items()}},
                                                  indent=1) + "\n", encoding="utf-8")
    return out


def fetch_funding(pilot: bool, max_weight: int) -> dict[str, Any]:
    days, px, dvol, meta = load_prices()
    miss = missing(needs(days, px, dvol))
    delisted = {c["name"] for c in meta["coins"] if c["delisted"]}
    coins = sorted(miss)
    if pilot:
        coins = [c for c in coins if c not in delisted][:1] + [c for c in coins if c in delisted][:1]
    (OUT / "funding").mkdir(parents=True, exist_ok=True)
    client, stop = _client(max_weight), None
    try:
        for coin in coins:
            data = _cache(OUT, coin) or {"coin": coin, "spans": [], "funding": []}
            fetch_days(client, coin, miss[coin], data, OUT / "funding" / f"{_safe(coin)}.json")
    except RuntimeError as exc:
        stop = str(exc)
    return _log_run("funding-pilot" if pilot else "funding", client, stop,
                    {"coins": len(coins), "max_weight_per_minute": max_weight}, root=OUT)


# ----------------------------------------------------------------------------- análise (offline)

def daily(days: list[int], rows: list[list[Any]], covered: set[int]) -> tuple[list[float | None], list[int]]:
    """*Funding* por dia UTC (hora que termina em t pertence ao dia de t − 1 ms), linhas repetidas contam uma vez;
    None fora dos dias coletados. Também devolve quantas taxas horárias caíram em cada dia."""
    total: dict[int, float] = defaultdict(float)
    count: dict[int, int] = defaultdict(int)
    for t, r in {int(_num(t)): r for t, r in rows}.items():
        d = (t // HOUR_MS * HOUR_MS - 1) // DAY_MS * DAY_MS
        total[d] += _num(r)
        count[d] += 1
    return [total[d] if d in covered else None for d in days], [count[d] for d in days]


def load_funding(days: list[int], coins: list[str]) -> tuple[Series, dict[str, list[int]]]:
    fund, hours = {}, {}
    for c in coins:
        rows = [row for d in (_cache(OOS, c), _cache(OUT, c)) if d for row in d["funding"]]
        fund[c], hours[c] = daily(days, rows, _covered(c))
    return fund, hours


def _ret(p: list[float | None], k: int) -> float:
    return p[k] / p[k - 1] - 1 if p[k] and p[k - 1] else 0.0


def target(variant: str, i: int, rank: list[str], px: Series, fund: Series, vol: bool) -> dict[str, float]:
    if variant == "BTC":
        return {"BTC": 1.0}
    w = dict(MAJORS)
    if variant in ("G1", "G2"):
        shorts = band(rank)
        if variant == "G2":
            def bad(c: str) -> bool:
                xs = [x for x in fund[c][i - FUND_DAYS + 1:i + 1] if x is not None]
                return bool(xs) and statistics.mean(xs) * 365 < G2_FLOOR
            shorts = [c for c in shorts if not bad(c)]
        w.update({c: -SHORT_GROSS / len(shorts) for c in shorts})
    if vol:
        hist = [sum(v * _ret(px[c], k) for c, v in w.items()) for k in range(i - VOL_DAYS + 1, i + 1)]
        sd = statistics.pstdev(hist)
        scale = 1.0 if sd == 0 else min(1.0, VOL_TARGET / sd)
        w = {c: v * scale for c, v in w.items()}
    return w


def simulate(variant: str, days: list[int], px: Series, dvol: Series, fund: Series, hours: dict[str, list[int]],
             cost: tuple[float, float], start: int, vol: bool = False) -> dict[str, Any]:
    """Retornos líquidos dos dias start+1..fim. Trocas a cada EVERY dias; entre trocas os pesos andam com os preços.
    Moeda que perde o fechamento é liquidada no último fechamento, sem custo, e o peso fica em caixa."""
    alt, major = cost
    reb = set(rebalances(start, len(days)))
    w: dict[str, float] = {}
    rets: list[float] = []
    contrib: dict[str, float] = defaultdict(float)
    legs = {"long": 0.0, "short": 0.0}
    turnover = short_funding = 0.0
    delistings: list[dict[str, Any]] = []
    missing_funding = partial_hours = empty_days = 0
    for i in range(start, len(days) - 1):
        c_day = 0.0
        if i in reb:
            tgt = target(variant, i, ranking(px, dvol, i), px, fund, vol)
            for c in set(tgt) | set(w):
                dw = abs(tgt.get(c, 0.0) - w.get(c, 0.0))
                side = major if c in MAJORS else alt
                c_day += dw * side
                contrib[c] -= dw * side
                turnover += dw
            w = {c: v for c, v in tgt.items() if v}
        pnl = 0.0
        moved: dict[str, float] = {}
        for c, v in list(w.items()):
            if px[c][i + 1] is None:
                delistings.append({"coin": c, "day": days[i], "weight": v, "coin_pnl": contrib[c]})
                del w[c]
                continue
            r = _ret(px[c], i + 1)
            f = fund[c][i + 1]
            if f is None:
                missing_funding += 1
                f = 0.0
            elif hours[c][i + 1] == 0:
                empty_days += 1
            elif hours[c][i + 1] < (24 if days[i + 1] >= HOURLY_FROM_MS else 3):
                partial_hours += 1
            part = v * r - v * f
            contrib[c] += part
            legs["long" if v > 0 else "short"] += part
            if v < 0:
                short_funding += -v * f
            pnl += part
            moved[c] = r
        rets.append((1 - c_day) * (1 + pnl) - 1)
        w = {c: v * (1 + moved[c]) / (1 + pnl) for c, v in w.items()}
    exit_cost = 0.0
    for c, v in w.items():
        side = major if c in MAJORS else alt
        exit_cost += abs(v) * side
        contrib[c] -= abs(v) * side
    rets[-1] = (1 + rets[-1]) * (1 - exit_cost) - 1
    return {"rets": rets, "contrib": dict(contrib), "legs": legs, "turnover": turnover,
            "short_funding": short_funding, "delistings": delistings, "missing_funding": missing_funding,
            "partial_hour_days": partial_hours, "empty_funding_days": empty_days}


def _positive_years(m: dict[str, Any]) -> int:
    return sum(1 for y in YEARS if y in m["years"] and m["years"][y]["return"] > 0)


def passes(m: dict[str, Any]) -> bool:
    share_ok = m["max_coin_share"] is not None and m["max_coin_share"] <= PASS_SHARE
    stable = _positive_years(m) >= PASS_YEARS or (all(h > 0 for h in m["halves_cagr"]) and share_ok)
    return m["cagr"] >= PASS_CAGR and m["sharpe"] >= PASS_SHARPE and m["max_drawdown"] <= PASS_DD and stable


def fails(m: dict[str, Any]) -> bool:
    return m["cagr"] < STOP_CAGR or m["sharpe"] < STOP_SHARPE


def verdict(g1: dict[str, Any], g2: dict[str, Any]) -> str:
    if passes(g1) or passes(g2):
        return "PASSAR"
    if fails(g1) and fails(g2):
        return "PARAR"
    return "INCONCLUSIVO"


def analyze() -> dict[str, Any]:
    days, px, dvol, meta = load_prices()
    need = needs(days, px, dvol)
    if (miss := missing(need)):
        raise RuntimeError(f"funding incompleto em {len(miss)} moedas: rode `funding`")
    start = first_day(px, dvol)
    fund, hours = load_funding(days, sorted(need))
    delisted = {c["name"] for c in meta["coins"] if c["delisted"]}
    res: dict[str, Any] = {}
    runs = [(v, s, False) for v in ("G1", "G2") for s in COSTS] + [(v, "base", True) for v in ("G1", "G2")] \
        + [("BTC", "base", False), ("LONG", "base", False)]
    for variant, scen, vol in runs:
        sim = simulate(variant, days, px, dvol, fund, hours, COSTS[scen], start, vol)
        m = metrics(sim["rets"], days, sim["contrib"], start=start)
        res[f"{variant}{'|vol' if vol else ''}|{scen}"] = {
            **m, "top_coin": max(m["contrib"], key=m["contrib"].get),
            **{k: sim[k] for k in ("legs", "turnover", "short_funding", "delistings", "missing_funding",
                                   "partial_hour_days", "empty_funding_days")}}
    reb = rebalances(start, len(days))
    out = {"start_day": days[start], "last_day": days[-1], "eval_days": len(days) - 1 - start,
           "rebalances": len(reb), "band_coins": len([c for c in need if c not in MAJORS]),
           "band_coins_delisted": sum(1 for c in need if c in delisted),
           "verdict": verdict(res["G1|base"], res["G2|base"]), "results": res}
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["estimate", "funding", "manifest", "analyze"])
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--max-weight", type=int, default=FETCH_WEIGHT_PER_MINUTE)
    a = p.parse_args()
    if a.cmd == "estimate":
        res: Any = estimate()
    elif a.cmd == "funding":
        res = fetch_funding(a.pilot, a.max_weight)
    elif a.cmd == "manifest":
        res = write_manifest(OUT)
    else:
        out = analyze()
        res = {k: v for k, v in out.items() if k != "results"}
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
