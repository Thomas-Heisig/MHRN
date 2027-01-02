import json
from pathlib import Path

from src.dashboard.current_release_projection import project_current_release


def test_release_projection_updates_from_review_without_mutating_release(
    tmp_path: Path,
) -> None:
    record: dict[str, object] = {
        "gate": "pending",
        "status": "release_candidate",
        "open": [
            "complete remaining Human Reviews including EXP-GEN-0041 and EXP-S6-SEM-CL-003 without automatic EVID promotion",
            "complete remaining Human Reviews and independent replication without automatic EVID promotion",
            "obtain genuinely external independent replication of central claims",
            "record all subsequent external review and replication outcomes without inferring positive results",
            "Obtain source-specific one-use authorization on the owner computer before any formal EVAL003-V2 precision diagnostic",
            "Keep this unrelated task open",
        ],
        "completed": [],
    }
    folder = tmp_path / "experiments" / "EXP-GEN-0041" / "analysis"
    folder.mkdir(parents=True)
    target = folder / "PREREGISTERED-CRITERIA-EVALUATION.json"
    target.write_text(json.dumps({"human_review": "PENDING"}), encoding="utf-8")
    before = project_current_release(record, tmp_path)
    assert "EXP-GEN-0041" in str(before["open"])
    review = target.with_name(target.name + ".human-review.json")
    review.write_text(
        json.dumps(
            {"review_status": "accepted_as_interpretation", "reviewer": "Thomas Heisig"}
        ),
        encoding="utf-8",
    )
    after = project_current_release(record, tmp_path)
    assert "EXP-GEN-0041" in str(after["completed"])
    assert "EXP-GEN-0041" not in str(after["open"])
    assert "EXP-S6-SEM-CL-003" in str(after["open"])
    assert "independent replication" in str(after["open"])
    assert "one-use authorization" in str(after["open"])
    assert "Keep this unrelated task open" in str(after["open"])
    assert not record["completed"] and after["gate"] == "pending"
    assert project_current_release(record, None)["open"] == record["open"]
