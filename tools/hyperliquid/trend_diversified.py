"""Tendência diversificada fora de cripto (D-030). Regra em plans/2026-12-24-tendencia-diversificada.md.

Uso: python3 -m tools.hyperliquid.trend_diversified {funding|sources|costs|run}
"""
import bisect
import csv
import json
import math
import random
import re
import statistics as st
import subprocess
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

OUT = Path("maelstrom-docs/raw/processed/2026-12-24-tendencia")
RAW = OUT / "raw"
# mercado: (moeda no xyz, arquivo no pysystemtrade, taxa bps, spread+impacto bps)
MARKETS = {
    "SP500": ("SP500", "SP500", 0.9, 2), "NASDAQ": ("XYZ100", "NASDAQ", 0.9, 2),
    "WTI": ("CL", "CRUDE_W_mini", 0.9, 2), "BRENT": ("BRENTOIL", "BRENT_W", 0.9, 2),
    "GAS": ("NATGAS", "GAS_US", 0.9, 2), "GOLD": ("GOLD", "GOLD", 9, 2),
    "SILVER": ("SILVER", "SILVER", 0.9, 2), "COPPER": ("COPPER", "COPPER", 0.9, 5),
    "PLATINUM": ("PLATINUM", "PLAT", 0.9, 5), "PALLADIUM": ("PALLADIUM", "PALLAD", 0.9, 5),
    "EUR": ("EUR", "EUR", 0.9, 5), "JPY": ("JPY", "JPY", 0.9, 5), "TBOND": ("TLT", "US20", 0.9, 5),
}
INVERTED = {"JPY"}       # xyz:JPY é dólar/iene; o futuro é iene/dólar
VOL_DAYS, TARGET_VOL, MAX_GROSS, FLOOR = 60, 0.10, 3.0, 0.01
START, END, MARGIN = "1991-01", "2024-03", 0.30
MAX_CALLS, FUNDING_DAYS = 130, 180
DBMF = {2020: 0.018, 2021: 0.1149, 2022: 0.2161, 2023: -0.0894}   # agregadores; só anos cheios


# ------------------------------------------------------------------ coleta
def fetch_funding():
    now = int(datetime(2026, 12, 24, tzinfo=timezone.utc).timestamp() * 1000)
    (RAW / "funding").mkdir(parents=True, exist_ok=True)
    calls = 0
    for name, (coin, *_) in MARKETS.items():
        path, rows, start = RAW / "funding" / f"{name}.json", [], now - FUNDING_DAYS * 86_400_000
        if path.exists():
            continue
        while start < now:
            if calls >= MAX_CALLS:
                raise SystemExit("teto de consultas atingido")
            body = json.dumps({"type": "fundingHistory", "coin": f"xyz:{coin}", "startTime": start, "endTime": now}).encode()
            req = urllib.request.Request("https://api.hyperliquid.xyz/info", body, {"Content-Type": "application/json"})
            page = json.load(urllib.request.urlopen(req, timeout=30))   # qualquer erro HTTP interrompe a coleta
            calls += 1
            time.sleep(2.5)
            if not page:
                break
            rows += page
            start = page[-1]["time"] + 1
        path.write_text(json.dumps(rows))
        print(name, len(rows), "consultas acumuladas", calls, flush=True)


def fetch_sources():
    (RAW / "futures").mkdir(parents=True, exist_ok=True)
    base = "https://raw.githubusercontent.com/pst-group/pysystemtrade/develop/data/futures/multiple_prices_csv/"
    jobs = {RAW / "futures" / f"{f}.csv": base + f + ".csv" for _, f, *_ in MARKETS.values()}
    jobs[RAW / "futures" / "DTB3.csv"] = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"
    jobs[RAW / "futures" / "sg_trend.html"] = "https://curvo.eu/backtest/en/market-index/sg-trend?currency=usd"
    jobs[RAW / "futures" / "aqr_tsmom.xlsx"] = ("https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/"
                                                 "Time-Series-Momentum-Factors-Monthly.xlsx")
    running = [subprocess.Popen(["curl", "-sSfL", "-m", "60", "-o", str(path), url])
               for path, url in jobs.items() if not path.exists()]
    if any([p.wait() for p in running]):
        raise SystemExit("falha ao baixar alguma fonte")


