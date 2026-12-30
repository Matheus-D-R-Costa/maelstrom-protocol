"""Porta de tamanho dos primos da Meteora (D-053). Só agregadores públicos gratuitos, até 60 consultas.

Uso: python3 -m tools.lp.gate totals|incentives|pools|report PASTA
Plano: maelstrom-docs/plans/2026-12-30-primos-meteora-porta-tamanho.md
"""
from __future__ import annotations

import gzip
import json
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import quote

LLAMA, YIELDS, GECKO = "https://api.llama.fi", "https://yields.llama.fi/pools", "https://api.geckoterminal.com/api/v2"
MAX_CALLS, PAUSE, MAX_PAGES, DAY = 60, 6, 8, 86400
FLOOR, GOAL, EXTRA, COVER, HIGH, DEPTH = 1e6, 3.4e6, .25, .80, 1.0, 10
CHAINS = {"BSC": "bsc", "Base": "base", "Avalanche": "avax", "Hyperliquid L1": "hyperevm"}
# (rede no DefiLlama, nome no DefiLlama, nome no GeckoTerminal)
DEXES = {"PancakeSwap V3": ("BSC", r"^pancake(swap)?.*v3", r"^pancake(swap)?.*v3"), "Uniswap V4": ("Base", r"uniswap.*v4", r"uniswap v4"),
         "Aero Slipstream": ("Base", r"^aero(drome)?.*slipstream", r"^aero(drome)?.*slipstream"),
         "LFJ": ("Avalanche", r"^(trader ?)?joe.*(v2|lb|liquidity)|^lfj.*(v2|lb|liquidity)", r"^(lfj|(trader ?)?joe).*v2\.")}
NOT_POOL = r"order ?book|spot|v2|stable|curve|balancer|aggregat|hyperliquid|pump|launch"      # fora da escolha na HyperEVM
KINDS = ("dailyFees", "dailySupplySideRevenue", "dailyTokenIncentives")
PANCAKE = {.01: .67, .05: .66, .25: .68, 1.0: .68}                      # parte do LP por faixa, no adaptador oficial
MAJOR = re.compile(r"^(W?(BTC|ETH|BNB|AVAX|HYPE)(\.[BE])?|(CB|T|L|FB|SOLV|U|K|H|BTC)BTC|BTCB|BTC\.B|W?(ST|R|CB|WE|EZ|RS|OS|WST|SUPEROETHB?|A?NKR)ETH|WEETH|WSTETH|ANKRETH|SUPEROETHB?"
                   r"|(S|ST|ASB|SLIS|W?B|ANKR|GG|K|W?ST|MH|BE|L|V)?(BNB|AVAX|HYPE)|.*USD.*|USD.*|DAI|S?FRAX|MIM|GHO|TUSD|EUR.*|.*EUR|BOLD|LISUSD|DOLA|CRVUSD|FEUSD|FDUSD)$")
Row = dict[str, Any]


def fetch(root: Path, name: str, url: str) -> Any:
    """Uma consulta, contada antes de sair; o bruto fica em disco e não é pedido de novo. Falha comum devolve None."""
    path = root / "raw" / f"{name}.json.gz"
    if path.exists():
        return json.loads(gzip.decompress(path.read_bytes()))
    stop, log = root / "BLOQUEIO.txt", root / "calls.txt"
    if stop.exists():
        raise SystemExit("PAROU antes: " + stop.read_text())
    if log.exists() and len(log.read_text().splitlines()) >= MAX_CALLS:
        raise SystemExit("PAROU: teto de 60 consultas")
    time.sleep(PAUSE)
    code: Any = "falha"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "research-client/1"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            code = r.status
        out = json.loads(body)
    except urllib.error.HTTPError as e:
        code = e.code
        if code in (401, 403, 429):
            stop.write_text(f"HTTP {code} em {url.split('/')[2]}\n")
            raise SystemExit(f"PAROU: HTTP {code} em {url.split('/')[2]}") from None
        return None
    except (OSError, ValueError):
        return None
    finally:
        with log.open("a") as f:
            f.write(f"{int(time.time())} {code} {url.split('/')[2]} {name}\n")
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(body))
    return out


def saved(root: Path, name: str) -> Any:
    path = root / "raw" / f"{name}.json.gz"
    return json.loads(gzip.decompress(path.read_bytes())) if path.exists() else None


