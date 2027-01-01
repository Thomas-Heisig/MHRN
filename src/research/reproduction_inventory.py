"""Read-only inventory of historical runs, preserving duplicate embedded IDs."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, cast


def _read_record(path: Path) -> tuple[dict[str, Any], str]:
    payload = path.read_bytes()
    record = json.loads(payload)
    if not isinstance(record, dict):
        raise ValueError(f"Expected object: {path.name}")
    return cast(dict[str, Any], record), hashlib.sha256(payload).hexdigest()


def build_reproduction_inventory(root: Path) -> dict[str, Any]:
    """Collect path-addressed and digest-addressed history without modifying it."""
    root = root.resolve()
    rows: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    for path in sorted((root / "experiments").rglob("manifest.json")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            errors.append({"path": relative, "error": "unsafe path"})
            continue
        try:
            manifest, digest = _read_record(path)
            status = manifest.get("experiment_status", "unknown")
            validity = manifest.get("validity")
            valid = (
                cast(dict[str, Any], validity).get("valid")
                if isinstance(validity, dict)
                else None
            )
            simulation = manifest.get("simulation")
            protocol = (
                cast(dict[str, Any], simulation).get("protocol")
                if isinstance(simulation, dict)
                else None
            )
            results = manifest.get("results")
            if protocol is None and isinstance(results, dict):
                protocol = cast(dict[str, Any], results).get("protocol")
            rows.append(
                {
                    "path": relative,
                    "sha256": digest,
                    "experiment_id": manifest.get("experiment_id"),
                    "protocol": protocol,
                    "status": status,
                    "valid": valid,
                    "research_run_mode": manifest.get("research_run_mode"),
                    "review_boundary": (
                        "execution_result_needs_review"
                        if status == "completed" and valid is True
                        else "diagnostic_or_incomplete_only"
                    ),
                }
            )
        except (OSError, ValueError, TypeError) as exc:
            errors.append({"path": relative, "error": type(exc).__name__})
    ids = Counter(
        str(row["experiment_id"])
        for row in rows
        if isinstance(row["experiment_id"], str)
    )
    archive_path = root / "archive" / "experiment_index.json"
    archived: list[dict[str, Any]] = []
    if (
        archive_path.is_file()
        and not archive_path.is_symlink()
        and archive_path.resolve().is_relative_to(root)
    ):
        try:
            archive, digest = _read_record(archive_path)
            entries_raw = archive.get("experiments", {})
            if not isinstance(entries_raw, dict):
                raise ValueError("archive entries must be an object")
            entries = cast(dict[str, object], entries_raw)
            by_path = {row["path"]: row for row in rows}
            for key, entry_raw in sorted(entries.items()):
                if not isinstance(entry_raw, dict):
                    errors.append(
                        {
                            "path": "archive/experiment_index.json",
                            "error": "invalid archive entry",
                        }
                    )
                    continue
                entry = cast(dict[str, Any], entry_raw)
                original = entry.get("original_path")
                target = (
                    str(original).rstrip("/") + "/manifest.json"
                    if isinstance(original, str)
                    else None
                )
                row = by_path.get(target)
                expected = entry.get("manifest_sha256")
                archived.append(
                    {
                        "index_id": key,
                        "archive_index_sha256": digest,
                        "original_path": original,
                        "archived_manifest_sha256": expected,
                        "current_manifest_sha256": row["sha256"] if row else None,
                        "embedded_id": row["experiment_id"] if row else None,
                        "status": (
                            "exact_path_digest_match"
                            if row and row["sha256"] == expected
                            else (
                                "manifest_digest_changed"
                                if row
                                else "archive_only_or_workflow_path"
                            )
                        ),
                    }
                )
        except (OSError, ValueError, TypeError) as exc:
            errors.append(
                {"path": "archive/experiment_index.json", "error": type(exc).__name__}
            )
    return {
        "scientific_evidence": False,
        "read_only": True,
        "manifest_count": len(rows),
        "embedded_unique_ids": len(ids),
        "duplicate_embedded_ids": {
            key: value for key, value in ids.items() if value > 1
        },
        "manifest_outcomes": dict(Counter(str(row["status"]) for row in rows)),
        "completed_invalid": sum(
            row["status"] == "completed" and row["valid"] is False for row in rows
        ),
        "archive_record_count": len(archived),
        "archive_outcomes": dict(Counter(row["status"] for row in archived)),
        "manifests": rows,
        "archive_records": archived,
        "read_errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--research-root", required=True, type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            build_reproduction_inventory(args.research_root),
            indent=2,
            ensure_ascii=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