# ------------------------------------------------------------------ leitura
def daily_returns(rows):
    """Último preço de cada dia; retorno sempre no mesmo contrato. Na rolagem usa o preço anterior do contrato novo."""
    day = {}
    for r in rows:
        if r["PRICE"]:
            day[r["DATETIME"][:10]] = r
    out, prev, missing = {}, None, 0
    for d in sorted(day):
        r = day[d]
        if prev:
            p = (prev["PRICE"] if prev["PRICE_CONTRACT"] == r["PRICE_CONTRACT"]
                 else prev["FORWARD"] if prev["FORWARD_CONTRACT"] == r["PRICE_CONTRACT"] else "")
            if p and float(p) > 0:
                out[d] = float(r["PRICE"]) / float(p) - 1
            else:
                out[d], missing = 0.0, missing + 1
        prev = r
    return out, missing


def load_rf():
    rows = [r for r in csv.reader((RAW / "futures" / "DTB3.csv").open())][1:]
    return {d: float(v) / 100 for d, v in rows if v not in ("", ".")}


def load_sg():
    """Primeira série mensal {date, value} da página (valor da carteira); devolve retornos por mês."""
    text = (RAW / "futures" / "sg_trend.html").read_text().replace('\\"', '"')
    pts = re.findall(r'\{"date":"(\d{4}-\d{2})-\d{2}","value":([\d.eE+-]+)\}', text)
    series = []
    for m, v in pts:
        if series and m <= series[-1][0]:
            break
        series.append((m, float(v)))
    return {b[0]: b[1] / a[1] - 1 for a, b in zip(series, series[1:])}


def load_aqr():
    import zipfile
    z = zipfile.ZipFile(RAW / "futures" / "aqr_tsmom.xlsx")
    out = {}
    for row in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S):
        v = re.findall(r"<v>(.*?)</v>", row)
        if len(v) >= 5 and v[0].isdigit() and int(v[0]) > 30000:
            out[(date(1899, 12, 30) + timedelta(int(v[0]))).isoformat()[:7]] = float(v[1])
    return out


# ------------------------------------------------------------------ custos
def drags(funding_annual, rf):
    """Custo extra anual de (comprado, vendido) no futuro equivalente: só a parte que prejudica, com piso."""
    return max(FLOOR, funding_annual - rf), max(FLOOR, rf - funding_annual)


def measure_costs():
    out = {}
    rf_all = load_rf()
    for name, (coin, _, fee, spread) in MARKETS.items():
        rows = json.loads((RAW / "funding" / f"{name}.json").read_text())
        f = st.mean(float(r["fundingRate"]) for r in rows) * 8760 * (-1 if name in INVERTED else 1)
        first = datetime.fromtimestamp(rows[0]["time"] / 1000, timezone.utc).date().isoformat()
        rf = st.mean(v for d, v in rf_all.items() if d >= first)
        lo, sh = drags(f, rf)
        out[name] = {"xyz": coin, "hours": len(rows), "from": first, "funding_annual": f, "tbill": rf,
                     "drag_long": lo, "drag_short": sh, "side_bps": fee + spread}
    return out


# ------------------------------------------------------------------ estratégia
def month_ends(days):
    return [a for a, b in zip(days, days[1:]) if a[:7] != b[:7]]


def year_back(d):
    return f"{int(d[:4]) - 1}{d[4:]}"


def signal(series_days, series_rets, d):
    """Sinal do retorno composto dos últimos 12 meses até d; None sem 12 meses de dados ou com dado velho."""
    i = bisect.bisect_right(series_days, d)
    if i < VOL_DAYS or series_days[0] > year_back(d) or (date.fromisoformat(d) - date.fromisoformat(series_days[i - 1])).days > 20:
        return None
    j = bisect.bisect_right(series_days, year_back(d))
    total = math.prod(1 + r for r in series_rets[j:i])
    vol = st.stdev(series_rets[i - VOL_DAYS:i]) * math.sqrt(252)
    return (1 if total > 1 else -1) / vol if vol > 0 else None


