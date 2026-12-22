"""Gate v5b — persistência da regra de consistência `perpAllTime` (somente leitura, gratuito).

Protocolo: maelstrom-docs/plans/2026-12-21-hyperliquid-gate-v5b.md. Aplica `monthly_returns` e
`consistency` da v5b sem alterar limiares, só com dados até cada corte, e compara aprovados (A) com
reprovados elegíveis (B) nos meses seguintes.

    python3 -m tools.hyperliquid.gate_v5b collect --phase pilot
    python3 -m tools.hyperliquid.gate_v5b analyze
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

from tools.hyperliquid.gate1_probe import LEADERBOARD_URL, ProbeClient, _num
from tools.hyperliquid.shadow_select import MIN_ACTIVE_MONTHS, consistency, monthly_returns, stage1

CUTOFFS = [
    ("2026-02", ["2026-03", "2026-04", "2026-05"]),
    ("2026-05", ["2026-06", "2026-07", "2026-08"]),
    ("2026-08", ["2026-09", "2026-10", "2026-11"]),
]
SEED = 20261221
PILOT_N = 100
TOP_N = 10
MIN_GROUP = 30
PERMUTATIONS = 10_000
RESERVE_PER_CALL = 30            # hipótese conservadora: `portfolio` não é listado nominalmente na documentação de pesos
MAX_WEIGHT_PER_MINUTE = 600      # metade do limite de 1.200 por IP; o ProbeClient reserva 120 antes de cada chamada
MIN_PAUSE = 1.0
UNIVERSE = Path("maelstrom-docs/raw/processed/2026-12-20-hyperliquid-shadow-select-v5b/candidates.json")
OUT_DIR = Path("maelstrom-docs/raw/processed/2026-12-21-hyperliquid-gate-v5b")
UNIVERSE_L1 = OUT_DIR / "universe-layer1.json"
L1_MIN_MONTHS = 3                # camada 1: conta precisa existir com >= 3 meses completos válidos no corte
L1_PNL = 50_000.0                # mesmo limiar do pré-filtro da v5b (MIN_ALLTIME_PNL), aplicado ao PnL perp no corte


# ----------------------------------------------------------------------------- dados

def strip_perp(resp: Any) -> dict[str, Any] | None:
    """Guarda só `perpAllTime` (PnL e saldo); `None` marca resposta sem perps (ausente, não zero)."""
    if not isinstance(resp, list):
        return None
    for item in resp:
        if isinstance(item, list) and len(item) == 2 and item[0] == "perpAllTime" and isinstance(item[1], dict):
            return {"pnlHistory": item[1].get("pnlHistory") or [],
                    "accountValueHistory": item[1].get("accountValueHistory") or []}
    return None


def _month_end_ms(ym: str) -> int:
    """Primeiro milissegundo do mês seguinte a `ym` (fronteira exclusiva)."""
    y, m = int(ym[:4]), int(ym[5:7])
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return int(datetime(y, m, 1, tzinfo=timezone.utc).timestamp() * 1000)


def _resp(perp: dict[str, Any], before_ms: int | None = None) -> list[Any]:
    keep = (lambda pts: pts) if before_ms is None else (lambda pts: [p for p in pts if _num(p[0]) < before_ms])
    return [["perpAllTime", {"pnlHistory": keep(perp.get("pnlHistory") or []),
                             "accountValueHistory": keep(perp.get("accountValueHistory") or [])}]]


def as_of_rows(perp: dict[str, Any], cutoff_ym: str) -> list[dict[str, Any]]:
    """Meses completos até o corte, sem nenhum ponto posterior a ele."""
    end = _month_end_ms(cutoff_ym)
    return monthly_returns(_resp(perp, end), end)


def forward_rows(perp: dict[str, Any], months: list[str]) -> list[dict[str, Any]]:
    """Meses da janela futura com a mesma convenção da v5b (meses com saldo médio < US$ 10 mil ficam fora)."""
    rows = monthly_returns(_resp(perp), _month_end_ms(months[-1]))
    return [r for r in rows if r["month"] in months]


def forward_change(perp: dict[str, Any], cutoff_ym: str, last_ym: str) -> float | None:
    """Sensibilidade: variação do PnL perp acumulado entre o fim do corte e o fim da janela, dividida pelo
    saldo médio do mês de corte. Não descarta meses de saldo baixo, para que quebras continuem visíveis."""
    pts = sorted((_num(t), _num(v)) for t, v in perp.get("pnlHistory") or [])
    cut, end = _month_end_ms(cutoff_ym), _month_end_ms(last_ym)
    at_cut = [v for t, v in pts if t < cut]
    at_end = [v for t, v in pts if t < end]
    start_cut = _month_end_ms(_prev_ym(cutoff_ym))
    avs = [_num(v) for t, v in perp.get("accountValueHistory") or [] if start_cut <= _num(t) < cut]
    if not at_cut or not at_end or not avs or statistics.mean(avs) <= 0:
        return None
    return (at_end[-1] - at_cut[-1]) / statistics.mean(avs)


def _prev_ym(ym: str) -> str:
    y, m = int(ym[:4]), int(ym[5:7])
    y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return f"{y:04d}-{m:02d}"


# ----------------------------------------------------------------------------- grupos e estatística

def assign_groups(data: dict[str, dict[str, Any] | None], cutoff_ym: str) -> dict[str, Any]:
    out: dict[str, Any] = {"A": [], "B": [], "ineligible": [], "absent": [], "score": {}}
    for addr in sorted(data):
        perp = data[addr]
        if perp is None:
            out["absent"].append(addr)
            continue
        rows = as_of_rows(perp, cutoff_ym)
        if len(rows) < MIN_ACTIVE_MONTHS:
            out["ineligible"].append(addr)
            continue
        c = consistency(rows)
        if c["passed"]:
            out["A"].append(addr)
            out["score"][addr] = c["score"]
        else:
            out["B"].append(addr)
    out["C"] = sorted(out["A"], key=lambda a: (-out["score"][a], a))[:TOP_N]
    out["D"] = sorted(random.Random(SEED).sample(out["A"], min(TOP_N, len(out["A"]))))
    return out


def cum_perp_pnl(perp: dict[str, Any], cutoff_ym: str) -> float | None:
    """PnL perp acumulado no fim do mês de corte (último ponto antes da fronteira)."""
    end = _month_end_ms(cutoff_ym)
    pts = sorted((_num(t), _num(v)) for t, v in perp.get("pnlHistory") or [] if _num(t) < end)
    return pts[-1][1] if pts else None


def layer1_groups(data: dict[str, dict[str, Any] | None], cutoff_ym: str) -> dict[str, list[str]]:
    """Camada 1 sem olhar o futuro: P = PnL perp acumulado no corte >= US$ 50 mil; N = demais elegíveis."""
    out: dict[str, list[str]] = {"P": [], "N": [], "ineligible": [], "absent": []}
    for addr in sorted(data):
        perp = data[addr]
        if perp is None:
            out["absent"].append(addr)
            continue
        if len(as_of_rows(perp, cutoff_ym)) < L1_MIN_MONTHS:
            out["ineligible"].append(addr)
            continue
        pnl = cum_perp_pnl(perp, cutoff_ym)
        out["P" if pnl is not None and pnl >= L1_PNL else "N"].append(addr)
    return out


def permutation_p(strata: list[tuple[list[float], list[float]]], n: int = PERMUTATIONS,
                  seed: int = SEED) -> tuple[float, float]:
    """Estatística = média, entre cortes, de mediana(A) − mediana(B); rótulos permutados dentro de cada corte.
    Retorna (estatística observada, p unilateral para A > B)."""
    def stat(groups: list[tuple[list[float], list[float]]]) -> float:
        return statistics.mean(statistics.median(a) - statistics.median(b) for a, b in groups)

    obs = stat(strata)
    rng = random.Random(seed)
    hits = 0
    for _ in range(n):
        perm = []
        for a, b in strata:
            pool = a + b
            rng.shuffle(pool)
            perm.append((pool[:len(a)], pool[len(a):]))
        hits += stat(perm) >= obs
    return obs, (hits + 1) / (n + 1)


def _ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3:
        return None
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def pilot_sample(addrs: list[str]) -> list[str]:
    return sorted(random.Random(SEED).sample(sorted(set(addrs)), PILOT_N))


# ----------------------------------------------------------------------------- coleta

def universe() -> list[str]:
    return sorted({p["address"] for p in json.loads(UNIVERSE.read_text(encoding="utf-8"))["portfolio_screened"]})


CACHE = OUT_DIR / "portfolio-perp.json.gz"
PIT_CACHE = OUT_DIR / "portfolio-perp-pit.json.gz"
PIT_TARGETS = OUT_DIR / "pit-targets.json"
LEADERBOARD_SNAPSHOT = OUT_DIR / "leaderboard-2026-12-21.json.gz"
PIT_SAMPLE = 5000


def load_cache(path: Path = CACHE) -> dict[str, dict[str, Any] | None]:
    return json.loads(gzip.open(path, "rt", encoding="utf-8").read()) if path.exists() else {}


def save_cache(cache: dict[str, dict[str, Any] | None], path: Path = CACHE) -> None:
    """Grava num arquivo temporário e troca de uma vez, para uma queda no meio não corromper o cache."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as fh:
        json.dump(cache, fh, separators=(",", ":"), sort_keys=True)
    os.replace(tmp, path)


