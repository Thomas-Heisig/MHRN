"""Independently verify matched R2 raw traces and the preregistered endpoint."""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any

from scripts import run_5d_matched_r2 as design


def one_sided_sign_test(differences: list[float]) -> tuple[float, int]:
    nonzero = [d for d in differences if d != 0.0]
    n = len(nonzero)
    if n == 0:
        return 1.0, 0
    positives = sum(d > 0.0 for d in nonzero)
    p = sum(math.comb(n, k) for k in range(positives, n + 1)) / 2**n
    return p, n


def paired_interval(differences: list[float]) -> list[float]:
    rng = random.Random(20261024)
    distribution = sorted(
        statistics.fmean(rng.choices(differences, k=len(differences)))
        for _ in range(20_000)
    )

    # Linear percentile interpolation, fixed before evaluation.
    def percentile(probability: float) -> float:
        position = probability * (len(distribution) - 1)
        low = int(position)
        return distribution[low] + (position - low) * (
            distribution[min(low + 1, len(distribution) - 1)] - distribution[low]
        )

    return [percentile(0.025), percentile(0.975)]


def trace_metrics(row: dict[str, Any]) -> dict[str, Any]:
    arm, seed = row["arm"], row["seed"]
    expected_edges = [
        [a, b, 55.0, 1] for a, b in design.build_edge_list(arm, seed, design.ARMS[arm])
    ]
    expected_coords = design.canonical_coords(design.ARMS[arm])
    if arm == "5d_shuffled":
        random.Random(seed ^ 0x5D5D5D).shuffle(expected_coords)
    if (
        row["node_count"] != 64
        or row["ticks"] != 128
        or row["edges"] != expected_edges
        or row["coordinates"] != [list(c) for c in expected_coords]
        or row["learning_updates"] != 0
        or row["weights_fixed"] is not True
    ):
        raise ValueError("R2 trace design mismatch")
    if len(row["spikes_by_tick"]) != 128 or len(row["deliveries_by_tick"]) != 128:
        raise ValueError("R2 trace tick coverage mismatch")
    active: set[int] = set()
    auc = 0.0
    half = None
    first = None
    spikes_total = 0
    outgoing = {node: 0 for node in range(64)}
    incoming = {node: 0 for node in range(64)}
    for source, target, _, _ in expected_edges:
        outgoing[source] += 1
        incoming[target] += 1
    prior_spikes: list[int] = []
    for tick, (spikes, deliveries) in enumerate(
        zip(row["spikes_by_tick"], row["deliveries_by_tick"], strict=True)
    ):
        if (
            not isinstance(spikes, list)
            or any(type(v) is not int or v not in range(64) for v in spikes)
            or spikes != sorted(set(spikes))
        ):
            raise ValueError("R2 invalid spike labels")
        if type(deliveries) is not int or deliveries != sum(
            outgoing[v] for v in prior_spikes
        ):
            raise ValueError("R2 delivered event counts do not match one-tick graph")
        prior_spikes = spikes
        active.update(spikes)
        spikes_total += len(spikes)
        if tick < 32:
            auc += len(active) / 64
        if half is None and len(active) >= 32:
            half = tick
        if first is None and any(v >= 60 for v in spikes):
            first = tick
    return {
        "activation_auc_0_32": auc,
        "half_activation_latency": half,
        "first_output_latency": first,
        "total_spikes": spikes_total,
        "delivered_events": sum(row["deliveries_by_tick"]),
        "in_degree": [incoming[i] for i in range(64)],
        "out_degree": [outgoing[i] for i in range(64)],
    }


