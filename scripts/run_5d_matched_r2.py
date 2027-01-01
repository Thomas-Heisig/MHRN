#!/usr/bin/env python3
"""Fail-closed R2 runner for the matched 5D ablation package.

Default mode runs synthetic integrity fixtures only. Evaluation seeds
96001-96030 require a matching freeze artifact and a separate authorization
artifact. The default does not run evaluation or write canonical DATA.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import platform
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.md"
CONFIG = ROOT / "configs/learning_experiment.yaml"
FREEZE = ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.executable.freeze.json"
AUTHORIZATION = (
    ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.authorization.json"
)

ARMS = {
    "1d": (64, 1, 1, 1, 1),
    "2d": (8, 8, 1, 1, 1),
    "3d": (4, 4, 4, 1, 1),
    "5d": (4, 2, 2, 2, 2),
    "5d_shuffled": (4, 2, 2, 2, 2),
    "random_graph": (4, 2, 2, 2, 2),
}
EVALUATION_SEEDS = tuple(range(96001, 96031))
SYNTHETIC_SEEDS = (31, 32, 33)


def stable_digest(value: object) -> str:
    payload = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def all_coords(
    shape: tuple[int, int, int, int, int],
) -> list[tuple[int, int, int, int, int]]:
    coords = list(itertools.product(*(range(size) for size in shape)))
    if len(coords) != 64:
        raise ValueError(f"shape {shape} must contain 64 coordinates")
    return [tuple(int(value) for value in coord) for coord in coords]


def coordinate_score(
    coord: tuple[int, int, int, int, int],
    shape: tuple[int, int, int, int, int],
) -> float:
    return sum(
        float(value) / float(max(size - 1, 1))
        for value, size in zip(coord, shape, strict=True)
    )


def canonical_coords(
    shape: tuple[int, int, int, int, int],
) -> list[tuple[int, int, int, int, int]]:
    return sorted(
        all_coords(shape),
        key=lambda coord: (coordinate_score(coord, shape), coord),
    )


def normalized_distance(
    left: tuple[
        int,
        int,
        int,
        int,
        int,
    ],
    right: tuple[
        int,
        int,
        int,
        int,
        int,
    ],
    shape: tuple[int, int, int, int, int],
) -> float:
    return math.sqrt(
        sum(
            (float(a - b) / float(max(size - 1, 1))) ** 2
            for a, b, size in zip(left, right, shape, strict=True)
        )
    )


def tie_key(seed: int, source: int, target: int) -> str:
    return hashlib.sha256(f"{seed}:{source}:{target}".encode("utf-8")).hexdigest()


def build_edge_list(
    arm: str,
    seed: int,
    shape: tuple[int, int, int, int, int],
) -> list[tuple[int, int]]:
    coords = canonical_coords(shape)
    if arm == "5d_shuffled":
        random.Random(seed ^ 0x5D5D5D).shuffle(coords)
    rng = random.Random(seed ^ 0x51A6E1)
    edges: list[tuple[int, int]] = []
    for source in range(63):
        future = list(range(source + 1, 64))
        degree = min(4, len(future))
        if arm == "random_graph":
            targets = sorted(rng.sample(future, degree))
        else:
            targets = sorted(
                future,
                key=lambda target: (
                    normalized_distance(coords[source], coords[target], shape),
                    tie_key(seed, source, target),
                    target,
                ),
            )[:degree]
        edges.extend((source, target) for target in targets)
    if len(edges) != 246:
        raise ValueError(f"{arm} produced {len(edges)} edges, expected 246")
    if len(set(edges)) != len(edges):
        raise ValueError(f"{arm} contains duplicate edges")
    return edges


def validate_preflight() -> dict[str, Any]:
    if not PROTOCOL.is_file():
        raise RuntimeError("R2 protocol is missing")
    if not CONFIG.is_file():
        raise RuntimeError("R2 config is missing")
    protocol_text = PROTOCOL.read_text(encoding="utf-8")
    required = (
        "96001–96030",
        "128 evaluation ticks",
        "20,000 resamples",
        "5d minus 3d",
        "execution_authorized=false",
    )
    missing = [text for text in required if text not in protocol_text]
    if missing:
        raise RuntimeError(f"R2 protocol preflight incomplete: {missing}")

    arm_checks: dict[str, dict[str, Any]] = {}
    for arm, shape in ARMS.items():
        seed_edges = {}
        for seed in SYNTHETIC_SEEDS:
            edges = build_edge_list(arm, seed, shape)
            seed_edges[str(seed)] = stable_digest(edges)
        first = build_edge_list(arm, SYNTHETIC_SEEDS[0], shape)
        outgoing = [0] * 64
        incoming = [0] * 64
        for source, target in first:
            outgoing[source] += 1
            incoming[target] += 1
        arm_checks[arm] = {
            "shape": list(shape),
            "edge_count": len(first),
            "out_degree_cap": 4,
            "outgoing_unique": sorted(set(outgoing)),
            "incoming_count": sum(incoming),
            "synthetic_seed_digests": seed_edges,
        }
    return {
        "classification": "ENGINEERING_PREFLIGHT",
        "execution_authorized": False,
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "protocol_sha256": sha256(PROTOCOL),
        "config_sha256": sha256(CONFIG),
        "runner_sha256": sha256(Path(__file__).resolve()),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "arms": arm_checks,
        "evaluation_seed_range": [96001, 96030],
        "synthetic_seeds": list(SYNTHETIC_SEEDS),
    }


def load_freeze() -> dict[str, Any]:
    if not FREEZE.is_file():
        raise RuntimeError("R2 freeze artifact is missing")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("protocol_id") != "PREREG-5D-MATCHED-R2":
        raise RuntimeError("R2 freeze artifact has wrong protocol ID")
    if freeze.get("freeze_status") != "FROZEN_EXECUTABLE":
        raise RuntimeError("R2 executable package is not frozen")
    if freeze.get("execution_authorized") is not False:
        raise RuntimeError("R2 freeze artifact must not authorize execution")
    if freeze.get("protocol_sha256") != sha256(PROTOCOL):
        raise RuntimeError("R2 freeze does not match the protocol")
    if freeze.get("runner_sha256") != sha256(Path(__file__).resolve()):
        raise RuntimeError("R2 freeze does not match the runner")
    return freeze


def run_evaluation(output: Path | None = None) -> dict[str, Any]:
    load_freeze()
    if not AUTHORIZATION.is_file():
        raise RuntimeError("separate R2 execution authorization is missing")
    authorization = json.loads(AUTHORIZATION.read_text(encoding="utf-8"))
    if authorization.get("protocol_id") != "PREREG-5D-MATCHED-R2":
        raise RuntimeError("R2 authorization has wrong protocol ID")
    if authorization.get("execution_authorized") is not True:
        raise RuntimeError("R2 execution is not authorized")
    if authorization.get("freeze_sha256") != sha256(FREEZE):
        raise RuntimeError("R2 authorization does not bind the frozen package")
    if output is None:
        raise RuntimeError("an explicit external output directory is required")
    if str(output.resolve()) != authorization.get("output_directory"):
        raise RuntimeError("R2 authorization does not bind the output directory")
    if not authorization.get("authorized_by") or not authorization.get("authorized_at"):
        raise RuntimeError("R2 execution requires dated named human authorization")
    try:
        timestamp = datetime.fromisoformat(authorization["authorized_at"])
    except (ValueError, TypeError) as exc:
        raise RuntimeError("R2 authorization date is invalid") from exc
    if timestamp.tzinfo is None:
        raise RuntimeError("R2 authorization date requires timezone")
    if str(ROOT) == str(output.resolve()) or ROOT in output.resolve().parents:
        raise RuntimeError("R2 execution must use an external output directory")
    if git("status", "--porcelain"):
        raise RuntimeError("R2 evaluation requires a clean source tree")
    # Imports are deferred so preflight never imports the simulation runtime.
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.matched_5d_campaign import run_campaign

    return run_campaign(output, freeze=load_freeze(), authorization=authorization)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--campaign-dir", type=Path)
    args = parser.parse_args()
    if args.execute and args.output:
        parser.error("--execute writes only to the authorized --campaign-dir")
    try:
        report = (
            run_evaluation(args.campaign_dir) if args.execute else validate_preflight()
        )
    except (json.JSONDecodeError, OSError, RuntimeError, ValueError) as exc:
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
