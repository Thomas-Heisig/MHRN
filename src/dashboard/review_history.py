"""Read-only projection of an existing completed canonical review.

The caller applies the inbox's existing review-validity predicate. No review is
created, and stored digest metadata is not asserted to be newly verified.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast


def completed_review_row(
    root: Path, artifact: Path, review: Path, experiment_id: str, kind: str
) -> dict[str, Any]:
    """Project only local canonical record metadata and source-file locators."""

    def relative(p: Path) -> str | None:
        try:
            return p.resolve().relative_to(root.resolve()).as_posix()
        except (OSError, ValueError):
            return None

    def load(p: Path) -> dict[str, Any]:
        if relative(p) is None:
            return {}
        try:
            value = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return {}
        return cast(dict[str, Any], value) if isinstance(value, dict) else {}

    r = load(review)
    t = load(artifact) if artifact.suffix.lower() == ".json" else {}
    return {
        "kind": kind,
        "experiment_id": experiment_id,
        "artifact_path": relative(artifact),
        "review_path": relative(review),
        "review_status": r.get("review_status"),
        "reviewed_at": r.get("reviewed_at"),
        "research_question_id": t.get("research_question_id")
        or t.get("research_question"),
        "report_id": r.get("report_id"),
        "recorded_target_digest": r.get("artifact_content_digest")
        or r.get("report_content_digest"),
        "classification": "recorded_canonical_review_not_automatic_evidence",
    }
