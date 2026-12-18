"""Scheduled 12-window accumulation campaign with a technical gate."""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from tools.p0_pumpswap.campaign_runner import build_plan, sha256, sleep_until, write_manifest


def technical_gate(result: dict) -> tuple[bool, str | None]:
    if result.get("gap_measurement") != "subscription_interval_complement_v2":
        return False, "medição legada de gaps não valida disponibilidade"
    if not result.get("connected_segments"):
        return False, "nenhum segmento conectado"
    try:
        gap_fraction = float(result["gap_fraction"])
        max_gap = float(result["max_gap_seconds"])
        silence = float(result["max_delivery_silence_seconds"])
    except (KeyError, ValueError, TypeError):
        return False, "telemetria incompleta ou inválida"
    if not all(math.isfinite(v) and v >= 0 for v in (gap_fraction, max_gap, silence)) or gap_fraction > 1:
        return False, "telemetria fora do domínio"
    if gap_fraction > 0.05:
        return False, f"gap_fraction={gap_fraction:.3f} > 0.05"
    if max_gap > 15:
        return False, f"max_gap_seconds={max_gap:.1f} > 15"
    if silence > 15:
        return False, f"delivery_silence={silence:.1f} > 15; cobertura incerta"
    output = result.get("event_output") or {}
    if output.get("error") or output.get("truncated") or not output.get("records"):
        return False, "arquivo de eventos vazio, truncado ou com erro"
    return True, None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--start-at", required=True, help="ISO UTC do primeiro window")
    parser.add_argument("--technical-result", type=Path, required=True)
    parser.add_argument("--windows", type=int, default=12)
    parser.add_argument("--interval-seconds", type=int, default=6 * 3600)
    parser.add_argument("--duration-seconds", type=int, default=1200)
    parser.add_argument("--max-events", type=int, default=2_000_000)
    args = parser.parse_args(argv)
    technical = json.loads(args.technical_result.read_text())
    ok, reason = technical_gate(technical)
    if not ok:
        print(f"gate técnico falhou: {reason}", file=sys.stderr)
        return 2
    start = datetime.fromisoformat(args.start_at).astimezone(timezone.utc)
    plan = build_plan(start, args.windows, args.interval_seconds)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    root = Path.cwd()
    pre_reg = root / "maelstrom-docs/plans/2026-12-09-accumulation-campaign.md"
    manifest_path = args.out_dir / "manifest.json"
    manifest = {
        "campaign": "accumulation-minutes-2026-12-09",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "start_utc": start.isoformat(),
        "windows_planned": args.windows,
        "interval_seconds": args.interval_seconds,
        "duration_seconds": args.duration_seconds,
        "technical_gate": {"result": str(args.technical_result), "passed": True},
        "pre_registration": str(pre_reg),
        "pre_registration_sha256": sha256(pre_reg),
        "code_sha256": {
            name: sha256(root / "tools/p0_pumpswap" / name)
            for name in ("long_probe.py", "accumulation_harness.py", "accumulation_campaign.py", "probe.py")
        },
        "policy": "read-only; 20min windows; 6h interval; no capital; no block coverage; no enrichment",
        "windows": [
            {
                "window": i + 1,
                "scheduled_utc": target.isoformat(),
                "status": "pending",
                "events_path": str(args.out_dir / f"w{i+1:02d}-events.jsonl.gz"),
                "result_path": str(args.out_dir / f"w{i+1:02d}-result.json"),
            }
            for i, target in enumerate(plan)
        ],
    }
    write_manifest(manifest_path, manifest)
    invalid = 0
    for index, target in enumerate(plan, 1):
        sleep_until(target)
        entry = manifest["windows"][index - 1]
        entry["actual_start_utc"] = datetime.now(timezone.utc).isoformat()
        entry["status"] = "collecting"
        write_manifest(manifest_path, manifest)
        command = [
            sys.executable, "-B", "-m", "tools.p0_pumpswap.long_probe",
            "--duration", str(args.duration_seconds),
            "--events-gzip-out", entry["events_path"],
            "--out", entry["result_path"],
            "--max-events", str(args.max_events),
        ]
        started = time.monotonic()
        try:
            completed = subprocess.run(command, cwd=root, capture_output=True, text=True,
                                       timeout=args.duration_seconds + 180)
            entry["exit_code"] = completed.returncode
            entry["stderr_tail"] = completed.stderr[-1000:]
        except Exception as exc:
            entry["error"] = f"{type(exc).__name__}: {exc}"
        entry["elapsed_seconds"] = round(time.monotonic() - started, 3)
        entry["actual_end_utc"] = datetime.now(timezone.utc).isoformat()
        if entry.get("exit_code") == 0:
            try:
                result = json.loads(Path(entry["result_path"]).read_text())
                entry["gap_fraction"] = result.get("gap_fraction")
                entry["max_gap_seconds"] = result.get("max_gap_seconds")
                entry["event_output"] = result.get("event_output")
                valid, reason = technical_gate(result)
                entry["valid"] = valid
                entry["invalid_reason"] = reason
                if not valid:
                    invalid += 1
                entry["status"] = "done" if valid else "invalid"
            except Exception as exc:
                entry["valid"] = False
                entry["error"] = f"{type(exc).__name__}: {exc}"
                entry["status"] = "failed"
                invalid += 1
        else:
            entry["valid"] = False
            entry["status"] = "failed"
            invalid += 1
        write_manifest(manifest_path, manifest)
        if invalid >= 3:
            manifest["stopped_early"] = f"3 janelas inválidas ({invalid})"
            write_manifest(manifest_path, manifest)
            break
    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
    write_manifest(manifest_path, manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
