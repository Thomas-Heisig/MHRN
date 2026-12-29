#!/usr/bin/env python3
"""Verify EXP-EMB002A-PROPRIOCEPTION-V3-20260920."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
EXP_ID = "EXP-EMB002A-PROPRIOCEPTION-V3-20260920"
OUT = ROOT / "research/experiments" / EXP_ID
PREREG = ROOT / "research/preregistrations/PREREG-EMB002A-PROPRIOCEPTION-DIRECT-V3.json"


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(path)
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


FROZEN_SOURCE_PATHS = {
    "canonical_embodiment_source": "src/research/connectome_embodiment.py",
    "runner_source": "scripts/run_emb002a_proprioception_v3.py",
    "preregistration": "research/preregistrations/PREREG-EMB002A-PROPRIOCEPTION-DIRECT-V3.json",
}


def verify_frozen_source_hashes(
    root: Path, source_commit: object, expected_hashes: Mapping[str, object]
) -> None:
    """Verify exact recorded historical Git bytes, never today's working source.

    Missing history is a validation failure, not permission to rerun an experiment
    or replace its recorded provenance.
    """
    if (
        not isinstance(source_commit, str)
        or re.fullmatch(r"[0-9a-f]{40}", source_commit) is None
    ):
        raise ValueError("Invalid recorded source freeze commit")
    try:
        kind = subprocess.run(
            ["git", "cat-file", "-t", source_commit],
            cwd=root,
            check=True,
            capture_output=True,
            timeout=30,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("Recorded source freeze commit is unavailable") from exc
    if kind.strip() != b"commit":
        raise ValueError("Recorded source freeze does not identify a Git commit")
    for key, path in FROZEN_SOURCE_PATHS.items():
        expected = expected_hashes.get(key)
        if (
            not isinstance(expected, str)
            or re.fullmatch(r"[0-9a-f]{64}", expected) is None
        ):
            raise ValueError(f"Missing or invalid frozen source digest: {key}")
        try:
            content = subprocess.run(
                ["git", "show", f"{source_commit}:{path}"],
                cwd=root,
                check=True,
                capture_output=True,
                timeout=30,
            ).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(
                f"Recorded frozen source path is unavailable: {path}"
            ) from exc
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Frozen source digest mismatch: {key}")


def main() -> int:
    prereg = read_json(PREREG)
    manifest = read_json(OUT / "manifest.json")
    stats = read_json(OUT / "analysis/statistics.json")
    review = read_json(OUT / "review_request.json")
    runs = json.loads((OUT / "data/evaluation.json").read_text(encoding="utf-8"))

    assert manifest["experiment_id"] == EXP_ID
    assert manifest["research_question"] == "RQ-EMB-002"
    assert manifest["hypothesis"] == "H-EMB-002-A"
    assert manifest["protocol"] == "embodied_proprioception_direct_v3"
    assert manifest["direct_test_of_hypothesis"] is True
    assert manifest["source_freeze"]["dirty_before_execution"] is False
    assert manifest["scientific_evidence"] is False
    assert manifest["automatic_evidence_promotion"] is False
    assert manifest["human_review_status"] == "PENDING"
    assert manifest["independent_replication"] is False
    assert manifest["integrity"]["pass"] is True
    assert stats["integrity"]["pass"] is True
    assert stats["p_values_computed"] is False
    assert stats["confirmatory_thresholds_applied"] is False
    assert review["human_review_status"] == "PENDING"

    seeds = set(map(int, prereg["design"]["seeds"]))
    conditions = set(prereg["design"]["conditions"])
    assert len(seeds) == 20
    assert conditions == {
        "closed_loop",
        "delayed_proprioception",
        "feedback_absent",
        "timing_shuffle",
    }
    assert isinstance(runs, list)
    assert len(runs) == 80
    assert {int(row["seed"]) for row in runs} == seeds
    assert {str(row["condition"]) for row in runs} == conditions
    assert all(row["runtime_error"] is None for row in runs)
    assert all(int(row["ticks_requested"]) == 1000 for row in runs)
    assert all(int(row["ticks_executed"]) == 1000 for row in runs)

    rows = {(int(row["seed"]), str(row["condition"])): row for row in runs}
    for seed in seeds:
        seed_rows = [rows[(seed, condition)] for condition in conditions]
        assert len({row["state_digest_before"] for row in seed_rows}) == 1
        assert (
            len(
                {
                    json.dumps(row["initial_body_state"], sort_keys=True)
                    for row in seed_rows
                }
            )
            == 1
        )
        assert len({json.dumps(row["graph"], sort_keys=True) for row in seed_rows}) == 1
        assert (
            rows[(seed, "timing_shuffle")]["donor_tape_sha256"]
            == rows[(seed, "closed_loop")]["sensor_tape_sha256"]
        )

    hashes = manifest["artifacts_sha256"]
    assert hashes["preregistration"] == sha256(PREREG)
    assert hashes["evaluation_data"] == sha256(OUT / "data/evaluation.json")
    assert hashes["statistics"] == sha256(OUT / "analysis/statistics.json")
    # Persisted DATA bind the actual executed source, not later development.
    verify_frozen_source_hashes(ROOT, manifest["source_freeze"]["commit"], hashes)

    for line in (OUT / "checksums.sha256").read_text(encoding="utf-8").splitlines():
        digest, relpath = line.split("  ", 1)
        assert sha256(OUT / relpath) == digest

    print(
        json.dumps(
            {
                "experiment_id": EXP_ID,
                "result_status": manifest["result_status"],
                "run_count": len(runs),
                "integrity": True,
                "means": manifest["results"]["mean_tracking_rmse_rad"],
                "human_review_status": "PENDING",
                "scientific_evidence": False,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