# --- Passo 1: totais por DEX ---
def daily(overview: Row | None, pattern: str) -> tuple[dict[int, float], list[str]]:
    """Soma diária dos protocolos cujo nome casa com o padrão, e os nomes usados."""
    days: dict[int, float] = {}
    names = set()
    for t, by in (overview or {}).get("totalDataChartBreakdown") or []:
        for name, v in by.items():
            if re.search(pattern, name, re.I):
                names.add(name)
                days[int(t) // DAY] = days.get(int(t) // DAY, 0.0) + (sum(v.values()) if isinstance(v, dict) else float(v or 0))
    return days, sorted(names)


def blocks(days: dict[int, float], last: int) -> list[float]:
    """Três blocos de 30 dias terminando em `last`, do mais novo para o mais antigo."""
    return [sum(days.get(last - 30 * k - i, 0.0) for i in range(30)) for k in range(3)]


def hyperevm(volumes: Row) -> list[str]:
    """As duas maiores DEXs de pool por volume de 30 dias, fora livro de ordens, V2 e agregadores."""
    rows = [(float(p.get("total30d") or 0), p.get("displayName") or p["name"]) for p in volumes.get("protocols") or [] if p.get("category") == "Dexs"]
    return [n for _, n in sorted(rows, reverse=True) if not re.search(NOT_POOL, n, re.I)][:2]


def totals(root: Path) -> None:
    for chain in CHAINS:
        for kind in KINDS:
            fetch(root, f"{chain[:4]}-{kind}", f"{LLAMA}/overview/fees/{quote(chain)}?dataType={kind}")
    fetch(root, "Hype-volume", f"{LLAMA}/overview/dexs/{quote('Hyperliquid L1')}?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true")


def dexes(root: Path) -> dict[str, tuple[str, str, str]]:
    names = hyperevm(saved(root, "Hype-volume") or {})
    return DEXES | {n: ("Hyperliquid L1", "^" + re.escape(n) + "$", "^" + re.escape(n.split()[0]) + r"\b") for n in names}


def summary(root: Path) -> dict[str, Row]:
    out = {}
    listed = (saved(root, "yields") or {}).get("data")
    for dex, (chain, pattern, _) in dexes(root).items():
        got = {k: daily(saved(root, f"{chain[:4]}-{k}"), pattern) for k in KINDS}
        fees, lp, extra = (got[k][0] for k in KINDS)
        guess = not lp and bool(fees)                                   # sem série do LP: as taxas totais servem só de teto
        if guess:
            got["dailySupplySideRevenue"], lp = got["dailyFees"], fees
        last = max(lp or fees or {0: 0}) - 1                            # último dia pode estar incompleto
        three = {k: blocks(got[k][0], last) for k in KINDS}
        known = saved(root, f"{chain[:4]}-dailyTokenIncentives") is not None
        if not known and listed is not None:                            # série fora do ar: soma da lista de pools de hoje, em qualquer par
            three["dailyTokenIncentives"] = [sum(r["reward"] for r in rewards(listed, chain, dex, every=True))] * 3
            known = True
        total = [a + b for a, b in zip(three["dailySupplySideRevenue"], three["dailyTokenIncentives"])]
        out[dex] = {"chain": chain, "names": {k: got[k][1] for k in KINDS}, "last_day": last, "fees": three["dailyFees"],
                    "lp": three["dailySupplySideRevenue"], "incentives": three["dailyTokenIncentives"], "ceiling": statistics.median(total),
                    "incentives_known": known, "lp_is_upper_bound": guess, "covered_days": sum(last - i in lp for i in range(90)), "fees_day": fees.get(last, 0.0)}
        if not lp:
            out[dex]["ceiling"] = None                                  # sem dado não é zero
    return out


# --- Passo 2: incentivos por pool ---
def volatile(tokens: list[str]) -> bool:
    return any(not MAJOR.match(t.upper().replace("₮", "T").strip()) for t in tokens)


def rewards(pools: list[Row], chain: str, dex: str, every: bool = False) -> list[Row]:
    """Pools de par volátil (ou todos) com incentivo, em dólares por 30 dias."""
    key = {"PancakeSwap V3": r"pancakeswap.*v3", "Uniswap V4": r"uniswap-v4", "Aero Slipstream": r"^aero(drome)?.*slipstream", "LFJ": r"joe|lfj"}.get(dex) or \
        re.sub(r"[^a-z0-9]+", ".*", dex.lower())
    out = []
    for p in pools:
        if p.get("chain") == chain and re.search(key, p.get("project", ""), re.I) and (p.get("apyReward") or 0) > 0 and (every or volatile(p["symbol"].split("-"))):
            month = p["tvlUsd"] * 30 / 365 / 100
            fee = 0.0 if dex == "Aero Slipstream" else (p.get("apyBase") or 0) * month          # Aero: incentivo ou taxa, nunca os dois
            out.append({"pool": p["symbol"], "meta": p.get("poolMeta"), "reward": p["apyReward"] * month, "fee": fee, "tokens": p.get("rewardTokens") or []})
    return sorted(out, key=lambda r: -r["reward"])


def incentives(root: Path) -> None:
    fetch(root, "yields", YIELDS)
    data = (saved(root, "yields") or {}).get("data") or []
    for dex, s in summary(root).items():
        found = rewards(data, s["chain"], dex)
        if s["ceiling"] is None or s["ceiling"] < FLOOR or sum(r["reward"] for r in found) < FLOOR * EXTRA:
            continue
        by: dict[str, float] = {}
        for r in found:
            for t in r["tokens"]:
                by[t] = by.get(t, 0) + r["reward"] / len(r["tokens"])
        for t in sorted(by, key=lambda t: -by[t])[:3]:
            fetch(root, f"token-{CHAINS[s['chain']]}-{t.lower()}", f"{GECKO}/networks/{CHAINS[s['chain']]}/tokens/{t}")


def sellable(root: Path, chain: str, token: str, daily_usd: float) -> bool:
    got = saved(root, f"token-{CHAINS[chain]}-{token.lower()}")
    a = ((got or {}).get("data") or {}).get("attributes") or {}
    return bool(a.get("price_usd")) and float((a.get("volume_usd") or {}).get("h24") or 0) >= DEPTH * daily_usd


# --- Passo 3: pools ---
def parse(page: Row | None) -> list[Row]:
    names = {x["id"]: x["attributes"]["symbol"] for x in (page or {}).get("included") or [] if x["type"] == "token"}
    out = []
    for p in (page or {}).get("data") or []:
        a, rel = p["attributes"], p["relationships"]
        fee = re.search(r"([\d.]+)\s*%\s*$", a["name"])
        out.append({"id": p["id"], "name": a["name"], "fee": float(fee[1]) if fee else None, "volume": float((a.get("volume_usd") or {}).get("h24") or 0),
                    "tokens": [names.get(rel[k]["data"]["id"]) or a["name"].split("/")[i].strip().split(" ")[0] for i, k in enumerate(("base_token", "quote_token"))],
                    "created": a.get("pool_created_at"), "tvl": float(a.get("reserve_in_usd") or 0)})
    return out


def share_to_lp(dex: str, fee: float, whole: float) -> float:
    return PANCAKE.get(fee, .68) if dex == "PancakeSwap V3" else whole


def gecko_ids(listing: Row | None, pattern: str) -> list[str]:
    return [d["id"] for d in (listing or {}).get("data") or [] if re.search(pattern, d["attributes"]["name"], re.I)]


def seen(root: Path, dex: str) -> dict[str, Row]:
    slug = re.sub(r"\W+", "-", dex)
    return {p["id"]: p for f in sorted((root / "raw").glob(f"pools-{slug}-*.json.gz")) for p in parse(json.loads(gzip.decompress(f.read_bytes())))}


def fee_day(pools: dict[str, Row]) -> float:
    return sum(p["volume"] * p["fee"] / 100 for p in pools.values() if p["fee"])


def pools(root: Path) -> None:
    for dex, s in summary(root).items():
        if s["ceiling"] is None or s["ceiling"] < FLOOR:
            continue
        net = CHAINS[s["chain"]]
        ids = gecko_ids(fetch(root, f"dexes-{net}", f"{GECKO}/networks/{net}/dexes"), dexes(root)[dex][2])
        slug = re.sub(r"\W+", "-", dex)
        for n in range(MAX_PAGES):
            if not ids or fee_day(seen(root, dex)) >= .95 * s["fees_day"] > 0:
                break
            one, page = ids[n % len(ids)], n // len(ids) + 1            # alterna entre as fábricas da mesma DEX
            fetch(root, f"pools-{slug}-{one}-{page}", f"{GECKO}/networks/{net}/dexes/{one}/pools?include=base_token,quote_token&sort=h24_volume_usd_desc&page={page}")


# --- Regra ---
def verdict(value: float, unseen: float, without: float, cover: float, extra: float) -> tuple[str, str]:
    if value + unseen < FLOOR:
        return "PARAR", "bolo abaixo de US$ 1 milhão mesmo com toda a parte não vista"
    if cover < COVER:
        return "INCONCLUSIVO", "pools lidos somam menos de 80% das taxas"
    if value < FLOOR or without < FLOOR:
        return "PARAR", "bolo abaixo de US$ 1 milhão" if value < FLOOR else "abaixo de US$ 1 milhão sem os 3 maiores pools"
    if value >= GOAL and extra >= EXTRA:
        return "SEGUE", "tamanho e incentivos"
    return "INCONCLUSIVO", "entre os dois cortes" if value < GOAL else "tem tamanho, mas incentivo abaixo de 25%"


def judge(root: Path, dex: str, s: Row, data: list[Row] | None) -> Row:
    if s["ceiling"] is None:
        return {"verdict": "INCONCLUSIVO", "why": "sem dado de taxas do LP"}
    if not s["incentives_known"]:
        return {"verdict": "INCONCLUSIVO", "why": "sem dado de incentivos"}
    if s["ceiling"] < FLOOR:
        return {"verdict": "PARAR", "why": "tudo que paga aos LPs fica abaixo de US$ 1 milhão"}
    lp = statistics.median(s["lp"])
    whole = sum(s["lp"]) / sum(s["fees"]) if sum(s["fees"]) else 1.0
    listed = seen(root, dex)
    base = max(fee_day(listed), s["fees_day"])
    cover = fee_day(listed) / base if base else 0.0
    weight = {i: p["volume"] * p["fee"] / 100 * share_to_lp(dex, p["fee"], whole) for i, p in listed.items() if p["fee"]}
    scale = lp / (sum(weight.values()) / cover) if cover else 0.0       # reparte o LP mensal pela taxa de hoje
    rich = {i: w * scale for i, w in weight.items() if listed[i]["fee"] >= HIGH and volatile(listed[i]["tokens"])}
    paid = rewards(data, s["chain"], dex) if data is not None else []
    per_token: dict[str, float] = {}
    for r in paid:
        for t in r["tokens"]:
            per_token[t] = per_token.get(t, 0) + r["reward"] / len(r["tokens"]) / 30
    good = [r | {"reward": r["reward"] * sum(sellable(root, s["chain"], t, per_token[t]) for t in r["tokens"]) / max(1, len(r["tokens"]))} for r in paid]
    good = [r for r in good if r["reward"] > 0]
    low = [r for r in good if (re.search(r"([\d.]+)%", r["meta"] or "") or ["", "0"])[1] and float((re.search(r"([\d.]+)%", r["meta"] or "") or ["", "0"])[1]) < HIGH]
    each = sorted([*rich.values(), *(r["reward"] for r in good), *(r["fee"] for r in low)], reverse=True)
    value, prize = sum(each), sum(r["reward"] for r in good)
    unseen = lp * (1 - cover) + (statistics.median(s["incentives"]) if data is None else max(0.0, sum(r["reward"] for r in paid) - prize))
    word, why = verdict(value, unseen, sum(each[3:]), cover, prize / value if value else 0.0)
    if s["lp_is_upper_bound"] and word == "SEGUE":
        word, why = "INCONCLUSIVO", "parte do LP desconhecida"
    top = sorted(rich.items(), key=lambda x: -x[1])[:8]
    return {"verdict": word, "why": why, "eligible_month": value, "unseen_month": unseen, "without_top3": sum(each[3:]), "coverage": cover, "incentive_share": prize / value if value else 0.0,
            "fees_1pct": sum(rich.values()), "fees_2pct": sum(v for i, v in rich.items() if listed[i]["fee"] >= 2), "volatile_any_fee": sum(w * scale for i, w in weight.items() if volatile(listed[i]["tokens"])),
            "incentives_listed": sum(r["reward"] for r in paid), "incentives_sellable": prize, "pools_read": len(listed), "without_fee": sum(p["fee"] is None for p in listed.values()),
            "volume_without_fee": sum(p["volume"] for p in listed.values() if p["fee"] is None), "volume_read": sum(p["volume"] for p in listed.values()),
            "top": [{"pool": listed[i]["name"], "month": v, "volume_day": listed[i]["volume"], "tvl": listed[i]["tvl"], "created": listed[i]["created"]} for i, v in top]}


def report(root: Path) -> Row:
    y = saved(root, "yields")
    return {d: s | judge(root, d, s, y["data"] if y and y.get("data") else None) for d, s in summary(root).items()}


def main() -> None:
    mode, root = sys.argv[1], Path(sys.argv[2])
    root.mkdir(parents=True, exist_ok=True)
    if mode == "report":
        out = report(root)
        (root / "report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        {"totals": totals, "incentives": incentives, "pools": pools}[mode](root)
        print(json.dumps(summary(root), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
