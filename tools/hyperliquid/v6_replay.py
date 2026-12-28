"""Refaz o livro A da v6 com e sem dupla contagem, sobre os dados do gravador (D-040). Offline.

Uso: python3 -m tools.hyperliquid.v6_replay PASTA_GRAVADOR ESTADO_INICIAL.json EVENTOS_DA_V6
O motor é o próprio `V6Shadow`. A versão corrigida muda só uma coisa: em conta unificada ou de portfolio margin, o saldo
efetivo é o das stablecoins do spot, sem somar o `accountValue` dos perps. As duas partem do mesmo estado da v6.
"""
from __future__ import annotations

import gzip
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from tools.hyperliquid.v6_index import WATCHLIST, V6Shadow

UNIFIED = ("unifiedAccount", "portfolioMargin")
PERIOD_S = 30 * 86400


def records(root: Path) -> Iterator[dict[str, Any]]:
    for p in sorted(root.glob("rec-*.jsonl.gz")):
        raw = p.read_bytes()
        for rec in _members(raw):
            yield rec


def _members(raw: bytes) -> Iterator[dict[str, Any]]:
    import zlib
    while raw:
        d = zlib.decompressobj(31)
        data = d.decompress(raw)
        if not d.eof:   # último ciclo cortado por queda
            return
        yield json.loads(data)
        raw = d.unused_data


class Recorded:
    """Responde às consultas do `V6Shadow` com um ciclo gravado."""

    def __init__(self, modes: dict[str, str], corrected: bool) -> None:
        self.modes, self.corrected, self.rec, self.rate_limited = modes, corrected, {}, False

    def info(self, payload: dict[str, Any], label: str) -> tuple[Any, str | None]:
        kind, a = payload["type"], payload.get("user")
        if kind == "allMids":
            res = self.rec.get("mids")
        elif kind == "metaAndAssetCtxs":
            ctx = self.rec.get("ctx")
            res = ctx and [{"universe": [{"name": c} for c in ctx]}, [{"funding": f, "markPx": m} for f, m in ctx.values()]]
        else:
            res = (self.rec["accounts"].get(a) or {}).get("spot" if kind == "spotClearinghouseState" else "perp")
            if res and kind == "clearinghouseState" and self.corrected and self.modes.get(a) in UNIFIED:
                res = res | {"marginSummary": res["marginSummary"] | {"accountValue": "0"}}
        return (res, None) if res else (None, "não gravado")


def replay(recs: list[dict[str, Any]], watch: dict[str, Any], initial: dict[str, Any], corrected: bool) -> dict[str, Any]:
    modes: dict[str, str] = {}
    for r in reversed(recs):   # antes da primeira leitura de uma conta, vale o primeiro modo conhecido
        modes |= {a: x["mode"] for a, x in r["accounts"].items() if x.get("mode")}
    if missing := {a for r in recs for a in r["accounts"]} - set(modes):
        raise ValueError(f"modo desconhecido em {len(missing)} contas: a gravação precisa de 66 ciclos")
    client, now = Recorded(modes, corrected), [0.0]
    first: dict[str, float] = {}
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "state.json").write_text(json.dumps(initial))
        v6 = V6Shadow(watch, Path(tmp), client, clock=lambda: now[0])
        v6.load_state()
        v6.last |= {"rebalance": 0.0, "spot": 0.0}
        end = v6.start_ms / 1000 + PERIOD_S
        last_mids: dict[str, float] = {}
        for r in recs:
            if r["slot"] > end:
                break
            modes |= {a: x["mode"] for a, x in r["accounts"].items() if x.get("mode")}
            if not r.get("mids"):
                continue
            client.rec, now[0] = r, float(r["slot"])
            last_mids = {k: float(v) for k, v in r["mids"].items()}
            first = first or {b.key: b.equity(last_mids) for b in v6.books} | {"slot": r["slot"]}
            v6.step()
            last_slot = r["slot"]
        return {"start": first["slot"], "end": last_slot,
                "returns": {b.key: b.equity(last_mids) / first[b.key] - 1 for b in v6.books}}


def official(events: Path, start: float, end: float, book: str = "A|base") -> float:
    """Retorno do livro real da v6 entre as marcações mais próximas do período gravado."""
    marks = []
    for p in sorted(events.glob("events-*.jsonl")):
        for line in p.read_text().splitlines():
            if '"kind": "mark"' in line:
                m = json.loads(line)
                marks.append((datetime.fromisoformat(m["utc"]).timestamp(), m["books"][book]["equity"]))
    near = lambda t: min(marks, key=lambda x: abs(x[0] - t))[1]
    return near(end) / near(start) - 1


def verdict(official_ret: float, corrected_ret: float) -> str:
    """D-040: sinais contrários no mesmo período tornam a v6 inconclusiva; retorno zero conta como não positivo."""
    return "INCONCLUSIVO" if (official_ret > 0) != (corrected_ret > 0) else "mantém o veredito oficial"


def main(root: Path, initial: Path, events: Path) -> None:
    recs, watch, state = list(records(root)), json.loads(WATCHLIST.read_text()), json.loads(initial.read_text())
    same, fixed = replay(recs, watch, state, False), replay(recs, watch, state, True)
    off = official(events, same["start"], same["end"])
    slots = (same["end"] - same["start"]) // 300 + 1
    print(json.dumps({"start": same["start"], "end": same["end"], "coverage": sum(bool(r.get("mids")) for r in recs) / slots,
                      "official_A": off, "replay_current": same["returns"], "replay_corrected": fixed["returns"],
                      "D-040": verdict(off, fixed["returns"]["A|base"])}, indent=1))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
