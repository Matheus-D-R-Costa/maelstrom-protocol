"""v6 — índice amplo de traders da Hyperliquid (shadow em papel, SOMENTE LEITURA).

Plano: maelstrom-docs/plans/2026-12-21-hyperliquid-v6-indice-amplo.md; universo em D-010. Sem chave, assinatura,
ordem ou capital: só POST /info (clearinghouseState, spotClearinghouseState, allMids, metaAndAssetCtxs e, na
triagem, userFillsByTime).

Saldo efetivo de um trader = `accountValue` perp + stablecoins USD do spot, com sinal (conta unificada: o colateral
pode estar no spot; empréstimo negativo reduz o saldo). Vale para o corte de US$ 10 mil e para a exposição.

- `universe` / `weights`: offline, a partir do universo congelado e do cache `portfolio-perp.json.gz` do Gate v5b.
- `triage`: avalia a copiabilidade da v5b na ordem sorteada até 100 aprovadas, com checkpoint e retomada.
- `freeze` tira quem tem saldo efetivo ao vivo < US$ 10 mil e sela índice e controle de mesmo tamanho
  (nada com menos de 50 aprovadas).
- `run`: segue as posições dos traders da lista e mantém 6 livros (A, B, C × custos base e pessimista).
- `summary`: lê os eventos e resume patrimônio, resultado e maior queda de cada livro (offline).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import requests

from tools.hyperliquid.gate1_probe import DAY_MS, ProbeClient, _num
from tools.hyperliquid.gate2_backtest import SLIP_BPS, TAKER_BPS
from tools.hyperliquid.gate_v5b import L1_PNL, _resp, load_cache
from tools.hyperliquid.shadow_select import evaluate_copiability, monthly_returns, sha_of
from tools.hyperliquid.tier_sim import capped_weights

# --- Parâmetros fixados no plano antes de rodar (sem calibração) ---
SEED = 20261221
INDEX_SIZE = 50
CAPITAL = 10_000.0
VOL_MONTHS = 12
VOL_FLOOR = 0.005
WEIGHT_CAP = 0.05
NET_CAP = 0.50            # |comprado − vendido| <= 50% do capital
ASSET_CAP = 0.20          # nocional bruto por ativo <= 20% do capital
VOL_TARGET = 0.021        # 2,1% ao dia
VOL_DAYS = 14
WARMUP_EXPOSURE = 0.5
REBALANCE_S = 300.0
REBALANCE_REL = 0.10
REBALANCE_MIN_USD = 50.0
POLL_S = 60.0
FUNDING_S = 3600.0
MARK_S = 300.0
TRIAGE_MAX_WEIGHT_PER_MINUTE = 700   # decisão do fundador: triagem na OCI, junto da v5b (500 -> 700 em 2026-12-22)
CHECKPOINT_EVERY = 25
MIN_PASSED = 50                      # decisão do fundador: >= 25 por grupo; abaixo disso não congela
MIN_TRADER_AV = 10_000.0             # decisão do fundador: saldo efetivo ao vivo < US$ 10 mil = fora / exposição zero
MAX_TRADER_LEVERAGE = 3.0            # decisão do fundador: alavancagem bruta sobre o saldo efetivo limitada a 3x
STABLECOINS = ("USDC", "USDT0", "USDE", "USDH")   # decisão do fundador: só stablecoins USD do spot, nunca tokens voláteis
SPOT_S = REBALANCE_S                 # saldo spot relido no ritmo do rebalanceamento, em cache entre ciclos
RUN_MAX_WEIGHT_PER_MINUTE = 420   # ProbeClient reserva 120: ~300 efetivos; com a v5b (~220) fica longe de 1.200
MIN_PAUSE = 0.6
RATE_LIMIT_BACKOFF_S = 65.0

FROZEN = Path("maelstrom-docs/plans/2026-12-21-hyperliquid-universe-frozen.json")
WATCHLIST = Path("maelstrom-docs/plans/2026-12-22-hyperliquid-v6-watchlist.json")
TRIAGE_DIR = Path("maelstrom-docs/raw/processed/2026-12-22-hyperliquid-v6-triage")
LIVE_DIR = Path("maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v6")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ----------------------------------------------------------------------------- universo e pesos (offline)

def last_perp_pnl(perp: dict[str, Any] | None) -> float | None:
    pts = sorted((_num(t), _num(v)) for t, v in (perp or {}).get("pnlHistory") or [])
    return pts[-1][1] if pts else None


def universe(frozen: dict[str, Any], cache: dict[str, Any]) -> list[str]:
    """D-010: contas do universo congelado com PnL perp acumulado (`perpAllTime`) >= US$ 50 mil, em ordem crescente."""
    out = []
    for row in frozen["accounts"]:
        pnl = last_perp_pnl(cache.get(row["address"]))
        if pnl is not None and pnl >= L1_PNL:
            out.append(row["address"])
    return sorted(out)


def triage_order(addrs: list[str]) -> list[str]:
    order = sorted(addrs)
    random.Random(SEED).shuffle(order)
    return order


def inv_vol_weights(addrs: list[str], cache: dict[str, Any], now_ms: int) -> dict[str, float]:
    """Peso ∝ 1/desvio dos últimos 12 meses perp válidos (piso 0,005), teto 5%; sem 12 meses, o peso cru mediano."""
    raw: dict[str, float | None] = {}
    for a in addrs:
        perp = cache.get(a)
        rets = [r["ret"] for r in monthly_returns(_resp(perp), now_ms)][-VOL_MONTHS:] if perp else []
        raw[a] = 1 / max(statistics.pstdev(rets), VOL_FLOOR) if len(rets) >= VOL_MONTHS else None
    known = [v for v in raw.values() if v is not None]
    med = statistics.median(known) if known else 1.0
    return capped_weights({a: (med if v is None else v) for a, v in raw.items()}, WEIGHT_CAP)


def equal_weights(addrs: list[str]) -> dict[str, float]:
    return {a: 1 / len(addrs) for a in addrs}


# ----------------------------------------------------------------------------- carteira-alvo (funções puras)

def trader_exposures(state: Any, stables: float) -> dict[str, float] | None:
    """Nocional com sinal ÷ saldo efetivo (perp de `clearinghouseState` + `stables` do spot), por moeda. None se
    ilegível. Saldo efetivo < US$ 10 mil conta como exposição zero; alavancagem bruta acima de 3 é reescalada para 3."""
    if not isinstance(state, dict):
        return None
    av = account_value(state) + stables
    if av < MIN_TRADER_AV:
        return {}
    out: dict[str, float] = {}
    for item in state.get("assetPositions") or []:
        pos = item.get("position") or {}
        szi, coin = _num(pos.get("szi")), pos.get("coin")
        if coin and szi != 0:
            out[str(coin)] = out.get(str(coin), 0.0) + (1 if szi > 0 else -1) * abs(_num(pos.get("positionValue"))) / av
    gross = sum(abs(e) for e in out.values())
    if gross > MAX_TRADER_LEVERAGE:
        out = {c: e * MAX_TRADER_LEVERAGE / gross for c, e in out.items()}
    return out


def account_value(state: dict[str, Any]) -> float:
    return _num((state.get("marginSummary") or {}).get("accountValue"))


def spot_stables(spot: Any) -> float | None:
    """Soma com sinal do `total` das stablecoins USD de uma resposta `spotClearinghouseState`. None se ilegível."""
    if not isinstance(spot, dict) or not isinstance(spot.get("balances"), list):
        return None
    return sum(_num(b.get("total")) for b in spot["balances"] if isinstance(b, dict) and b.get("coin") in STABLECOINS)


def combine(weights: dict[str, float], exposures: dict[str, dict[str, float]]) -> dict[str, float]:
    """Fração do capital por moeda: soma de peso × exposição do trader."""
    out: dict[str, float] = {}
    for trader, w in weights.items():
        for coin, e in (exposures.get(trader) or {}).items():
            out[coin] = out.get(coin, 0.0) + w * e
    return out


def cap_assets(frac: dict[str, float], cap: float = ASSET_CAP) -> dict[str, float]:
    return {c: max(-cap, min(cap, f)) for c, f in frac.items()}


def cap_direction(frac: dict[str, float], cap: float = NET_CAP) -> dict[str, float]:
    """Corta proporcionalmente o lado dominante até |comprado − vendido| = cap."""
    long = sum(f for f in frac.values() if f > 0)
    short = -sum(f for f in frac.values() if f < 0)
    net = long - short
    if abs(net) <= cap:
        return dict(frac)
    if net > 0:
        k = (cap + short) / long
        return {c: f * k if f > 0 else f for c, f in frac.items()}
    k = (cap + long) / short
    return {c: f * k if f < 0 else f for c, f in frac.items()}


def vol_exposure(daily_returns: list[float]) -> float:
    """mín(1, 2,1% ÷ desvio diário dos últimos 14 dias); 50% antes de haver 14 dias."""
    if len(daily_returns) < VOL_DAYS:
        return WARMUP_EXPOSURE
    sd = statistics.pstdev(daily_returns[-VOL_DAYS:])
    return 1.0 if sd <= 0 else min(1.0, VOL_TARGET / sd)


def unscaled_target(weights: dict[str, float], exposures: dict[str, dict[str, float]], direction: bool) -> dict[str, float]:
    """Teto por ativo e, se `direction`, trava de direção; o alvo de volatilidade vem depois."""
    frac = cap_assets(combine(weights, exposures))
    return cap_direction(frac) if direction else frac


def rebalance_orders(target_usd: dict[str, float], current_usd: dict[str, float]) -> dict[str, float]:
    """Nocional a negociar por moeda: só quando a diferença passa de 10% do alvo e de US$ 50."""
    out = {}
    for coin in sorted(set(target_usd) | set(current_usd)):
        diff = target_usd.get(coin, 0.0) - current_usd.get(coin, 0.0)
        if abs(diff) > REBALANCE_REL * abs(target_usd.get(coin, 0.0)) and abs(diff) > REBALANCE_MIN_USD:
            out[coin] = diff
    return out


# ----------------------------------------------------------------------------- volatilidade do índice

class IndexVol:
    """Retornos diários UTC da carteira-alvo sem alvo de volatilidade, marcados pelo `allMids`."""

    def __init__(self) -> None:
        self.frac: dict[str, float] = {}
        self.mids: dict[str, float] = {}
        self.day: str | None = None
        self.day_growth = 1.0
        self.daily: list[float] = []

    def step(self, frac: dict[str, float], mids: dict[str, float], t_ms: float) -> None:
        r = sum(f * (mids[c] / self.mids[c] - 1) for c, f in self.frac.items()
                if self.mids.get(c) and mids.get(c))
        day = datetime.fromtimestamp(t_ms / 1000, timezone.utc).strftime("%Y-%m-%d")
        if self.day is not None and day != self.day:
            self.daily.append(self.day_growth - 1)
            self.day_growth = 1.0
        self.day_growth *= 1 + r
        self.day, self.frac, self.mids = day, dict(frac), dict(mids)

    def to_dict(self) -> dict[str, Any]:
        return {"frac": self.frac, "mids": self.mids, "day": self.day, "day_growth": self.day_growth, "daily": self.daily}

    def load(self, d: dict[str, Any]) -> None:
        self.frac, self.mids, self.day = d["frac"], d["mids"], d["day"]
        self.day_growth, self.daily = d["day_growth"], d["daily"]


# ----------------------------------------------------------------------------- livro em papel

class Book:
    def __init__(self, name: str, group: str, weighting: str, locks: bool, scenario: str) -> None:
        self.name, self.group, self.weighting, self.locks, self.scenario = name, group, weighting, locks, scenario
        self.cash = CAPITAL
        self.units: dict[str, float] = {}
        self.fees = self.slippage = self.funding = 0.0
        self.traded = 0.0

    @property
    def key(self) -> str:
        return f"{self.name}|{self.scenario}"

    def equity(self, mids: dict[str, float]) -> float:
        return self.cash + sum(u * mids[c] for c, u in self.units.items() if c in mids)

    def current_usd(self, mids: dict[str, float]) -> dict[str, float]:
        return {c: u * mids[c] for c, u in self.units.items() if c in mids and u != 0}

    def trade(self, coin: str, usd: float, mid: float) -> dict[str, Any]:
        """Compra (usd > 0) ou vende ao meio ± slippage do cenário, pagando taxa taker sobre o nocional executado."""
        slip = SLIP_BPS[self.scenario] / 1e4
        px = mid * (1 + slip if usd > 0 else 1 - slip)
        qty = usd / mid
        fee = TAKER_BPS / 1e4 * abs(qty) * px
        self.cash -= qty * px + fee
        self.units[coin] = self.units.get(coin, 0.0) + qty
        if abs(self.units[coin]) * mid < 1e-6:
            del self.units[coin]
        self.fees += fee
        self.slippage += abs(qty) * mid * slip
        self.traded += abs(usd)
        return {"book": self.key, "coin": coin, "usd": usd, "mid": mid, "px": px, "fee": fee}

    def pay_funding(self, rates: dict[str, float], marks: dict[str, float]) -> float:
        """Taxa horária: comprado paga quando positiva; vendido recebe."""
        paid = sum(u * marks[c] * rates[c] for c, u in self.units.items() if c in rates and c in marks)
        self.cash -= paid
        self.funding += paid
        return paid

    def to_dict(self) -> dict[str, Any]:
        return {"cash": self.cash, "units": self.units, "fees": self.fees, "slippage": self.slippage,
                "funding": self.funding, "traded": self.traded}

    def load(self, d: dict[str, Any]) -> None:
        self.cash, self.units = d["cash"], d["units"]
        self.fees, self.slippage, self.funding, self.traded = d["fees"], d["slippage"], d["funding"], d["traded"]


BOOK_SPECS = (("A", "index", "inv_vol", True), ("B", "index", "equal", False), ("C", "control", "inv_vol", True))


def make_books() -> list[Book]:
    return [Book(n, g, w, locks, s) for n, g, w, locks in BOOK_SPECS for s in ("base", "pess")]


def book_target(book: Book, weights: dict[str, float], exposures: dict[str, dict[str, float]],
                exposure: float, equity: float) -> dict[str, float]:
    frac = unscaled_target(weights, exposures, direction=book.locks)
    scale = (exposure if book.locks else 1.0) * equity
    return {c: f * scale for c, f in frac.items() if f != 0}


# ----------------------------------------------------------------------------- execução (I/O fino)

def parse_ctxs(res: Any) -> tuple[dict[str, float], dict[str, float]]:
    """(taxa de funding horária, preço de marcação) por moeda a partir de `metaAndAssetCtxs`."""
    if not (isinstance(res, list) and len(res) == 2 and isinstance(res[0], dict)):
        return {}, {}
    rates, marks = {}, {}
    for meta, ctx in zip(res[0].get("universe") or [], res[1] or []):
        name = meta.get("name")
        if name and isinstance(ctx, dict):
            rates[name], marks[name] = _num(ctx.get("funding")), _num(ctx.get("markPx"))
    return rates, marks


class V6Shadow:
    def __init__(self, watchlist: dict[str, Any], out_dir: Path, client: Any,
                 clock: Callable[[], float] = time.time) -> None:
        self.weights = {"index": {"inv_vol": watchlist["weights"]["index"],
                                  "equal": equal_weights(list(watchlist["weights"]["index"]))},
                        "control": {"inv_vol": watchlist["weights"]["control"]}}
        self.traders = sorted(set(watchlist["weights"]["index"]) | set(watchlist["weights"]["control"]))
        self.out_dir, self.client, self.clock = out_dir, client, clock
        out_dir.mkdir(parents=True, exist_ok=True)
        self.books = make_books()
        self.vol = {"index": IndexVol(), "control": IndexVol()}
        self.exposures: dict[str, dict[str, float]] = {}
        self.stables: dict[str, float] = {}
        self.last = {"rebalance": 0.0, "funding": 0.0, "mark": 0.0, "spot": 0.0}
        self.start_ms = int(clock() * 1000)

    def log(self, kind: str, **data: Any) -> None:
        rec = {"utc": utc_now(), "kind": kind, **data}
        with (self.out_dir / f"events-{rec['utc'][:10]}.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def mids(self) -> dict[str, float]:
        res, err = self.client.info({"type": "allMids"}, "allMids")
        if err or not isinstance(res, dict):
            self.log("error", where="allMids", error=err)
            return {}
        return {k: _num(v) for k, v in res.items() if not k.startswith("@")}

    def poll_spot(self) -> None:
        """Atualiza o saldo de stablecoins no spot de cada trader; em erro mantém o último conhecido."""
        for a in self.traders:
            res, err = self.client.info({"type": "spotClearinghouseState", "user": a}, f"spot:{a[:8]}")
            stables = None if err else spot_stables(res)
            if stables is None:
                self.log("error", where="spotClearinghouseState", trader=a, error=err)
                continue
            self.stables[a] = stables

    def poll_states(self) -> None:
        """Atualiza a exposição de cada trader sobre o saldo efetivo; em erro mantém a última conhecida.
        Sem saldo spot conhecido ainda, conta só o perp."""
        for a in self.traders:
            res, err = self.client.info({"type": "clearinghouseState", "user": a}, f"state:{a[:8]}")
            exp = None if err else trader_exposures(res, self.stables.get(a, 0.0))
            if exp is None:
                self.log("error", where="clearinghouseState", trader=a, error=err)
                continue
            self.exposures[a] = exp

    def step(self) -> None:
        if self.clock() - self.last["spot"] >= SPOT_S:
            self.poll_spot()
            self.last["spot"] = self.clock()
        self.poll_states()
        mids = self.mids()
        if not mids:
            return
        now = self.clock()
        t_ms = now * 1000
        for group in ("index", "control"):
            self.vol[group].step(unscaled_target(self.weights[group]["inv_vol"], self.exposures, True), mids, t_ms)
        if now - self.last["funding"] >= FUNDING_S:
            res, err = self.client.info({"type": "metaAndAssetCtxs"}, "metaAndAssetCtxs")
            rates, marks = parse_ctxs(None if err else res)
            if rates:
                if self.last["funding"]:
                    for b in self.books:
                        self.log("funding", book=b.key, paid=b.pay_funding(rates, marks))
                self.last["funding"] = now
            else:
                self.log("error", where="metaAndAssetCtxs", error=err)
        if now - self.last["rebalance"] >= REBALANCE_S:
            for b in self.books:
                exposure = vol_exposure(self.vol[b.group].daily)
                target = book_target(b, self.weights[b.group][b.weighting], self.exposures, exposure, b.equity(mids))
                orders = rebalance_orders({c: v for c, v in target.items() if c in mids}, b.current_usd(mids))
                for coin, usd in orders.items():
                    self.log("trade", exposure=exposure, **b.trade(coin, usd, mids[coin]))
            self.last["rebalance"] = now
        if now - self.last["mark"] >= MARK_S:
            self.log("mark", books={b.key: {"equity": b.equity(mids), "gross": sum(abs(v) for v in b.current_usd(mids).values()),
                                            "net": sum(b.current_usd(mids).values()), "fees": b.fees,
                                            "slippage": b.slippage, "funding": b.funding}
                                    for b in self.books},
                     exposure={g: vol_exposure(v.daily) for g, v in self.vol.items()})
            self.last["mark"] = now
        self.save_state()

    def save_state(self) -> None:
        state = {"saved_utc": utc_now(), "start_ms": self.start_ms, "last": self.last, "exposures": self.exposures,
                 "stables": self.stables, "books": {b.key: b.to_dict() for b in self.books},
                 "vol": {g: v.to_dict() for g, v in self.vol.items()}}
        tmp = self.out_dir / "state.json.tmp"
        tmp.write_text(json.dumps(state), encoding="utf-8")
        os.replace(tmp, self.out_dir / "state.json")

    def load_state(self) -> bool:
        path = self.out_dir / "state.json"
        if not path.exists():
            return False
        state = json.loads(path.read_text(encoding="utf-8"))
        self.start_ms, self.last, self.exposures = state["start_ms"], state["last"], state["exposures"]
        self.stables = state["stables"]
        for b in self.books:
            b.load(state["books"][b.key])
        for g, v in self.vol.items():
            v.load(state["vol"][g])
        return True


# ----------------------------------------------------------------------------- triagem (exige autorização)

def select(evaluated: list[dict[str, Any]]) -> dict[str, list[str]] | None:
    """Decisão do fundador (2026-12-22): n = mín(50, aprovadas // 2) para o índice e n para o controle, na ordem
    sorteada; com menos de 50 aprovadas (25 por grupo) não congela nada."""
    passed = [e["address"] for e in evaluated if e["passed"]]
    if len(passed) < MIN_PASSED:
        return None
    n = min(INDEX_SIZE, len(passed) // 2)
    return {"index": passed[:n], "control": passed[n:2 * n]}


def _evaluation_error(ev: dict[str, Any]) -> str | None:
    return ev.get("state_error") or ev.get("history_error")


def triage(client: Any, order: list[str], now_ms: int, done: list[dict[str, Any]],
           checkpoint: Callable[[list[dict[str, Any]]], None]) -> tuple[list[dict[str, Any]], str | None]:
    """Copiabilidade da v5b na ordem sorteada, retomando de `done`. Para com 100 aprovadas, no fim do universo ou
    no primeiro erro (HTTP 429 incluso); a conta com erro não é gravada, para ser refeita na retomada."""
    evaluated = list(done)
    seen = {e["address"] for e in evaluated}
    stop = None
    for a in order:
        if sum(e["passed"] for e in evaluated) >= 2 * INDEX_SIZE:
            break
        if a in seen:
            continue
        ev = evaluate_copiability(client, {"address": a}, now_ms - 30 * DAY_MS, now_ms, {})
        err = _evaluation_error(ev) or ("HTTP 429" if client.rate_limited else None)
        if err:
            stop = f"{a}: {err}"
            break
        evaluated.append({k: ev[k] for k in ("address", "passed", "reasons", "closed_cycles", "hold_median_min",
                                             "fills_per_day", "opposite_overlap", "open_positions_now")})
        if len(evaluated) % CHECKPOINT_EVERY == 0:
            checkpoint(evaluated)
    checkpoint(evaluated)
    return evaluated, stop


def _write_json(path: Path, data: Any) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def run_triage() -> dict[str, Any]:
    cache = load_cache()
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    order = triage_order(universe(frozen, cache))
    TRIAGE_DIR.mkdir(parents=True, exist_ok=True)
    ev_path, req_path = TRIAGE_DIR / "evaluated.json", TRIAGE_DIR / "requests.json"
    prev = json.loads(ev_path.read_text(encoding="utf-8")) if ev_path.exists() else {}
    now_ms = prev.get("window_end_ms") or int(time.time() * 1000)   # retomada mantém a mesma janela de 30 dias
    reqs = json.loads(req_path.read_text(encoding="utf-8")) if req_path.exists() else {"runs": []}
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-v6-triage/1"
    client = ProbeClient(session, max_info_calls=20_000, max_weight_per_minute=TRIAGE_MAX_WEIGHT_PER_MINUTE,
                         min_pause=MIN_PAUSE)
    run = {"utc_start": utc_now()}

    def checkpoint(evaluated: list[dict[str, Any]]) -> None:
        _write_json(ev_path, {"window_end_ms": now_ms, "universe": len(order), "evaluated": evaluated})
        statuses = [r["status"] for r in client.request_log]
        run.update(utc_last=utc_now(), calls=client.calls, rate_limited=client.rate_limited,
                   weight=sum(r["weight_estimate"] for r in client.request_log),
                   status_counts={str(s): statuses.count(s) for s in set(statuses)})
        _write_json(req_path, {"runs": reqs["runs"] + [run]})

    evaluated, stop = triage(client, order, now_ms, prev.get("evaluated", []), checkpoint)
    run["stop"] = stop
    checkpoint(evaluated)
    return {"universe": len(order), "evaluated": len(evaluated), "passed": sum(e["passed"] for e in evaluated),
            "stop": stop, "finished": stop is None}


def live_balance_filter(client: Any, addrs: list[str]) -> tuple[list[str], dict[str, dict[str, float]], str | None]:
    """Saldo efetivo ao vivo (perp + stablecoins do spot) dos aprovados, na ordem; sai quem tiver < US$ 10 mil.
    Para no primeiro erro."""
    balances: dict[str, dict[str, float]] = {}
    for a in addrs:
        res, err = client.info({"type": "clearinghouseState", "user": a}, f"state:{a[:8]}")
        if err or not isinstance(res, dict) or client.rate_limited:
            return [], balances, f"{a}: {err or 'HTTP 429'}"
        spot, err = client.info({"type": "spotClearinghouseState", "user": a}, f"spot:{a[:8]}")
        stables = None if err else spot_stables(spot)
        if stables is None or client.rate_limited:
            return [], balances, f"{a}: {err or ('HTTP 429' if client.rate_limited else 'spot ilegível')}"
        perp = account_value(res)
        balances[a] = {"perp": perp, "spot_stables": stables, "effective": perp + stables}
    return [a for a in addrs if balances[a]["effective"] >= MIN_TRADER_AV], balances, None


def freeze() -> dict[str, Any]:
    """Congela a lista depois da triagem completa: corte de saldo ao vivo, divisão meio a meio, pesos e selo."""
    cache = load_cache()
    data = json.loads((TRIAGE_DIR / "evaluated.json").read_text(encoding="utf-8"))
    evaluated, now_ms = data["evaluated"], data["window_end_ms"]
    passed = [e["address"] for e in evaluated if e["passed"]]
    if len(evaluated) < data["universe"] and len(passed) < 2 * INDEX_SIZE:
        raise RuntimeError("triagem incompleta: retome `triage` antes de congelar")
    session = requests.Session()
    session.headers["User-Agent"] = "maelstrom-hyperliquid-v6-triage/1"
    client = ProbeClient(session, max_info_calls=500, max_weight_per_minute=TRIAGE_MAX_WEIGHT_PER_MINUTE,
                         min_pause=MIN_PAUSE)
    kept, balances, stop = live_balance_filter(client, passed)
    out: dict[str, Any] = {"passed": len(passed), "stop": stop, "calls": client.calls, "watchlist": None}
    if stop:
        return out
    groups = select([{"address": a, "passed": True} for a in kept])
    out.update(kept=len(kept), excluded_low_balance=[a for a in passed if a not in set(kept)])
    if groups is None:
        return out
    body = {"version": "v6", "frozen_utc": utc_now(), "window_end_ms": now_ms, "universe": data["universe"],
            "evaluated": len(evaluated), "passed": len(passed), "kept_after_balance": len(kept),
            "excluded_low_balance": out["excluded_low_balance"], "stablecoins": list(STABLECOINS),
            "balances_live": balances,
            "index": groups["index"], "control": groups["control"],
            "weights": {g: inv_vol_weights(addrs, cache, now_ms) for g, addrs in groups.items()},
            "params": {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))}}
    sealed = {**body, "sha256": sha_of(body)}
    _write_json(WATCHLIST, sealed)
    out.update(watchlist=str(WATCHLIST), index=len(groups["index"]), control=len(groups["control"]),
               sha256=sealed["sha256"])
    return out


# ----------------------------------------------------------------------------- resumo (offline)

def summarize(out_dir: Path) -> dict[str, Any]:
    marks = [json.loads(line) for p in sorted(out_dir.glob("events-*.jsonl"))
             for line in p.read_text(encoding="utf-8").splitlines() if '"kind": "mark"' in line]
    out: dict[str, Any] = {}
    for rec in marks:
        for key, m in rec["books"].items():
            b = out.setdefault(key, {"peak": CAPITAL, "max_dd": 0.0})
            b["peak"] = max(b["peak"], m["equity"])
            b["max_dd"] = max(b["max_dd"], 1 - m["equity"] / b["peak"])
            b.update(equity=m["equity"], net_pct=m["equity"] / CAPITAL - 1, fees=m["fees"],
                     slippage=m["slippage"], funding=m["funding"])
    return {"marks": len(marks), "first": marks[0]["utc"] if marks else None, "last": marks[-1]["utc"] if marks else None,
            "books": out}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["universe", "triage", "freeze", "run", "summary"])
    p.add_argument("--out-dir", type=Path, default=LIVE_DIR)
    a = p.parse_args()
    if a.cmd == "universe":
        cache = load_cache()
        u = universe(json.loads(FROZEN.read_text(encoding="utf-8")), cache)
        print(json.dumps({"universe": len(u), "first_in_order": triage_order(u)[:3]}, indent=1))
    elif a.cmd == "triage":
        print(json.dumps(run_triage(), indent=1))
    elif a.cmd == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif a.cmd == "summary":
        print(json.dumps(summarize(a.out_dir), indent=1))
    else:
        watch = json.loads(WATCHLIST.read_text(encoding="utf-8"))
        session = requests.Session()
        session.headers["User-Agent"] = "maelstrom-hyperliquid-forward-shadow/6"
        client = ProbeClient(session, max_info_calls=10**9, request_log=deque(maxlen=2_000),  # 30 dias sem crescer
                             max_weight_per_minute=RUN_MAX_WEIGHT_PER_MINUTE, min_pause=MIN_PAUSE)
        shadow = V6Shadow(watch, a.out_dir, client)
        resumed = shadow.load_state()
        shadow.log("start", version="v6", resumed=resumed, watchlist_sha256=watch.get("sha256"),
                   traders=len(shadow.traders))
        try:
            while True:
                t0 = time.time()
                shadow.step()
                if client.rate_limited:
                    shadow.log("error", where="rate_limit", error=f"HTTP 429; backoff {RATE_LIMIT_BACKOFF_S}s")
                    time.sleep(RATE_LIMIT_BACKOFF_S)
                    client.rate_limited = False
                    continue
                time.sleep(max(0.0, POLL_S - (time.time() - t0)))
        except KeyboardInterrupt:
            shadow.save_state()


if __name__ == "__main__":
    main()