def pit_sample() -> list[str]:
    """Amostra uniforme do leaderboard completo salvo em 2026-12-21 (semente fixa)."""
    rows = json.loads(gzip.open(LEADERBOARD_SNAPSHOT, "rt", encoding="utf-8").read())["rows"]
    addrs = sorted({r["ethAddress"].lower() for r in rows})
    return sorted(random.Random(SEED).sample(addrs, PIT_SAMPLE))


def write_pit_targets() -> dict[str, Any]:
    sample = pit_sample()
    cached = load_cache()
    todo = [a for a in sample if a not in cached]
    PIT_TARGETS.write_text(json.dumps({"sample": sample, "todo": todo}), encoding="utf-8")
    return {"sample": len(sample), "already_cached": len(sample) - len(todo), "todo": len(todo)}


def fetch_universe_layer1() -> dict[str, Any]:
    """Baixa o leaderboard público e salva o `stage1_size_active` de hoje com a marca `allTime` >= US$ 50 mil."""
    resp = requests.get(LEADERBOARD_URL, timeout=120, headers={"User-Agent": "maelstrom-hyperliquid-gate-v5b/1"})
    resp.raise_for_status()
    rows = resp.json()["leaderboardRows"]
    perf, size_active = stage1(rows)
    perf_set = {p["address"] for p in perf}
    out = {"utc": datetime.now(timezone.utc).isoformat(), "leaderboard_rows": len(rows),
           "size_active": len(size_active), "perf_today": len(perf_set),
           "accounts": {p["address"]: p["address"] in perf_set for p in size_active}}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    UNIVERSE_L1.write_text(json.dumps(out, sort_keys=True), encoding="utf-8")
    return {k: v for k, v in out.items() if k != "accounts"}


