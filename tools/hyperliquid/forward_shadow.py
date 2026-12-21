"""Forward shadow v5 gratuito e SOMENTE LEITURA: segue watchlist + controle pareado ao vivo e simula o seguidor.

Sem chave privada, sem assinatura, sem ordem, sem capital. Só POST /info (clearinghouseState, userFillsByTime,
l2Book, allMids, fundingHistory). Melhorias da v5:
  1. Polling leve via `clearinghouseState` (peso 2) a cada 45 s; só consulta `userFillsByTime` (peso 20+) na 1ª rodada,
     quando as posições do trader mudam ou na varredura de segurança a cada 10 min — mantendo o consumo bem abaixo do
     teto de 1200/min compartilhado no mesmo IP com a v4.
  2. Guarda em tempo real na abertura: pula pernas de livro long/short simultâneo, > 3 posições abertas ou perna < 12%
     do nocional bruto do trader, registrando snapshot (`guard`) e `skip` auditáveis.
  3. Netting por livro (`netting_opposite`) e teto de 2 posições simultâneas na mesma moeda/direção (`coin_crowded`).
  4. Três variantes por grupo x atraso (3/5 s): `1x_stop` (stop -10%), `1x_mirror` (sem stop fixo; sai com o alvo,
     mantendo guarda de liquidação) e `2x_stop` (12 livros no total).
  5. Backoff em HTTP 429 sem encerrar o processo.
"""

from __future__ import annotations

import argparse
import heapq
import json
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import requests

from tools.hyperliquid.gate1_probe import ProbeClient, _num
from tools.hyperliquid.shadow_select import native_fills

BANK, MARGIN, MAX_POS, MAX_PER_TRADER = 100.0, 20.0, 4, 1
MAX_PER_COIN = 2
MAX_OPEN_POSITIONS = 3
MIN_LEG_FRACTION = 0.12
STOP_PCT, MMR, TAKER_BPS = 0.10, 0.05, 4.5
DELAYS = (3, 5)
GROUPS = ("principal", "control")
VARIANTS: dict[str, tuple[int, float | None]] = {
    "1x_stop": (1, STOP_PCT),
    "1x_mirror": (1, None),
    "2x_stop": (2, STOP_PCT),
}
OVERLAP_MS = 5_000
SEEN_KEEP = 5_000

DEFAULT_INTERVAL_S = 45.0
STATE_SAFETY_POLL_S = 600.0
V5_MAX_WEIGHT_PER_MINUTE = 340   # com RESERVED_WEIGHT=120 -> teto efetivo 220/min (~18% do limite 1200/min por IP; soma com v4 ~804 <= 1024)
V5_MIN_PAUSE = 0.6
RATE_LIMIT_BACKOFF_S = 65.0


class Seen:
    """Conjunto de tids vistos que preserva a ordem de inserção (para persistir os mais recentes)."""

    def __init__(self) -> None:
        self._d: dict[Any, None] = {}

    def __contains__(self, tid: Any) -> bool:
        return tid in self._d

    def add(self, tid: Any) -> None:
        self._d[tid] = None
        if len(self._d) > 4 * SEEN_KEEP:
            self._d = dict.fromkeys(list(self._d)[-SEEN_KEEP:])

    def recent(self, n: int = SEEN_KEEP) -> list[Any]:
        return list(self._d)[-n:]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ----------------------------------------------------------------------------- sinais e guarda em tempo real

def detect_events(fills: list[dict[str, Any]], seen: Any) -> list[dict[str, Any]]:
    """Abertura/fechamento do alvo a partir de fills novos (dedupe por tid; ordem corrigida; só perp cripto nativo)."""
    events = []
    for f in native_fills([f for f in fills if f.get("tid") not in seen]):
        seen.add(f.get("tid"))
        size = abs(_num(f.get("sz")))
        before = _num(f.get("startPosition"))
        after = before + (size if str(f.get("side")).upper() == "B" else -size)
        eps = 1e-9 * max(1.0, size)
        base = {"coin": f["coin"], "t_fill": _num(f["time"]), "px": _num(f["px"]), "tid": f.get("tid")}
        if abs(before) > eps and (abs(after) <= eps or (after > 0) != (before > 0)):
            events.append({**base, "action": "close", "dir": 1 if before > 0 else -1})
        if abs(after) > eps and (abs(before) <= eps or (after > 0) != (before > 0)):
            events.append({**base, "action": "open", "dir": 1 if after > 0 else -1})
    return events


