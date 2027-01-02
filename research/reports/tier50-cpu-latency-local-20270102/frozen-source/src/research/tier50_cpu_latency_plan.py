"""Prospective bounded CPU reference deadline benchmark, not learning or EVID."""

from __future__ import annotations

import math
from statistics import mean, median
from typing import Any

SCHEMA = "MHRN_TIER50_CPU_REFERENCE_LOCAL_V1"
SEEDS = (42001, 42002, 42003)
COUNTS = (128, 1024, 5000, 10000, 25000, 100000)
WARMUP = 32
MEASURED = 256
DEADLINE_NS = 20_000_000
OFFSETS = (1, 17, 31, 61)
WEIGHT = 25.0
RAM_RESERVE = 4 * 1024**3
DISK_RESERVE = 8 * 1024**3
WALL_SECONDS = 1800
ARM_SECONDS = 300


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_BOUNDED_ENGINEERING_DATA_NOT_EVID",
        "seeds": list(SEEDS),
        "neuron_counts": list(COUNTS),
        "warmup_ticks": WARMUP,
        "measured_ticks": MEASURED,
        "deadline_ns": DEADLINE_NS,
        "arms": len(SEEDS) * len(COUNTS),
        "total_native_ticks": len(SEEDS) * len(COUNTS) * (WARMUP + MEASURED),
        "graph": "canonical base256 reference builder, each source exactly four outgoing directed edges to modulo offsets 1,17,31,61, weight 25, delays1..4; all membrane updates, no skipped ticks. Source config learning_experiment.yaml with disabled learning update engine, existing debug invariants True; stimulus eight uniquely seed-selected IDs current100 every16 ticks.",
        "measurement": "fresh child process per arm, sequential fixed ascending size then seed; time.perf_counter_ns per native injection+step, also wall interval including per-tick recording/RSS; nearest-rank p95/p99, median p50, no trimmed outliers. Host CPU process-time, sampled process RSS before build, after build, after each tick, end; not allocator-separated neuron/gate/cluster bytes, energy/memory bandwidth unavailable.",
        "decision": "An engineering finite-window deadline candidate only if every one of three seeds completes all ticks; zero compute tick misses >20ms AND zero end-to-end wall tick misses >20ms; total wall throughput >=50 Hz. Report all sizes. No sustained indefinite real-time guarantee, hardware-independent claim, learning or GPU.",
        "limits": {
            "arm_seconds": ARM_SECONDS,
            "campaign_seconds": WALL_SECONDS,
            "ram_reserve": RAM_RESERVE,
            "disk_reserve": DISK_RESERVE,
        },
        "stop": "invalid row, source change, resource cap or timeout, preserve partial. No retry or missing seed replacement.",
        "evidence_promoted": False,
    }


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    if len(rows) != MEASURED or [x["tick"] for x in rows] != list(
        range(WARMUP, WARMUP + MEASURED)
    ):
        raise ValueError("exact measured tick coverage required")

    def dist(values: list[int]) -> dict[str, Any]:
        if any(type(x) is not int or x <= 0 for x in values):
            raise ValueError("invalid measured time")
        s = sorted(values)
        return {
            "mean_ns": mean(values),
            "p50_ns": median(values),
            "p95_ns": s[math.ceil(0.95 * len(s)) - 1],
            "p99_ns": s[math.ceil(0.99 * len(s)) - 1],
            "max_ns": max(values),
            "misses": sum(x > DEADLINE_NS for x in values),
            "ticks_per_second": len(values) * 1e9 / sum(values),
            "total_ns": sum(values),
        }

    for x in rows:
        if (
            type(x["spike_count"]) is not int
            or x["spike_count"] < 0
            or type(x["events_processed"]) is not int
            or x["events_processed"] < 0
            or type(x["rss_bytes"]) is not int
            or x["rss_bytes"] <= 0
            or type(x["wall_ns"]) is not int
            or type(x["compute_ns"]) is not int
            or x["wall_ns"] < x["compute_ns"]
        ):
            raise ValueError("invalid row or timing")
    compute = dist([x["compute_ns"] for x in rows])
    wall = dist([x["wall_ns"] for x in rows])
    return {
        "compute": compute,
        "wall": wall,
        "spikes": sum(x["spike_count"] for x in rows),
        "events": sum(x["events_processed"] for x in rows),
        "sampled_peak_rss_bytes": max(x["rss_bytes"] for x in rows),
        "deadline_candidate": compute["misses"] == wall["misses"] == 0
        and wall["ticks_per_second"] >= 50,
    }


def analyze(arms: list[dict[str, Any]]) -> dict[str, Any]:
    index = {(x["seed"], x["neurons"]): x for x in arms}
    if len(arms) != len(SEEDS) * len(COUNTS) or set(index) != {
        (seed, n) for seed in SEEDS for n in COUNTS
    }:
        raise ValueError("complete matrix required")
    passed = [
        n
        for n in COUNTS
        if all(index[seed, n]["summary"]["deadline_candidate"] for seed in SEEDS)
    ]
    return {
        "classification": "BOUNDED_LOCAL_ENGINEERING_OBSERVATION_NOT_EVID",
        "complete_arms": len(arms),
        "measured_ticks": len(arms) * MEASURED,
        "warmup_ticks": len(arms) * WARMUP,
        "passing_sizes": passed,
        "largest_observed_passing_size": max(passed) if passed else None,
        "arms": arms,
        "evidence_promoted": False,
        "scope": protocol()["decision"],
    }