def universe_layer1() -> dict[str, bool]:
    return json.loads(UNIVERSE_L1.read_text(encoding="utf-8"))["accounts"]


def collect(phase: str) -> dict[str, Any]:
    cache_path, log_name = CACHE, "requests.json"
    if phase == "pit":
        targets = json.loads(PIT_TARGETS.read_text(encoding="utf-8"))["todo"]
        cache_path, log_name = PIT_CACHE, "requests-pit.json"
    elif phase == "layer1":
        targets = sorted(universe_layer1())
    else:
        addrs = universe()
        pilot = pilot_sample(addrs)
        targets = pilot if phase == "pilot" else [a for a in addrs if a not in set(pilot)]
    cache = load_cache(cache_path)
    todo = [a for a in targets if a not in cache]
    log: list[dict[str, Any]] = []
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-gate-v5b/1"
    client = ProbeClient(session, max_info_calls=len(todo), request_log=log,
                         max_weight_per_minute=MAX_WEIGHT_PER_MINUTE, min_pause=MIN_PAUSE)
    stop = None
    for i, addr in enumerate(todo, 1):
        res, err = client.info({"type": "portfolio", "user": addr}, f"portfolio:{addr[:10]}")
        if err:
            stop = f"{addr}: {err}"
            break
        cache[addr] = strip_perp(res)
        if i % 25 == 0:
            save_cache(cache, cache_path)
    save_cache(cache, cache_path)
    run = {"phase": phase, "utc_start": log[0]["utc_started"] if log else None,
           "utc_end": log[-1]["utc_started"] if log else None, "targets": len(targets), "todo": len(todo),
           "calls": client.calls, "weight_estimate": sum(r["weight_estimate"] for r in log),
           "weight_reserved_cap": len(todo) * RESERVE_PER_CALL,
           "status_counts": _count(str(r["status"]) for r in log), "stop": stop, "requests": log}
    path = OUT_DIR / log_name
    runs = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    path.write_text(json.dumps(runs + [run], indent=1, default=str), encoding="utf-8")
    return {k: v for k, v in run.items() if k != "requests"}


