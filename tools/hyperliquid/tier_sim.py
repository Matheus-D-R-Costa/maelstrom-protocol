"""Simulação das séries de promoção e rebaixamento (hipótese; somente leitura, sem consultas).

Regras fixadas antes de rodar em maelstrom-docs/wiki/series-promocao-rebaixamento-hyperliquid.md.
Usa o cache `perpAllTime` do Gate v5b. Uso:

    python3 -m tools.hyperliquid.tier_sim
"""
from __future__ import annotations

import json
import random
import statistics
from typing import Any

from tools.hyperliquid.gate_v5b import (
    MONTHLY_CUTOFFS, OUT_DIR, SEED, _next_ym, as_of_rows, assign_groups, cutoff_av, forward_change, load_cache,
    universe,
)

N = 10
MONTH_DROP = -0.20      # rebaixa se perder >= 20% no mês
CUM_DROP = -0.30        # rebaixa se acumular <= -30% desde a entrada
QUARANTINE = 3          # meses na Série D antes de poder voltar
WEIGHT_CAP = 0.20
VOL_WINDOW = 12
VOL_FLOOR = 0.005
BRAKE = -0.15           # freio: perda da carteira que reduz a exposição do mês seguinte
BRAKE_EXPOSURE = 0.5
DRAWS = 2000
PROMISING_PCT = 98.75   # 0,05 / 4 variantes
MIN_COPY_AV = 10_000.0  # emenda pós-artefato: sem saldo perp médio >= US$ 10 mil no mês da decisão, não é copiável


def copy_ret(perp: dict[str, Any], t: str) -> float:
    """Retorno copiado no mês seguinte à decisão em `t`; perda limitada a -100%; sem saldo no corte = 0."""
    r = forward_change(perp, t, _next_ym(t))
    return 0.0 if r is None else max(r, -1.0)


def month_states(data: dict[str, dict[str, Any] | None], months: list[str]) -> dict[str, dict[str, Any]]:
    states = {}
    for t in months:
        g = assign_groups(data, t)
        copyable = {a for a in g["A"] + g["B"] if cutoff_av(data[a], t) >= MIN_COPY_AV}
        g["A"] = [a for a in g["A"] if a in copyable]
        g["B"] = [a for a in g["B"] if a in copyable]
        vol = {}
        for a in g["A"]:
            rets = [r["ret"] for r in as_of_rows(data[a], t)][-VOL_WINDOW:]
            vol[a] = max(statistics.pstdev(rets), VOL_FLOOR)
        states[t] = {"approved": g["A"], "eligible": g["A"] + g["B"], "score": g["score"], "vol": vol,
                     "ret": {a: copy_ret(data[a], t) for a in g["A"] + g["B"]}}
    return states


def capped_weights(raw: dict[str, float], cap: float = WEIGHT_CAP) -> dict[str, float]:
    """Normaliza pesos com teto por nome, redistribuindo o excesso; com poucos nomes, pesos iguais."""
    if len(raw) * cap < 1:
        return {k: 1 / len(raw) for k in raw}
    fixed: set[str] = set()
    while True:
        free = 1 - cap * len(fixed)
        rest = {k: v for k, v in raw.items() if k not in fixed}
        s = sum(rest.values())
        w = {**{k: cap for k in fixed}, **{k: free * v / s for k, v in rest.items()}}
        over = {k for k in rest if w[k] > cap + 1e-12}
        if not over:
            return w
        fixed |= over


def _portfolio(weights: dict[str, float], ret: dict[str, float]) -> float:
    return sum(w * ret[a] for a, w in weights.items())


def run_v0(states: dict[str, dict[str, Any]]) -> list[float]:
    out = []
    for t, s in states.items():
        top = sorted(s["approved"], key=lambda a: (-s["score"][a], a))[:N]
        out.append(_portfolio({a: 1 / len(top) for a in top}, s["ret"]) if top else 0.0)
    return out