def verify_rows(path: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    expected = {(seed, arm) for seed in design.EVALUATION_SEEDS for arm in design.ARMS}
    results: dict[tuple[int, str], dict[str, Any]] = {}
    records = manifest["runs"]
    if len(records) != len(expected):
        raise ValueError("R2 requires exactly 180 complete cells")
    expected_names = {"manifest.json"}
    if manifest.get("status") == "COMPLETE_PENDING_HUMAN_REVIEW":
        expected_names.add("analysis.json")
    expected_names.update(f"{seed}-{arm}.json" for seed, arm in expected)
    expected_names.update(f"{seed}-{arm}.stderr" for seed, arm in expected)
    entries = list(path.iterdir())
    if {entry.name for entry in entries} != expected_names or any(
        entry.is_symlink() or not entry.is_file() for entry in entries
    ):
        raise ValueError("R2 unexpected or missing output artifact")
    cpu = 0.0
    for record in records:
        seed, arm = record["seed"], record["arm"]
        key = (seed, arm)
        if key not in expected or key in results:
            raise ValueError("R2 unknown or duplicate cell")
        name = f"{seed}-{arm}.json"
        if record["file"] != name:
            raise ValueError("R2 trace path mismatch")
        stderr = path / f"{seed}-{arm}.stderr"
        if (
            record["stderr_file"] != stderr.name
            or design.sha256(stderr) != record["stderr_sha256"]
        ):
            raise ValueError("R2 worker stderr binding mismatch")
        file = path / name
        if file.is_symlink() or design.sha256(file) != record["sha256"]:
            raise ValueError("R2 trace hash mismatch")
        row = json.loads(file.read_text(encoding="utf-8"))
        if row["seed"] != seed or row["arm"] != arm:
            raise ValueError("R2 trace label mismatch")
        for field in ("state_digest_before", "state_digest_after"):
            digest = row[field]
            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)
            ):
                raise ValueError("R2 invalid canonical state digest")
        limits = {
            "peak_rss_bytes": 2 * 1024**3,
            "wall_seconds": 60.0,
            "cpu_seconds": 3 * 3600.0,
        }
        for field, cap in limits.items():
            value = row[field]
            if (
                not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not 0 <= value <= cap
            ):
                raise ValueError("R2 resource receipt invalid")
        if row["cpu_seconds"] != record["cpu_seconds"]:
            raise ValueError("R2 CPU receipt mismatch")
        cpu += row["cpu_seconds"]
        results[key] = trace_metrics(row)
    if (
        set(results) != expected
        or cpu > 3 * 3600
        or sum(f.stat().st_size for f in path.iterdir() if f.is_file()) > 2 * 1024**3
    ):
        raise ValueError("R2 coverage or aggregate resources invalid")

    differences = [
        results[(seed, "5d")]["activation_auc_0_32"]
        - results[(seed, "3d")]["activation_auc_0_32"]
        for seed in design.EVALUATION_SEEDS
    ]
    mean = statistics.fmean(differences)
    p, non_tied = one_sided_sign_test(differences)
    return {
        "protocol_id": "PREREG-5D-MATCHED-R2",
        "valid": True,
        "classification": (
            "SUPPORTED_WITHIN_PREREGISTERED_PROTOCOL"
            if mean > 0 and p < 0.05
            else "NO_PREDEFINED_SUPPORT_DETECTED"
        ),
        "primary_contrast": "5d minus 3d",
        "paired_seeds": len(differences),
        "paired_differences": differences,
        "paired_mean": mean,
        "one_sided_sign_test_p": p,
        "effective_non_tied_n": non_tied,
        "descriptive_paired_bootstrap_ci95": paired_interval(differences),
        "seed_arm_metrics": [
            {"seed": seed, "arm": arm, **results[(seed, arm)]}
            for seed in design.EVALUATION_SEEDS
            for arm in design.ARMS
        ],
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "human_review_required": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.campaign / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE_PENDING_HUMAN_REVIEW":
        raise RuntimeError("R2 campaign is not complete")
    freeze = design.load_freeze()
    if (
        manifest.get("freeze_sha256") != design.sha256(design.FREEZE)
        or manifest.get("authorization_sha256") != design.sha256(design.AUTHORIZATION)
        or manifest.get("source_bindings") != freeze.get("source_bindings")
        or manifest.get("environment") != freeze.get("environment")
        or manifest.get("cpu_seconds", float("inf"))
        + manifest.get("parent_cpu_seconds", float("inf"))
        > 3 * 3600
    ):
        raise RuntimeError("R2 manifest source/authorization/resource binding mismatch")
    result = verify_rows(args.campaign, manifest)
    stored = args.campaign / "analysis.json"
    if (
        design.sha256(stored) != manifest["analysis_sha256"]
        or json.loads(stored.read_text(encoding="utf-8")) != result
    ):
        raise RuntimeError(
            "R2 stored analysis does not match independent recomputation"
        )
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
