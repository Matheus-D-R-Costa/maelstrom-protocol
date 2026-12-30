"""LP só com SOL na Meteora: a escolha da moeda vira regra? (D-045). Só leitura pública da API da Meteora, sem conta nem chave.

Uso: python3 -m tools.meteora.coin pilot PASTA_DO_PASSO_2 PASTA_DO_CUSTO_DE_VENDA PASTA_DO_PILOTO
Repete o piloto de pilot.json com até 100 velas por consulta e grava pilot-2.json. O piloto não calcula retorno. Plano: maelstrom-docs/plans/2026-12-30-meteora-escolha-de-moeda.md
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from tools.meteora.lp_realized import SOL, Client, read_rows

CAP, CAP_STAGE1, CANDLES = 200, 10_000, 100   # a API recusa 144 velas por resposta
STEP, HOUR, DAY = 300, 3600, 86400
SHARE, NEAR = .9, .10
Row = dict[str, Any]


# --- Variáveis conhecidas antes da entrada ---
def before(candles: list[Row], opened: int) -> list[Row]:
    """Velas de 5 minutos da hora anterior, só as já fechadas na entrada."""
    return [c for c in candles if opened - HOUR <= c["timestamp"] and c["timestamp"] + STEP <= opened]


def features(created: int, candles: list[Row], opened: int, inverted: bool = False) -> Row:
    """Idade em segundos, volume e variação de preço da hora anterior. Sem vela fechada, só a idade."""
    past = before(candles, opened)
    move = None
    if past and past[0]["open"] > 0 and past[-1]["close"] > 0:
        move = past[-1]["close"] / past[0]["open"]
        move = (1 / move if inverted else move) - 1
    return {"age": opened - created, "volume": sum(c["volume"] for c in past) if past else None, "move": move}


# --- Piloto ---
def candles(c: Client, pool: str, frame: str, start: int, end: int) -> list[Row]:
    d = c.get(f"/pools/{pool}/ohlcv?timeframe={frame}&start_time={start}&end_time={end}")
    return sorted((d or {}).get("data") or [], key=lambda x: x["timestamp"])


def near_top(rows: list[Row], opened: int, top: float, inverted: bool) -> bool | None:
    """O topo da faixa (SOL por memecoin) cabe na vela da entrada, com 10% de folga? Sem negócio nela, usa a anterior."""
    past = [r for r in rows if r["timestamp"] <= opened]
    if not past or past[-1]["low"] <= 0:
        return None
    lo, hi = past[-1]["low"], past[-1]["high"]
    if inverted:
        lo, hi = 1 / hi, 1 / lo
    return lo * (1 - NEAR) <= top <= hi * (1 + NEAR)


def windows(entries: list[int], span: int) -> int:
    """Quantas respostas de `span` segundos cobrem todas as entradas e a hora anterior a cada uma."""
    n, end = 0, -1
    for t in sorted(entries):
        if t > end:
            n, end = n + 1, t - HOUR + span
    return n


def share(ok: list[bool]) -> float:
    return sum(ok) / len(ok) if ok else 0.0


def life(c: Client, pool: str, created: int, now: int) -> float:
    """Volume somado das velas diárias desde a criação, em respostas de até 100 velas."""
    day = created // DAY * DAY
    return sum(x["volume"] for a in range(day, now, CANDLES * DAY) for x in candles(c, pool, "24h", a, min(now, a + (CANDLES - 1) * DAY)))


def pilot(entries: dict[str, list[Row]], first: list[Row], c: Client) -> Row:
    """Mesmos pools e posições do primeiro piloto. Velas primeiro; volume só de quem falhou antes pelo tamanho do pedido."""
    rows = []
    for old in first:
        t, start = old["opened"], old["opened"] // STEP * STEP - HOUR
        top = next(e["hi"] for e in entries[old["pool"]] if e["opened"] == t)
        fine = candles(c, old["pool"], "5m", start, start + (CANDLES - 1) * STEP)
        rows.append({k: old[k] for k in ("pool", "opened", "created", "dead", "inverted", "volume_ratio")} | {
            "candles": len(fine), "price_ok": near_top(fine, t, top, old["inverted"]), "features": features(old["created"], fine, t, old["inverted"])})
    for r in rows:
        if not r["volume_ratio"]:
            total = c.get(f"/pools/{r['pool']}")["cumulative_metrics"]["volume"]
            r["volume_ratio"] = life(c, r["pool"], r["created"], int(time.time())) / total
    return judge(rows, entries) | {"calls": c.n}


def judge(rows: list[Row], entries: dict[str, list[Row]]) -> Row:
    ratios, prices = [r["volume_ratio"] for r in rows], [r["price_ok"] for r in rows if r["price_ok"] is not None]
    need = len(entries) + sum(windows([x["opened"] for x in e], CANDLES * STEP) for e in entries.values())
    checks = {"1_velas_antigas": share([r["candles"] > 0 for r in rows]) >= SHARE, "2_preco": share(prices) >= SHARE,
              "3_volume_em_dolar": share([abs(x - 1) <= NEAR for x in ratios]) >= SHARE, "4_cabe_no_teto": need <= CAP_STAGE1}
    return {"pilot": "PASSOU" if all(checks.values()) else "PARAR E AVISAR", "checks": checks, "pools": len(rows), "with_candles": sum(r["candles"] > 0 for r in rows),
            "dead": sum(r["dead"] for r in rows), "inverted": sum(r["inverted"] for r in rows), "price_checked": len(prices), "price_ok": sum(prices),
            "volume_ok": sum(abs(x - 1) <= NEAR for x in ratios), "with_hour_before": sum(r["features"]["volume"] is not None for r in rows),
            "with_move": sum(r["features"]["move"] is not None for r in rows), "stage1_calls": need, "rows": rows}


def load(step2: Path, sale: Path) -> dict[str, list[Row]]:
    """Só horário de entrada e topo da faixa; nenhum campo de resultado é usado."""
    opened = {p["id"]: p["opened"] for r in read_rows(step2 / "draws.jsonl") if "wallet" in r for p in r["wallet"]["positions"]}
    out: dict[str, list[Row]] = {}
    for r in read_rows(sale / "positions.jsonl"):
        for p in r.get("positions", []):
            out.setdefault(p["pool"], []).append({"id": p["id"], "opened": opened[p["id"]], "hi": p["hi"]})
    return out


def main(argv: list[str]) -> None:
    if len(argv) != 4 or argv[0] != "pilot":
        raise SystemExit(__doc__)
    root = Path(argv[3])
    first = json.loads((root / "pilot.json").read_text())["rows"]
    text = json.dumps(pilot(load(Path(argv[1]), Path(argv[2])), first, Client(root, {"api": CAP})), indent=1, ensure_ascii=False)
    (root / "pilot-2.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
