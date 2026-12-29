#!/usr/bin/env python3
"""Fail-closed task-matched NEST/Lava benchmark preparation and runner."""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class FrameworkAvailability:
    name: str
    installed: bool
    version: str | None
    import_name: str


def _version(import_name: str) -> str | None:
    spec = importlib.util.find_spec(import_name)
    if spec is None:
        return None
    try:
        module = __import__(import_name)
        version = getattr(module, "__version__", None)
        return str(version) if version is not None else "installed"
    except Exception:
        return "installed_import_failed"


def available_frameworks() -> dict[str, FrameworkAvailability]:
    return {
        "nest": FrameworkAvailability(
            "NEST",
            importlib.util.find_spec("nest") is not None,
            _version("nest"),
            "nest",
        ),
        "lava": FrameworkAvailability(
            "Lava",
            importlib.util.find_spec("lava") is not None,
            _version("lava"),
            "lava",
        ),
    }


def _git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def build_report(
    *, neurons: int, synapses: int, ticks: int, seed: int
) -> dict[str, Any]:
    if neurons < 2 or synapses < 1 or ticks < 1:
        raise ValueError("benchmark dimensions must be positive")
    frameworks = available_frameworks()
    return {
        "schema_version": 1,
        "benchmark": "task_matched_external_snn_long_horizon",
        "status": "PREPARED_RUNTIME_DEPENDENCY_BLOCKED",
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "git_commit": _git_commit(),
        "task": {
            "neurons": neurons,
            "synapses": synapses,
            "ticks": ticks,
            "seed": seed,
            "matched_controls": [
                "same neuron count",
                "same synapse count",
                "same edge weight/delay/seed",
                "same input trace",
                "same dt and tick horizon",
                "same learning-off/noise/holdout partition",
            ],
            "primary_metrics": [
                "task success",
                "wall time",
                "memory peak",
                "synapse candidate visits",
                "deterministic output digest",
                "long-horizon retention",
            ],
        },
        "frameworks": {
            name: {
                "name": item.name,
                "installed": item.installed,
                "version": item.version,
                "import_name": item.import_name,
                "execution_status": (
                    "available" if item.installed else "dependency_missing"
                ),
            }
            for name, item in frameworks.items()
        },
        "execution_result": "not_executed",
        "claim_boundary": "This package prepares matched external-simulator benchmarks. Missing NEST/Lava or a missing native task adapter is a dependency gap, not a numerical or scientific result.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--neurons", type=int, default=10000)
    parser.add_argument("--synapses", type=int, default=100000)
    parser.add_argument("--ticks", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = build_report(
            neurons=args.neurons,
            synapses=args.synapses,
            ticks=args.ticks,
            seed=args.seed,
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    payload = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
