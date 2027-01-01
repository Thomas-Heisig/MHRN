"""Report display fixtures; no real decisions or scientific data written."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from src.dashboard.report_owner_decisions import read_report_owner_decisions
from src.dashboard.review_inbox import build_review_inbox

FOLDER = "reports/human-review-20270101"
PREFIX = FOLDER + "/"
PACKET = PREFIX + "REVIEW-CAND-FIXTURE.json"
SIGHT = PACKET + ".owner-sighting.json"
INTERPRET = PACKET + ".owner-interpretation.json"
MANIFEST = PREFIX + "OWNER-DECISION-BUNDLE-MANIFEST-20270101.json"


def _write(root: Path, path: str, data: dict[str, Any]) -> dict[str, Any]:
    raw = json.dumps(data).encode()
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(raw)
    return {
        "path": "research/" + path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


def _bundle(root: Path) -> dict[str, Any]:
    packet = _write(root, PACKET, {"packet_id": "FIXTURE", "title": "Fixture report"})
    base = {
        "schema_version": 1,
        "artifact_path": PACKET,
        "artifact_content_digest": packet["sha256"],
        "signature": None,
        "scientific_evidence": False,
        "automatic_evid_promotion": False,
        "independent_external_review": False,
        "canonical_experiment_review": False,
    }
    first = {
        **base,
        "record_type": "owner_sighting_acknowledgement",
        "decision_literal": "Sighted fixture",
        "sighting_status": "ACKNOWLEDGED",
        "acknowledged_at": "2027-01-01T10:00:00+00:00",
        "human_review_completed_for_this_interpretation": False,
    }
    sight = _write(root, SIGHT, first)
    second = {
        **base,
        "record_type": "owner_interpretation_decision_for_imported_report",
        "decision_literal": "Accepted fixture",
        "review_status": "accepted_as_interpretation",
        "reviewed_at": "2027-01-01T10:01:00+00:00",
        "human_review_completed_for_this_interpretation": True,
        "scope": "Fixture scope, not an experiment review.",
        "previous_sighting_path": SIGHT,
        "previous_sighting_sha256": sight["sha256"],
    }
    interpretation = _write(root, INTERPRET, second)
    events = []
    for path, record in ((SIGHT, first), (INTERPRET, second)):
        events.append(
            {
                "path": "research/" + path,
                "packet_sha256": packet["sha256"],
                "literal": record["decision_literal"],
                "source": {
                    "timestamp": record.get("reviewed_at")
                    or record.get("acknowledged_at"),
                    "message_id": "PRIVATE-FIXTURE-MESSAGE",
                },
            }
        )
    manifest = {
        "schema_version": 1,
        "bundle_record_type": "append_only_owner_review_and_technical_reconciliation",
        "scientific_evidence": False,
        "automatic_evid_promotion": False,
        "independent_external_review": False,
        "new_evidence_count": 0,
        "owner_event_count": len(events),
        "files": [packet, sight, interpretation],
        "owner_events": events,
    }
    _write(root, MANIFEST, manifest)
    return manifest


def test_absent_reports_are_not_fake_reviews(tmp_path: Path) -> None:
    inbox = build_review_inbox(tmp_path)
    assert inbox["completed"] == inbox["open"] == 0
    assert inbox["report_owner_decisions"]["status"] == "not_available"
    (tmp_path / FOLDER).mkdir(parents=True)
    assert read_report_owner_decisions(tmp_path)["status"] == "not_available"


def test_report_history_hash_verified_and_separate_from_canonical_counts(
    tmp_path: Path,
) -> None:
    _bundle(tmp_path)
    inbox = build_review_inbox(tmp_path)
    status = inbox["report_owner_decisions"]
    assert inbox["completed"] == inbox["open"] == 0
    assert status["status"] == "byte_verified"
    assert status["packet_count"] == 1 and status["event_count"] == 2
    assert [event["kind"] for event in status["items"][0]["events"]] == [
        "owner-sighting",
        "owner-interpretation",
    ]
    assert status["items"][0]["events"][1]["prior_sighting_bound"] is True
    assert status["scientific_evidence"] is False
    assert "PRIVATE-FIXTURE-MESSAGE" not in json.dumps(status)


@pytest.mark.parametrize("target", [PACKET, SIGHT, INTERPRET])
def test_changed_bound_record_never_appears_valid(tmp_path: Path, target: str) -> None:
    _bundle(tmp_path)
    (tmp_path / target).write_text("{}")
    status = read_report_owner_decisions(tmp_path)
    assert status["status"] == "invalid" and status["items"] == []


def test_manifest_cannot_point_to_arbitrary_file(tmp_path: Path) -> None:
    manifest = _bundle(tmp_path)
    manifest["owner_events"][0]["path"] = "research/" + PREFIX + "../private.json"
    _write(tmp_path, MANIFEST, manifest)
    assert read_report_owner_decisions(tmp_path)["status"] == "invalid"


def test_windows_traversal_in_prior_link_fails_closed(tmp_path: Path) -> None:
    manifest = _bundle(tmp_path)
    record = json.loads((tmp_path / INTERPRET).read_text())
    record["previous_sighting_path"] = PREFIX + "..\\private.json"
    changed = _write(tmp_path, INTERPRET, record)
    manifest["files"][-1] = changed
    _write(tmp_path, MANIFEST, manifest)
    assert read_report_owner_decisions(tmp_path)["status"] == "invalid"