def parse_positions(state_resp: Any) -> list[dict[str, Any]]:
    """Extrai posições abertas (`szi != 0`) de uma resposta `clearinghouseState`."""
    if not isinstance(state_resp, dict):
        return []
    out: list[dict[str, Any]] = []
    for item in state_resp.get("assetPositions") or []:
        pos = item.get("position") or {}
        coin = pos.get("coin")
        szi = _num(pos.get("szi"))
        if coin and abs(szi) > 0:
            out.append({"coin": str(coin), "szi": szi, "value": abs(_num(pos.get("positionValue")))})
    return out


def guard_reason(positions: list[dict[str, Any]] | None, coin: str) -> tuple[str | None, dict[str, Any]]:
    """Avalia snapshot de `clearinghouseState` para um sinal de abertura em `coin`. Função pura."""
    if positions is None:
        return "guard_unavailable", {"n_open": 0, "gross_usd": 0.0, "coin_usd": 0.0, "leg_fraction": 0.0, "positions": []}
    n_open = len(positions)
    gross = sum(abs(p["value"]) for p in positions)
    has_long = any(p["szi"] > 0 for p in positions)
    has_short = any(p["szi"] < 0 for p in positions)
    leg = next((p for p in positions if p["coin"] == coin), None)
    coin_usd = abs(leg["value"]) if leg else 0.0
    frac = (coin_usd / gross) if gross > 0 else 0.0
    info = {"n_open": n_open, "gross_usd": gross, "coin_usd": coin_usd, "leg_fraction": frac, "positions": positions}
    if n_open > MAX_OPEN_POSITIONS:
        return "too_many_positions", info
    if has_long and has_short:
        return "long_short", info
    if leg is None:
        return "position_not_in_state", info
    if frac < MIN_LEG_FRACTION:
        return "minor_leg", info
    return None, info


def backoff_if_limited(client: Any, log_fn: Callable[..., None], sleep_fn: Callable[[float], None],
                       wait_s: float = RATE_LIMIT_BACKOFF_S) -> bool:
    """Em HTTP 429, registra, aguarda a janela rolar e limpa a flag sem encerrar o processo."""
    if not getattr(client, "rate_limited", False):
        return False
    log_fn("error", where="rate_limit", error=f"HTTP 429; backoff {wait_s}s sem encerrar")
    sleep_fn(wait_s)
    client.rate_limited = False
    return True


# ----------------------------------------------------------------------------- preço executável

def walk_book(levels: list[dict[str, Any]], usd: float) -> float | None:
    """VWAP ao consumir `levels` (já ordenados do melhor ao pior) por `usd` de nocional; None se faltar profundidade."""
    remaining, units = usd, 0.0
    for lv in levels:
        px, sz = _num(lv.get("px")), _num(lv.get("sz"))
        take = min(remaining, px * sz)
        if px <= 0 or take <= 0:
            continue
        units += take / px
        remaining -= take
        if remaining <= 1e-9:
            return usd / units
    return None


def executable_price(book: dict[str, Any], direction: int, entering: bool, usd: float) -> float | None:
    """Compra (long entra / short sai) consome asks; venda (short entra / long sai) consome bids."""
    levels = book.get("levels") or [[], []]
    buy = (direction > 0) == entering
    side = levels[1] if buy else levels[0]
    return walk_book(side, usd)


# ----------------------------------------------------------------------------- livro simulado