def _count(items: Any) -> dict[str, int]:
    out: dict[str, int] = {}
    for x in items:
        out[x] = out.get(x, 0) + 1
    return out


# ----------------------------------------------------------------------------- análise

def _fwd_median(perp: dict[str, Any], months: list[str]) -> float | None:
    rows = forward_rows(perp, months)
    return statistics.median(r["ret"] for r in rows) if rows else None


def analyze(cache: dict[str, dict[str, Any] | None], universe_size: int) -> dict[str, Any]:
    full = len(cache) >= universe_size
    summary: dict[str, Any] = {"accounts": len(cache), "universe": universe_size, "complete": full,
                               "with_perp": sum(1 for v in cache.values() if v is not None), "cutoffs": []}
    strata, diffs = [], []
    for cut, months in CUTOFFS:
        g = assign_groups(cache, cut)
        row: dict[str, Any] = {"cutoff": cut, "forward": months, "absent": len(g["absent"]),
                               "ineligible": len(g["ineligible"]), "A": len(g["A"]), "B": len(g["B"]),
                               "A_projected_full": round(len(g["A"]) / max(len(cache), 1) * universe_size)}
        if full:   # o piloto só mede cobertura; desempenho futuro só é olhado na varredura completa
            fa = {a: _fwd_median(cache[a], months) for a in g["A"]}
            fb = {b: _fwd_median(cache[b], months) for b in g["B"]}
            a_vals = [v for v in fa.values() if v is not None]
            b_vals = [v for v in fb.values() if v is not None]
            sens = lambda xs: [v for v in (forward_change(cache[x], cut, months[-1]) for x in xs) if v is not None]
            row.update({
                "A_with_forward": len(a_vals), "B_with_forward": len(b_vals),
                "valid": len(a_vals) >= MIN_GROUP and len(b_vals) >= MIN_GROUP,
                "median_A": statistics.median(a_vals) if a_vals else None,
                "median_B": statistics.median(b_vals) if b_vals else None,
                "median_C": _median([fa.get(a) for a in g["C"]]), "median_D": _median([fa.get(a) for a in g["D"]]),
                "spearman_score_forward_A": spearman([g["score"][a] for a in fa if fa[a] is not None], a_vals),
                "sensitivity_median_A": _median(sens(g["A"])), "sensitivity_median_B": _median(sens(g["B"])),
            })
            if row["valid"]:
                row["diff"] = row["median_A"] - row["median_B"]
                strata.append((a_vals, b_vals))
                diffs.append(row["diff"])
        summary["cutoffs"].append(row)
    if not full:
        summary["pilot_decision"] = ("INCONCLUSIVO — parar antes da fase 2"
                                     if all(r["A_projected_full"] < MIN_GROUP for r in summary["cutoffs"])
                                     else "seguir para a fase 2 (exige autorização)")
        return summary
    summary.update(decide(strata, diffs))
    return summary


def decide(strata: list[tuple[list[float], list[float]]], diffs: list[float], min_valid: int = 2) -> dict[str, Any]:
    """Critérios pré-registrados: PASSAR / PARAR / INCONCLUSIVO a partir dos cortes válidos (maioria dos cortes)."""
    if len(strata) < min_valid:
        return {"cutoffs_valid": len(strata), "verdict": "INCONCLUSIVO"}
    obs, p = permutation_p(strata)
    pos = sum(d > 0 for d in diffs)
    half = len(strata) / 2
    out = {"aggregate_diff": obs, "p_one_sided": p, "cutoffs_positive": pos, "cutoffs_valid": len(strata)}
    if obs <= 0 or (len(strata) - pos) > half:
        out["verdict"] = "PARAR"
    elif p < 0.05 and pos > half:
        out["verdict"] = "PASSAR"
    else:
        out["verdict"] = "INCONCLUSIVO"
    return out


