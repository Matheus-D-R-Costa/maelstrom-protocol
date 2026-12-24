"""Radar kill-fast de chains EVM para arbitragem atômica e liquidações (D-037).

Somente leitura de dados públicos gratuitos (DefiLlama, L2Beat e DexScreener).
Plano: maelstrom-docs/plans/2026-12-24-mev-radar-chains-porta.md
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# --- Parâmetros pré-registrados (congelados antes de qualquer consulta) ---
MIN_TVL = 20_000_000.0
MAX_TVL = 2_000_000_000.0
MIN_DEX_COUNT = 3
MIN_DEX_VOL_24H = 500_000.0
MIN_CHAIN_DEX_VOL_24H = 5_000_000.0
MIN_LENDING_TVL = 5_000_000.0
MAX_TOP_DEX_SHARE = 0.80
PASS_CHAINS = 3

CALL_CAP = 15
PAUSE_S = 1.1
UA = "maelstrom-mev-radar/1 (read-only research)"
DEFAULT_OUT = Path("maelstrom-docs/raw/processed/2026-12-24-mev-radar-chains")

SATURATED_EVM = frozenset({
    "Ethereum",
    "Arbitrum",
    "Base",
    "Optimism",
    "OP Mainnet",
    "BSC",
    "Polygon",
    "Avalanche",
})

# Apelidos conhecidos entre /v2/chains, /protocols e /overview/dexs da DefiLlama (somente junção de nomes).
CHAIN_ALIASES = {
    "robinhood": "Robinhood Chain",
    "xlayer": "X Layer",
    "hyperliquid": "Hyperliquid L1",
    "avax": "Avalanche",
    "binance": "BSC",
    "optimism": "OP Mainnet",
    "xdai": "Gnosis",
    "rsk": "Rootstock",
}

# Chains EVM conhecidas cujo campo `chainId` vem nulo em /v2/chains da DefiLlama.
EVM_KNOWN_NULL_CHAIN_ID = frozenset({
    "X Layer",
    "Flare",
    "PulseChain",
    "RISE",
})

NON_EVM_OVERRIDE = frozenset({
    "Solana",
    "Sui",
    "Tron",
    "Aptos",
    "TON",
    "Bitcoin",
    "Starknet",
    "Osmosis",
    "Near",
    "Cardano",
    "Algorand",
    "Stellar",
    "Ripple",
    "Polkadot",
    "Stacks",
    "CosmosHub",
    "Injective",
    "Waves",
    "Tezos",
    "MultiversX",
    "Hedera",
    "ICP",
    "Movement",
    "Fuel",
    "Aleo",
    "Ergo",
    "Kaspa",
    "Litecoin",
    "Dogecoin",
    "BitcoinCash",
    "Hyperliquid L1",
})

URLS = {
    "chains": "https://api.llama.fi/v2/chains",
    "protocols": "https://api.llama.fi/protocols",
    "dexs": "https://api.llama.fi/overview/dexs?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true",
    "l2beat": "https://l2beat.com/api/scaling/summary",
}


# --- Cliente HTTP só leitura com orçamento estrito ---
class ReadOnlyClient:
    def __init__(self, cap: int = CALL_CAP, pause_s: float = PAUSE_S):
        self.cap = cap
        self.pause_s = pause_s
        self.requests: list[dict[str, Any]] = []
        self._last = 0.0

    def get_json(self, label: str, url: str, optional: bool = False) -> Any | None:
        if len(self.requests) >= self.cap:
            raise SystemExit(f"STOP: teto de {self.cap} consultas atingido")
        wait = self._last + self.pause_s - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        status = 0
        err_msg = None
        body = b""
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                status = resp.status
                body = resp.read()
        except urllib.error.HTTPError as e:
            status = e.code
            err_msg = str(e)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            status = 599
            err_msg = repr(e)
        self.requests.append({
            "n": len(self.requests) + 1,
            "label": label,
            "url": url,
            "status": status,
            "bytes": len(body),
            "error": err_msg,
            "utc": datetime.now(timezone.utc).isoformat(),
        })
        if status == 429:
            raise SystemExit(f"STOP {label}: HTTP 429")
        if status == 200:
            return json.loads(body.decode("utf-8"))
        if optional:
            return None
        raise SystemExit(f"STOP {label}: HTTP {status} ({err_msg})")


# --- Funções puras determinísticas ---
def is_evm_chain(chain_row: dict[str, Any]) -> bool:
    """Identifica chains EVM usando EIP-155 chainId da DefiLlama + exclusão explícita não-EVM."""
    name = str(chain_row.get("name") or "")
    if not name or name in NON_EVM_OVERRIDE:
        return False
    if name in EVM_KNOWN_NULL_CHAIN_ID:
        return True
    cid = chain_row.get("chainId")
    if cid is None or cid == "":
        return False
    try:
        return int(cid) > 0
    except (TypeError, ValueError):
        return False


def _norm_chain_key(name: str) -> str:
    return name.strip().lower()


def _resolve_chain_name(raw_name: str, canonical_chains: dict[str, str]) -> str:
    nk = _norm_chain_key(raw_name)
    if nk in CHAIN_ALIASES:
        aliased = CHAIN_ALIASES[nk]
        return canonical_chains.get(_norm_chain_key(aliased), aliased)
    return canonical_chains.get(nk, raw_name)


def extract_dex_volumes_by_chain(
    dex_overview: dict[str, Any],
    canonical_chains: dict[str, str],
) -> tuple[dict[str, dict[str, float]], int]:
    """Extrai volume 24h por (chain -> {dex_name: vol_24h}).

    Usa `breakdown24h` quando disponível para não duplicar DEXs multichain;
    para DEXs de 1 única chain sem `breakdown24h`, usa `total24h`.
    Retorna (volumes_por_chain, multichain_sem_breakdown_ignorados).
    """
    by_chain: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    skipped_multi = 0
    for p in dex_overview.get("protocols") or []:
        dex_name = str(p.get("displayName") or p.get("name") or "unknown")
        bd = p.get("breakdown24h")
        if isinstance(bd, dict) and bd:
            for raw_chain, sub in bd.items():
                cname = _resolve_chain_name(str(raw_chain), canonical_chains)
                if isinstance(sub, dict):
                    vol = sum(float(v or 0.0) for v in sub.values() if isinstance(v, (int, float)))
                elif isinstance(sub, (int, float)):
                    vol = float(sub)
                else:
                    vol = 0.0
                if vol > 0:
                    by_chain[cname][dex_name] += vol
            continue
        chains = p.get("chains") or []
        vol = float(p.get("total24h") or 0.0)
        if len(chains) == 1 and vol > 0:
            cname = _resolve_chain_name(str(chains[0]), canonical_chains)
            by_chain[cname][dex_name] += vol
        elif len(chains) > 1 and vol > 0:
            skipped_multi += 1
    return ({c: dict(d) for c, d in by_chain.items()}, skipped_multi)


def extract_protocol_stats_by_chain(
    protocols: list[dict[str, Any]],
    canonical_chains: dict[str, str],
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, list[str]]]]:
    """Extrai protocolos de Lending por chain (TVL) e forks conhecidos de DEXs/Lending."""
    lending_by_chain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    forks_by_chain: dict[str, dict[str, list[str]]] = defaultdict(dict)
    for p in protocols:
        cat = str(p.get("category") or "")
        name = str(p.get("name") or "")
        forks = [str(x) for x in (p.get("forkedFrom") or []) if x]
        chain_tvls = p.get("chainTvls") or {}
        for raw_chain, val in chain_tvls.items():
            rc = str(raw_chain)
            if "-" in rc and rc.split("-", 1)[1] in {"borrowed", "staking", "pool2", "vesting", "doublecounted", "liquidstaking", "offers"}:
                continue
            if rc in {"borrowed", "staking", "pool2", "vesting", "doublecounted", "liquidstaking", "offers"}:
                continue
            if not isinstance(val, (int, float)):
                continue
            cname = _resolve_chain_name(rc, canonical_chains)
            if cat.lower() == "lending" and float(val) > 0:
                lending_by_chain[cname].append({"name": name, "tvl": float(val), "forks": forks})
            if cat.lower() in {"dexs", "dexes", "lending"} and forks:
                forks_by_chain[cname][name] = forks
    for c in lending_by_chain:
        lending_by_chain[c].sort(key=lambda x: (-x["tvl"], x["name"]))
    return dict(lending_by_chain), dict(forks_by_chain)


def index_l2beat(l2beat_payload: Any) -> dict[str, dict[str, Any]]:
    """Indexa resumo L2Beat por nome/slug normalizado (apenas descritivo)."""
    if not isinstance(l2beat_payload, dict):
        return {}
    projects = (l2beat_payload.get("data") or {}).get("projects")
    if isinstance(projects, dict):
        items = list(projects.values())
    elif isinstance(projects, list):
        items = projects
    else:
        return {}
    out: dict[str, dict[str, Any]] = {}
    for proj in items:
        if not isinstance(proj, dict):
            continue
        info = {
            "name": proj.get("name"),
            "slug": proj.get("slug"),
            "category": proj.get("category"),
            "stage": proj.get("stage"),
            "provider": proj.get("provider"),
            "tvs": (proj.get("tvs") or {}).get("breakdown", {}).get("total")
            if isinstance(proj.get("tvs"), dict) else None,
        }
        for key in (proj.get("name"), proj.get("slug")):
            if key:
                out[_norm_chain_key(str(key))] = info
    return out


def evaluate_chain(
    name: str,
    chain_id: int | None,
    tvl: float,
    dex_vols: dict[str, float],
    lending_list: list[dict[str, Any]],
    forks_map: dict[str, list[str]],
    l2_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Avalia uma única chain EVM contra os 4 critérios pré-registrados."""
    sorted_dexs = sorted(dex_vols.items(), key=lambda kv: (-kv[1], kv[0]))
    dex_total_24h = sum(v for _, v in sorted_dexs)
    qual_dexs = [(d, v) for d, v in sorted_dexs if v >= MIN_DEX_VOL_24H]
    top_dex_name, top_dex_vol = sorted_dexs[0] if sorted_dexs else (None, 0.0)
    top_dex_share = (top_dex_vol / dex_total_24h) if dex_total_24h > 0 else 1.0

    qual_lending = [x for x in lending_list if x["tvl"] >= MIN_LENDING_TVL]
    lending_total_tvl = sum(x["tvl"] for x in lending_list)

    c1_tvl = MIN_TVL <= tvl <= MAX_TVL
    c2_dex = len(qual_dexs) >= MIN_DEX_COUNT and dex_total_24h >= MIN_CHAIN_DEX_VOL_24H
    c3_lending = len(qual_lending) >= 1
    c4_no_monopoly = dex_total_24h > 0 and top_dex_share <= MAX_TOP_DEX_SHARE
    passed = c1_tvl and c2_dex and c3_lending and c4_no_monopoly

    reasons = []
    if not c1_tvl:
        reasons.append("tvl_out_of_range")
    if len(qual_dexs) < MIN_DEX_COUNT:
        reasons.append("few_active_dexs")
    if dex_total_24h < MIN_CHAIN_DEX_VOL_24H:
        reasons.append("low_dex_vol")
    if not c3_lending:
        reasons.append("no_lending_5m")
    if not c4_no_monopoly:
        reasons.append("single_dex_monopoly")

    known_forks = sorted({f for fs in forks_map.values() for f in fs})
    return {
        "chain": name,
        "chain_id": chain_id,
        "tvl": tvl,
        "dex_vol_24h": dex_total_24h,
        "dex_count_all": len(sorted_dexs),
        "dex_count_500k": len(qual_dexs),
        "top_dex": top_dex_name,
        "top_dex_share": top_dex_share,
        "top_dexs": [{"name": d, "vol_24h": v, "forks": forks_map.get(d, [])} for d, v in sorted_dexs[:6]],
        "lending_tvl": lending_total_tvl,
        "lending_count_5m": len(qual_lending),
        "top_lending": lending_list[:5],
        "known_forks": known_forks[:12],
        "l2beat": l2_info,
        "checks": {"c1_tvl": c1_tvl, "c2_dex": c2_dex, "c3_lending": c3_lending, "c4_no_monopoly": c4_no_monopoly},
        "passed": passed,
        "fail_reasons": reasons,
    }


