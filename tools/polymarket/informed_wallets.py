"""Sonda de só leitura: carteiras informadas na Polymarket (D-025).

Plano: maelstrom-docs/plans/2026-12-23-polymarket-carteiras-informadas.md (Emenda 1 e seguintes).

Comandos, em ordem: markets → formation → history → maker → follower → insiders → analyze (offline) → manifest.
A coleta é retomável: cada item vira um arquivo JSON, e itens já gravados são pulados. A coleta usa só a
biblioteca padrão, para rodar na OCI sem instalar nada.

Regra de parada (aprovada pelo fundador): 4xx de parâmetro → registra e segue; 429 → para; 5xx ou falha de
rede → uma nova tentativa após 5 s, e se repetir, para. Emenda 3: 503 `request_timeout` → novas tentativas após
10, 30 e 60 s; se ainda falhar, o item é gravado como falho e pulado; 3 itens falhos seguidos → para.
Teto global de consultas: CALL_CAP. Emenda 4: itens de uma etapa em paralelo (--workers), com limite global
de PAUSE segundos entre o início de duas consultas quaisquer (≤ 2 por segundo) e parada compartilhada.
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GAMMA = "https://gamma-api.polymarket.com"
DATA = "https://data-api.polymarket.com"
OUT = Path("maelstrom-docs/raw/processed/2026-12-23-polymarket-carteiras")
SUBS = ("markets/formacao", "markets/teste", "formation", "history", "maker", "follower", "insiders")
UA = "research-client/1"
CALL_CAP = 15_000
PAUSE = 0.5                      # ≤ 2 consultas por segundo
SEED = 20261223


def ts(day: str) -> int:
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())


FORM_START, FORM_END = ts("2025-01-01"), ts("2026-01-01")      # fim do mercado dentro de 2025
TEST_START, TEST_END = ts("2026-01-01"), ts("2026-12-01")      # início ≥ 2026-01-01 e fim < 2026-12-01
TEST_MID = ts("2026-06-16")                                     # divisão em duas metades
HISTORY_START = ts("2024-10-01")                                # last_event_at mínimo no histórico por carteira
MIN_VOLUME = 500_000
LO, HI = 0.05, 0.95
FEE_RATE = 0.05                  # alíquota conservadora em mercados com taxa: taxa = ações × 0,05 × p × (1 − p)

FORMATION_SAMPLE = 1000          # metade por semestre
MIN_SAMPLE_MARKETS = 5           # para virar candidata
N_CANDIDATES = 1000
FORMATION_PAGES = 3
HISTORY_PAGES = 5
MIN_MARKETS, MIN_COST = 20, 5_000
MAX_TWO_SIDE, MAX_MAKER = 0.30, 0.50
GROUP, MAX_CHECK = 100, 300
N_FOLLOW_INFORMED, N_FOLLOW_CONTROL = 800, 400
FOLLOWER_PAGES = 20
DELAYS = (60, 300)
FOLLOW_WINDOW = 3600
INSIDER_MIN_USD, INSIDER_NEW_DAYS, INSIDER_MAX = 10_000, 7, 200

POS_KEYS = ("proxy_wallet", "condition_id", "token_id", "avg_price", "total_size", "realized_pnl", "status",
            "first_entry_at", "last_event_at")
TRADE_KEYS = ("proxy_wallet", "token_id", "side", "price", "size", "timestamp")


# ----------------------------------------------------------------------------- cliente

TIMEOUT_WAITS = (10, 30, 60)
MAX_FAIL_STREAK = 3


class ItemFailed(Exception):
    """503 request_timeout persistente: o item é pulado e contado (Emenda 3)."""


class Client:
    def __init__(self, root: Path, cap: int = CALL_CAP, pause: float = PAUSE, workers: int = 1):
        self.log = root / "requests.jsonl"
        self.n = sum(1 for _ in self.log.open()) if self.log.exists() else 0
        self.cap, self.pause, self.workers = cap, pause, workers
        self.streak = 0
        self.stopped: str | None = None
        self._lock = threading.Lock()
        self._next = 0.0

    def _slot(self) -> None:
        """Reserva o próximo horário de início (global entre workers) e conta a consulta."""
        with self._lock:
            if self.stopped:
                raise SystemExit(self.stopped)
            if self.n >= self.cap:
                self.stopped = f"STOP: teto de {self.cap} consultas atingido"
                raise SystemExit(self.stopped)
            now = time.monotonic()
            start = max(now, self._next)
            self._next = start + self.pause
            self.n += 1
            n = self.n
        time.sleep(max(0.0, start - now))
        return n

    def _record(self, n: int, label: str, url: str, params: dict, status: int) -> None:
        with self._lock:
            with self.log.open("a") as f:
                f.write(json.dumps({"n": n, "label": label, "url": url, "params": params,
                                    "status": status, "utc": int(time.time())}) + "\n")

    def _fetch(self, url: str, params: dict[str, Any]) -> tuple[int, str]:
        q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None}, doseq=True)
        req = urllib.request.Request(f"{url}?{q}", headers={"User-Agent": UA, "Accept": "application/json", "Accept-Encoding": "gzip"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
                return r.status, (gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body).decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return 599, repr(e)

    def get(self, url: str, params: dict[str, Any], label: str) -> Any:
        timeouts = 0
        other5xx = 0
        while True:
            n = self._slot()
            status, body = self._fetch(url, params)
            self._record(n, label, url, params, status)
            if status == 200:
                return json.loads(body)
            if status == 429:
                raise SystemExit(f"STOP {label}: HTTP 429")
            if status == 503 and "request_timeout" in body:
                if timeouts < len(TIMEOUT_WAITS):
                    time.sleep(TIMEOUT_WAITS[timeouts])
                    timeouts += 1
                    continue
                raise ItemFailed(label)
            if status >= 500:
                if other5xx == 0:
                    other5xx = 1
                    time.sleep(5)
                    continue
                raise SystemExit(f"STOP {label}: HTTP {status} repetido: {body[:200]}")
            print(f"  4xx {label}: {status} {body[:150]}", flush=True)
            return None

    def item(self, path: Path, fetch) -> None:
        """Grava fetch() em path; se falhar por timeout persistente, grava {'failed': True} e segue (Emenda 3)."""
        try:
            obj = fetch()
            with self._lock:
                self.streak = 0
        except ItemFailed as e:
            with self._lock:
                self.streak += 1
                streak = self.streak
                if streak >= MAX_FAIL_STREAK:
                    self.stopped = f"STOP: {MAX_FAIL_STREAK} itens falhos seguidos"
            print(f"  FALHOU {e} (seguidos: {streak})", flush=True)
            if streak >= MAX_FAIL_STREAK:
                raise SystemExit(self.stopped)
            obj = {"failed": True}
        _write(path, obj)

    def run(self, jobs: list[tuple[Path, Any]], label: str, every: int = 50) -> None:
        """Executa (path, fetch) pendentes em paralelo; a primeira parada interrompe todos."""
        jobs = [(p, f) for p, f in jobs if not p.exists()]
        done = 0
        with ThreadPoolExecutor(max_workers=self.workers) as ex:
            futs = [ex.submit(self.item, p, f) for p, f in jobs]
            for fut in as_completed(futs):
                try:
                    fut.result()
                except BaseException as e:
                    with self._lock:
                        self.stopped = self.stopped or str(e)
                    for other in futs:
                        other.cancel()
                    raise SystemExit(self.stopped)
                done += 1
                if done % every == 0:
                    print(f"{label} {done}/{len(jobs)}, consultas {self.n}", flush=True)

    def pages(self, url: str, params: dict[str, Any], label: str, max_pages: int,
              stop=None) -> tuple[list[dict], bool]:
        """Percorre páginas da Data API (`data` + `pagination.next_cursor`). Devolve (linhas, bateu_teto).
        `stop(linhas_da_página)` → True encerra antes do teto."""
        rows: list[dict] = []
        cursor = None
        for k in range(max_pages):
            r = self.get(url, {**params, "cursor": cursor}, f"{label}:p{k}")
            if r is None:
                return rows, False
            data = r.get("data") or []
            rows += data
            cursor = (r.get("pagination") or {}).get("next_cursor")
            if not cursor or not data or (stop and stop(data)):
                return rows, False
        return rows, True


def slim(rows: list[dict], keys: tuple[str, ...]) -> list[dict]:
    return [{k: r.get(k) for k in keys} for r in rows]


def _write(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj), encoding="utf-8")
    tmp.replace(path)


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- mercados

def _iso(s: str | None) -> int | None:
    if not s:
        return None
    try:
        return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def parse_market(m: dict) -> dict | None:
    """Mercado binário resolvido em 0/1 → registro compacto; None nos demais (anulados, fracionados, >2 lados)."""
    try:
        outs, prices, toks = (json.loads(m[k]) for k in ("outcomes", "outcomePrices", "clobTokenIds"))
        prices = [float(p) for p in prices]
    except (KeyError, TypeError, ValueError):
        return None
    if len(outs) != 2 or len(toks) != 2 or sorted(prices) != [0.0, 1.0]:
        return None
    start, end = _iso(m.get("startDate")), _iso(m.get("endDate"))
    if start is None or end is None:
        return None
    q = m.get("question") or ""
    return {"condition": m.get("conditionId"), "question": q, "start": start, "end": end,
            "volume": float(m.get("volumeNum") or 0), "tokens": toks, "win_token": toks[prices.index(1.0)],
            "fees": bool(m.get("feesEnabled")), "fee_type": m.get("feeType"),
            "excluded": "up or down" in q.lower() or end - start < 86_400}


def in_formation(m: dict) -> bool:
    return not m["excluded"] and m["volume"] >= MIN_VOLUME and FORM_START <= m["end"] < FORM_END


def in_test(m: dict) -> bool:
    return not m["excluded"] and m["volume"] >= MIN_VOLUME and m["start"] >= TEST_START and m["end"] < TEST_END


def cmd_markets(root: Path, c: Client) -> None:
    windows = {"formacao": {"end_date_min": "2025-01-01T00:00:00Z", "end_date_max": "2025-12-31T23:59:59Z"},
               "teste": {"start_date_min": "2026-01-01T00:00:00Z", "end_date_max": "2026-11-30T23:59:59Z"}}
    for name, flt in windows.items():
        d = root / "markets" / name
        done = sorted(d.glob("page_*.json"))
        cursor = _read(done[-1]).get("next_cursor") if done else None
        if done and not cursor:
            continue
        k = len(done)
        while True:
            r = c.get(f"{GAMMA}/markets/keyset", {"closed": "true", "limit": 100, "volume_num_min": MIN_VOLUME,
                                                   **flt, "after_cursor": cursor}, f"markets:{name}:{k}")
            if r is None:
                raise SystemExit(f"STOP markets:{name}: resposta inesperada")
            ms = [p for p in map(parse_market, r.get("markets") or []) if p]
            _write(d / f"page_{k:04d}.json", {"n_raw": len(r.get("markets") or []), "markets": ms,
                                              "next_cursor": r.get("next_cursor")})
            cursor, k = r.get("next_cursor"), k + 1
            if k % 20 == 0:
                print(f"markets {name}: {k} páginas, consultas {c.n}", flush=True)
            if not cursor:
                break


def load_markets(root: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted((root / "markets").glob("*/page_*.json")):
        for m in _read(f)["markets"]:
            out[m["condition"]] = m
    return out


# ----------------------------------------------------------------------------- formação

def formation_sample(markets: dict[str, dict], n: int = FORMATION_SAMPLE) -> list[str]:
    half = ts("2025-07-01")
    rnd = random.Random(SEED)
    out: list[str] = []
    for side in (True, False):
        pool = sorted(c for c, m in markets.items() if in_formation(m) and (m["end"] < half) == side)
        out += rnd.sample(pool, min(n // 2, len(pool)))
    return out


def cmd_formation(root: Path, c: Client) -> None:
    sample = formation_sample(load_markets(root))
    print(f"formação: {len(sample)} mercados sorteados", flush=True)
    jobs = []
    for i, cond in enumerate(sample):
        def fetch(cond=cond, i=i):
            out: dict[str, Any] = {}
            for status in ("CLOSED", "OPEN"):
                rows, cap = c.pages(f"{DATA}/v2/positions", {"condition": cond, "status": status, "limit": 1000},
                                    f"form:{i}:{status}", FORMATION_PAGES)
                out[status] = slim(rows, POS_KEYS)
                out[f"{status}_cap"] = cap
            return out
        jobs.append((root / "formation" / f"{cond}.json", fetch))
    c.run(jobs, "formação")


def dedupe_positions(*lists: list[dict]) -> list[dict]:
    seen: dict[tuple, dict] = {}
    for rows in lists:
        for p in rows:
            seen.setdefault((p.get("proxy_wallet"), p.get("token_id")), p)
    return list(seen.values())


def cost(p: dict) -> float:
    return float(p.get("avg_price") or 0) * float(p.get("total_size") or 0)


def candidates(root: Path, markets: dict[str, dict], n: int = N_CANDIDATES) -> list[str]:
    # contadores simples por carteira (sem conjuntos), um arquivo por vez: memória baixa
    n_markets: dict[str, int] = defaultdict(int)
    spent: dict[str, float] = defaultdict(float)
    for f in sorted((root / "formation").glob("*.json")):
        d = _read(f)
        if d.get("failed"):
            continue
        here: set[str] = set()
        for p in dedupe_positions(d.get("CLOSED", []), d.get("OPEN", [])):
            w = p["proxy_wallet"]
            here.add(w)
            spent[w] += cost(p)
        for w in here:
            n_markets[w] += 1
        del d
    pool = [w for w, k in n_markets.items() if k >= MIN_SAMPLE_MARKETS]
    return sorted(pool, key=lambda w: (-spent[w], w))[:n]


# ----------------------------------------------------------------------------- histórico por carteira

HISTORY_STATUSES = ("CLOSED", "OPEN")


def cmd_history(root: Path, c: Client) -> None:
    cands = candidates(root, load_markets(root))
    _write(root / "history" / "_candidates.json", cands)
    print(f"histórico: {len(cands)} candidatas", flush=True)
    jobs = []
    for i, w in enumerate(cands):
        def fetch(w=w, i=i):
            out: dict[str, Any] = {}
            for status in HISTORY_STATUSES:
                rows, cap = c.pages(f"{DATA}/v2/positions", {"user": w, "status": status, "limit": 1000,
                                                              "start": HISTORY_START}, f"hist:{i}:{status}",
                                    HISTORY_PAGES)
                out[status] = slim(rows, POS_KEYS)
                out[f"{status}_cap"] = cap
            return out
        jobs.append((root / "history" / f"{w}.json", fetch))
    c.run(jobs, "histórico")


def wallet_stats(positions: list[dict], markets: dict[str, dict], keep) -> dict[str, Any]:
    """Recorrência, custo e retorno de segurar até o fim (pagamento ÷ preço médio − 1, ponderado pelo custo,
    só com preço médio entre LO e HI) nas posições cujos mercados passam em `keep`."""
    tokens_by_market: dict[str, set] = defaultdict(set)
    total = rank_cost = rank_gain = 0.0
    for p in positions:
        m = markets.get(p.get("condition_id"))
        if not m or not keep(m):
            continue
        avg, size = float(p.get("avg_price") or 0), float(p.get("total_size") or 0)
        k = avg * size
        if k <= 0:
            continue
        tokens_by_market[m["condition"]].add(p.get("token_id"))
        total += k
        if LO <= avg <= HI:
            payout = 1.0 if p.get("token_id") == m["win_token"] else 0.0
            rank_cost += k
            rank_gain += size * payout - k
    n = len(tokens_by_market)
    return {"markets": n, "cost": total, "rank_cost": rank_cost,
            "ret": rank_gain / rank_cost if rank_cost > 0 else None,
            "two_side": sum(len(s) > 1 for s in tokens_by_market.values()) / n if n else 0.0}


def history_positions(d: dict) -> list[dict]:
    return dedupe_positions(*(d.get(s, []) for s in HISTORY_STATUSES))


def ranking(root: Path, markets: dict[str, dict]) -> list[dict]:
    """Carteiras recorrentes (formação), ordenadas pelo retorno de segurar até o fim; exclui quem bateu o teto."""
    out = []
    for w in _read(root / "history" / "_candidates.json"):
        path = root / "history" / f"{w}.json"
        if not path.exists():
            continue
        d = _read(path)
        if d.get("failed"):
            continue
        capped = any(d.get(f"{s}_cap") for s in HISTORY_STATUSES)
        s = wallet_stats(history_positions(d), markets, in_formation)
        out.append({"wallet": w, "capped": capped, **s})
    elig = [r for r in out if not r["capped"] and r["markets"] >= MIN_MARKETS and r["cost"] >= MIN_COST
            and r["ret"] is not None]
    return sorted(elig, key=lambda r: (-r["ret"], r["wallet"]))


def check_orders(ranked: list[dict]) -> tuple[list[dict], list[dict]]:
    """Ordem de verificação: informadas do topo para baixo (só retorno > 0); controle do meio para fora."""
    top = [r for r in ranked if r["ret"] > 0]
    mid = len(ranked) // 2
    middle = sorted(range(len(ranked)), key=lambda i: (abs(i - mid), i))
    return top, [ranked[i] for i in middle]


# ----------------------------------------------------------------------------- fração maker

def maker_fraction(taker_rows: list[dict], all_rows: list[dict], all_capped: bool) -> float | None:
    """1 − (linhas taker ÷ linhas taker+maker) na mesma janela. Se a página com maker encheu, a janela começa
    depois do negócio mais antigo dela (estrito, para não cortar empates no meio)."""
    if not all_rows:
        return None
    if all_capped:
        t0 = min(int(r["timestamp"]) for r in all_rows)
        n_all = sum(int(r["timestamp"]) > t0 for r in all_rows)
        n_t = sum(int(r["timestamp"]) > t0 for r in taker_rows)
    else:
        n_all, n_t = len(all_rows), len(taker_rows)
    if n_all == 0:
        return None
    return max(0.0, 1.0 - n_t / n_all)


def maker_file(root: Path, w: str) -> Path:
    return root / "maker" / f"{w}.json"


def maker_job(c: Client, w: str, i: int):
    def fetch():
        out = {}
        for flag in ("true", "false"):
            r = c.get(f"{DATA}/v2/trades", {"user": w, "taker_only": flag, "limit": 1000,
                                             "start": FORM_START, "end": FORM_END - 1}, f"maker:{i}:{flag}")
            rows = (r or {}).get("data") or []
            out[flag] = slim(rows, ("timestamp",))
            out[f"{flag}_more"] = bool(((r or {}).get("pagination") or {}).get("has_more"))
        return out
    return fetch


def read_maker(root: Path, w: str) -> float | None:
    d = _read(maker_file(root, w))
    if d.get("failed"):
        return None
    return maker_fraction(d["true"], d["false"], d["false_more"])


def select_groups(root: Path, markets: dict[str, dict], pending: list[str] | None = None) -> dict[str, Any]:
    """Aplica os filtros (dois lados, maker) na ordem de verificação até GROUP aprovadas ou MAX_CHECK verificadas.
    O mesmo filtro vale para informadas e controle. Carteira sem fração maker gravada entra em `pending` e conta
    provisoriamente como aprovada; o chamador baixa as pendentes e repete até não sobrar nenhuma."""
    ranked = ranking(root, markets)
    top, middle = check_orders(ranked)
    groups: dict[str, Any] = {"ranked": len(ranked)}
    taken: set[str] = set()
    for name, order in (("informed", top), ("control", middle)):
        chosen, tentative, excl = [], 0, {"two_side": 0, "maker": 0, "maker_unknown": 0}
        for k, r in enumerate(order[:MAX_CHECK]):
            if len(chosen) + tentative >= GROUP:
                break
            if r["wallet"] in taken:
                continue
            if r["two_side"] > MAX_TWO_SIDE:
                excl["two_side"] += 1
                continue
            if not maker_file(root, r["wallet"]).exists():
                if pending is None:
                    raise ValueError(f"fração maker ausente: {r['wallet']}")
                pending.append((r["wallet"], k))
                tentative += 1
                taken.add(r["wallet"])
                continue
            mf = read_maker(root, r["wallet"])
            if mf is None:
                excl["maker_unknown"] += 1
                continue
            if mf > MAX_MAKER:
                excl["maker"] += 1
                continue
            chosen.append({**r, "maker": mf})
            taken.add(r["wallet"])
        groups[name] = chosen
        groups[f"{name}_excluded"] = excl
    return groups


def cmd_maker(root: Path, c: Client) -> None:
    markets = load_markets(root)
    while True:
        pending: list[tuple[str, int]] = []
        g = select_groups(root, markets, pending)
        if not pending:
            break
        c.run([(maker_file(root, w), maker_job(c, w, k)) for w, k in pending], "maker", every=25)
    _write(root / "maker" / "_groups.json", g)
    print(f"grupos: ranqueadas {g['ranked']}, informadas {len(g['informed'])}, controle {len(g['control'])}, "
          f"excluídas {g['informed_excluded']} / {g['control_excluded']}, consultas {c.n}", flush=True)


# ----------------------------------------------------------------------------- entradas e seguidor

def test_entries(root: Path, markets: dict[str, dict], wallets: list[str]) -> list[dict]:
    """Uma entrada por carteira e mercado de teste: o lado com maior custo."""
    out = []
    for w in wallets:
        best: dict[str, dict] = {}
        for p in history_positions(_read(root / "history" / f"{w}.json")):
            m = markets.get(p.get("condition_id"))
            if not m or not in_test(m) or cost(p) <= 0 or not p.get("first_entry_at"):
                continue
            if m["condition"] not in best or cost(p) > cost(best[m["condition"]]):
                best[m["condition"]] = p
        for cond, p in best.items():
            m = markets[cond]
            out.append({"wallet": w, "condition": cond, "token": p["token_id"], "t0": int(p["first_entry_at"]),
                        "avg": float(p["avg_price"]), "cost": cost(p), "end": m["end"], "fees": m["fees"],
                        "payout": 1.0 if p["token_id"] == m["win_token"] else 0.0})
    return out


def follower_sample(entries: list[dict], n: int, salt: str) -> list[dict]:
    pool = sorted((e for e in entries if LO <= e["avg"] <= HI), key=lambda e: (e["wallet"], e["condition"]))
    return random.Random(f"{SEED}:{salt}").sample(pool, min(n, len(pool)))


def cmd_follower(root: Path, c: Client) -> None:
    markets = load_markets(root)
    g = _read(root / "maker" / "_groups.json")
    plan = {}
    for name, n in (("informed", N_FOLLOW_INFORMED), ("control", N_FOLLOW_CONTROL)):
        ents = test_entries(root, markets, [r["wallet"] for r in g[name]])
        plan[name] = {"entries": len(ents), "sample": follower_sample(ents, n, name)}
    _write(root / "follower" / "_plan.json", plan)
    t_min: dict[str, int] = {}
    for p in plan.values():
        for e in p["sample"]:
            t_min[e["condition"]] = min(t_min.get(e["condition"], e["t0"]), e["t0"])
    conds = sorted(t_min)
    print(f"seguidor: {sum(len(p['sample']) for p in plan.values())} entradas em {len(conds)} mercados", flush=True)
    jobs = []
    for i, cond in enumerate(conds):
        def fetch(cond=cond, i=i):
            target = t_min[cond] + min(DELAYS)
            rows, cap = c.pages(f"{DATA}/v2/trades", {"condition": cond, "side": "BUY", "limit": 1000},
                                f"follow:{i}", FOLLOWER_PAGES,
                                stop=lambda page: min(int(r["timestamp"]) for r in page) <= target)
            return {"rows": slim(rows, TRADE_KEYS), "capped": cap, "t_min": t_min[cond]}
        jobs.append((root / "follower" / f"{cond}.json", fetch))
    c.run(jobs, "seguidor")


def follower_price(rows: list[dict], capped: bool, e: dict, delay: int) -> tuple[str, float | None]:
    """Primeiro BUY taker no mesmo token, de outra carteira, entre t0+delay e t0+delay+60 min.
    'cap' se o teto de páginas impediu chegar até t0+delay; 'none' se não houve negócio na janela."""
    lo, hi = e["t0"] + delay, e["t0"] + delay + FOLLOW_WINDOW
    if not rows:
        return ("cap", None) if capped else ("none", None)
    oldest = min(int(r["timestamp"]) for r in rows)
    best = None
    for r in rows:
        t = int(r["timestamp"])
        if (r.get("token_id") == e["token"] and r.get("side") == "BUY" and r.get("proxy_wallet") != e["wallet"]
                and lo <= t <= hi and (best is None or t < int(best["timestamp"]))):
            best = r
    if best is not None:
        return "ok", float(best["price"])
    return ("cap", None) if capped and oldest > lo else ("none", None)


def net_return(payout: float, price: float, fees: bool) -> float:
    fee = FEE_RATE * price * (1 - price) if fees else 0.0
    return payout / (price + fee) - 1


# ----------------------------------------------------------------------------- carteiras novas (à parte)

def cmd_insiders(root: Path, c: Client) -> None:
    big: dict[str, dict] = {}
    for f in sorted((root / "follower").glob("0x*.json")):
        for r in _read(f).get("rows", []):
            usd = float(r["price"]) * float(r["size"])
            if usd >= INSIDER_MIN_USD:
                k = r["proxy_wallet"]
                if k not in big or int(r["timestamp"]) < int(big[k]["timestamp"]):
                    big[k] = {**r, "condition": f.stem, "usd": usd}
    wallets = sorted(big)
    pick = random.Random(f"{SEED}:insiders").sample(wallets, min(INSIDER_MAX, len(wallets)))
    jobs = []
    for i, w in enumerate(pick):
        def fetch(w=w, i=i):
            r = c.get(f"{DATA}/v2/activity", {"user": w, "sort_direction": "ASC", "start": 1, "limit": 1},
                      f"insider:{i}")
            first = ((r or {}).get("data") or [{}])[0].get("timestamp") if r else None
            return {"bet": big[w], "first_activity": first}
        jobs.append((root / "insiders" / f"{w}.json", fetch))
    c.run(jobs, "carteiras novas")
    print(f"carteiras novas: {len(pick)} de {len(wallets)} apostas grandes, consultas {c.n}", flush=True)


# ----------------------------------------------------------------------------- análise (offline)

def bootstrap_mean(by_market: dict[str, list[float]], reps: int = 2000, seed: int = SEED) -> tuple[float, float]:
    keys = sorted(by_market)
    rnd = random.Random(seed)
    means = []
    for _ in range(reps):
        vals = [v for k in (rnd.choice(keys) for _ in keys) for v in by_market[k]]
        means.append(sum(vals) / len(vals))
    means.sort()
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def summarize(rets: list[tuple[str, int, float]]) -> dict[str, Any]:
    """rets: (mercado, t0, retorno)."""
    if not rets:
        return {"n": 0, "markets": 0}
    by_market: dict[str, list[float]] = defaultdict(list)
    for cnd, _, r in rets:
        by_market[cnd].append(r)
    mean = sum(r for *_, r in rets) / len(rets)
    lo, hi = bootstrap_mean(by_market) if len(by_market) > 1 else (mean, mean)
    h1 = [r for _, t, r in rets if t < TEST_MID]
    h2 = [r for _, t, r in rets if t >= TEST_MID]
    total = sum(r for *_, r in rets)
    top = max(sum(v) for v in by_market.values())
    return {"n": len(rets), "markets": len(by_market), "mean": mean, "ci95": [lo, hi],
            "hit": sum(r > 0 for *_, r in rets) / len(rets),
            "half1": sum(h1) / len(h1) if h1 else None, "half2": sum(h2) / len(h2) if h2 else None,
            "n_half1": len(h1), "n_half2": len(h2),
            "top_market_share": top / total if total > 0 else None}


def verdict(inf: dict[str, Any], ctl: dict[str, Any]) -> str:
    if inf["n"] < 300 or inf["markets"] < 100:
        return "INCONCLUSIVO"
    above = ctl.get("n", 0) > 0 and inf["mean"] > ctl["mean"]
    if inf["mean"] <= 0.01 or inf["ci95"][0] <= 0 or not above:
        return "PARAR"
    ok = (inf["mean"] >= 0.05 and inf["half1"] is not None and inf["half1"] > 0 and inf["half2"] is not None
          and inf["half2"] > 0 and inf["top_market_share"] is not None and inf["top_market_share"] <= 0.25)
    return "PASSAR" if ok else "INCONCLUSIVO"


def cmd_analyze(root: Path) -> dict[str, Any]:
    markets = load_markets(root)
    g = _read(root / "maker" / "_groups.json")
    plan = _read(root / "follower" / "_plan.json")
    rows_by: dict[str, tuple[list[dict], bool]] = {}
    out: dict[str, Any] = {
        "markets": {"formacao": sum(in_formation(m) for m in markets.values()),
                    "teste": sum(in_test(m) for m in markets.values()),
                    "excluidos": sum(m["excluded"] for m in markets.values())},
        "ranked": g["ranked"], "excluded": {k: g[f"{k}_excluded"] for k in ("informed", "control")},
        "formation_ret": {k: [r["ret"] for r in g[k]] for k in ("informed", "control")}}
    for name in ("informed", "control"):
        ents = test_entries(root, markets, [r["wallet"] for r in g[name]])
        mid = [e for e in ents if LO <= e["avg"] <= HI]
        res: dict[str, Any] = {
            "entries": len(ents), "entries_5_95": len(mid),
            "hold_own_5_95": summarize([(e["condition"], e["t0"], e["payout"] / e["avg"] - 1) for e in mid]),
            "hold_own_all": summarize([(e["condition"], e["t0"], e["payout"] / e["avg"] - 1) for e in ents]),
            "days_to_end_median": sorted((e["end"] - e["t0"]) / 86400 for e in ents)[len(ents) // 2] if ents else None,
            "cost_median": sorted(e["cost"] for e in ents)[len(ents) // 2] if ents else None}
        for delay in DELAYS:
            status_n: dict[str, int] = defaultdict(int)
            early_cap = early_total = 0
            rets = []
            for e in plan[name]["sample"]:
                if e["condition"] not in rows_by:
                    p = root / "follower" / f"{e['condition']}.json"
                    d = _read(p) if p.exists() else {"failed": True}
                    rows_by[e["condition"]] = None if d.get("failed") else (d["rows"], d["capped"])
                st, price = (("falhou", None) if rows_by[e["condition"]] is None
                             else follower_price(*rows_by[e["condition"]], e, delay))
                status_n[st] += 1
                m = markets[e["condition"]]
                early = e["t0"] - m["start"] < (m["end"] - m["start"]) / 2
                early_total += early
                early_cap += early and st == "cap"
                if st == "ok":
                    rets.append((e["condition"], e["t0"], net_return(e["payout"], price, e["fees"])))
            res[f"follower_{delay}s"] = {**summarize(rets), "status": dict(status_n),
                                         "early_entries": early_total, "early_capped": early_cap}
        out[name] = res
    out["verdict"] = verdict(out["informed"]["follower_300s"], out["control"]["follower_300s"])
    out["failed_items"] = {s: sum(bool(_read(f).get("failed")) for f in (root / s).glob("0x*.json"))
                           for s in ("formation", "history", "maker", "follower", "insiders")}
    ins = [d for d in (_read(f) for f in sorted((root / "insiders").glob("*.json"))) if not d.get("failed")]
    new = []
    for d in ins:
        b, fa = d["bet"], d["first_activity"]
        m = markets.get(b["condition"])
        if fa is not None and int(b["timestamp"]) - int(fa) <= INSIDER_NEW_DAYS * 86400 and m:
            new.append(1.0 if b["token_id"] == m["win_token"] else 0.0)
    out["insiders"] = {"checked": len(ins), "new_wallet_bets": len(new),
                       "new_wallet_hit": sum(new) / len(new) if new else None}
    _write(root / "analysis.json", out)
    return out


def cmd_manifest(root: Path) -> dict[str, Any]:
    from tools.hyperliquid.momentum_oos import write_manifest  # só local; a coleta na OCI não precisa
    return write_manifest(root, SUBS)


# ----------------------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("markets", "formation", "history", "maker", "follower", "insiders", "collect",
                                    "analyze", "manifest"))
    ap.add_argument("--root", type=Path, default=OUT)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(argv)
    a.root.mkdir(parents=True, exist_ok=True)
    if a.cmd == "analyze":
        print(json.dumps(cmd_analyze(a.root), indent=1, default=str))
        return
    if a.cmd == "manifest":
        print(cmd_manifest(a.root))
        return
    c = Client(a.root, workers=a.workers)
    steps = {"markets": cmd_markets, "formation": cmd_formation, "history": cmd_history, "maker": cmd_maker,
             "follower": cmd_follower, "insiders": cmd_insiders}
    for name in (list(steps) if a.cmd == "collect" else [a.cmd]):
        print(f"== {name} (consultas até aqui: {c.n})", flush=True)
        steps[name](a.root, c)
    print(f"FIM: consultas {c.n}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
