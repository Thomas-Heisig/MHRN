"""Read-only, byte-bound report decisions, separate from experiment reviews."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, cast

_BUNDLE = re.compile(r"human-review-(\d{8})")
_PACKET = re.compile(r"REVIEW-(?:CAND|HIST)-[A-Z0-9-]+\.json")
_HASH = re.compile(r"[a-f0-9]{64}")
_TYPES = {
    "owner-interpretation": "owner_interpretation_decision_for_imported_report",
    "owner-sighting": "owner_sighting_acknowledgement",
    "owner-provenance": "owner_historical_provenance_reconciliation_attestation",
    "owner-confirmation": "owner_confirmation_of_existing_bounded_interpretation",
}
_MAX_BYTES = 128_000


def _read(path: Path) -> tuple[dict[str, Any], str, int]:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > _MAX_BYTES:
        raise ValueError("Invalid report record")
    data = path.read_bytes()
    if len(data) > _MAX_BYTES:
        raise ValueError("Invalid report record")
    value: object = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError("Invalid report record")
    return cast(dict[str, Any], value), hashlib.sha256(data).hexdigest(), len(data)


def _mapping(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Expected object")
    return cast(dict[str, Any], value)


def _rows(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise ValueError("Invalid bundle rows")
    rows = cast(list[object], value)
    if len(rows) > 128:
        raise ValueError("Invalid bundle rows")
    return [_mapping(item) for item in rows]


def _text(value: object, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("Missing or oversized record field")
    return value


def _digest(value: object) -> str:
    digest = _text(value, 64)
    if not _HASH.fullmatch(digest):
        raise ValueError("Invalid digest")
    return digest


def _date(value: object) -> datetime:
    date = datetime.fromisoformat(_text(value, 64))
    if date.tzinfo is None:
        raise ValueError("Missing timezone")
    return date


def _bound_json(
    folder: Path, relative: str, prefix: str, entries: dict[str, dict[str, Any]]
) -> tuple[dict[str, Any], str]:
    if not relative.startswith(prefix) or "/" in relative[len(prefix) :]:
        raise ValueError("Non-local report path")
    name = relative[len(prefix) :]
    if name in {"", ".", ".."} or any(char in name for char in ("\\", ":", "\x00")):
        raise ValueError("Invalid report path")
    row = entries.get("research/" + relative)
    if row is None:
        raise ValueError("Unbound report path")
    value, digest, size = _read(folder / name)
    if digest != _digest(row.get("sha256")) or size != row.get("bytes"):
        raise ValueError("Report bytes mismatch")
    return value, digest


def _bundle(folder: Path, date: str) -> list[dict[str, Any]]:
    manifest, _, _ = _read(folder / f"OWNER-DECISION-BUNDLE-MANIFEST-{date}.json")
    if (
        manifest.get("schema_version") != 1
        or manifest.get("bundle_record_type")
        != "append_only_owner_review_and_technical_reconciliation"
        or manifest.get("scientific_evidence") is not False
        or manifest.get("automatic_evid_promotion") is not False
        or manifest.get("independent_external_review") is not False
        or manifest.get("new_evidence_count") != 0
    ):
        raise ValueError("Bundle crosses report boundary")
    entries: dict[str, dict[str, Any]] = {}
    for row in _rows(manifest.get("files")):
        path = _text(row.get("path"))
        if path in entries:
            raise ValueError("Duplicate bundle path")
        entries[path] = row
    events = _rows(manifest.get("owner_events"))
    if manifest.get("owner_event_count") != len(events):
        raise ValueError("Wrong event count")
    prefix = f"reports/{folder.name}/"
    packets: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    for event in events:
        full_path = _text(event.get("path"))
        if full_path.startswith("research/experiments/"):
            continue  # Canonical experiment reviews use their existing inbox.
        if not full_path.startswith("research/" + prefix) or full_path in seen:
            raise ValueError("Invalid report event path")
        seen.add(full_path)
        relative = full_path.removeprefix("research/")
        name = relative.removeprefix(prefix)
        packet_name, separator, suffix = name.partition(".json.")
        packet_name += ".json"
        kind = suffix.removesuffix(".json")
        if (
            not separator
            or not suffix.endswith(".json")
            or kind not in _TYPES
            or not _PACKET.fullmatch(packet_name)
        ):
            raise ValueError("Unrecognized report event")
        packet_path = prefix + packet_name
        packet, packet_digest = _bound_json(folder, packet_path, prefix, entries)
        record, record_digest = _bound_json(folder, relative, prefix, entries)
        if (
            record.get("schema_version") != 1
            or record.get("record_type") != _TYPES[kind]
            or record.get("artifact_path") != packet_path
            or record.get("artifact_content_digest") != packet_digest
            or _digest(event.get("packet_sha256")) != packet_digest
            or record.get("decision_literal") != event.get("literal")
            or record.get("independent_external_review") is not False
            or record.get("automatic_evid_promotion") is not False
            or (
                kind != "owner-sighting"
                and record.get("canonical_experiment_review") is not False
            )
            or record.get("canonical_experiment_review") is True
            or "signature" not in record
            or record.get("signature") is not None
        ):
            raise ValueError("Report decision mismatch")
        if kind == "owner-confirmation":
            if (
                record.get("scientific_evidence_promotion") is not False
                or record.get("new_evidence") is not False
                or record.get("new_scientific_interpretation_decision") is not False
            ):
                raise ValueError("Historical confirmation exceeds scope")
        elif record.get("scientific_evidence") is not False:
            raise ValueError("Report is not non-evidential")
        if kind == "owner-interpretation" and (
            record.get("review_status") != "accepted_as_interpretation"
            or record.get("human_review_completed_for_this_interpretation") is not True
        ):
            raise ValueError("Unknown interpretation status")
        if kind == "owner-sighting" and (
            record.get("sighting_status") != "ACKNOWLEDGED"
            or record.get("human_review_completed_for_this_interpretation") is not False
        ):
            raise ValueError("Sighting is not a review")
        if kind == "owner-provenance" and (
            record.get("scientific_interpretation_decision") is not None
            or record.get("human_review_completed_for_this_interpretation") is not False
        ):
            raise ValueError("Provenance is not a review")
        recorded_at = _date(record.get("reviewed_at") or record.get("acknowledged_at"))
        if recorded_at != _date(_mapping(event.get("source")).get("timestamp")):
            raise ValueError("Event time mismatch")
        item = packets.setdefault(
            packet_path,
            {
                "packet_id": _text(packet.get("packet_id"), 120),
                "title": _text(packet.get("title"), 500),
                "packet_path": packet_path,
                "packet_sha256": packet_digest,
                "events": [],
            },
        )
        # A previous sighting is displayed as history only; check exact linked bytes.
        previous = record.get("previous_sighting_path")
        if previous is not None:
            if previous != packet_path + ".owner-sighting.json":
                raise ValueError("Invalid prior sighting path")
            previous_record, prior_digest = _bound_json(
                folder, _text(previous), prefix, entries
            )
            if (
                prior_digest != record.get("previous_sighting_sha256")
                or previous_record.get("artifact_path") != packet_path
                or previous_record.get("record_type") != _TYPES["owner-sighting"]
            ):
                raise ValueError("Invalid prior sighting")
        event_view: dict[str, Any] = {
            "kind": kind,
            "decision": _text(record.get("decision_literal"), 500),
            "recorded_at": recorded_at.isoformat(),
            "scope": _text(record.get("scope")) if record.get("scope") else None,
            "record_sha256": record_digest,
            "prior_sighting_bound": previous is not None,
        }
        cast(list[dict[str, Any]], item["events"]).append(event_view)
    for packet_view in packets.values():
        cast(list[dict[str, Any]], packet_view["events"]).sort(
            key=lambda row: _date(row["recorded_at"])
        )
    return list(packets.values())


def read_report_owner_decisions(research_root: Path) -> dict[str, Any]:
    """Project validated public-to-the-local-dashboard metadata, never write."""
    root = research_root.resolve()
    reports = root / "reports"
    result: dict[str, Any] = {
        "status": "not_available",
        "packet_count": 0,
        "event_count": 0,
        "items": [],
        "canonical_experiment_review": False,
        "scientific_evidence": False,
        "independent_external_review": False,
    }
    if reports.is_symlink() or not reports.is_dir():
        return result
    try:
        directories = sorted(
            folder
            for folder in reports.iterdir()
            if _BUNDLE.fullmatch(folder.name)
            and (
                folder / f"OWNER-DECISION-BUNDLE-MANIFEST-{folder.name[-8:]}.json"
            ).exists()
        )
    except OSError:
        return {**result, "status": "invalid"}
    if not directories:
        return result
    if len(directories) > 32:
        return {**result, "status": "invalid"}
    records: list[dict[str, Any]] = []
    for folder in directories:
        if folder.is_symlink() or not folder.is_dir():
            return {**result, "status": "invalid"}
        match = _BUNDLE.fullmatch(folder.name)
        assert match is not None
        try:
            records.extend(_bundle(folder, match.group(1)))
        except (OSError, ValueError, TypeError):
            return {**result, "status": "invalid"}
    return {
        **result,
        "status": "byte_verified",
        "packet_count": len(records),
        "event_count": sum(len(cast(list[object], row["events"])) for row in records),
        "items": records,
    }
