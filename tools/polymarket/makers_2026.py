"""Nota descritiva: os *market makers* de 2025 seguiram lucrativos em 2026? (100% offline) — D-027.

Definições fixadas antes: maelstrom-docs/plans/2026-12-24-vaults-sobrevivencia.md.

    python3 -m tools.polymarket.makers_2026
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from tools.polymarket import informed_wallets as iw

OUT = Path("maelstrom-docs/raw/processed/2026-12-24-vaults-sobrevivencia/makers.json")
MIN_POSITIONS = 20


def position_pnl(p: dict, win_token: str) -> tuple[float, float]:
    """(teto, piso): o piso supõe perda total do custo nas perdedoras não resgatadas."""
    realized = float(p.get("realized_pnl") or 0)
    lost = p.get("status") != "CLOSED" and p["token_id"] != win_token
    return realized, min(realized, -iw.cost(p)) if lost else realized


def wallet_year(positions: list[dict], markets: dict[str, dict]) -> dict[str, list[float]]:
    """período → [posições, custo, PnL teto, PnL piso]; semestre pelo fim do mercado."""
    out: dict[str, list[float]] = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for p in positions:
        m = markets.get(p.get("condition_id"))
        if not m or not iw.in_test(m) or iw.cost(p) <= 0:
            continue
        hi, lo = position_pnl(p, m["win_token"])
        for k in ("2026", "S1" if m["end"] < iw.TEST_MID else "S2"):
            for i, v in enumerate((1, iw.cost(p), hi, lo)):
                out[k][i] += v
    return dict(out)


def excluded_makers(order: list[dict]) -> list[str]:
    out = []
    for r in order[:iw.MAX_CHECK]:
        if r["two_side"] <= iw.MAX_TWO_SIDE and iw.maker_file(iw.OUT, r["wallet"]).exists():
            f = iw.read_maker(iw.OUT, r["wallet"])
            if f is not None and f > iw.MAX_MAKER:
                out.append(r["wallet"])
    return out


def summary(stats: list[dict[str, list[float]]], period: str) -> dict[str, Any]:
    xs = [s[period] for s in stats if period in s and s[period][0] >= MIN_POSITIONS]
    if not xs:
        return {"carteiras": 0}
    out: dict[str, Any] = {"carteiras": len(xs), "custo": sum(x[1] for x in xs)}
    for name, i in (("teto", 2), ("piso", 3)):
        rets = [x[i] / x[1] for x in xs]
        gains = sorted((x[i] for x in xs), reverse=True)
        out[name] = {"mediana": statistics.median(rets), "lucrativas": sum(r > 0 for r in rets) / len(rets),
                     "agregado": sum(gains) / out["custo"], "pnl": sum(gains), "pnl_top5": sum(gains[:5]),
                     "pnl_5_piores": sum(gains[-5:])}
    return out


def main() -> None:
    markets = iw.load_markets(iw.OUT)
    top, mid = map(excluded_makers, iw.check_orders(iw.ranking(iw.OUT, markets)))
    both = set(top) & set(mid)
    res: dict[str, Any] = {"nos_dois_grupos": len(both)}
    for name, wallets in (("topo", top), ("meio", mid)):
        st = [wallet_year(iw.history_positions(iw._read(iw.OUT / "history" / f"{w}.json")), markets)
              for w in wallets if w not in both]
        halves = [s for s in st if all(s.get(k, [0])[0] >= MIN_POSITIONS for k in ("S1", "S2"))]
        res[name] = {"carteiras": len(st), "sem_posicao_em_2026": sum("2026" not in s for s in st),
                     **{k: summary(st, k) for k in ("2026", "S1", "S2")},
                     "ativas_nos_dois_semestres": len(halves),
                     "lucrativas_nos_dois": {n: sum(all(s[k][i] > 0 for k in ("S1", "S2")) for s in halves)
                                              for n, i in (("teto", 2), ("piso", 3))}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(res, indent=1, ensure_ascii=False)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
