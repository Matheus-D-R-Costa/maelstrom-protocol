"""Summarize existing P0 transaction-fee samples offline, without RPC calls."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path


def summarize_samples(documents: list[dict]) -> dict:
    seen: dict[str, dict] = {}
    unavailable = excluded = 0
    for document in documents:
        for row in (document.get("enrichment") or {}).get("samples") or []:
            fee = row.get("fee")
            if row.get("null") is True or fee is None:
                unavailable += 1
                continue
            if not isinstance(fee, int) or isinstance(fee, bool) or fee < 0:
                raise ValueError("meta.fee deve ser um inteiro não negativo em lamports")
            count = row.get("program_instruction_count")
            if not row.get("signature") or "err" not in row or not isinstance(count, int) or count < 1:
                excluded += 1
                continue
            record = {key: row.get(key) for key in ("signature", "slot", "fee", "err", "program_instruction_count")}
            previous = seen.get(record["signature"])
            if previous is not None and previous != record:
                raise ValueError("amostras conflitantes para a mesma assinatura")
            seen[record["signature"]] = record

    def stats(rows: list[dict]) -> dict:
        values = sorted(r["fee"] for r in rows)
        return {"transactions": len(values), "min_lamports": min(values) if values else None,
                "median_lamports": statistics.median(values) if values else None,
                "max_lamports": max(values) if values else None}

    success = [row for row in seen.values() if row["err"] is None]
    failed = [row for row in seen.values() if row["err"] is not None]
    return {
        "scope": "meta.fee de transações amostradas; não custo garantido do bot",
        "unit": "lamports_per_transaction", "lamports_per_sol": 1_000_000_000,
        "successful_transactions": stats(success), "failed_transactions": stats(failed),
        "unavailable_rows": unavailable, "excluded_rows": excluded,
        "samples": list(seen.values()),
        "limitations": [
            "meta.fee inclui base/prioridade; não somar prioridade novamente",
            "tips/transferências Jito, rent e taxas DEX não são cobertos por meta.fee",
            "uma transação pode conter várias instruções/swaps; não é taxa por trade",
            "amostra pequena, antiga e sujeita a viés de disponibilidade e seleção",
            "não há pares compra/venda reconciliados; não inferir round trip nem probabilidade de inclusão",
            "dados indisponíveis não foram convertidos em custo zero",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = summarize_samples([json.loads(path.read_text()) for path in args.input])
    result["code_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result["sources"] = [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in args.input]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("samples", "sources", "limitations")}, indent=2))


if __name__ == "__main__":
    main()
