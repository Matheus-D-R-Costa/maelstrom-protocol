"""Simulação do motor de pesos, peças 1 e 2 (hipótese; somente leitura, sem consultas).

Regras fixadas antes de rodar em maelstrom-docs/wiki/motor-pesos-hyperliquid.md. Uso:

    python3 -m tools.hyperliquid.weight_sim
"""
from __future__ import annotations

import json
import math
import random
import statistics
from typing import Any

from tools.hyperliquid.gate_v5b import MONTHLY_CUTOFFS, OUT_DIR, SEED, _next_ym, as_of_rows, load_cache, universe
from tools.hyperliquid.tier_sim import capped_weights, metrics, month_states, percentile

CAP = 0.10
HISTORY = 24
SD_FLOOR = 0.005
ETA = 1.0
DRAWS = 2000
PROMISING_PCT = 98.33   # 0,05 / 3 variantes


def add_history(states: dict[str, dict[str, Any]], data: dict[str, dict[str, Any] | None]) -> None:
    """Acrescenta (média, desvio, n) dos últimos meses válidos de cada elegível copiável."""
    for t, s in states.items():
        hist = {}
        for a in s["eligible"]:
            rets = [r["ret"] for r in as_of_rows(data[a], t)][-HISTORY:]
            if rets:
                hist[a] = (statistics.mean(rets), max(statistics.pstdev(rets), SD_FLOOR), len(rets))
        s["hist"] = hist


def _cap(raw: dict[str, float]) -> dict[str, float]:
    return capped_weights(raw, CAP) if raw else {}


def shrink_weights(s: dict[str, Any]) -> dict[str, float]:
    """W1: média encolhida (Bayes empírico) em direção à média das elegíveis; peso ∝ max(μ̂, 0)/s²."""
    h = s["hist"]
    means = [m for m, _, _ in h.values()]
    if len(means) < 2:
        return _cap({a: 1.0 for a in s["approved"]})
    mu0 = statistics.mean(means)
    tau2 = max(statistics.pvariance(means) - statistics.mean(sd * sd / n for _, sd, n in h.values()), 0.0)
    raw = {}
    for a in s["approved"]:
        if a not in h:
            continue
        m, sd, n = h[a]
        k = tau2 / (tau2 + sd * sd / n) if tau2 > 0 else 0.0
        mu_hat = mu0 + k * (m - mu0)
        if mu_hat > 0:
            raw[a] = mu_hat / (sd * sd)
    return _cap(raw or {a: 1.0 for a in s["approved"]})


def run_shrink(states: dict[str, dict[str, Any]]) -> list[float]:
    return [sum(w * s["ret"][a] for a, w in shrink_weights(s).items()) for s in states.values()]


def run_hedge(states: dict[str, dict[str, Any]], pool_key: str, eta: float = ETA) -> list[float]:
    """W2/W3: pesos multiplicativos; sai quem deixa o grupo, entra quem chega com o peso médio atual."""
    w: dict[str, float] = {}
    curve = []
    for s in states.values():
        pool = set(s[pool_key])
        w = {a: v for a, v in w.items() if a in pool}
        avg = statistics.mean(w.values()) if w else 1.0
        for a in pool - set(w):
            w[a] = avg
        if not w:
            curve.append(0.0)
            continue
        weights = _cap(w)
        curve.append(sum(v * s["ret"][a] for a, v in weights.items()))
        w = {a: v * math.exp(eta * max(-1.0, min(1.0, s["ret"][a]))) for a, v in w.items()}
        top = max(w.values())
        w = {a: v / top for a, v in w.items()}          # só reescala, para não estourar
    return curve


def equal(states: dict[str, dict[str, Any]], key: str) -> list[float]:
    return [statistics.mean(s["ret"][a] for a in s[key]) if s[key] else 0.0 for s in states.values()]


def run_random(states: dict[str, dict[str, Any]], draws: int = DRAWS, seed: int = SEED) -> list[list[float]]:
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        curve = []
        for s in states.values():
            k = min(len(s["approved"]), len(s["eligible"]))
            pick = rng.sample(sorted(s["eligible"]), k) if k else []
            curve.append(statistics.mean(s["ret"][a] for a in pick) if pick else 0.0)
        out.append(curve)
    return out


def evaluate(states: dict[str, dict[str, Any]], draws: int = DRAWS) -> dict[str, Any]:
    rand = [metrics(c) for c in run_random(states, draws)]
    r_total, r_dd = [m["total"] for m in rand], [m["max_drawdown"] for m in rand]
    refs = {"T_equal_approved": equal(states, "approved"), "E_equal_eligible": equal(states, "eligible")}
    variants = {"W1": run_shrink(states), "W2": run_hedge(states, "approved"), "W3": run_hedge(states, "eligible")}
    out: dict[str, Any] = {"months": [_next_ym(t) for t in states], "draws": draws, "variants": {}, "references": {}}
    for name, curve in variants.items():
        m = metrics(curve)
        pt, pd = percentile(m["total"], r_total), percentile(m["max_drawdown"], r_dd, higher_is_better=False)
        promising = (pt >= PROMISING_PCT and pd >= 50) or (pd >= PROMISING_PCT and pt >= 50)
        out["variants"][name] = {**m, "curve": curve, "pct_total_vs_R": pt, "pct_drawdown_vs_R": pd,
                                 "verdict": "PROMISSORA" if promising else "SEM EVIDÊNCIA"}
    for name, curve in refs.items():
        out["references"][name] = {**metrics(curve), "curve": curve}
    out["references"]["R_random"] = {"median_total": statistics.median(r_total),
                                     "median_max_drawdown": statistics.median(r_dd)}
    return out


def main() -> None:
    cache = load_cache()
    data = {a: cache[a] for a in universe() if a in cache}
    states = month_states(data, MONTHLY_CUTOFFS)
    add_history(states, data)
    result = evaluate(states)
    (OUT_DIR / "analysis-weights.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
