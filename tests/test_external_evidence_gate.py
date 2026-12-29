from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_external_evidence_gate_remains_not_complete() -> None:
    gate = json.loads(
        (ROOT / "research/external_evidence_gate.json").read_text(encoding="utf-8")
    )
    assert gate["status"] == "NOT_COMPLETE"
    assert gate["independent_replication"]["status"] == "NOT_OBTAINED"
    assert gate["independent_replication"]["completed_artifacts"] == []
    assert (
        gate["independent_replication"]["internal_replicates_are_not_independent"]
        is True
    )
    assert gate["external_ethics"]["status"] == "NOT_RECORDED"
    assert gate["automatic_promotion"] is False
