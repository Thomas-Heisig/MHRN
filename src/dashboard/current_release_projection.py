"""Derive current release tasks from the actual local research records.

Historical release records are not reevaluated. Unknown proof remains open.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, cast

from .review_inbox import build_review_inbox

_REVIEW_IDS = {"EXP-GEN-0041", "EXP-S6-SEM-CL-003"}
_EVAL_ID = "EXP-LOCAL-EVAL003-V2-20270101"


def _mapping(value: object) -> dict[str, Any]:
    return cast(dict[str, Any], value) if isinstance(value, dict) else {}


def _text_list(value: object) -> list[str]:
    return (
        [v for v in cast(list[object], value) if isinstance(v, str)]
        if isinstance(value, list)
        else []
    )


def _eval_completed(root: Path) -> bool:
    base = root / "experiments" / _EVAL_ID
    manifest = base / "manifest.json"
    # Exact immutable technical review records the independent raw recount, including the manifest digest.
    try:
        raw = manifest.read_bytes()
        report = (base / "technical-review-local.md").read_text(encoding="utf-8")
        data = _mapping(json.loads(raw))
        valid = _mapping(data.get("validity"))
        results = _mapping(data.get("results"))
        return (
            data.get("experiment_id") == _EVAL_ID
            and data.get("experiment_status") == "completed"
            and valid.get("valid") is True
            and valid.get("runtime_error_count") == 0
            and valid.get("fatal_error_count") == 0
            and results.get("protocol") == "brian2_precision_diagnostic_v2"
            and results.get("status") == "COMPLETE_BOUNDED_DIAGNOSTIC_REVIEW_PENDING"
            and hashlib.sha256(raw).hexdigest() in report
            and "7/7 conditions completed" in report
            and "one-use local authorization consumed" in report
        )
    except (OSError, ValueError, UnicodeError):
        return False


def project_current_release(
    record: dict[str, object], research_root: Path | None
) -> dict[str, object]:
    """Return a derived current view, never write back or change any gate/EVID."""
    result = dict(record)
    if research_root is None or not (research_root / "experiments").is_dir():
        result["task_projection"] = {
            "status": "unavailable",
            "source": "research registry",
        }
        return result
    original_open = _text_list(record.get("open"))
    if not any(
        "complete remaining Human Reviews including" in item for item in original_open
    ):
        return result
    try:
        inbox = build_review_inbox(research_root)
        verified = {
            str(r.get("experiment_id"))
            for r in cast(list[dict[str, Any]], inbox["completed_items"])
        }
        pending = {
            str(r.get("experiment_id"))
            for r in cast(list[dict[str, Any]], inbox["items"])
        }
        named_done = _REVIEW_IDS.intersection(verified).difference(pending)
        eval_done = _eval_completed(research_root)
    except (OSError, ValueError, KeyError, TypeError):
        result["task_projection"] = {
            "status": "unavailable",
            "source": "research registry",
        }
        return result
    opened: list[str] = []
    completed = _text_list(record.get("completed"))
    review_count = int(inbox["open"])
    local = _mapping(inbox.get("local_data_reviews"))
    local_status = (
        f"Lokale DATA-Interpretationen: {local['owner_decisions']}/{local['candidate_count']} entschieden, {local['pending_owner_count']} offen."
        if local.get("status") == "verified"
        else "Lokale DATA-Interpretationen: nicht verifiziert."
    )
    if review_count:
        opened.append(
            f"Kanonische Human Reviews: {review_count} offen; {inbox['completed']} abgeschlossen. {local_status} Keine automatische EVID-Promotion."
        )
    elif local.get("status") != "verified" or local.get("pending_owner_count"):
        opened.append(local_status)
    for eid in sorted(_REVIEW_IDS):
        if eid in named_done:
            completed.append(
                f"{eid}: vorhandene menschliche Review-Entscheidung im kanonischen Register; keine automatische EVID-Promotion."
            )
        else:
            opened.append(
                f"{eid}: vollständige menschliche Review-Entscheidung nicht bestätigt."
            )
    for item in original_open:
        if item.startswith(
            "complete remaining Human Reviews including"
        ) or item.startswith(
            "complete remaining Human Reviews and independent replication"
        ):
            continue
        if item.startswith("record all subsequent external review and replication"):
            # Kept with the genuine external replication task, not counted twice.
            continue
        if item.startswith("obtain genuinely external independent replication"):
            opened.append(
                item
                + "; record all external outcomes without inferring positive results"
            )
        elif item.startswith(
            "Complete genuinely independent scientific replication and review"
        ):
            opened.append(
                "Separate immutable experiment DOI deposits and scoped software publication follow-up (docs/08-roadmap/TODO.md)."
            )
        elif (
            item.startswith("Obtain source-specific one-use authorization")
            and eval_done
        ):
            completed.append(
                "EVAL003-V2 executed under consumed one-use local authorization: 7/7 conditions, source-bound technical review; scientific interpretation/canonical review remains separate."
            )
        else:
            opened.append(item)
    result["open"] = list(dict.fromkeys(opened))
    result["completed"] = list(dict.fromkeys(completed))
    result["task_projection"] = {
        "status": "derived",
        "source": "research review inbox and exact EVAL003-V2 technical receipt",
        "canonical_open": review_count,
        "canonical_completed": inbox["completed"],
        "local_data_reviews": local_status,
        "historical_releases_unchanged": True,
        "automatic_evid_promotion": False,
        "original_open_count": len(original_open),
    }
    return result
