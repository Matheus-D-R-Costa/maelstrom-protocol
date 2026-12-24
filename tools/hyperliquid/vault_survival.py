"""Antecipar a quebra de *User Vaults* e risco de cauda do HLP (100% offline) — D-027.

Plano (regras e critério fixados antes): maelstrom-docs/plans/2026-12-24-vaults-sobrevivencia.md.

    python3 -m tools.hyperliquid.vault_survival vaults
    python3 -m tools.hyperliquid.vault_survival hlp
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tools.hyperliquid.vault_index import Points, Vault, load_vaults, month_starts

OUT = Path("maelstrom-docs/raw/processed/2026-12-24-vaults-sobrevivencia")
DAY = 86_400_000
WEEK = 7 * DAY
MIN_TVL, MIN_POINTS, MAX_STALE = 100_000.0, 8, 21 * DAY
MIN_BASE, FLOOR = 1_000.0, -0.99
SPLIT = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp() * 1000)
HORIZONS = (12, 4)                       # semanas; a primeira decide
BREAK, EMPTY, NAIVE_DD = 0.50, 0.80, 0.30
BUDGET, L2, SEED, REPS = 0.20, 1.0, 20261224, 2000
MIN_RECALL, MIN_GAIN, MIN_LEAD, MIN_VAULTS = 0.50, 0.10, 14.0, 20
FEATURES = ("queda", "volatilidade", "fluxo_4s", "pior_intervalo", "idade", "tamanho")
RISKY_IF_LOW = {"fluxo_4s", "pior_intervalo", "idade", "tamanho"}


# ----------------------------------------------------------------------------- cota

def interval_return(av0: float, av1: float, dpnl: float, mildest: bool = False) -> float:
    flow = av1 - av0 - dpnl
    den = av0 + (max(flow, 0.0) if mildest else flow / 2)
    return 0.0 if av0 < MIN_BASE or den <= 0 else max(FLOOR, dpnl / den)


def share_series(av: Points, pnl: Points, mildest: bool = False) -> list[dict[str, float]]:
    """Um registro por ponto: t, valor, cota, retorno, fluxo e semanas do intervalo que termina nele."""
    p = dict(pnl)
    pts = [(t, a, p[t]) for t, a in av if t in p]
    out: list[dict[str, float]] = []
    q = 1.0
    for i, (t, a, x) in enumerate(pts):
        r = flow = weeks = 0.0
        if i:
            t0, a0, x0 = pts[i - 1]
            r, flow, weeks = interval_return(a0, a, x - x0, mildest), a - a0 - (x - x0), (t - t0) / WEEK
            q *= 1 + r
        out.append({"t": t, "av": a, "q": q, "r": r, "flow": flow, "weeks": weeks})
    return out


# ----------------------------------------------------------------------------- linhas vault-corte

def features(s: list[dict[str, float]], cut: int) -> dict[str, float] | None:
    past = [x for x in s if x["t"] <= cut]
    if (not past or cut - past[-1]["t"] > MAX_STALE or past[-1]["av"] < MIN_TVL
            or sum(x["av"] > 0 for x in past[:-1]) < MIN_POINTS):
        return None
    now = past[-1]
    rs = [x["r"] / math.sqrt(x["weeks"]) for x in past if x["weeks"] > 0 and x["t"] > cut - 26 * WEEK]
    before = [x for x in past if x["t"] <= cut - 4 * WEEK]
    base = before[-1]["av"] if before else 0.0
    flow = sum(x["flow"] for x in past if x["t"] > (before[-1]["t"] if before else cut))
    return {"queda": 1 - now["q"] / max(x["q"] for x in past),
            "volatilidade": statistics.pstdev(rs) if len(rs) > 1 else 0.0,
            "fluxo_4s": flow / max(base, MIN_BASE),
            "pior_intervalo": min(x["r"] for x in past),
            "idade": math.log(max(1.0, (cut - next(x["t"] for x in past if x["av"] > 0)) / WEEK)),
            "tamanho": math.log(now["av"])}


def outcome(s: list[dict[str, float]], cut: int, weeks: int) -> tuple[int | None, bool]:
    """(instante da quebra ou None, esvaziou sem quebrar)."""
    now = [x for x in s if x["t"] <= cut][-1]
    fut = [x for x in s if cut < x["t"] <= cut + weeks * WEEK]
    broke = next((int(x["t"]) for x in fut if x["q"] <= now["q"] * (1 - BREAK)), None)
    return broke, broke is None and any(x["av"] <= now["av"] * (1 - EMPTY) for x in fut)


def build(vaults: dict[str, Vault], weeks: int, mildest: bool = False) -> list[dict[str, Any]]:
    series = {a: s for a, v in vaults.items() if (s := share_series(v.av, v.pnl, mildest))}
    last = int(max(s[-1]["t"] for s in series.values()))
    cuts = month_starts(int(min(s[0]["t"] for s in series.values())), last)
    rows = []
    for a, s in series.items():
        for cut in cuts:
            if cut + weeks * WEEK > last or (f := features(s, cut)) is None:
                continue
            broke, emptied = outcome(s, cut, weeks)
            rows.append({"vault": a, "cut": cut, "x": f, "broke": broke, "emptied": emptied})
    return rows


# ----------------------------------------------------------------------------- modelo

def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        for k in range(n):
            if k != i:
                f = m[k][i] / m[i][i]
                m[k] = [x - f * y for x, y in zip(m[k], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit(rows: list[dict[str, Any]], ys: list[bool]):
    """Logística L2 (Newton), com corte p1/p99 e padronização do treino. Devolve a função de escore."""
    scale = {}
    for k in FEATURES:
        v = sorted(r["x"][k] for r in rows)
        lo, hi = v[int(0.01 * (len(v) - 1))], v[int(0.99 * (len(v) - 1))]
        c = [min(hi, max(lo, x)) for x in v]
        scale[k] = (lo, hi, statistics.mean(c), statistics.pstdev(c) or 1.0)

    def vec(r: dict[str, Any]) -> list[float]:
        return [1.0] + [(min(hi, max(lo, r["x"][k])) - mu) / sd for k, (lo, hi, mu, sd) in scale.items()]

    xs = [vec(r) for r in rows]
    n = len(FEATURES) + 1
    w = [0.0] * n
    for _ in range(50):
        g = [L2 * w[j] if j else 0.0 for j in range(n)]
        h = [[(L2 if i == j and i else 0.0) for j in range(n)] for i in range(n)]
        for x, y in zip(xs, ys):
            z = max(-30.0, min(30.0, sum(a * b for a, b in zip(w, x))))
            p = 1 / (1 + math.exp(-z))
            for i in range(n):
                g[i] += (p - y) * x[i]
                for j in range(n):
                    h[i][j] += p * (1 - p) * x[i] * x[j]
        step = _solve(h, g)
        w = [a - b for a, b in zip(w, step)]
        if max(map(abs, step)) < 1e-8:
            break
    return (lambda r: sum(a * b for a, b in zip(w, vec(r)))), dict(zip(("intercepto", *FEATURES), w))


# ----------------------------------------------------------------------------- avaliação

def alerts(rows: list[dict[str, Any]], score, budget) -> list[bool]:
    """Por corte, alerta os budget(linhas do corte) maiores escores."""
    by: dict[int, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by[r["cut"]].append(i)
    out = [False] * len(rows)
    for ids in by.values():
        for i in sorted(ids, key=lambda i: (-score(rows[i]), rows[i]["vault"]))[:budget([rows[i] for i in ids])]:
            out[i] = True
    return out


def top20(rs: list[dict[str, Any]]) -> int:
    return math.ceil(BUDGET * len(rs))


def naive(r: dict[str, Any]) -> bool:
    return r["x"]["queda"] > NAIVE_DD


def recall(flags: list[bool], ys: list[bool]) -> float | None:
    return sum(f and y for f, y in zip(flags, ys)) / sum(ys) if any(ys) else None


def precision(flags: list[bool], ys: list[bool]) -> float | None:
    return sum(f and y for f, y in zip(flags, ys)) / sum(flags) if any(flags) else None


def gain_ci(rows: list[dict[str, Any]], a: list[bool], b: list[bool], ys: list[bool]) -> list[float] | None:
    by: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r, fa, fb, y in zip(rows, a, b, ys):
        if y:
            by[r["vault"]][0] += int(fa) - int(fb)
            by[r["vault"]][1] += 1
    if len(by) < 2:
        return None
    rnd, items = random.Random(SEED), list(by.values())
    g = sorted(sum(x for x, _ in s) / sum(n for _, n in s)
               for s in (rnd.choices(items, k=len(items)) for _ in range(REPS)))
    return [g[int(0.025 * REPS)], g[int(0.975 * REPS) - 1]]


def leads(rows: list[dict[str, Any]], flags: list[bool]) -> list[float]:
    """Dias entre o primeiro alerta na janela e a quebra, por quebra distinta capturada."""
    first: dict[tuple[str, int], int] = {}
    for r, f in zip(rows, flags):
        if f and r["broke"] is not None:
            k = (r["vault"], r["broke"])
            first[k] = min(first.get(k, r["cut"]), r["cut"])
    return [(t - cut) / DAY for (_, t), cut in first.items()]


def verdict(m: dict[str, Any]) -> str:
    if m["vaults_com_desfecho"] < MIN_VAULTS:
        return "INCONCLUSIVO"
    ok = (m["captura_20"] >= MIN_RECALL and m["ganho"] >= MIN_GAIN
          and m["antecedencia_mediana"] is not None and m["antecedencia_mediana"] >= MIN_LEAD)
    if not ok:
        return "PARAR"
    return "PASSAR" if m["ganho_ic95"] and m["ganho_ic95"][0] > 0 else "INCONCLUSIVO"


def evaluate(rows: list[dict[str, Any]], weeks: int, label) -> dict[str, Any]:
    train = [r for r in rows if r["cut"] + weeks * WEEK <= SPLIT]
    test = [r for r in rows if r["cut"] >= SPLIT]
    score, coef = fit(train, [label(r) for r in train])
    ys = [label(r) for r in test]
    m20 = alerts(test, score, top20)
    nv = [naive(r) for r in test]
    same = alerts(test, score, lambda rs: sum(map(naive, rs)))
    ld = leads(test, m20)
    singles = {}
    for k in FEATURES:
        sign = -1 if k in RISKY_IF_LOW else 1
        singles[k] = recall(alerts(test, lambda r, k=k, s=sign: s * r["x"][k], top20), ys)
    rec_same, rec_nv = recall(same, ys), recall(nv, ys)
    return {"treino": {"linhas": len(train), "positivos": sum(label(r) for r in train),
                       "vaults_com_desfecho": len({r["vault"] for r in train if label(r)})},
            "teste": {"linhas": len(test), "vaults": len({r["vault"] for r in test}), "positivos": sum(ys),
                      "cortes": len({r["cut"] for r in test})},
            "vaults_com_desfecho": len({r["vault"] for r, y in zip(test, ys) if y}),
            "coeficientes": coef, "captura_20": recall(m20, ys), "precisao_20": precision(m20, ys),
            "regra_boba": {"alertas": sum(nv), "captura": rec_nv, "precisao": precision(nv, ys)},
            "modelo_mesmo_orcamento": {"captura": rec_same, "precisao": precision(same, ys)},
            "ganho": None if rec_same is None else rec_same - rec_nv, "ganho_ic95": gain_ci(test, same, nv, ys),
            "quebras_capturadas": len(ld), "quebras_distintas": len({(r["vault"], r["broke"]) for r in test
                                                                       if r["broke"] is not None}),
            "antecedencia_mediana": statistics.median(ld) if ld else None, "captura_20_por_sinal": singles}


def broke(r: dict[str, Any]) -> bool:
    return r["broke"] is not None


def cmd_vaults() -> dict[str, Any]:
    vaults, _ = load_vaults()
    out: dict[str, Any] = {}
    for w in HORIZONS:
        rows = build(vaults, w)
        out[f"quebra_{w}s"] = evaluate(rows, w, broke)
        if w == HORIZONS[0]:
            out["veredito"] = verdict(out[f"quebra_{w}s"])
            out["esvaziamento_12s"] = evaluate(rows, w, lambda r: r["emptied"])
    mild = evaluate(build(vaults, HORIZONS[0], mildest=True), HORIZONS[0], broke)
    out["sensibilidade_menor_perda"] = {**mild, "veredito": verdict(mild)}
    return out


# ----------------------------------------------------------------------------- HLP (descritivo)

def cmd_hlp() -> dict[str, Any]:
    vaults, hlp = load_vaults()
    s = share_series(hlp.av, hlp.pnl)
    d = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).date().isoformat()
    peak, peak_t, dds, cur = 0.0, 0.0, [], None
    for x in s:
        if x["q"] >= peak:
            if cur:
                dds.append({**cur, "recuperou": d(x["t"])})
                cur = None
            peak, peak_t = x["q"], x["t"]
        elif cur is None or 1 - x["q"] / peak > cur["queda"]:
            cur = {"pico": d(peak_t), "fundo": d(x["t"]), "queda": 1 - x["q"] / peak}
    if cur:
        dds.append({**cur, "recuperou": None})
    broken: dict[str, set[str]] = defaultdict(set)
    alive: dict[str, set[str]] = defaultdict(set)
    for r in build(vaults, 4):
        alive[d(r["cut"])[:7]].add(r["vault"])
        if broke(r):
            broken[d(r["cut"])[:7]].add(r["vault"])
    rate = {m: len(broken[m]) / len(v) for m, v in alive.items() if len(v) >= 10}
    month: dict[str, float] = defaultdict(lambda: 1.0)
    for x in s[1:]:
        month[d(x["t"])[:7]] *= 1 + x["r"]
    ms = sorted(rate)
    last12 = [x for x in s if x["t"] > s[-1]["t"] - 365 * DAY]
    year = last12[-1]["q"] / last12[0]["q"] * (1 + last12[0]["r"])
    g = year ** (1 / 12) - 1
    return {"pontos": len(s), "de": d(s[0]["t"]), "ate": d(s[-1]["t"]), "valor_atual": s[-1]["av"],
            "intervalo_dias_mediano": statistics.median(x["weeks"] * 7 for x in s[1:]),
            "retorno_12m": year - 1, "intervalos_negativos": sum(x["r"] < 0 for x in s[1:]),
            "piores_intervalos": [{"fim": d(x["t"]), "dias": round(x["weeks"] * 7, 1), "r": x["r"],
                                   "pnl": x["r"] and next(p for t, p in hlp.pnl if t == x["t"])
                                   - s_prev_pnl(hlp.pnl, x["t"])}
                                  for x in sorted(s[1:], key=lambda x: x["r"])[:6]],
            "maiores_quedas": sorted(dds, key=lambda x: -x["queda"])[:5],
            "meses_com_mais_quebras": [{"mes": m, "taxa": rate[m], "vaults": len(alive[m]), "hlp": month[m] - 1}
                                       for m in sorted(ms, key=lambda m: -rate[m])[:6]],
            "correlacao_taxa_quebra_hlp": statistics.correlation([rate[m] for m in ms], [month[m] for m in ms]),
            "meses_para_recuperar": {str(x): -math.log(1 - x) / math.log(1 + g) if g > 0 else None
                                     for x in (0.05, 0.10, 0.20)}}


def s_prev_pnl(pnl: Points, t: float) -> float:
    return [p for u, p in pnl if u < t][-1]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["vaults", "hlp"])
    cmd = p.parse_args().cmd
    res = cmd_vaults() if cmd == "vaults" else cmd_hlp()
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(res, indent=1, ensure_ascii=False)
    (OUT / f"{cmd}.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
