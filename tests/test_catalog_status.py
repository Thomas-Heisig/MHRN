"""Catalog metadata is bounded, read-only and independent of evidence promotion."""

import json
import shutil
from pathlib import Path

from src.research.catalog_status import question_facets
from src.research.registry import ResearchRegistry


def test_catalog_facets_preserve_evidence_boundary(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1] / "research"
    for folder in ("registry", "protocols", "preregistrations"):
        shutil.copytree(root / folder, tmp_path / folder)
    experiment = tmp_path / "experiments" / "EXP-FACET-001"
    experiment.mkdir(parents=True)
    (experiment / "manifest.json").write_text(
        json.dumps(
            {"research_questions": ["RQ-MSBA-E01"], "experiment_status": "completed"}
        )
    )
    for suffix, validity, errors in (
        (
            "valid",
            {"valid": True, "runtime_error_count": 0, "fatal_error_count": 0},
            [],
        ),
        (
            "contradiction",
            {"valid": False, "runtime_error_count": 1, "fatal_error_count": 0},
            [],
        ),
        (
            "error",
            {"valid": True, "runtime_error_count": 0, "fatal_error_count": 0},
            [{}],
        ),
    ):
        folder = tmp_path / "experiments" / f"EXP-FACET-{suffix}"
        folder.mkdir()
        (folder / "manifest.json").write_text(
            json.dumps(
                {
                    "research_questions": ["RQ-MSBA-E01", "RQ-MSBA-E01"],
                    "experiment_status": "completed",
                    "validity": validity,
                    "runtime_errors": errors,
                }
            )
        )
    registry = ResearchRegistry(tmp_path / "registry").load_all()
    rows = {row["id"]: row for row in question_facets(tmp_path, registry)}
    assert len(rows) == len(registry.questions)
    assert rows["RQ-MSBA-E01"]["operational"] is True
    assert rows["RQ-MSBA-E01"]["experiment_progress"] == "data_available"
    assert rows["RQ-MSBA-E01"]["evidence_status"] == "none"
    assert rows["RQ-DET-001"]["evidence_status"] == "review_required"
    assert rows["RQ-SNN-001"]["operational"] is True
    assert all(row["progress_is_not_evidence"] for row in rows.values())
    assert all(row["literature_is_not_evidence"] for row in rows.values())
    for q in registry.questions.values():
        row = rows[q.id]
        assert row["literature_ids"] == q.literature
        assert [x["id"] for x in row["literature_sources"]] == [
            v.source_id for v in registry.sources_for_question(q.id)
        ]
        assert row["protocol_binding_status"] == (
            "registered_native_protocol"
            if row["operational"]
            else "no_registered_native_protocol"
        )

    msba = rows["RQ-MSBA-E01"]
    assert msba["completed_manifest_count"] == 4
    assert msba["completed_manifest_validity_counts"] == {
        "valid_reported": 1,
        "invalid": 2,
        "unknown": 1,
    }
    assert msba["evidence_linkage"] == "none"
    assert msba["evidence_records"] == []
    temporal = rows["RQ-TEMP-002"]
    assert temporal["evidence_status"] == "review_required"  # legacy API only
    assert temporal["evidence_linkage"] == "linked"
    review = next(
        record
        for record in temporal["evidence_records"]
        if record["id"] == "EVID-2026-20"
    )
    assert review["recorded_evidence_outcome"] == "supports"
    assert review["human_review_recorded"] is True
    assert review["human_review_decision"] == "supports"
    assert review["reviewer"] == "Thomas Heisig"
    assert review["review_date"] == "2026-09-27"
    assert "six-neuron" in review["decision_scope"]
    assert review["independent_authorship_replication"] is False
    legacy = next(
        record
        for row in rows.values()
        for record in row["evidence_records"]
        if record["id"] == "EVID-2026-01"
    )
    assert legacy["recorded_evidence_outcome"] == "supports"
    assert legacy["human_review_recorded"] is False
    assert legacy["human_review_decision"] is None
    assert legacy["independent_authorship_replication"] is None
    path = tmp_path / "registry" / "evidence" / "EVID-2026-20.json"
    original = json.loads(path.read_text())
    original["verification"]["human_review"]["experiment_id"] = "EXP-UNRELATED"
    path.write_text(json.dumps(original))
    reread = {row["id"]: row for row in question_facets(tmp_path, registry)}
    mismatch = next(
        record
        for record in reread["RQ-TEMP-002"]["evidence_records"]
        if record["id"] == "EVID-2026-20"
    )
    assert mismatch["human_review_recorded"] is False
    assert mismatch["human_review_decision"] is None
    path.unlink()
    reread = {row["id"]: row for row in question_facets(tmp_path, registry)}
    missing = next(
        record
        for record in reread["RQ-TEMP-002"]["evidence_records"]
        if record["id"] == "EVID-2026-20"
    )
    assert missing["record_available"] is False
    assert missing["human_review_decision"] is None
    assert missing["independent_authorship_replication"] is None