def run_series(states: dict[str, dict[str, Any]], risk: bool, brake: bool) -> dict[str, Any]:
    titular: dict[str, dict[str, float]] = {}   # endereço -> {"last": retorno do último mês, "cum": fator desde a entrada}
    banned_until: dict[str, int] = {}
    exposure, curve, demotions, entries = 1.0, [], 0, 0
    for i, (t, s) in enumerate(states.items()):
        approved = set(s["approved"])
        for a in list(titular):
            h = titular[a]
            if a not in approved or h["last"] <= MONTH_DROP or h["cum"] - 1 <= CUM_DROP:
                del titular[a]
                banned_until[a] = i + QUARANTINE
                demotions += 1
        bench = sorted((a for a in approved if a not in titular and banned_until.get(a, -1) <= i),
                       key=lambda a: (-s["score"][a], a))
        for a in bench[: N - len(titular)]:
            titular[a] = {"last": 0.0, "cum": 1.0}
            entries += 1
        if not titular:
            curve.append(0.0)
            continue
        raw = {a: 1 / s["vol"][a] for a in titular} if risk else {a: 1.0 for a in titular}
        w = capped_weights(raw) if risk else {a: 1 / len(titular) for a in titular}
        port = exposure * _portfolio(w, s["ret"])
        curve.append(port)
        for a in titular:
            titular[a]["last"] = s["ret"][a]
            titular[a]["cum"] *= 1 + s["ret"][a]
        if brake:
            exposure = BRAKE_EXPOSURE if port <= BRAKE else (1.0 if port >= 0 else exposure)
    return {"curve": curve, "demotions": demotions, "entries": entries}


def run_all_approved(states: dict[str, dict[str, Any]]) -> list[float]:
    return [statistics.mean(s["ret"][a] for a in s["approved"]) if s["approved"] else 0.0 for s in states.values()]


def run_random(states: dict[str, dict[str, Any]], draws: int = DRAWS, seed: int = SEED) -> list[list[float]]:
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        curve = []
        for s in states.values():
            pick = rng.sample(sorted(s["eligible"]), min(N, len(s["eligible"])))
            curve.append(statistics.mean(s["ret"][a] for a in pick) if pick else 0.0)
        out.append(curve)
    return out


def metrics(curve: list[float]) -> dict[str, float]:
    equity, peak, max_dd = 1.0, 1.0, 0.0
    for r in curve:
        equity *= 1 + r
        peak = max(peak, equity)
        max_dd = max(max_dd, 1 - equity / peak)
    return {"total": equity - 1, "mean": statistics.mean(curve), "worst": min(curve), "max_drawdown": max_dd,
            "positive_months": sum(r > 0 for r in curve), "months": len(curve)}


def percentile(value: float, sample: list[float], higher_is_better: bool = True) -> float:
    better = sum(v < value if higher_is_better else v > value for v in sample)
    ties = sum(v == value for v in sample)
    return 100 * (better + ties / 2) / len(sample)


def evaluate(states: dict[str, dict[str, Any]], draws: int = DRAWS) -> dict[str, Any]:
    rand = [metrics(c) for c in run_random(states, draws)]
    r_total = [m["total"] for m in rand]
    r_dd = [m["max_drawdown"] for m in rand]
    variants = {"V0": {"curve": run_v0(states)}, "V1": run_series(states, risk=False, brake=False),
                "V2": run_series(states, risk=True, brake=False), "V3": run_series(states, risk=True, brake=True)}
    out: dict[str, Any] = {"months": [_next_ym(t) for t in states], "draws": draws, "variants": {}}
    for name, v in variants.items():
        m = metrics(v["curve"])
        pt, pd = percentile(m["total"], r_total), percentile(m["max_drawdown"], r_dd, higher_is_better=False)
        promising = (pt >= PROMISING_PCT and pd >= 50) or (pd >= PROMISING_PCT and pt >= 50)
        out["variants"][name] = {**m, **{k: v[k] for k in ("demotions", "entries") if k in v}, "curve": v["curve"],
                                 "pct_total_vs_R": pt, "pct_drawdown_vs_R": pd,
                                 "verdict": "PROMISSORA" if promising else "SEM EVIDÊNCIA"}
    out["T_all_approved"] = {**metrics(c := run_all_approved(states)), "curve": c}
    out["R_random"] = {"median_total": statistics.median(r_total), "mean_total": statistics.mean(r_total),
                       "median_max_drawdown": statistics.median(r_dd),
                       "p5_total": statistics.quantiles(r_total, n=20)[0],
                       "p95_total": statistics.quantiles(r_total, n=20)[-1]}
    return out


def main() -> None:
    cache = load_cache()
    data = {a: cache[a] for a in universe() if a in cache}
    result = evaluate(month_states(data, MONTHLY_CUTOFFS))
    (OUT_DIR / "analysis-series.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
