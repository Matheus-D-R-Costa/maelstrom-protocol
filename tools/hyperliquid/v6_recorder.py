"""Gravador só leitura das 66 contas da v6 (D-040). Só biblioteca padrão, para caber na RAM da OCI.

Uso: python3 -m tools.hyperliquid.v6_recorder WATCHLIST PASTA
A cada 5 minutos: posições, saldos completos do spot (voláteis inclusive), preços e funding. Um membro gzip por ciclo,
em um arquivo por dia UTC. Para o ciclo no primeiro HTTP 429 e pula o seguinte. Não lê nem escreve nada da v5b ou da v6.
"""
from __future__ import annotations

import gzip
import http.client
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

HOST = "api.hyperliquid.xyz"
SLOT_S = 300
PAUSE_S = 1.0            # ~125 de peso por minuto durante o ciclo; média perto de 60
MAX_ERRORS = 3           # erros seguidos que encerram o ciclo
END_TS = datetime(2027, 1, 21, 17, tzinfo=timezone.utc).timestamp()   # a v6 completa 30 dias às 16:29 UTC


class RateLimited(Exception):
    pass


class CycleAborted(Exception):
    pass


class Client:
    def __init__(self, sleep: Callable[[float], None] = time.sleep) -> None:
        self.conn: http.client.HTTPSConnection | None = None
        self.sleep, self.errors = sleep, 0

    def _post(self, body: dict[str, Any]) -> tuple[int, bytes]:
        if self.conn is None:
            self.conn = http.client.HTTPSConnection(HOST, timeout=30)
        self.conn.request("POST", "/info", json.dumps(body), {"Content-Type": "application/json", "User-Agent": "research-recorder/1"})
        r = self.conn.getresponse()
        return r.status, r.read()

    def info(self, body: dict[str, Any]) -> Any:
        """Resposta, ou None em erro isolado. RateLimited no primeiro 429; CycleAborted após erros seguidos."""
        self.sleep(PAUSE_S)
        try:
            status, raw = self._post(body)
            if status == 429:
                raise RateLimited
            if status == 200:
                out = json.loads(raw)
                self.errors = 0
                return out
        except (OSError, http.client.HTTPException, ValueError):
            pass
        if self.conn is not None:
            self.conn.close()
            self.conn = None
        self.errors += 1
        if self.errors >= MAX_ERRORS:
            self.errors = 0
            raise CycleAborted
        return None


def spot_names(meta: dict[str, Any]) -> dict[str, str]:
    """Nome do par em `allMids` -> token do spot, só para pares contra USDC (token 0)."""
    tokens = {t["index"]: t["name"] for t in meta["tokens"]}
    return {u["name"]: tokens[u["tokens"][0]] for u in meta["universe"] if u["tokens"][1] == 0}


def cycle(client: Any, traders: list[str], slot: int, with_meta: bool, clock: Callable[[], float] = time.time) -> dict[str, Any]:
    """Um retrato. Preços e funding vêm depois das posições, na mesma ordem da v6; se o ciclo parar, ficam ausentes."""
    rec: dict[str, Any] = {"slot": slot, "t0": clock(), "accounts": {}, "stop": None}
    try:
        for i, a in enumerate(traders):
            row = {"spot": client.info({"type": "spotClearinghouseState", "user": a}),
                   "perp": client.info({"type": "clearinghouseState", "user": a})}
            rec["accounts"][a] = row
            if slot // SLOT_S % len(traders) == i:   # o modo da conta muda pouco: uma por ciclo
                row["mode"] = client.info({"type": "userAbstraction", "user": a})
        if with_meta and (meta := client.info({"type": "spotMeta"})):
            rec["spot_names"] = spot_names(meta)
        ctx = client.info({"type": "metaAndAssetCtxs"})
        if ctx:
            rec["ctx"] = {m["name"]: [c["funding"], c["markPx"]] for m, c in zip(ctx[0]["universe"], ctx[1])}
        mids = client.info({"type": "allMids"})
        if mids:
            rec["mids"] = {k: v for k, v in mids.items() if not k.startswith("#")}
    except RateLimited:
        rec["stop"] = "429"
    except CycleAborted:
        rec["stop"] = "erros"
    rec["t1"] = clock()
    return rec


def append(out: Path, rec: dict[str, Any]) -> None:
    day = datetime.fromtimestamp(rec["slot"], timezone.utc).strftime("%Y-%m-%d")
    data = gzip.compress(json.dumps(rec, separators=(",", ":")).encode())
    fd = os.open(out / f"rec-{day}.jsonl.gz", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, data)   # uma escrita só: uma queda não deixa meio ciclo
    finally:
        os.close(fd)


def next_slot(now: float, last: dict[str, Any] | None) -> int:
    """Próximo múltiplo de 5 minutos; depois de um 429, pula um ciclo inteiro."""
    return (int(now) // SLOT_S + (2 if last and last["stop"] == "429" else 1)) * SLOT_S


def main(watchlist: Path, out: Path) -> None:
    w = json.loads(watchlist.read_text())
    traders = w["index"] + w["control"]
    out.mkdir(parents=True, exist_ok=True)
    client, last, meta_day = Client(), None, None
    while (slot := next_slot(time.time(), last)) < END_TS:
        time.sleep(max(0.0, slot - time.time()))
        last = cycle(client, traders, slot, with_meta=meta_day != slot // 86400)
        if "spot_names" in last:
            meta_day = slot // 86400
        append(out, last)
        bad = sum(r["perp"] is None or r["spot"] is None for r in last["accounts"].values())
        print(slot, "contas", len(last["accounts"]), "falhas", bad, "parada", last["stop"], f"{last['t1'] - last['t0']:.0f}s", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
