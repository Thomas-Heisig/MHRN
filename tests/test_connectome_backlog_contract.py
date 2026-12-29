from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_connectome_backlog_preserves_biological_and_evidence_boundaries() -> None:
    contract = json.loads(
        (ROOT / "research/connectome_backlog_status.json").read_text(
            encoding="utf-8"
        )
    )
    assert contract["status"] == "PROGRAMME_BOUNDARY_COMPLETE_CONFIRMATORY_WORK_OPEN"
    assert contract["release_blocking"] is False
    biological = contract["biological_reference"]
    assert biological["status"] == "NOT_ACQUIRED"
    assert biological["licensed_subset"] is False
    assert biological["pinned_artifact"] is False
    assert biological["exact_source_model_replication"] is False
    assert biological["independent_validation"] is False
    confirmatory = contract["tracks"]["confirmatory_replication"]
    assert confirmatory["independent_runs"] is False
    assert confirmatory["human_review"] == "NOT_PERFORMED"
    assert confirmatory["automatic_evidence_promotion"] is False
