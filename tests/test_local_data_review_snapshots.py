import hashlib
import json
from pathlib import Path

from src.dashboard.local_data_review_snapshots import read_local_data_reviews
from src.dashboard.review_inbox import build_review_inbox


def _put(root: Path, rel: str, obj: dict) -> str:
    path = root / rel.removeprefix("research/")
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def test_local_review_snapshot_separate_and_tamper_evident(tmp_path: Path) -> None:
    eid = "EXP-LOCAL-FIXTURE"
    candidate_path = "research/reports/fixture/CANDIDATE.json"
    candidate_sha = _put(tmp_path, candidate_path, {"experiment_id": eid})
    queue_path = "research/reports/fixture/QUEUE.json"
    queue_sha = _put(
        tmp_path,
        queue_path,
        {
            "kind": "LOCAL_DATA_REVIEW_DOSSIER_NOT_EVID",
            "evidence_promoted": False,
            "entries": [
                {
                    "experiment_id": eid,
                    "candidate_path": candidate_path,
                    "candidate_sha256": candidate_sha,
                    "evidence_promoted": False,
                    "recommended_disposition": "positive",
                    "recommended_scope": "Synthetic test",
                }
            ],
        },
    )
    name = (
        "research/reports/owner-data-review-snapshot-20270102-00/REVIEW-SNAPSHOT.json"
    )
    _put(
        tmp_path,
        name,
        {
            "schema_version": 1,
            "kind": "LOCAL_OWNER_DATA_INTERPRETATION_REVIEW_SNAPSHOT_NOT_EVID",
            "evidence_promoted": False,
            "publication_authorized": False,
            "external_review_count": 0,
            "canonical_reviews_added": 0,
            "owner_decisions": 0,
            "original_queue": {"path": queue_path, "sha256": queue_sha},
            "reviewed": [],
            "pending": [eid],
            "candidate_count": 1,
            "pending_owner_count": 1,
        },
    )
    inbox = build_review_inbox(tmp_path)
    assert inbox["open"] == 0 and inbox["completed"] == 0
    data = inbox["local_data_reviews"]
    assert data["status"] == "verified" and data["pending_owner_count"] == 1
    assert data["items"][0]["owner_decision"] is None
    assert data["scientific_evidence"] is False
    _put(tmp_path, candidate_path, {"experiment_id": eid, "changed": True})
    assert read_local_data_reviews(tmp_path)["status"] == "invalid"


def test_missing_snapshot_is_not_verified(tmp_path: Path) -> None:
    result = read_local_data_reviews(tmp_path)
    assert result["status"] == "not_available"
    assert result["candidate_count"] is None
