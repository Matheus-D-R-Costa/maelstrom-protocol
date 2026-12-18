"""Scheduled short-window micro-flow campaign for Maelstrom Phase 0."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def build_plan(start: datetime, windows: int, interval_seconds: int) -> list[datetime]:
    return [start + timedelta(seconds=i * interval_seconds) for i in range(windows)]


def sleep_until(target: datetime) -> None:
    delay = (target - datetime.now(timezone.utc)).total_seconds()
    if delay > 0:
        time.sleep(delay)


def sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(path: Path, manifest: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--windows", type=int, default=12)
    parser.add_argument("--interval-seconds", type=int, default=3600)
    parser.add_argument("--duration-seconds", type=int, default=60)
    parser.add_argument("--max-events", type=int, default=100_000)
    parser.add_argument("--start-at", help="ISO UTC opcional; padrão agora")
    args = parser.parse_args(argv)
    start = (
        datetime.fromisoformat(args.start_at).astimezone(timezone.utc)
        if args.start_at else datetime.now(timezone.utc).replace(microsecond=0)
    )
    plan = build_plan(start, args.windows, args.interval_seconds)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = args.out_dir / "manifest.json"
    root = Path.cwd()
    manifest = {
        "campaign": "microflow-2026-12-08",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "start_utc": start.isoformat(),
        "windows_planned": args.windows,
        "interval_seconds": args.interval_seconds,
        "duration_seconds": args.duration_seconds,
        "cwd": str(root),
        "code_sha256": {
            name: sha256(root / "tools/p0_pumpswap" / name)
            for name in ("probe.py", "harness.py")
        },
        "policy": "read-only; one 60s window per hour; no block coverage; no enrichment; no capital",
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
    log_path = args.out_dir / "campaign.log"
    for index, target in enumerate(plan, 1):
        sleep_until(target)
        entry = manifest["windows"][index - 1]
        entry["actual_start_utc"] = datetime.now(timezone.utc).isoformat()
        entry["status"] = "collecting"
        write_manifest(manifest_path, manifest)
        command = [
            sys.executable, "-B", "-m", "tools.p0_pumpswap.probe",
            "--duration", str(args.duration_seconds),
            "--enrich-sample", "0",
            "--skip-block-coverage",
            "--skip-block-subscribe-probe",
            "--events-gzip-out", entry["events_path"],
            "--max-events", str(args.max_events),
            "--omit-events",
            "--out", entry["result_path"],
        ]
        started = time.monotonic()
        try:
            completed = subprocess.run(
                command, cwd=root, capture_output=True, text=True,
                timeout=args.duration_seconds + 120,
            )
            entry["exit_code"] = completed.returncode
            entry["stdout_tail"] = completed.stdout[-1000:]
            entry["stderr_tail"] = completed.stderr[-1000:]
        except Exception as exc:
            entry["error"] = f"{type(exc).__name__}: {exc}"
        entry["actual_end_utc"] = datetime.now(timezone.utc).isoformat()
        entry["elapsed_seconds"] = round(time.monotonic() - started, 3)
        entry["status"] = "done" if entry.get("exit_code") == 0 else "failed"
        if entry.get("events_path") and Path(entry["events_path"]).exists():
            entry["events_created"] = Path(entry["events_path"]).stat().st_size
        write_manifest(manifest_path, manifest)
        with log_path.open("a", encoding="utf-8") as log:
            log.write(json.dumps({
                "window": index, "status": entry["status"],
                "start": entry.get("actual_start_utc"), "end": entry.get("actual_end_utc"),
                "events_created": entry.get("events_created"), "error": entry.get("error"),
            }, ensure_ascii=False) + "\n")
    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
    write_manifest(manifest_path, manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