class ShadowBook:
    def __init__(self, group: str, variant: str, delay: int) -> None:
        if variant not in VARIANTS:
            raise ValueError(f"variante inválida: {variant}")
        self.group, self.variant, self.delay = group, variant, delay
        self.leverage, self.stop_pct = VARIANTS[variant]
        self.realized = 0.0
        self.positions: dict[tuple[str, str], dict[str, Any]] = {}
        self.trades: list[dict[str, Any]] = []
        self.skips: dict[str, int] = defaultdict(int)

    @property
    def key(self) -> str:
        return f"{self.group}|{self.variant}|{self.delay}s"

    def try_reserve(self, trader: str, coin: str, direction: int, t: float) -> str | None:
        if (trader, coin) in self.positions or any(k[0] == trader for k in self.positions):
            reason = "trader_busy"
        elif any(p["coin"] == coin and p["dir"] != direction for p in self.positions.values()):
            reason = "netting_opposite"
        elif sum(1 for p in self.positions.values() if p["coin"] == coin and p["dir"] == direction) >= MAX_PER_COIN:
            reason = "coin_crowded"
        elif len(self.positions) >= MAX_POS:
            reason = "max_positions"
        elif BANK + self.realized - MARGIN * len(self.positions) < MARGIN:
            reason = "no_cash"
        else:
            self.positions[(trader, coin)] = {"trader": trader, "coin": coin, "dir": direction, "t_sig": t,
                                              "state": "reserved", "entry": None, "units": 0.0, "t_e": None}
            return None
        self.skips[reason] += 1
        return reason

    def fill_entry(self, trader: str, coin: str, px: float | None, t: float) -> dict[str, Any] | None:
        pos = self.positions.get((trader, coin))
        if pos is None or pos["state"] != "reserved":
            return None
        if px is None:
            del self.positions[(trader, coin)]
            self.skips["no_depth"] += 1
            return None
        notional = MARGIN * self.leverage
        pos.update(state="open", entry=px, units=notional / px, notional=notional, t_e=t)
        return pos

    def cancel(self, trader: str, coin: str) -> None:
        pos = self.positions.get((trader, coin))
        if pos and pos["state"] == "reserved":
            del self.positions[(trader, coin)]

    def stop_hits(self, mids: dict[str, float]) -> list[tuple[str, str, str]]:
        hits = []
        for (trader, coin), pos in self.positions.items():
            mid = mids.get(coin)
            if pos["state"] != "open" or mid is None:
                continue
            adverse = pos["dir"] * (pos["entry"] - mid) / pos["entry"]
            if adverse >= 1 / self.leverage - MMR:
                hits.append((trader, coin, "liquidated"))
            elif self.stop_pct is not None and adverse >= self.stop_pct:
                hits.append((trader, coin, "stop"))
        return hits

    def close(self, trader: str, coin: str, px: float | None, t: float, reason: str, funding_sum: float = 0.0,
              mid_fallback: float | None = None) -> dict[str, Any] | None:
        pos = self.positions.get((trader, coin))
        if pos is None or pos["state"] != "open":
            return None
        exit_px = px if px is not None else mid_fallback
        if exit_px is None:
            return None
        d = pos["dir"]
        if reason == "liquidated" or d * (pos["entry"] - exit_px) / pos["entry"] >= 1 / self.leverage - MMR:
            pnl, reason = -MARGIN, "liquidated"
            gross = fees = fund = 0.0
        else:
            gross = d * (exit_px - pos["entry"]) * pos["units"]
            fees = TAKER_BPS / 1e4 * (pos["notional"] + pos["units"] * exit_px)
            fund = -d * funding_sum * pos["units"] * pos["entry"]
            pnl = gross - fees + fund
        del self.positions[(trader, coin)]
        self.realized += pnl
        trade = {"book": self.key, "group": self.group, "variant": self.variant, "leverage": self.leverage,
                 "delay": self.delay, "trader": trader, "coin": coin, "dir": d, "t_e": pos["t_e"], "t_x": t,
                 "entry": pos["entry"], "exit": exit_px, "reason": reason, "pnl": pnl, "gross": gross,
                 "fees": fees, "funding": fund, "px_missing_book": px is None}
        self.trades.append(trade)
        return trade

    def to_dict(self) -> dict[str, Any]:
        return {"realized": self.realized, "positions": [p for p in self.positions.values()],
                "skips": dict(self.skips), "n_trades": len(self.trades)}

    def load(self, data: dict[str, Any]) -> None:
        self.realized = data["realized"]
        self.positions = {(p["trader"], p["coin"]): p for p in data["positions"]}
        self.skips = defaultdict(int, data["skips"])


# ----------------------------------------------------------------------------- execução (I/O fino)