def backtest(rets, costs, cost_mult=1.0):
    """Decide no último dia do mês, executa no fechamento seguinte. Devolve P&L diário por mercado, sobre o capital."""
    days = sorted(set().union(*rets.values()))
    s_days = {m: sorted(r) for m, r in rets.items()}
    s_rets = {m: [rets[m][d] for d in s_days[m]] for m in rets}
    ends, raw_w, w, pending = set(month_ends(days)), {}, {}, None
    raw_hist, pnl, gross_hist = [], {}, {}
    for d in days:
        raw_hist.append(sum(x * rets[m].get(d, 0.0) for m, x in raw_w.items()))
        row = {m: x * rets[m].get(d, 0.0) for m, x in w.items()}
        for m, x in w.items():
            row[m] -= cost_mult * abs(x) * costs[m]["drag_long" if x > 0 else "drag_short"] / 252
        if pending is not None:
            new_raw, new_w = pending
            for m in set(w) | set(new_w):
                trade = abs(new_w.get(m, 0.0) - w.get(m, 0.0))
                row[m] = row.get(m, 0.0) - cost_mult * trade * costs[m]["side_bps"] / 1e4
            raw_w, w, pending = new_raw, new_w, None
        pnl[d], gross_hist[d] = row, sum(abs(x) for x in w.values())
        if d in ends:
            sig = {m: s for m in rets if (s := signal(s_days[m], s_rets[m], d)) is not None}
            new_raw = {m: s / len(sig) for m, s in sig.items()}
            scale = 0.0
            if len(raw_hist) >= 252 and any(raw_hist[-252:]) and raw_hist[-252] != 0:
                scale = TARGET_VOL / (st.stdev(raw_hist[-252:]) * math.sqrt(252))
            gross = sum(abs(x) for x in new_raw.values()) * scale
            if gross > MAX_GROSS:
                scale *= MAX_GROSS / gross
            pending = (new_raw, {m: x * scale for m, x in new_raw.items()} if scale else {})
    return pnl, gross_hist


def monthly(daily):
    out = {}
    for d, r in daily.items():
        out[d[:7]] = (1 + out.get(d[:7], 0.0)) * (1 + r) - 1
    return out


def sharpe(x):
    return st.mean(x) / st.stdev(x) * math.sqrt(12)


def cagr(x):
    return math.prod(1 + r for r in x) ** (12 / len(x)) - 1


def max_drawdown(rs):
    level = peak = 1.0
    worst = 0.0
    for r in rs:
        level *= 1 + r
        peak = max(peak, level)
        worst = min(worst, level / peak - 1)
    return worst


def boot_sharpe(x, block=12, n=10_000, seed=30):
    rng, size, k = random.Random(seed), len(x), math.ceil(len(x) / block)
    ext = x + x[:block]
    out = []
    for _ in range(n):
        s = []
        for _ in range(k):
            i = rng.randrange(size)
            s += ext[i:i + block]
        m = sum(s[:size]) / size
        v = sum((a - m) ** 2 for a in s[:size]) / (size - 1)
        out.append(m / math.sqrt(v) * math.sqrt(12))
    out.sort()
    return [out[int(0.025 * n)], out[int(0.975 * n)]]


def corr(a, b):
    ks = sorted(set(a) & set(b))
    x, y = [a[k] for k in ks], [b[k] for k in ks]
    mx, my = st.mean(x), st.mean(y)
    return sum((p - mx) * (q - my) for p, q in zip(x, y)) / math.sqrt(sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y))


def summarize(pnl, rf_daily, cash_share):
    """cash_share: fração do capital que rende T-bill. Sharpe sempre sobre o excesso ao T-bill."""
    keep = [d for d in sorted(pnl) if START <= d[:7] <= END]
    total = monthly({d: sum(pnl[d].values()) + cash_share * rf_daily[d] for d in keep})
    cash = monthly({d: rf_daily[d] for d in keep})
    exc = {m: total[m] - cash[m] for m in total}
    x = list(exc.values())
    return total, cash, exc, {
        "cagr": cagr(list(total.values())), "cash_cagr": cagr(list(cash.values())),
        "excess_mean_annual": st.mean(x) * 12, "vol": st.stdev(total.values()) * math.sqrt(12), "sharpe": sharpe(x),
        "max_drawdown": max_drawdown([sum(pnl[d].values()) + cash_share * rf_daily[d] for d in keep])}


def verdict(c1, c2, c3, c4, dbmf_wins):
    if not (c1 and c2):
        return "PARAR"
    return "PASSAR" if c3 and c4 and not dbmf_wins else "INCONCLUSIVO"