def _compare(cache: dict[str, dict[str, Any] | None], a: list[str], b: list[str], months: list[str]) -> dict[str, Any]:
    a_vals = [v for v in (_fwd_median(cache[x], months) for x in a) if v is not None]
    b_vals = [v for v in (_fwd_median(cache[x], months) for x in b) if v is not None]
    return {"a_vals": a_vals, "b_vals": b_vals, "n_a": len(a_vals), "n_b": len(b_vals),
            "median_a": statistics.median(a_vals) if a_vals else None,
            "median_b": statistics.median(b_vals) if b_vals else None,
            "valid": len(a_vals) >= MIN_GROUP and len(b_vals) >= MIN_GROUP}


MONTHLY_CUTOFFS = [f"2026-{m:02d}" for m in range(1, 11)]
MONTHLY_MIN_VALID = 5


def _next_ym(ym: str) -> str:
    y, m = map(int, ym.split("-"))
    return f"{y + m // 12}-{m % 12 + 1:02d}"


def analyze_monthly(cache: dict[str, dict[str, Any] | None], addrs: list[str]) -> dict[str, Any]:
    """Reseleção mensal: regra de consistência no fim de cada mês, comparada só no mês seguinte."""
    data = {a: cache[a] for a in addrs if a in cache}
    summary: dict[str, Any] = {"universe": len(addrs), "cached": len(data), "cutoffs": []}
    strata, diffs = [], []
    for cut in MONTHLY_CUTOFFS:
        nxt = [_next_ym(cut)]
        g = assign_groups(data, cut)
        cmp = _compare(cache, g["A"], g["B"], nxt)
        a_pairs = [(g["score"][x], v) for x in g["A"] if (v := _fwd_median(cache[x], nxt)) is not None]
        row = {"cutoff": cut, "forward": nxt[0], "A": len(g["A"]), "B": len(g["B"]),
               "A_with_forward": cmp["n_a"], "B_with_forward": cmp["n_b"],
               "median_A": cmp["median_a"], "median_B": cmp["median_b"], "valid": cmp["valid"],
               "spearman_score_forward_A": spearman([s for s, _ in a_pairs], [v for _, v in a_pairs])
               if len(a_pairs) >= 3 else None}
        if cmp["valid"]:
            row["diff"] = cmp["median_a"] - cmp["median_b"]
            strata.append((cmp["a_vals"], cmp["b_vals"]))
            diffs.append(row["diff"])
        summary["cutoffs"].append(row)
    summary.update(decide(strata, diffs, MONTHLY_MIN_VALID))
    return summary


PIT_AV_RANGE = (25_000.0, 5_000_000.0)   # mesma faixa de saldo da v5b, medida no mês de corte
PIT_MIN_MONTHS = 3
DEAD_AV = 1_000.0
BOOTSTRAP = 2000


def cutoff_av(perp: dict[str, Any], t: str) -> float:
    """Saldo perp médio no mês de corte (0 se não houver pontos)."""
    start, end = _month_end_ms(_prev_ym(t)), _month_end_ms(t)
    avs = [_num(v) for ts, v in perp.get("accountValueHistory") or [] if start <= _num(ts) < end]
    return statistics.mean(avs) if avs else 0.0


def _last_av(perp: dict[str, Any]) -> float:
    pts = sorted((_num(t), _num(v)) for t, v in perp.get("accountValueHistory") or [])
    return pts[-1][1] if pts else 0.0


BROKE_LOSS = -0.5   # diagnóstico pós-desenho: morta com perda perp >= 50% do saldo do corte = "quebrou"


def dead_split(perp: dict[str, Any], cut: str) -> str | None:
    """Conta morta no fim (saldo < US$ 1 mil): "broke" se o PnL perp desde o corte perdeu >= 50% do saldo
    do corte, senão "withdrew" (o saldo sumiu por saque/transferência, não por perda). None se viva."""
    if _last_av(perp) >= DEAD_AV:
        return None
    pts = sorted((_num(t), _num(v)) for t, v in perp.get("pnlHistory") or [])
    at_cut = [v for t, v in pts if t < _month_end_ms(cut)]
    av = cutoff_av(perp, cut)
    if not at_cut or not pts or av <= 0:
        return "unknown"
    return "broke" if (pts[-1][1] - at_cut[-1]) / av <= BROKE_LOSS else "withdrew"


GAIN_CAP = 1.0      # sensibilidade pós-desenho: ganho limitado a +100% do saldo do corte
AV_GROWTH = 3.0     # sensibilidade pós-desenho: saldo no fim da janela > 3x o do corte (provável depósito)