class Shadow:
    def __init__(self, watchlist: dict[str, Any], out_dir: Path, client: Any, clock: Callable[[], float] = time.time,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        self.group_of = {t["address"]: "principal" for t in watchlist["principal"]}
        self.group_of.update({t["address"]: "control" for t in watchlist["control"]})
        self.out_dir, self.client, self.clock, self.sleep = out_dir, client, clock, sleep
        out_dir.mkdir(parents=True, exist_ok=True)
        self.books = [ShadowBook(g, var, dly) for g in GROUPS for var in VARIANTS for dly in DELAYS]
        self.cursor: dict[str, float] = {}
        self.pos_sig: dict[str, list[list[Any]]] = {}
        self.last_fills_poll: dict[str, float] = {}
        self._last_poll_ok = True
        self.seen = Seen()
        self.tasks: list[tuple[float, int, dict[str, Any]]] = []
        self.seq = 0
        self.l2_cache: dict[tuple[str, int], dict[str, Any] | None] = {}
        self.start_ms = int(self.clock() * 1000)

    # -- log
    def log(self, kind: str, **data: Any) -> None:
        rec = {"utc": utc_now(), "kind": kind, **data}
        with (self.out_dir / f"events-{rec['utc'][:10]}.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def _schedule(self, due: float, task: dict[str, Any]) -> None:
        self.seq += 1
        heapq.heappush(self.tasks, (due, self.seq, task))

    # -- API
    def trader_state(self, address: str) -> list[dict[str, Any]] | None:
        res, err = self.client.info({"type": "clearinghouseState", "user": address}, f"state:{address[:8]}")
        if err or not isinstance(res, dict):
            self.log("error", where="clearinghouseState", trader=address, error=err)
            return None
        return parse_positions(res)

    def l2(self, coin: str) -> dict[str, Any] | None:
        key = (coin, int(self.clock()))
        if key not in self.l2_cache:
            res, err = self.client.info({"type": "l2Book", "coin": coin}, f"l2Book:{coin}")
            self.l2_cache = {k: v for k, v in self.l2_cache.items() if k[1] >= key[1] - 2}
            self.l2_cache[key] = res if isinstance(res, dict) and not err else None
            if err:
                self.log("error", where="l2Book", coin=coin, error=err)
        return self.l2_cache[key]

    def mids(self) -> dict[str, float]:
        res, err = self.client.info({"type": "allMids"}, "allMids")
        if err or not isinstance(res, dict):
            self.log("error", where="allMids", error=err)
            return {}
        return {k: _num(v) for k, v in res.items()}

    def funding_sum(self, coin: str, t0: float, t1: float) -> float:
        res, err = self.client.info({"type": "fundingHistory", "coin": coin, "startTime": int(t0), "endTime": int(t1)},
                                    f"funding:{coin}")
        if err or not isinstance(res, list):
            self.log("error", where="fundingHistory", coin=coin, error=err)
            return 0.0
        return sum(_num(r.get("fundingRate")) for r in res if t0 < _num(r.get("time")) <= t1)

    # -- ciclo
    def poll_trader(self, address: str) -> list[dict[str, Any]]:
        start = int(self.cursor.get(address, self.start_ms) - OVERLAP_MS)
        fills: list[dict[str, Any]] = []
        self._last_poll_ok = True
        for _ in range(3):
            res, err = self.client.info({"type": "userFillsByTime", "user": address, "startTime": start,
                                         "endTime": int(self.clock() * 1000) + 60_000}, f"poll:{address[:8]}")
            if err or not isinstance(res, list):
                self.log("error", where="userFillsByTime", trader=address, error=err)
                self._last_poll_ok = False
                return []
            fills.extend(res)
            if len(res) < 2000:
                break
            start = int(max(_num(f["time"]) for f in res)) + 1
        if fills:
            self.cursor[address] = max(_num(f["time"]) for f in fills)
        return detect_events(fills, self.seen)

    def on_event(self, address: str, ev: dict[str, Any], positions: list[dict[str, Any]] | None) -> None:
        detected = self.clock()
        group = self.group_of[address]
        self.log("signal", trader=address, group=group, **ev, detected_ms=int(detected * 1000),
                 lag_s=round(detected - ev["t_fill"] / 1000, 2))
        group_books = [b for b in self.books if b.group == group]
        if ev["action"] == "open":
            g_reason, g_info = guard_reason(positions, ev["coin"])
            self.log("guard", trader=address, group=group, coin=ev["coin"], dir=ev["dir"], reason=g_reason, **g_info)
            if g_reason is not None:
                for book in group_books:
                    book.skips[g_reason] += 1
                    self.log("skip", book=book.key, trader=address, coin=ev["coin"], reason=g_reason)
                return
        for book in group_books:
            if ev["action"] == "open":
                reason = book.try_reserve(address, ev["coin"], ev["dir"], detected)
                if reason:
                    self.log("skip", book=book.key, trader=address, coin=ev["coin"], reason=reason)
                    continue
            self._schedule(detected + book.delay, {"book": book, "trader": address, "ev": ev})

    def run_task(self, task: dict[str, Any]) -> None:
        book: ShadowBook = task["book"]
        trader, ev = task["trader"], task["ev"]
        coin = ev["coin"]
        now_ms = int(self.clock() * 1000)
        if ev["action"] == "open":
            pos = book.positions.get((trader, coin))
            if pos is None or pos["state"] != "reserved":
                return
            snap = self.l2(coin)
            px = executable_price(snap, ev["dir"], True, MARGIN * book.leverage) if snap else None
            done = book.fill_entry(trader, coin, px, now_ms)
            self.log("entry" if done else "skip", book=book.key, trader=trader, coin=coin, dir=ev["dir"], px=px,
                     target_px=ev["px"], t=now_ms, reason=None if done else "no_depth")
        else:
            pos = book.positions.get((trader, coin))
            if pos is None:
                return
            if pos["state"] == "reserved":
                book.cancel(trader, coin)
                self.log("skip", book=book.key, trader=trader, coin=coin, reason="target_closed_before_entry")
                return
            self._exit(book, trader, coin, "target", now_ms)

    def _exit(self, book: ShadowBook, trader: str, coin: str, reason: str, now_ms: int, mid: float | None = None) -> None:
        pos = book.positions[(trader, coin)]
        snap = self.l2(coin)
        px = executable_price(snap, pos["dir"], False, pos["notional"]) if snap else None
        fund = self.funding_sum(coin, pos["t_e"], now_ms)
        trade = book.close(trader, coin, px, now_ms, reason, fund, mid_fallback=mid)
        if trade:
            self.log("exit", **trade)

    def check_stops(self) -> None:
        open_books = [b for b in self.books if any(p["state"] == "open" for p in b.positions.values())]
        if not open_books:
            return
        mids = self.mids()
        for book in open_books:
            for trader, coin, reason in book.stop_hits(mids):
                self._exit(book, trader, coin, reason, int(self.clock() * 1000), mid=mids.get(coin))

    def mark(self) -> None:
        mids = self.mids()
        keep = {c: mids[c] for c in ("BTC", "ETH") if c in mids}
        for b in self.books:
            keep.update({p["coin"]: mids[p["coin"]] for p in b.positions.values() if p["coin"] in mids})
        self.log("mark", mids=keep)

    def drain(self, upto: float) -> None:
        while self.tasks and self.tasks[0][0] <= upto:
            _, _, task = heapq.heappop(self.tasks)
            self.run_task(task)

    def round(self) -> None:
        for address in self.group_of:
            positions = self.trader_state(address)
            if positions is None:
                self.drain(self.clock())
                continue
            sig = sorted([[p["coin"], p["szi"]] for p in positions], key=lambda x: x[0])
            now = self.clock()
            need_poll = (
                address not in self.last_fills_poll
                or sig != self.pos_sig.get(address)
                or (now - self.last_fills_poll[address]) >= STATE_SAFETY_POLL_S
            )
            if need_poll:
                events = self.poll_trader(address)
                if self._last_poll_ok:
                    self.pos_sig[address] = sig
                    self.last_fills_poll[address] = now
                for ev in events:
                    self.on_event(address, ev, positions)
            self.drain(self.clock())
        while self.tasks and self.tasks[0][0] <= self.clock() + 6:  # atrasos de 3/5 s recém-agendados
            wait = self.tasks[0][0] - self.clock()
            if wait > 0:
                self.sleep(wait)
            self.drain(self.clock())
        self.check_stops()
        self.save_state()

    def save_state(self) -> None:
        state = {"saved_utc": utc_now(), "cursor": self.cursor, "pos_sig": self.pos_sig,
                 "books": {b.key: b.to_dict() for b in self.books},
                 "start_ms": self.start_ms, "seen": self.seen.recent()}
        (self.out_dir / "state.json").write_text(json.dumps(state, default=str), encoding="utf-8")

    def load_state(self) -> bool:
        path = self.out_dir / "state.json"
        if not path.exists():
            return False
        state = json.loads(path.read_text(encoding="utf-8"))
        self.cursor, self.start_ms = state["cursor"], state["start_ms"]
        self.pos_sig = state.get("pos_sig", {})
        for tid in state.get("seen", []):
            self.seen.add(tid)
        for b in self.books:
            if b.key in state["books"]:
                b.load(state["books"][b.key])
        return True


# ----------------------------------------------------------------------------- resumo

def summarize(out_dir: Path) -> dict[str, Any]:
    """Lê os JSONL e compara principal x controle (1x_stop, 1x_mirror, 2x_stop) x buy-and-hold BTC/ETH. Offline."""
    exits, entries, marks, starts = [], {}, [], None
    skips_by_book: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for path in sorted(out_dir.glob("events-*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if rec["kind"] == "exit":
                exits.append(rec)
            elif rec["kind"] == "entry":
                entries[(rec["book"], rec["trader"], rec["coin"])] = rec
            elif rec["kind"] == "skip" and rec.get("book") and rec.get("reason"):
                skips_by_book[rec["book"]][rec["reason"]] += 1
            elif rec["kind"] == "mark":
                marks.append(rec)
            elif rec["kind"] == "start":
                starts = rec
    books: dict[str, dict[str, Any]] = {}
    for tr in exits:
        b = books.setdefault(tr["book"], {"net_usd": 0.0, "trades": 0, "wins": 0, "liquidations": 0, "stops": 0,
                                         "fees": 0.0, "funding": 0.0, "curve": [], "traders": defaultdict(float)})
        b["net_usd"] += tr["pnl"]
        b["trades"] += 1
        b["wins"] += tr["pnl"] > 0
        b["liquidations"] += tr["reason"] == "liquidated"
        b["stops"] += tr["reason"] == "stop"
        b["fees"] += tr["fees"]
        b["funding"] += tr["funding"]
        b["curve"].append(b["net_usd"])
        b["traders"][tr["trader"]] += tr["pnl"]
    out_books = {}
    for key, b in sorted(books.items()):
        peak, dd = 0.0, 0.0
        for v in b.pop("curve"):
            peak = max(peak, v)
            dd = max(dd, peak - v)
        top = max(b["traders"].items(), key=lambda kv: abs(kv[1])) if b["traders"] else None
        out_books[key] = {**{k: v for k, v in b.items() if k != "traders"}, "net_pct": b["net_usd"],
                          "max_dd_usd": dd, "top_trader_pnl": top, "win_rate": b["wins"] / b["trades"],
                          "skips": dict(skips_by_book.get(key, {}))}
    bh = {}
    if starts and marks:
        for coin in ("BTC", "ETH"):
            p0, p1 = starts.get("mids", {}).get(coin), marks[-1]["mids"].get(coin)
            if p0 and p1:
                bh[coin] = {"net_usd": BANK * ((p1 / p0) - 1) - 2 * TAKER_BPS / 1e4 * BANK, "note": "sem funding"}
    return {
        "books": out_books,
        "skips": {k: dict(v) for k, v in sorted(skips_by_book.items())},
        "buy_and_hold": bh,
        "exits": len(exits),
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["run", "summary"])
    p.add_argument("--watchlist", type=Path, default=Path("maelstrom-docs/plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json"))
    p.add_argument("--out-dir", type=Path, default=Path("maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b"))
    p.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_S, help="segundos entre rodadas de polling")
    p.add_argument("--max-rounds", type=int, default=0, help="0 = até Ctrl+C")
    a = p.parse_args()
    if a.cmd == "summary":
        print(json.dumps(summarize(a.out_dir), indent=1, default=str))
        return
    watch = json.loads(a.watchlist.read_text(encoding="utf-8"))
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-forward-shadow/5"
    client = ProbeClient(session, max_info_calls=10**9,
                         max_weight_per_minute=V5_MAX_WEIGHT_PER_MINUTE, min_pause=V5_MIN_PAUSE)
    shadow = Shadow(watch, a.out_dir, client)
    resumed = shadow.load_state()
    mids0 = shadow.mids()
    shadow.log("start", version="v5", resumed=resumed, watchlist_sha256=watch.get("sha256"),
               traders=len(shadow.group_of), mids={c: mids0[c] for c in ("BTC", "ETH") if c in mids0})
    rounds, last_mark = 0, 0.0
    try:
        while a.max_rounds == 0 or rounds < a.max_rounds:
            t0 = time.time()
            shadow.round()
            if backoff_if_limited(client, shadow.log, time.sleep):
                continue
            if time.time() - last_mark >= 3600:
                shadow.mark()
                last_mark = time.time()
            rounds += 1
            time.sleep(max(0.0, a.interval - (time.time() - t0)))
    except KeyboardInterrupt:
        pass
    shadow.mark()
    shadow.save_state()
    print(json.dumps(summarize(a.out_dir), indent=1, default=str))


if __name__ == "__main__":
    main()
