"""Passo 1 da porta D-034: dívida por rede EVM. Regra em plans/2026-12-24-antiliquidacao-porta.md.

Uso: python3 -m tools.lending.debt_map PASTA
"""
import collections
import json
import sys
import urllib.request
from pathlib import Path

COVERED = {"Ethereum", "Arbitrum", "OP Mainnet", "Optimism", "Base", "Linea", "Plasma"}     # seis redes do DeFi Saver
HYPEREVM = {"Hyperliquid L1", "HyperEVM"}
MIN_DEBT, MAX_CHAINS, SHARE_LISTED = 100e6, 8, 1e6


def by_chain(protocols, evm):
    out = collections.defaultdict(list)
    for p in protocols:
        if p.get("category") != "Lending":
            continue
        for k, v in (p.get("chainTvls") or {}).items():
            chain = k.removesuffix("-borrowed")
            if k.endswith("-borrowed") and chain in evm and isinstance(v, (int, float)) and v > 0:
                out[chain].append((v, p["name"], p["slug"]))
    return {c: sorted(x, reverse=True) for c, x in out.items()}


def universe(debt):
    """HyperEVM sempre; mais até 8 redes fora das seis com pelo menos US$ 100 mi."""
    total = {c: sum(v for v, *_ in x) for c, x in debt.items()}
    others = sorted((c for c in total if c not in COVERED | HYPEREVM and total[c] >= MIN_DEBT), key=total.get, reverse=True)
    return [c for c in total if c in HYPEREVM] + others[:MAX_CHAINS], total


def verdict_debt(largest):
    return "PASSAR" if largest >= 300e6 else "PARAR" if largest < 100e6 else "INCONCLUSIVO"


def verdict_share(liquidated_year, coverage, top_week):
    """Fatia = US$ 96 mi / volume liquidado por ano. coverage = fração da dívida com liquidações medidas."""
    share = 96e6 / liquidated_year if liquidated_year else float("inf")
    if share <= 0.10:
        return share, "INCONCLUSIVO" if top_week > 0.5 else "PASSAR"
    if share > 0.25 and 96e6 / (liquidated_year / coverage if liquidated_year else 1) > 0.25 and coverage >= 0.7:
        return share, "PARAR"
    return share, "INCONCLUSIVO"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=60) as r:
        return json.loads(r.read())


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    evm = {c["name"] for c in get("https://api.llama.fi/v2/chains") if c.get("chainId")} | HYPEREVM
    debt = by_chain(get("https://api.llama.fi/protocols"), evm)
    chosen, total = universe(debt)
    largest = max((total[c] for c in chosen), default=0)
    out = {"criterio_1": verdict_debt(largest), "maior_divida_usd": round(largest),
           "redes": {c: {"divida_usd": round(total[c]), "protocolos": [[n, s, round(v)] for v, n, s in debt[c] if v >= SHARE_LISTED]} for c in chosen},
           "todas_acima_de_20mi": {c: round(v) for c, v in sorted(total.items(), key=lambda x: -x[1]) if v >= 20e6}}
    (folder / "debt.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
