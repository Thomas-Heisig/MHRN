#!/usr/bin/env python3
"""Run one explicitly selected early-suite sparse engineering tier, never DATA/EVID."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import psutil

from scripts.benchmark_ladder import run_tier
from scripts.benchmark_plastic_network import estimate_peak_bytes
from scripts.prepare_simulator_benchmark_suite import (
    MANIFEST,
    load_manifest,
    prepare_report,
)

RESERVE_BYTES = 2 * 1024**3


def run_sparse_tier(
    tier: int, *, memory_budget_bytes: int, execute: bool = False
) -> dict[str, Any]:
    """Default to preflight; reject nonmanifest tiers and unsafe host allocation."""
    preparation = prepare_report(MANIFEST)
    spec = load_manifest(MANIFEST)["workloads"]["sparse_scaling"]
    if (
        type(tier) is not int
        or tier not in spec["tiers"]
        or tier > spec["parameters"]["large_tier_safety_limit"]
    ):
        raise ValueError("tier is not an allowed locked sparse configuration")
    if type(memory_budget_bytes) is not int or memory_budget_bytes <= 0:
        raise ValueError("memory budget must be a positive number of bytes")
    edges_per_neuron = spec["parameters"]["connections_per_neuron"]
    max_edges = tier * edges_per_neuron
    # Existing conservative plastic object-graph estimate, with an explicit 25% margin.
    estimated = math.ceil(estimate_peak_bytes(tier, max_edges) * 1.25)
    available = int(psutil.virtual_memory().available)
    safe = estimated <= memory_budget_bytes and estimated + RESERVE_BYTES <= available
    report: dict[str, Any] = {
        "classification": (
            "ENGINEERING_VERIFICATION"
            if execute and safe
            else "ENGINEERING_PREPARATION"
        ),
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "manifest_sha256": preparation["manifest_sha256"],
        "tier": tier,
        "max_edges": max_edges,
        "requested_ticks": spec["ticks"],
        "seed": spec["seed"],
        "memory": {
            "available_bytes_before": available,
            "estimated_bytes_with_margin": estimated,
            "budget_bytes": memory_budget_bytes,
            "reserve_bytes": RESERVE_BYTES,
            "preflight_passed": safe,
            "estimate_is_not_hard_limit": True,
        },
        "status": "blocked_preflight" if not safe else "prepared_not_executed",
        "passed": None,
        "data": None,
        "provenance": {
            "source_sha256": {
                **preparation["source_sha256"],
                "scripts/run_sparse_simulator_benchmark.py": hashlib.sha256(
                    Path(__file__).read_bytes()
                ).hexdigest(),
            },
            "python": preparation["python"],
            "platform": preparation["platform"],
        },
        "limitations": [
            "One sparse tier only; no matched framework or scientific result.",
            "Memory estimate and tracemalloc are not operating system RSS or a hard allocation cap.",
        ],
    }
    if not safe or not execute:
        return report
    try:
        result = run_tier(tier, spec["ticks"], spec["seed"], edges_per_neuron)
        missing = set(spec["required_metrics"]) - result.keys()
        if missing:
            raise ValueError(f"missing declared metrics: {sorted(missing)}")

        def nonnegative(value: object) -> bool:
            return (
                type(value) in (float, int)
                and isinstance(value, (int, float))
                and math.isfinite(value)
                and value >= 0
            )

        checks = {
            "dimensions_match": result["neurons"] == tier
            and result["ticks"] == spec["ticks"]
            and type(result["synapses"]) is int
            and 0 < result["synapses"] <= max_edges,
            "finite_phases": all(
                nonnegative(result[key])
                for key in (
                    "build_seconds",
                    "initialization_seconds",
                    "simulation_only_seconds",
                    "python_peak_memory_bytes",
                    "neurons_per_second",
                    "synapses_per_second",
                )
            ),
            "scope": result["semantic_parity"] == "not_applicable_scaling_workload"
            and result["codegen_seconds"] is None,
        }
        report.update(
            status="completed" if all(checks.values()) else "failed",
            passed=all(checks.values()),
            data=result,
            checks=checks,
        )
    except (MemoryError, OSError, ValueError, RuntimeError) as exc:
        report.update(
            status="failed",
            passed=False,
            failure={"type": type(exc).__name__, "message": str(exc)},
        )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tier", type=int, required=True)
    parser.add_argument("--memory-budget-mib", type=int, default=2048)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Explicitly execute only the selected preflighted tier.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New report path; never overwrite existing receipts.",
    )
    args = parser.parse_args()
    if args.output.exists():
        parser.error("report path already exists")
    report = run_sparse_tier(
        args.tier,
        memory_budget_bytes=args.memory_budget_mib * 1024**2,
        execute=args.execute,
    )
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    return 0 if report["status"] in {"prepared_not_executed", "completed"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
