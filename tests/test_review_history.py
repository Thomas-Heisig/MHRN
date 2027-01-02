"""Focused read-only metadata projection regression."""

import json
from pathlib import Path

from src.dashboard.review_history import completed_review_row


def test_completed_review_row_keeps_decision_scope_and_paths(tmp_path: Path) -> None:
    directory = tmp_path / "experiments" / "EXP-1"
    directory.mkdir(parents=True)
    target = directory / "request.json"
    target.write_text(json.dumps({"research_question_id": "RQ-1"}), encoding="utf-8")
    decision = directory / "request.json.human-review.json"
    decision.write_text(
        json.dumps(
            {
                "review_status": "rejected",
                "reviewed_at": "2027-01-01",
                "artifact_content_digest": "abc",
                "comments": "Private text",
            }
        ),
        encoding="utf-8",
    )
    result = completed_review_row(tmp_path, target, decision, "EXP-1", "artifact")
    assert result["artifact_path"] == "experiments/EXP-1/request.json"
    assert result["review_path"] == "experiments/EXP-1/request.json.human-review.json"
    assert result["review_status"] == "rejected"
    assert result["research_question_id"] == "RQ-1"
    assert result["recorded_target_digest"] == "abc"
    assert "comments" not in result
    assert (
        result["classification"] == "recorded_canonical_review_not_automatic_evidence"
    )