def _pit_sensitivity(data: dict[str, Any], elig: list[str], fc: dict[str, float], cut: str,
                     last: str) -> dict[str, Any]:
    """A métrica divide o PnL pelo saldo do corte: depósitos depois do corte inflam ganhos que um seguidor
    proporcional ao saldo não captura. Mede quanto a média depende disso."""
    grew = {a for a in elig if cutoff_av(data[a], last) > AV_GROWTH * cutoff_av(data[a], cut)}
    rest = [fc[a] for a in elig if a not in grew]
    return {"mean_gain_capped": statistics.mean(min(fc[a], GAIN_CAP) for a in elig),
            "frac_av_grew_3x": len(grew) / len(elig),
            "mean_without_av_grew_3x": statistics.mean(rest) if rest else None,
            "median_without_av_grew_3x": statistics.median(rest) if rest else None}


def _bootstrap_ci(vals: list[float], stat: Any) -> list[float]:
    rng = random.Random(SEED)
    est = sorted(stat([rng.choice(vals) for _ in vals]) for _ in range(BOOTSTRAP))
    return [est[int(0.025 * BOOTSTRAP)], est[int(0.975 * BOOTSTRAP) - 1]]


def analyze_pit(cache: dict[str, dict[str, Any] | None], sample: list[str]) -> dict[str, Any]:
    """Universo "como era na data": elegibilidade pelo saldo no corte; métrica que conta quebras como perda."""
    data = {a: cache.get(a) for a in sample}
    out: dict[str, Any] = {"sample": len(sample), "fetched": sum(1 for a in sample if a in cache),
                           "complete": all(a in cache for a in sample), "cutoffs": []}
    tests = {"consistency": ([], []), "layer1": ([], [])}
    for cut, months in CUTOFFS:
        last = months[-1]
        elig, fc = [], {}
        for a, perp in data.items():
            if not perp:
                continue
            av = cutoff_av(perp, cut)
            if not (PIT_AV_RANGE[0] <= av <= PIT_AV_RANGE[1]) or len(as_of_rows(perp, cut)) < PIT_MIN_MONTHS:
                continue
            v = forward_change(perp, cut, last)
            if v is None:
                continue
            elig.append(a)
            fc[a] = max(v, -1.0)
        long_hist = [a for a in elig if len(as_of_rows(data[a], cut)) >= MIN_ACTIVE_MONTHS]
        a_grp = [a for a in long_hist if consistency(as_of_rows(data[a], cut))["passed"]]
        b_grp = [a for a in long_hist if a not in set(a_grp)]
        p_grp = [a for a in elig if (cum_perp_pnl(data[a], cut) or 0.0) >= L1_PNL]
        n_grp = [a for a in elig if a not in set(p_grp)]
        vals = [fc[a] for a in elig]
        row: dict[str, Any] = {
            "cutoff": cut, "forward": months, "eligible": len(elig),
            "dead_by_end_frac": (sum(_last_av(data[a]) < DEAD_AV for a in elig) / len(elig)) if elig else None,
            "dead_split": {k: sum(dead_split(data[a], cut) == k for a in elig)
                           for k in ("broke", "withdrew", "unknown")},
            "all_eligible": ({"median": statistics.median(vals), "mean": statistics.mean(vals),
                              "median_ci95": _bootstrap_ci(vals, statistics.median),
                              "mean_ci95": _bootstrap_ci(vals, statistics.mean),
                              "frac_total_loss": sum(v <= -1.0 for v in vals) / len(vals),
                              **_pit_sensitivity(data, elig, fc, cut, last),
                              "frac_positive": sum(v > 0 for v in vals) / len(vals)} if vals else None)}
        for name, (g1, g2) in {"consistency": (a_grp, b_grp), "layer1": (p_grp, n_grp)}.items():
            x, y = [fc[a] for a in g1], [fc[a] for a in g2]
            ok = len(x) >= MIN_GROUP and len(y) >= MIN_GROUP
            row[name] = {"n_1": len(x), "n_2": len(y), "valid": ok,
                         "median_1": statistics.median(x) if x else None,
                         "median_2": statistics.median(y) if y else None,
                         "broke_1": sum(dead_split(data[a], cut) == "broke" for a in g1),
                         "broke_2": sum(dead_split(data[a], cut) == "broke" for a in g2)}
            if ok:
                row[name]["diff"] = statistics.median(x) - statistics.median(y)
                tests[name][0].append((x, y))
                tests[name][1].append(row[name]["diff"])
        for key, grp in (("secondary_monthly_median_1", a_grp), ("secondary_monthly_median_2", b_grp)):
            meds = [m for m in (_fwd_median(data[a], months) for a in grp) if m is not None]
            row["consistency"][key] = statistics.median(meds) if meds else None
        out["cutoffs"].append(row)
    out["verdicts"] = {name: decide(strata, diffs) for name, (strata, diffs) in tests.items()}
    return out


