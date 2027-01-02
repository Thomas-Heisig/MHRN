"""Read-only local DATA owner-review snapshot, distinct from canonical reviews."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, cast

_NAME = re.compile(r"owner-data-review-snapshot-(\d{8})(?:-(v\d+))?-(\d{2})")
_ID = re.compile(r"EXP-LOCAL-[A-Z0-9-]+")
_HASH = re.compile(r"[a-f0-9]{64}")
_DECISIONS = {
    "accept_bounded_positive_interpretation": "Begrenzte positive Interpretation akzeptieren",
    "accept_bounded_negative_interpretation": "Begrenzte negative Interpretation akzeptieren",
    "human_sighting_only": "Nur menschlich gesichtet",
    "reject_or_recheck": "Ablehnen / erneut pr\u00fcfen",
}
_MAX_BYTES = 2_000_000


_UNBOUND = object()


def _read(
    root: Path, relative: object, digest: object = _UNBOUND
) -> tuple[dict[str, Any], str]:
    if (
        not isinstance(relative, str)
        or not relative.startswith("research/reports/")
        or any(c in relative for c in ("\\", ":", "\x00"))
    ):
        raise ValueError("Invalid local-review path")
    parts = PurePosixPath(relative).parts
    if len(parts) < 4 or any(p in (".", "..") for p in parts):
        raise ValueError("Invalid local-review path")
    path = root.joinpath(*parts[1:])
    if not path.resolve().is_relative_to(root) or any(
        p.is_symlink()
        for p in (path, *path.parents)
        if p != root and p.is_relative_to(root)
    ):
        raise ValueError("Unbound local-review path")
    if not path.is_file() or path.stat().st_size > _MAX_BYTES:
        raise ValueError("Missing or oversized local-review record")
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if digest is not _UNBOUND and (
        not isinstance(digest, str) or not _HASH.fullmatch(digest) or actual != digest
    ):
        raise ValueError("Local-review hash mismatch")
    value: object = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("Invalid local-review object")
    return cast(dict[str, Any], value), actual


def _rows(value: object) -> list[dict[str, Any]]:
    if (
        not isinstance(value, list)
        or not all(isinstance(x, dict) for x in cast(list[object], value))
        or len(cast(list[object], value)) > 256
    ):
        raise ValueError("Invalid local-review rows")
    return cast(list[dict[str, Any]], value)


def _replay_metadata(root: Path, row: dict[str, Any]) -> dict[str, Any]:
    """Use stored freeze time and independently recounted records, not file mtime."""
    refs_value = row.get("source_artifact_references")
    refs = cast(dict[str, Any], refs_value) if isinstance(refs_value, dict) else {}
    result: dict[str, Any] = {
        "registered_at": None,
        "replay_path": None,
        "replay_format": None,
    }
    try:
        f = cast(dict[str, Any], refs["freeze_sha256"])
        frozen, _ = _read(root, f["path"], f["sha256"])
        time = frozen.get("created_utc")
        if isinstance(time, str) and datetime.fromisoformat(time).tzinfo is not None:
            result["registered_at"] = time
        formats = {
            "EXP-LOCAL-D01V12-READOUT-GAIN-20270102": "v12_recount_scores",
            "EXP-LOCAL-FLUT004-CPU-REFERENCE-20270102": "flut004_recount_phases",
        }
        fmt = formats.get(str(row["experiment_id"]))
        if fmt:
            ref = cast(dict[str, Any], refs["recount_sha256"])
            measured, _ = _read(root, ref["path"], ref["sha256"])
            if (
                measured.get("all_primary_requirements_met") is True
                and measured.get("evidence_promoted") is False
            ):
                result["replay_format"] = fmt
                result["replay_path"] = str(ref["path"]).removeprefix("research/")
    except (OSError, ValueError, TypeError, KeyError, UnicodeError):
        pass
    return result


def _read_local_data_review_batch(
    research_root: Path, batch: str | None
) -> dict[str, Any]:
    root = research_root.resolve()
    reports = root / "reports"
    result: dict[str, Any] = {
        "status": "not_available",
        "candidate_count": None,
        "owner_decisions": None,
        "pending_owner_count": None,
        "items": [],
        "canonical_experiment_review": False,
        "independent_external_review": False,
        "scientific_evidence": False,
        "automatic_evid_promotion": False,
    }
    if reports.is_symlink() or not reports.is_dir():
        return result
    try:
        folders: list[tuple[str, int, str]] = []
        for p in reports.iterdir():
            match = _NAME.fullmatch(p.name)
            if match and match[2] == batch:
                folders.append((match[1], int(match[3]), p.name))
        if not folders:
            return result
        _, count, name = max(folders)
        prefix = f"research/reports/{name}/"
        snapshot, snapshot_hash = _read(root, prefix + "REVIEW-SNAPSHOT.json")
        if (
            snapshot.get("schema_version") != 1
            or snapshot.get("kind")
            != "LOCAL_OWNER_DATA_INTERPRETATION_REVIEW_SNAPSHOT_NOT_EVID"
            or snapshot.get("evidence_promoted") is not False
            or snapshot.get("publication_authorized") is not False
            or snapshot.get("external_review_count") != 0
            or snapshot.get("canonical_reviews_added") != 0
            or snapshot.get("owner_decisions") != count
        ):
            raise ValueError("Invalid review snapshot boundary")
        qref = snapshot.get("original_queue")
        if not isinstance(qref, dict):
            raise ValueError("Original queue missing")
        queue, queue_sha = _read(
            root,
            cast(dict[str, Any], qref).get("path"),
            cast(dict[str, Any], qref).get("sha256"),
        )
        if (
            queue.get("kind") != "LOCAL_DATA_REVIEW_DOSSIER_NOT_EVID"
            or queue.get("evidence_promoted") is not False
        ):
            raise ValueError("Wrong source queue")
        candidates: dict[str, dict[str, Any]] = {}
        for row in _rows(queue.get("entries")):
            eid = row.get("experiment_id")
            if (
                not isinstance(eid, str)
                or not _ID.fullmatch(eid)
                or eid in candidates
                or row.get("evidence_promoted") is not False
            ):
                raise ValueError("Invalid candidate identity")
            candidate, _ = _read(
                root, row.get("candidate_path"), row.get("candidate_sha256")
            )
            if candidate.get("experiment_id") != eid:
                raise ValueError("Candidate identity mismatch")
            candidates[eid] = row
        reviewed = _rows(snapshot.get("reviewed"))
        pending_value = snapshot.get("pending")
        if not isinstance(pending_value, list) or not all(
            isinstance(x, str) for x in cast(list[object], pending_value)
        ):
            raise ValueError("Invalid pending review list")
        pending = cast(list[str], pending_value)
        if (
            len(reviewed) != count
            or len(pending) != len(set(pending))
            or snapshot.get("candidate_count") != len(candidates)
            or snapshot.get("pending_owner_count") != len(pending)
        ):
            raise ValueError("Snapshot count mismatch")
        decisions: dict[str, dict[str, Any]] = {}
        for rec in reviewed:
            eid = rec.get("experiment_id")
            if (
                not isinstance(eid, str)
                or eid not in candidates
                or eid in decisions
                or rec.get("path") != prefix + eid + ".owner-interpretation.json"
            ):
                raise ValueError("Review target mismatch")
            row = candidates[eid]
            decision, digest = _read(root, rec.get("path"), rec.get("sha256"))
            status = decision.get("review_status")
            source = decision.get("source")
            binding = decision.get("decision_source")
            if (
                not isinstance(status, str)
                or status not in _DECISIONS
                or decision.get("record_type")
                != "owner_interpretation_decision_for_local_data_report"
                or decision.get("schema_version") != 1
                or decision.get("experiment_id") != eid
                or decision.get("scope") != row.get("recommended_scope")
                or decision.get("decision_literal") != _DECISIONS[status]
                or rec.get("decision") != status
                or decision.get("reviewer_role") != "project_owner"
                or not isinstance(decision.get("reviewer"), str)
                or not decision["reviewer"].strip()
                or decision.get("human_review_completed_for_this_interpretation")
                is not True
                or decision.get("canonical_experiment_review") is not False
                or decision.get("canonical_experiment_id") is not None
                or decision.get("scientific_evidence") is not False
                or decision.get("automatic_evid_promotion") is not False
                or decision.get("independent_external_review") is not False
                or decision.get("publication_authorized") is not False
                or decision.get("signature") is not None
                or not isinstance(source, dict)
                or not isinstance(binding, dict)
                or cast(dict[str, Any], source).get("candidate_sha256")
                != row.get("candidate_sha256")
                or rec.get("candidate_sha256") != row.get("candidate_sha256")
                or cast(dict[str, Any], source).get("candidate_path")
                != row.get("candidate_path")
                or cast(dict[str, Any], source).get("source_commit")
                != row.get("source_commit")
                or cast(dict[str, Any], source).get("artifact_references")
                != row.get("source_artifact_references")
                or cast(dict[str, Any], source).get("technical_review_report_sha256")
                != row.get("review_report_sha256")
                or cast(dict[str, Any], source).get("technical_review_report_path")
                != row.get("review_report_path")
                or cast(dict[str, Any], binding).get("original_queue_sha256")
                != queue_sha
                or not isinstance(
                    cast(dict[str, Any], binding).get("private_original_record_sha256"),
                    str,
                )
                or not _HASH.fullmatch(
                    cast(dict[str, Any], binding)["private_original_record_sha256"]
                )
                or rec.get("reviewed_at") != decision.get("reviewed_at")
            ):
                raise ValueError("Owner decision binding mismatch")
            if (
                status == "accept_bounded_positive_interpretation"
                and row.get("recommended_disposition") != "positive"
            ):
                raise ValueError("Positive decision scope mismatch")
            if (
                status == "accept_bounded_negative_interpretation"
                and row.get("recommended_disposition") != "negative_composite"
            ):
                raise ValueError("Negative decision scope mismatch")
            timestamp = datetime.fromisoformat(str(decision.get("reviewed_at")))
            if timestamp.tzinfo is None:
                raise ValueError("Review time missing timezone")
            decisions[eid] = {
                "decision": decision["decision_literal"],
                "status": status,
                "reviewed_at": timestamp.isoformat(),
                "reviewer": decision["reviewer"],
                "decision_sha256": digest,
                "decision_path": rec["path"].removeprefix("research/"),
            }
        if set(decisions).intersection(pending) or set(decisions).union(pending) != set(
            candidates
        ):
            raise ValueError("Review partition mismatch")
        items: list[dict[str, Any]] = []
        for eid, row in candidates.items():
            items.append(
                {
                    "experiment_id": eid,
                    "recommended_disposition": row["recommended_disposition"],
                    "scope": row["recommended_scope"],
                    "candidate_sha256": row["candidate_sha256"],
                    "candidate_path": row["candidate_path"].removeprefix("research/"),
                    "owner_decision": decisions.get(eid),
                    **_replay_metadata(root, row),
                }
            )
        return {
            **result,
            "status": "verified",
            "candidate_count": len(candidates),
            "owner_decisions": len(decisions),
            "pending_owner_count": len(pending),
            "snapshot_sha256": snapshot_hash,
            "items": items,
        }
    except (OSError, ValueError, TypeError, KeyError, UnicodeError):
        return {**result, "status": "invalid"}


def read_local_data_reviews(research_root: Path) -> dict[str, Any]:
    root = research_root.resolve()
    reports = root / "reports"
    legacy = _read_local_data_review_batch(root, None)
    if not reports.is_dir() or reports.is_symlink():
        return legacy
    batches: set[str] = set()
    try:
        for p in reports.iterdir():
            match = _NAME.fullmatch(p.name)
            if match and match[2] is not None:
                batches.add(match[2])
    except OSError:
        return {**legacy, "status": "invalid"}
    if not batches:
        return legacy
    results = [
        legacy,
        *(_read_local_data_review_batch(root, batch) for batch in sorted(batches)),
    ]
    if any(x["status"] == "invalid" for x in results):
        return {**legacy, "status": "invalid"}
    verified = [x for x in results if x["status"] == "verified"]
    if not verified:
        return legacy
    items: list[dict[str, Any]] = []
    ids: set[str] = set()
    for result in verified:
        for item in _rows(result["items"]):
            eid = str(item["experiment_id"])
            if eid in ids:
                return {**legacy, "status": "invalid"}
            ids.add(eid)
            items.append(item)
    decisions = sum(item["owner_decision"] is not None for item in items)
    return {
        **legacy,
        "status": "verified",
        "items": items,
        "candidate_count": len(items),
        "owner_decisions": decisions,
        "pending_owner_count": len(items) - decisions,
        "snapshot_hashes": [x["snapshot_sha256"] for x in verified],
    }