def run():
    costs = json.loads((OUT / "costs.json").read_text())
    rets, missing = {}, {}
    for m, (_, f, *_) in MARKETS.items():
        rets[m], missing[m] = daily_returns(csv.DictReader((RAW / "futures" / f"{f}.csv").open()))
        rets[m] = {d: r for d, r in rets[m].items() if d >= "1988-01-01"}
    rf = load_rf()
    rf_days = sorted(rf)
    days = sorted(set().union(*rets.values()))
    gap = {b: (date.fromisoformat(b) - date.fromisoformat(a)).days for a, b in zip(days, days[1:])}
    rf_daily = {d: rf[rf_days[bisect.bisect_right(rf_days, d) - 1]] * gap.get(d, 1) / 365 for d in days}
    pnl, gross = backtest(rets, costs)
    total, cash, exc, main = summarize(pnl, rf_daily, 1 - MARGIN)
    keep = [d for d in sorted(pnl) if START <= d[:7] <= END]
    by_market = {m: sum(pnl[d].get(m, 0.0) for d in keep) for m in MARKETS}
    net = sum(by_market.values())
    span = lambda a, b: st.mean(v for m, v in exc.items() if a <= m <= b) * 12
    periods = {"1991-2007": span("1991-01", "2007-12"), "2008-2024": span("2008-01", END), "ultimos_10": span("2014-04", END)}
    sg = {m: r for m, r in load_sg().items() if "2000-01" <= m <= END and m in cash}
    sg_exc = {m: r - cash[m] for m, r in sg.items()}
    aqr = corr(exc, load_aqr())
    years = {y: {"regra": math.prod(1 + r for m, r in total.items() if m[:4] == str(y)) - 1,
                 "sg_trend": math.prod(1 + r for m, r in sg.items() if m[:4] == str(y)) - 1 if y >= 2001 else None,
                 "dbmf": DBMF.get(y)} for y in range(1991, 2025)}
    ours4 = math.prod(1 + years[y]["regra"] for y in DBMF) - 1
    dbmf4 = math.prod(1 + r for r in DBMF.values()) - 1
    ci = boot_sharpe(list(exc.values()))
    c1 = main["sharpe"] >= 0.40 and ci[0] > 0
    c2 = all(v > 0 for v in periods.values())
    ours_sg, sg_sh = sharpe([exc[m] for m in sg]), sharpe(list(sg_exc.values()))
    share = max(by_market.values()) / net if net > 0 else None
    c4 = main["max_drawdown"] >= -0.25 and share is not None and share <= 0.35
    stress = summarize(backtest(rets, costs, 2.0)[0], rf_daily, 1 - MARGIN)[3]
    floor_costs = {m: {**c, "drag_long": FLOOR, "drag_short": FLOOR} for m, c in costs.items()}
    floor_pnl = backtest(rets, floor_costs)[0]
    _, _, floor_exc, floor = summarize(floor_pnl, rf_daily, 1 - MARGIN)
    floor["ic95_sharpe"] = boot_sharpe(list(floor_exc.values()))
    floor["sharpe_desde_2000"] = sharpe([floor_exc[m] for m in sg])
    floor["ultimos_10"] = st.mean(v for m, v in floor_exc.items() if m >= "2014-04") * 12
    free = summarize(backtest(rets, costs, 0.0)[0], rf_daily, 1.0)[3]
    out = {"meses": len(exc), "conferencia_aqr": aqr, "principal": main, "ic95_sharpe": ci, "periodos_excesso": periods,
           "sg_trend": {"meses": len(sg), "sharpe_regra": ours_sg, "sharpe_sg": sg_sh, "cagr_sg": cagr(list(sg.values())),
                        "cagr_regra": cagr([total[m] for m in sg])},
           "dbmf_2020_2023": {"regra": ours4, "dbmf": dbmf4}, "contribuicao": by_market, "maior_fatia": share,
           "caixa_0pct": summarize(pnl, rf_daily, 0.0)[3], "custo_dobrado": stress, "funding_so_piso": floor, "sem_custo_100pct_tbill": free,
           "exposicao_bruta_media": st.mean(gross[d] for d in keep), "dias_sem_preco_de_rolagem": missing, "anos": years,
           "criterios": {"1_sharpe": c1, "2_estabilidade": c2, "3_sg_trend": ours_sg > sg_sh, "4_risco": c4, "dbmf_vence": dbmf4 > ours4},
           "verdict": "CONFERIR CÓDIGO" if aqr < 0.5 else verdict(c1, c2, ours_sg > sg_sh, c4, dbmf4 > ours4)}
    (OUT / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "funding":
        fetch_funding()
    elif cmd == "sources":
        fetch_sources()
    elif cmd == "costs":
        from tools.hyperliquid.momentum_oos import write_manifest
        c = measure_costs()
        (OUT / "costs.json").write_text(json.dumps(c, indent=1) + "\n")
        print(json.dumps(write_manifest(RAW, ("funding", "futures"), "*")))
        (RAW / "manifest.json").rename(OUT / "manifest.json")
        for m, r in c.items():
            print(m, {k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})
    elif cmd == "run":
        run()
