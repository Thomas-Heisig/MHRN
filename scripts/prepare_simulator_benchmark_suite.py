#!/usr/bin/env python3
"""Prepare and validate the frozen early MHRN simulator benchmark suite."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.acceleration.cuda.recurrent.state import stable_digest

MANIFEST = (
    ROOT / "research/verification/simulator_benchmarks/early_suite_v1.json"
)
MANIFEST_DIGEST = "056016b70afe030fac70f7fd74c1bfc05b91c876ac0af2dbc907dbd104202b2f"
REQUIRED_WORKLOADS = (
    "point_neuron",
    "fixed_delay_recurrent_edge",
    "bounded_recurrent",
    "sparse_scaling",
    "bounded_plastic_network",
)


def manifest_digest(path: Path = MANIFEST) -> str:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("benchmark suite manifest must be a JSON object")
    return stable_digest(manifest)


def load_manifest(path: Path = MANIFEST) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("benchmark suite manifest must be a JSON object")
    if manifest_digest(path) != MANIFEST_DIGEST:
        raise ValueError("early benchmark suite manifest does not match the locked digest")
    if manifest.get("scientific_evidence") is not False:
        raise ValueError("early benchmark suite must not declare scientific evidence")
    if manifest.get("automatic_evidence_promotion") is not False:
        raise ValueError("early benchmark suite must not enable evidence promotion")
    workloads = manifest.get("workloads")
    if not isinstance(workloads, dict):
        raise ValueError("benchmark suite is missing workloads")
    missing = [name for name in REQUIRED_WORKLOADS if name not in workloads]
    if missing:
        raise ValueError(
            "benchmark suite is missing workloads: " + ", ".join(missing)
        )
    for name, workload in workloads.items():
        if not isinstance(workload, dict):
            raise ValueError(f"workload {name} must be a JSON object")
        if workload.get("adapter"):
            adapter = ROOT / str(workload["adapter"])
            if not adapter.is_file():
                raise ValueError(f"workload {name} adapter is missing: {adapter}")
        if not workload.get("required_metrics"):
            raise ValueError(f"workload {name} has no required metrics")
    return manifest


def prepare_report(path: Path = MANIFEST) -> dict[str, Any]:
    manifest = load_manifest(path)
    return {
        "classification": "ENGINEERING_PREPARATION",
        "suite_id": manifest["suite_id"],
        "manifest_sha256": manifest_digest(path),
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "workload_count": len(manifest["workloads"]),
        "workloads": {
            name: {
                "status": workload["status"],
                "adapter": workload["adapter"],
                "required_metrics": workload["required_metrics"],
            }
            for name, workload in manifest["workloads"].items()
        },
        "global_mapping": manifest["global_mapping"],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "source_files": [
            "scripts/prepare_simulator_benchmark_suite.py",
            "research/verification/simulator_benchmarks/early_suite_v1.json",
        ],
        "source_sha256": {
            relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            for relative in (
                "scripts/prepare_simulator_benchmark_suite.py",
                "research/verification/simulator_benchmarks/early_suite_v1.json",
            )
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = prepare_report(args.manifest)
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