def analyze_all(
    chains_raw: list[dict[str, Any]],
    protocols_raw: list[dict[str, Any]],
    dexs_raw: dict[str, Any],
    l2beat_raw: Any = None,
) -> dict[str, Any]:
    """Executa toda a triagem determinística da Etapa 1 (zero I/O)."""
    canonical = {_norm_chain_key(str(c.get("name") or "")): str(c.get("name") or "") for c in chains_raw if c.get("name")}
    dex_vols, skipped_multi = extract_dex_volumes_by_chain(dexs_raw, canonical)
    lending_by_chain, forks_by_chain = extract_protocol_stats_by_chain(protocols_raw, canonical)
    l2_idx = index_l2beat(l2beat_raw)

    non_evm_top: list[dict[str, Any]] = []
    saturated_rows: list[dict[str, Any]] = []
    emerging_rows: list[dict[str, Any]] = []

    for c in chains_raw:
        name = str(c.get("name") or "")
        tvl = float(c.get("tvl") or 0.0)
        if not name:
            continue
        if not is_evm_chain(c):
            if tvl >= MIN_TVL:
                non_evm_top.append({"chain": name, "tvl": tvl, "chainId": c.get("chainId")})
            continue
        raw_cid = c.get("chainId")
        cid = int(raw_cid) if raw_cid not in (None, "") else None
        row = evaluate_chain(
            name=name,
            chain_id=cid,
            tvl=tvl,
            dex_vols=dex_vols.get(name, {}),
            lending_list=lending_by_chain.get(name, []),
            forks_map=forks_by_chain.get(name, {}),
            l2_info=l2_idx.get(_norm_chain_key(name)),
        )
        if name in SATURATED_EVM:
            saturated_rows.append(row)
        else:
            emerging_rows.append(row)

    passed = sorted((r for r in emerging_rows if r["passed"]), key=lambda r: (-r["dex_vol_24h"], -r["tvl"]))
    near_miss = sorted(
        (r for r in emerging_rows if not r["passed"] and r["tvl"] >= MIN_TVL and r["dex_vol_24h"] > 0),
        key=lambda r: (-sum(r["checks"].values()), -r["dex_vol_24h"]),
    )[:20]
    saturated_rows.sort(key=lambda r: -r["tvl"])
    non_evm_top.sort(key=lambda r: -r["tvl"])

    n_pass = len(passed)
    verdict = "PASSAR" if n_pass >= PASS_CHAINS else ("INCONCLUSIVO" if n_pass >= 1 else "PARAR")

    return {
        "params": {
            "MIN_TVL": MIN_TVL,
            "MAX_TVL": MAX_TVL,
            "MIN_DEX_COUNT": MIN_DEX_COUNT,
            "MIN_DEX_VOL_24H": MIN_DEX_VOL_24H,
            "MIN_CHAIN_DEX_VOL_24H": MIN_CHAIN_DEX_VOL_24H,
            "MIN_LENDING_TVL": MIN_LENDING_TVL,
            "MAX_TOP_DEX_SHARE": MAX_TOP_DEX_SHARE,
            "PASS_CHAINS": PASS_CHAINS,
            "SATURATED_EVM": sorted(SATURATED_EVM),
        },
        "counts": {
            "total_chains_defillama": len(chains_raw),
            "evm_emerging": len(emerging_rows),
            "evm_emerging_in_tvl_band": sum(r["checks"]["c1_tvl"] for r in emerging_rows),
            "evm_saturated": len(saturated_rows),
            "non_evm_ge_20m": len(non_evm_top),
            "multichain_dexs_without_breakdown": skipped_multi,
            "passed_count": n_pass,
        },
        "verdict": verdict,
        "passed": passed,
        "near_miss": near_miss,
        "saturated_reference": saturated_rows,
        "non_evm_excluded_top10": non_evm_top[:10],
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_collect_and_analyze(out_dir: Path, check_dexscreener: bool = True) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = out_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    client = ReadOnlyClient()

    chains_raw = client.get_json("defillama_chains", URLS["chains"])
    protocols_raw = client.get_json("defillama_protocols", URLS["protocols"])
    dexs_raw = client.get_json("defillama_dexs", URLS["dexs"])
    l2beat_raw = client.get_json("l2beat_summary", URLS["l2beat"], optional=True)

    saved_raw = {}
    for name, payload in (("chains", chains_raw), ("protocols", protocols_raw), ("dexs", dexs_raw), ("l2beat", l2beat_raw)):
        if payload is None:
            continue
        p = raw_dir / f"{name}.json.gz"
        with gzip.open(p, "wt", encoding="utf-8") as f:
            json.dump(payload, f)
        saved_raw[f"raw/{name}.json.gz"] = {"bytes": p.stat().st_size, "sha256": _sha256_file(p)}

    result = analyze_all(chains_raw, protocols_raw, dexs_raw, l2beat_raw)

    # Checagem descritiva opcional no DexScreener (≤ 5 chamadas, só nas top aprovadas)
    dexscreener_notes: dict[str, Any] = {}
    if check_dexscreener and result["passed"]:
        for row in result["passed"][:5]:
            cname = row["chain"]
            q = urllib.parse.quote(cname)
            ds = client.get_json(f"dexscreener_{cname}", f"https://api.dexscreener.com/latest/dex/search?q={q}", optional=True)
            if isinstance(ds, dict) and isinstance(ds.get("pairs"), list):
                # Filtra pares cujo chainId bate aproximadamente com o nome da chain
                slug = _norm_chain_key(cname).replace(" ", "")
                matched = [
                    pr for pr in ds["pairs"]
                    if slug in _norm_chain_key(str(pr.get("chainId") or "")).replace("-", "").replace("_", "")
                    or _norm_chain_key(str(pr.get("chainId") or "")) in slug
                ]
                dex_ids = sorted({str(pr.get("dexId")) for pr in matched if pr.get("dexId")})
                dexscreener_notes[cname] = {
                    "matched_pairs_in_search": len(matched),
                    "dex_ids_seen": dex_ids[:10],
                }
    result["dexscreener_check"] = dexscreener_notes
    result["utc"] = datetime.now(timezone.utc).isoformat()
    result["requests_count"] = len(client.requests)

    (out_dir / "analysis.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "requests.json").write_text(json.dumps(client.requests, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest = {
        "utc": result["utc"],
        "files": saved_raw,
        "requests_count": len(client.requests),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def analyze_offline(out_dir: Path) -> dict[str, Any]:
    """Reexecuta a análise determinística 100% offline sobre os brutos já salvos em `out_dir/raw`."""
    raw_dir = out_dir / "raw"
    load_gz = lambda n: json.loads(gzip.open(raw_dir / f"{n}.json.gz", "rt", encoding="utf-8").read())
    chains_raw = load_gz("chains")
    protocols_raw = load_gz("protocols")
    dexs_raw = load_gz("dexs")
    l2_path = raw_dir / "l2beat.json.gz"
    l2beat_raw = load_gz("l2beat") if l2_path.exists() else None
    result = analyze_all(chains_raw, protocols_raw, dexs_raw, l2beat_raw)
    prev_path = out_dir / "analysis.json"
    if prev_path.exists():
        prev = json.loads(prev_path.read_text(encoding="utf-8"))
        result["dexscreener_check"] = prev.get("dexscreener_check", {})
        result["requests_count"] = prev.get("requests_count", 0)
    result["utc"] = datetime.now(timezone.utc).isoformat()
    (out_dir / "analysis.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-dexscreener", action="store_true")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args(argv)
    res = analyze_offline(args.out_dir) if args.offline else run_collect_and_analyze(args.out_dir, check_dexscreener=not args.no_dexscreener)
    print(json.dumps({k: v for k, v in res.items() if k not in ("near_miss", "saturated_reference")}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
