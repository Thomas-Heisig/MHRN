from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_coupled_cognition_closure_preserves_evidence_boundaries() -> None:
    contract = json.loads(
        (ROOT / "research/coupled_cognition_closure.json").read_text(
            encoding="utf-8"
        )
    )
    restore = contract["coupled_snapshot_restore"]
    assert restore["status"] == "verified"
    assert all(restore["proofs"].values())

    learning = contract["snn_learning_validation"]
    assert learning["seeds"] == 16
    assert learning["runs"] == 80
    assert learning["holdout_episodes_per_arm_seed"] == 40
    assert learning["human_review_status"] == "PENDING"
    assert learning["independent_replication"] is False
    assert learning["scientific_evidence"] is False
    assert learning["automatic_evidence_promotion"] is False
    assert contract["automatic_promotion"] is False
