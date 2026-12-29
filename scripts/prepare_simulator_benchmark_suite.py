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

from scripts.benchmark_brian2_reference import (  # noqa: E402
    MANIFEST_DIGEST as FIXTURE_DIGEST,
)
from scripts.benchmark_brian2_reference import (  # noqa: E402
    load_manifest as load_fixture,
)
from scripts.benchmark_brian2_reference import (  # noqa: E402
    verify_locked_sources,
)
from src.acceleration.cuda.recurrent.state import stable_digest  # noqa: E402

MANIFEST = ROOT / "research/verification/simulator_benchmarks/early_suite_v1.json"
MANIFEST_DIGEST = "0e892d3f60e96c3589527500664acff4d5a36a089f10a35642e2cbd8e2c5f2df"
REQUIRED_WORKLOADS = (
    "point_neuron",
    "fixed_delay_recurrent_edge",
    "bounded_recurrent",
    "sparse_scaling",
    "bounded_plastic_network",
    "bounded_plastic_network_learning_on",
    "bounded_plastic_network_learning_on",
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
    if stable_digest(manifest) != MANIFEST_DIGEST:
        raise ValueError(
            "early benchmark suite manifest does not match the locked digest"
        )
    if manifest.get("scientific_evidence") is not False:
        raise ValueError("early benchmark suite must not declare scientific evidence")
    if manifest.get("automatic_evidence_promotion") is not False:
        raise ValueError("early benchmark suite must not enable evidence promotion")
    workloads = manifest.get("workloads")
    if not isinstance(workloads, dict):
        raise ValueError("benchmark suite is missing workloads")
    missing = [name for name in REQUIRED_WORKLOADS if name not in workloads]
    if missing:
        raise ValueError("benchmark suite is missing workloads: " + ", ".join(missing))
    for name, workload in workloads.items():
        if not isinstance(workload, dict):
            raise ValueError(f"workload {name} must be a JSON object")
        for field in ("adapter", "reference"):
            if workload.get(field):
                source = ROOT / str(workload[field])
                if not source.is_file():
                    raise ValueError(f"workload {name} {field} is missing: {source}")
        if not workload.get("required_metrics"):
            raise ValueError(f"workload {name} has no required metrics")
    return manifest


def validate_fixture_mapping(manifest: dict[str, Any], fixture: dict[str, Any]) -> None:
    """Keep the suite descriptor bound to the executable Stage-1 fixture."""
    point = manifest["workloads"]["point_neuron"]
    edge = manifest["workloads"]["fixed_delay_recurrent_edge"]
    if (
        manifest["stage1_fixture_sha256"] != FIXTURE_DIGEST
        or manifest["global_mapping"]["dt_ms"] != fixture["translation"]["dt_ms"]
        or manifest["global_mapping"]["brian2_version"]
        != fixture["framework"]["version"]
        or point["ticks"] != len(fixture["cases"]["single_neuron"]["currents"])
        or point["parameters"]["currents"]
        != fixture["cases"]["single_neuron"]["currents"]
        or point["parameters"]["initial_v"] != fixture["model"]["initial_v"]
        or point["parameters"]["initial_u"] != fixture["model"]["initial_u"]
        or edge["neurons"] != fixture["cases"]["fixed_delay"]["neurons"]
        or edge["ticks"] != fixture["cases"]["fixed_delay"]["ticks"]
        or edge["parameters"]
        != {
            key: fixture["cases"]["fixed_delay"][key]
            for key in ("source_current_tick_0", "weight", "delay_ticks")
        }
    ):
        raise ValueError("suite and Stage-1 fixture mappings do not match")


def prepare_report(path: Path = MANIFEST) -> dict[str, Any]:
    manifest = load_manifest(path)
    fixture = load_fixture()
    verify_locked_sources(fixture)
    validate_fixture_mapping(manifest, fixture)
    try:
        manifest_label = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        manifest_label = str(path.resolve())
    source_paths = {
        "scripts/prepare_simulator_benchmark_suite.py",
        *(workload["adapter"] for workload in manifest["workloads"].values()),
        *(
            workload["reference"]
            for workload in manifest["workloads"].values()
            if workload.get("reference")
        ),
    }
    sources = {
        relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        for relative in sorted(source_paths)
    }
    sources[manifest_label] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {
        "classification": "ENGINEERING_PREPARATION",
        "suite_id": manifest["suite_id"],
        "manifest_sha256": stable_digest(manifest),
        "manifest_file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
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
        "source_files": list(sources),
        "source_sha256": sources,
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
