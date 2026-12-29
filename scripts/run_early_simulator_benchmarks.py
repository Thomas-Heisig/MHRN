#!/usr/bin/env python3
"""Run one small, locked early-suite workload as engineering verification."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

from scripts.benchmark_ladder import run_tier
from scripts.benchmark_plastic_network import run_benchmark
from scripts.prepare_simulator_benchmark_suite import (
    MANIFEST,
    load_manifest,
    prepare_report,
)

ROOT = Path(__file__).resolve().parents[1]
RUNNABLE_WORKLOADS = (
    "bounded_recurrent",
    "bounded_plastic_network",
    "bounded_plastic_network_learning_on",
)


def _finite_nonnegative(value: object) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
        and value >= 0
    )


def _recurrent_checks(spec: dict[str, Any], result: dict[str, Any]) -> dict[str, bool]:
    return {
        "dimensions_match": (
            result["neurons"] == spec["neurons"]
            and result["synapses"] == spec["expected_synapses"]
            and result["ticks"] == spec["ticks"]
            and result["connections_per_neuron_requested"]
            == spec["parameters"]["connections_per_neuron"]
        ),
        "timing_and_memory_valid": all(
            _finite_nonnegative(result[field])
            for field in (
                "build_seconds",
                "initialization_seconds",
                "simulation_only_seconds",
                "python_peak_memory_bytes",
            )
        ),
        "scope_is_scaling_not_parity": (
            result["semantic_parity"] == "not_applicable_scaling_workload"
            and result["codegen_seconds"] is None
        ),
    }


def _plastic_checks(spec: dict[str, Any], result: dict[str, Any]) -> dict[str, bool]:
    params = spec["parameters"]
    stats = result["learning_stats"]
    drift = result["maximum_absolute_weight_drift"]
    if params["plasticity_mode"] == "off":
        learning_matches_mode = (
            stats["updates"] == 0
            and stats["stdp_weight_updates"] == 0
            and stats["reward_weight_updates"] == 0
            and drift == 0.0
        )
    else:
        learning_matches_mode = (
            stats["updates"] > 0
            and stats["stdp_weight_updates"] > 0
            and stats["reward_weight_updates"] > 0
            and _finite_nonnegative(drift)
            and drift > 0.0
        )
    return {
        "dimensions_and_settings_match": (
            result["neurons"] == spec["neurons"]
            and result["synapses"] == spec["synapses"]
            and result["epochs"] == spec["epochs"]
            and result["seed"] == spec["seed"]
            and result["plasticity_mode"] == params["plasticity_mode"]
            and result["activity_profile"] == params["activity_profile"]
            and result["memory_budget_bytes"] == params["memory_budget_bytes"]
            and result["workload"]["connection_delay_ticks"] == params["delay_ticks"]
        ),
        "learning_matches_mode": learning_matches_mode,
        "numeric_stability": (
            result["numeric_stability_passed"] is True
            and result["final_weights_finite"] is True
            and result["final_out_of_bounds_weights"] == 0
        ),
        "functional_stability": (
            result["functional_activity_passed"] is True
            and result["stability_invariants_passed"] is True
        ),
        "scope_is_engineering": result["scientific_evidence"] is False,
    }


def run_workload(name: str, manifest_path: Path = MANIFEST) -> dict[str, Any]:
    """Run only the explicitly selected bounded workload with locked parameters."""
    if name not in RUNNABLE_WORKLOADS:
        raise ValueError(f"workload is not available for bounded execution: {name}")
    preparation = prepare_report(manifest_path)
    manifest = load_manifest(manifest_path)
    spec = manifest["workloads"][name]
    params = spec["parameters"]
    if name == "bounded_recurrent":
        result = run_tier(
            spec["neurons"],
            spec["ticks"],
            spec["seed"],
            params["connections_per_neuron"],
        )
    else:
        result = run_benchmark(
            neuron_count=spec["neurons"],
            synapse_count=spec["synapses"],
            epochs=spec["epochs"],
            seed=spec["seed"],
            plasticity_mode=params["plasticity_mode"],
            activity_profile=params["activity_profile"],
            memory_budget_bytes=params["memory_budget_bytes"],
            stability_interval=params["stability_interval"],
        )
    missing = set(spec["required_metrics"]) - result.keys()
    if missing:
        raise ValueError(
            f"workload result is missing required metrics: {sorted(missing)}"
        )
    checks = (
        _recurrent_checks(spec, result)
        if name == "bounded_recurrent"
        else _plastic_checks(spec, result)
    )
    sources = dict(preparation["source_sha256"])
    sources["scripts/run_early_simulator_benchmarks.py"] = hashlib.sha256(
        Path(__file__).read_bytes()
    ).hexdigest()
    return {
        "schema_version": 1,
        "classification": "ENGINEERING_VERIFICATION",
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "suite_id": manifest["suite_id"],
        "manifest_sha256": preparation["manifest_sha256"],
        "workload": name,
        "workload_specification": spec,
        "checks": checks,
        "passed": all(checks.values()),
        "result": result,
        "provenance": {
            "python": preparation["python"],
            "platform": preparation["platform"],
            "source_sha256": sources,
        },
        "limitations": [
            "Engineering verification only; not preregistered DATA or EVID.",
            "No matched Brian 2 comparison or framework speed claim.",
            "The recurrent scaling adapter does not validate state trajectories.",
            "Selected source hashes are not a complete clean-source freeze.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workload", required=True, choices=RUNNABLE_WORKLOADS)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    try:
        report = run_workload(args.workload, args.manifest)
        payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(payload)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
