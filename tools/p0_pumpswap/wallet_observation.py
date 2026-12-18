"""Bounded, offline exploratory wallet observations; not wallet PnL or a copy backtest."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from tools.p0_pumpswap.accumulation_harness import _round_trip_return
from tools.p0_pumpswap.harness import WSOL, orient_events

BASE = Path("maelstrom-docs/raw/processed")
WALLETS = (
    "2MpbvBtL8duQcuK653pq1piUj2KEoTzokpYdpDE7Fuzv",
    "Bwdh18LjinKvmaaygPVukBpjisPy1VkrnzKUAYuzHuNc",
    "35oQzQoNaDpsjvCnaWzFSPXXddb22pQM4UUAqBaUqgCo",
)


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compare_exits(events: list[dict], wallet: str) -> list[dict]:
    """One case per observed buy; sell 100% after first target sell is exploratory."""
    rows = []
    events = sorted(events, key=lambda e: e["received_utc"])
    for pos, signal in enumerate(events):
        if signal.get("user") != wallet or signal.get("event_type") != "buy":
            continue
        entry = next((e for e in events[pos + 1:] if e.get("slot", -1) >= signal["slot"] + 1), None)
        sell = next((e for e in events[pos + 1:] if e.get("user") == wallet and e.get("event_type") == "sell"), None)
        row = {"buy_signature": signal.get("signature"), "buy_time": signal["received_utc"],
               "buy_slot": signal["slot"], "status": "missing_entry", "entry_time": None,
               "entry_slot": None, "target_first_sell_time": sell["received_utc"] if sell else None,
               "first_sell_exit_time": None, "first_sell_exit_slot": None,
               "first_sell_model_return": None, "fixed_5min_exit_time": None,
               "fixed_5min_model_return": None}
        rows.append(row)
        if entry is None:
            continue
        row.update(entry_time=entry["received_utc"], entry_slot=entry["slot"], status="missing_target_sell")
        target_time = datetime.fromisoformat(entry["received_utc"]) + timedelta(seconds=300)
        fixed = next((e for e in events if datetime.fromisoformat(e["received_utc"]) >= target_time), None)
        if fixed:
            row["fixed_5min_exit_time"] = fixed["received_utc"]
            row["fixed_5min_model_return"] = _round_trip_return(entry, fixed, 100_000_000, 50)
        if sell is None:
            continue
        if sell["received_utc"] <= entry["received_utc"]:
            row["status"] = "target_sold_before_entry"
            continue
        exit_event = next((e for e in events if e["received_utc"] > sell["received_utc"]
                           and e.get("slot", -1) >= sell["slot"] + 1), None)
        if exit_event is None:
            row["status"] = "missing_exit_after_target_sell"
            continue
        row.update(status="modeled", first_sell_exit_time=exit_event["received_utc"],
                   first_sell_exit_slot=exit_event["slot"],
                   first_sell_model_return=_round_trip_return(entry, exit_event, 100_000_000, 50))
    return rows


def run() -> dict:
    campaign = BASE / "2026-12-09-accumulation-campaign"
    audit = BASE / "2026-12-14-accumulation-partial-audit"
    scope = json.loads((audit / "scope.json").read_text())
    metadata_path = audit / "metadata.json"
    metadata = json.loads(metadata_path.read_text())["metadata"]
    grouped = defaultdict(list)
    pools_by_window = defaultdict(set)
    windows = []
    for row in scope["windows"]:
        number = row["window"]
        if number not in range(2, 9):
            raise ValueError("escopo deve ser W02–W08")
        path = Path(row["path"])
        if sha(path) != row["sha256"]:
            raise ValueError(f"hash divergente: {path}")
        windows.append(number)
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            for line in stream:
                if not any(wallet in line for wallet in WALLETS):
                    continue
                event = json.loads(line)
                if event.get("user") not in WALLETS or event.get("event_type") not in ("buy", "sell") or event.get("tx_err"):
                    continue
                grouped[(event["user"], number, event["pool"])].append(event)
                pools_by_window[number].add(event["pool"])
    if sorted(windows) != list(range(2, 9)):
        raise ValueError("escopo incompleto ou repetido")
    pool_events = defaultdict(list)
    for row in scope["windows"]:
        number = row["window"]
        if not pools_by_window[number]:
            continue
        with gzip.open(Path(row["path"]), "rt", encoding="utf-8") as stream:
            for line in stream:
                if not any(pool in line for pool in pools_by_window[number]):
                    continue
                event = json.loads(line)
                if event.get("pool") in pools_by_window[number] and event.get("event_type") in ("buy", "sell") and not event.get("tx_err"):
                    pool_events[(number, event["pool"])].append(event)
    result = {"scope": "W02-W08; successful decoded PumpSwap events only", "wallets": {},
              "source_sha256": {r["path"]: r["sha256"] for r in scope["windows"]},
              "metadata_sha256": sha(metadata_path),
              "limitations": ["janelas interrompidas e esparsas não reconstroem histórico completo ou PnL de 7 dias",
                              "sem saldos iniciais, transferências ou outras DEXs não há livro de posições confiável",
                              "saída integral na primeira venda do alvo não é cópia proporcional",
                              "next-slot é hipótese otimista, não prova de execução; custos de rede/tips e creator fee ausentes",
                              "seleção retrospectiva desta carteira e duas observações não validam estratégia",
                              "metadados atuais de creator/mints não provam vínculos históricos ou ausência de rug"]}
    for wallet in WALLETS:
        counts = Counter()
        observations = []
        cases = []
        for (owner, window, pool), events in grouped.items():
            if owner != wallet:
                continue
            counts.update(e["event_type"] for e in events)
            info = metadata.get(pool)
            observations.append({"window": window, "pool": pool, "events": len(events),
                                 "native_counts": dict(Counter(e["event_type"] for e in events)),
                                 "base_mint": info.get("base_mint") if info else None,
                                 "quote_mint": info.get("quote_mint") if info else None,
                                 "current_creator_match": wallet in (info.get("creator"), info.get("coin_creator")) if info else None})
            if info:
                oriented, _ = orient_events(pool_events[(window, pool)], {pool: info})
                if oriented and oriented[0].get("quote_mint") == WSOL:
                    cases.extend({"window": window, "pool": pool, **case} for case in compare_exits(oriented, wallet))
        result["wallets"][wallet] = {"native_events": sum(counts.values()), "native_counts": dict(counts),
                                      "observations": observations, "exploratory_cases": cases}
    result["code_sha256"] = {name: sha(Path("tools/p0_pumpswap") / name)
                             for name in ("wallet_observation.py", "harness.py", "accumulation_harness.py")}
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("não sobrescrever evidência existente")
    result = run()
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps(result["wallets"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