def analyze_layer1(cache: dict[str, dict[str, Any] | None], today_flag: dict[str, bool]) -> dict[str, Any]:
    """Camada 1: P (PnL perp acumulado no corte >= US$ 50 mil) contra N; diagnóstico com o filtro de hoje."""
    data = {a: cache.get(a) for a in today_flag}
    summary: dict[str, Any] = {"universe": len(today_flag), "cached": sum(1 for a in today_flag if a in cache),
                               "complete": all(a in cache for a in today_flag), "cutoffs": []}
    strata, diffs, strata_today, diffs_today = [], [], [], []
    for cut, months in CUTOFFS:
        g = layer1_groups(data, cut)
        main = _compare(cache, g["P"], g["N"], months)
        elig = g["P"] + g["N"]
        today = _compare(cache, [a for a in elig if today_flag[a]], [a for a in elig if not today_flag[a]], months)
        row = {"cutoff": cut, "forward": months, "absent": len(g["absent"]), "ineligible": len(g["ineligible"]),
               "P": len(g["P"]), "N": len(g["N"]), "P_with_forward": main["n_a"], "N_with_forward": main["n_b"],
               "median_P": main["median_a"], "median_N": main["median_b"], "valid": main["valid"],
               "today_filter": {"n_yes": today["n_a"], "n_no": today["n_b"],
                                "median_yes": today["median_a"], "median_no": today["median_b"]}}
        if main["valid"]:
            row["diff"] = main["median_a"] - main["median_b"]
            strata.append((main["a_vals"], main["b_vals"]))
            diffs.append(row["diff"])
        if today["valid"]:
            strata_today.append((today["a_vals"], today["b_vals"]))
            diffs_today.append(today["median_a"] - today["median_b"])
        summary["cutoffs"].append(row)
    summary.update(decide(strata, diffs))
    summary["today_filter_diagnostic"] = decide(strata_today, diffs_today)
    return summary


def _median(xs: list[float | None]) -> float | None:
    vals = [x for x in xs if x is not None]
    return statistics.median(vals) if vals else None


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["universe-layer1", "collect", "analyze", "analyze-layer1", "analyze-monthly",
                                     "pit-targets", "analyze-pit"])
    p.add_argument("--phase", choices=["pilot", "full", "layer1", "pit"], default="pilot")
    a = p.parse_args()
    if a.cmd == "pit-targets":
        print(json.dumps(write_pit_targets(), indent=1))
        return
    if a.cmd == "analyze-pit":
        cache = {**load_cache(), **load_cache(PIT_CACHE)}
        result = analyze_pit(cache, json.loads(PIT_TARGETS.read_text(encoding="utf-8"))["sample"])
        (OUT_DIR / "analysis-pit.json").write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
        print(json.dumps(result, indent=1, default=str))
        return
    if a.cmd == "universe-layer1":
        print(json.dumps(fetch_universe_layer1(), indent=1))
        return
    if a.cmd == "collect":
        print(json.dumps(collect(a.phase), indent=1, default=str))
        return
    if a.cmd == "analyze-monthly":
        result = analyze_monthly(load_cache(), universe())
        (OUT_DIR / "analysis-monthly.json").write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
        print(json.dumps(result, indent=1, default=str))
        return
    if a.cmd == "analyze-layer1":
        result = analyze_layer1(load_cache(), universe_layer1())
        (OUT_DIR / "analysis-layer1.json").write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
        print(json.dumps(result, indent=1, default=str))
        return
    result = analyze(load_cache(), len(universe()))
    name = "analysis-full.json" if result["complete"] else "analysis-pilot.json"
    (OUT_DIR / name).write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    print(json.dumps(result, indent=1, default=str))


if __name__ == "__main__":
    main()
