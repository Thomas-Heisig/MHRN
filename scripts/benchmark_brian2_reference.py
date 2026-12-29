#!/usr/bin/env python3
"""Run two locked engineering fixtures through existing Stage-1 reference probes."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import platform
import time
from pathlib import Path
from typing import Any

from src.acceleration.cuda.recurrent.state import stable_digest
from src.verification.parity import exact_spike_parity, state_vector_parity

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research/verification/simulator_benchmarks/stage1_reference_v1.json"
MANIFEST_DIGEST = "15e95d2f72d47caccfe73d03a185614741d391e8614d044705e5db9db7707aad"
STATE_FIELDS = ("v", "u", "threshold_adaptation", "firing_rate_estimate")
SOURCES = (
    "scripts/benchmark_brian2_reference.py",
    "scripts/run_stage1_reference_integrator_calibration.py",
    "scripts/run_stage1_reference_synapse_calibration.py",
    "reference/stage1_topology_brian2/integrator_probe.py",
    "reference/stage1_topology_brian2/synapse_probe.py",
    "src/core/network.py",
    "src/core/neuron.py",
    "src/core/neuron_models.py",
    "src/core/synapse.py",
)


def load_manifest(path: Path = MANIFEST) -> dict[str, Any]:
    """Reject any changed fixture, including changes accompanied by a new hash."""
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or stable_digest(manifest) != MANIFEST_DIGEST:
        raise ValueError(
            "engineering fixture manifest does not match the locked digest"
        )
    return manifest


def verify_locked_sources(manifest: dict[str, Any], root: Path = ROOT) -> None:
    """Reject drift in the selected fixture implementations before execution."""
    for path, expected in manifest["source_sha256"].items():
        content = (root / path).read_text(encoding="utf-8").encode("utf-8")
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"locked fixture source changed: {path}")


def compare_single(
    native: list[dict[str, Any]], reference: list[dict[str, Any]], tolerance: float
) -> dict[str, Any]:
    """Compare every declared tick and state; empty or truncated runs fail closed."""
    if len(native) != 8 or len(reference) != 8:
        raise ValueError("single-neuron fixture must contain exactly eight ticks")
    native_spikes = [i for i, row in enumerate(native) if row["spiked"]]
    reference_spikes = [i for i, row in enumerate(reference) if row["spiked"]]
    d1 = exact_spike_parity(native_spikes, reference_spikes)
    d2 = {
        field: state_vector_parity(
            [row[field] for row in native],
            [row[field] for row in reference],
            tolerance=tolerance,
        )
        for field in STATE_FIELDS
    }
    return {
        "passed": d1.passed and all(result.passed for result in d2.values()),
        "spikes": d1.to_mapping(),
        "state": {field: result.to_mapping() for field, result in d2.items()},
    }


def compare_delay(
    native: list[dict[str, Any]], reference: list[dict[str, Any]], tolerance: float
) -> dict[str, Any]:
    """Compare both spike streams, target state and delayed event delivery."""
    if len(native) != 3 or len(reference) != 3:
        raise ValueError("fixed-delay fixture must contain exactly three ticks")
    if any(row["tick"] != tick for tick, row in enumerate(native)) or any(
        row["tick"] != tick for tick, row in enumerate(reference)
    ):
        raise ValueError("fixed-delay fixture ticks must be consecutive")
    native_events = [
        (tick, name)
        for tick, row in enumerate(native)
        for name in ("source", "target")
        if row[f"{name}_spiked"]
    ]
    reference_events = [
        (tick, name)
        for tick, row in enumerate(reference)
        for name in ("source", "target")
        if row[name]["spiked"]
    ]
    d1 = exact_spike_parity(native_events, reference_events)
    d2 = {
        field: state_vector_parity(
            [row[f"target_{field}"] for row in native],
            [row["target"][field] for row in reference],
            tolerance=tolerance,
        )
        for field in STATE_FIELDS
    }
    native_deliveries = [row["delivered_events"] for row in native]
    reference_deliveries = [row["delivered_events"] for row in reference]
    delivery_pass = native_deliveries == reference_deliveries == [0, 1, 0]
    reference_currents = [row["target_synaptic_current"] for row in reference]
    current_pass = all(
        math.isclose(current, expected, rel_tol=0.0, abs_tol=tolerance)
        for current, expected in zip(reference_currents, (0.0, 55.0, 0.0))
    )
    return {
        "passed": (
            d1.passed
            and delivery_pass
            and current_pass
            and all(r.passed for r in d2.values())
        ),
        "spikes": d1.to_mapping(),
        "state": {field: result.to_mapping() for field, result in d2.items()},
        "delivery_passed": delivery_pass,
        "reference_current_passed": current_pass,
        "reference_target_synaptic_current": reference_currents,
        "native_deliveries": native_deliveries,
        "reference_deliveries": reference_deliveries,
    }


def run_benchmark(manifest_path: Path = MANIFEST) -> dict[str, Any]:
    """Run bounded engineering checks, never a preregistered research campaign."""
    manifest = load_manifest(manifest_path)
    verify_locked_sources(manifest)
    try:
        brian = importlib.import_module("brian2")
    except ImportError as exc:
        raise RuntimeError("Brian2 2.10.1 is required for this fixture") from exc
    if brian.__version__ != manifest["framework"]["version"]:
        raise RuntimeError("Brian2 version does not match the locked fixture")

    from reference.stage1_topology_brian2.integrator_probe import run_trajectory
    from reference.stage1_topology_brian2.synapse_probe import (
        run_two_neuron_delay_probe,
    )
    from scripts.run_stage1_reference_integrator_calibration import run_mhrn_trajectory
    from scripts.run_stage1_reference_synapse_calibration import run_mhrn

    tolerance = manifest["parity"]["absolute_tolerance"]
    started = time.perf_counter()
    native_single = run_mhrn_trajectory(manifest["cases"]["single_neuron"]["currents"])
    native_delay = run_mhrn()
    native_seconds = time.perf_counter() - started
    started = time.perf_counter()
    reference_single = [
        row.to_dict()
        for row in run_trajectory(manifest["cases"]["single_neuron"]["currents"])
    ]
    reference_delay = [row.to_dict() for row in run_two_neuron_delay_probe()]
    brian_seconds = time.perf_counter() - started
    single = compare_single(native_single, reference_single, tolerance)
    delay = compare_delay(native_delay, reference_delay, tolerance)
    return {
        "classification": "ENGINEERING_VERIFICATION",
        "manifest_sha256": MANIFEST_DIGEST,
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "passed": single["passed"] and delay["passed"],
        "cases": {"single_neuron": single, "fixed_delay": delay},
        "timing": {
            "native_total_seconds": native_seconds,
            "brian_total_seconds": brian_seconds,
            "scope": "Each total includes setup and simulation; Brian includes code generation.",
            "build_codegen_seconds": None,
            "initialization_seconds": None,
            "simulation_only_seconds": None,
            "memory_peak_bytes": None,
        },
        "provenance": {
            "python": platform.python_version(),
            "brian2": brian.__version__,
            "source_sha256": {
                path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                for path in SOURCES
            },
        },
        "limitations": [
            "Host-managed integer delay is not a Brian2 Synapses benchmark.",
            "No speedup, whole-framework, biological or independent-replication claim.",
            "Build, initialization, simulation and memory are not separately measured.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    report = run_benchmark(args.manifest)
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
