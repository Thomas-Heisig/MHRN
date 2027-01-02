"""Read-only local D01 progress from one operator-configured campaign.

No request parameter selects a path, starts a run, changes a scientific
artifact, or accepts evidence. Markers are immutable files emitted by runner.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, cast

from src.research.d01_native_plan import (
    CONDITIONS,
    HOLDOUT_EPISODES,
    SEEDS,
    TASKS,
    TRAIN_EPISODES,
)
from src.research.d01_native_plan import SCHEMA as PLAN_SCHEMA
from src.research.d01_native_runner import RUN_SCHEMA

MAX_BYTES = 1024**2
TOTAL_ARMS = len(TASKS) * len(SEEDS) * len(CONDITIONS)


def _read(path: Path, root: Path) -> dict[str, Any]:
    actual = path.resolve(strict=True)
    if (
        path.is_symlink()
        or not actual.is_relative_to(root)
        or actual.stat().st_size > MAX_BYTES
    ):
        raise ValueError("unsafe or excessive progress marker")
    value: object = json.loads(actual.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("invalid progress object")
    return cast(dict[str, Any], value)


def _status(status: str, **fields: Any) -> dict[str, Any]:
    return {
        "schema": "MHRN_D01_READ_ONLY_PROGRESS_V1",
        "status": status,
        "launch_allowed": False,
        "scientific_evidence": False,
        "persisted": False,
        **fields,
    }


def local_d01_progress() -> dict[str, Any]:
    configured = os.environ.get("MHRN_D01_LIVE_PATH")
    if not configured:
        return _status("NOT_CONFIGURED")
    path = Path(configured)
    if not path.is_absolute() or not path.name.startswith("EXP-LOCAL-D01-"):
        return _status("STATUS_UNAVAILABLE")
    if not path.exists():
        return _status("NOT_STARTED", run_id=path.name)
    try:
        if path.is_symlink():
            raise ValueError("symlink campaign path")
        root = path.resolve(strict=True)
        started = _read(root / "started.json", root)
        if started.get("schema") != RUN_SCHEMA or not isinstance(
            started.get("source"), dict
        ):
            raise ValueError("unrecognized campaign")
        source = cast(dict[str, Any], started["source"]).get("commit", "")
        progress = root / "progress"
        if progress.is_symlink():
            raise ValueError("symlink progress path")
        names = sorted(
            f
            for f in progress.glob("*.json")
            if re.fullmatch(r"[0-9]{8}\.json", f.name)
        )
        if not names:
            return _status("STARTING", run_id=path.name, source=source)
        marker = _read(names[-1], root)
        if (
            marker.get("schema") != RUN_SCHEMA
            or marker.get("classification") != "PROGRESS_NOT_OUTCOME"
        ):
            raise ValueError("unrecognized progress marker")
        for key, limit in (
            ("completed_arms", TOTAL_ARMS),
            ("completed_training_episodes", TOTAL_ARMS * TRAIN_EPISODES),
            ("completed_holdout_episodes", TOTAL_ARMS * HOLDOUT_EPISODES),
        ):
            value = marker.get(key)
            if type(value) is not int or not 0 <= value <= limit:
                raise ValueError("invalid progress count")
        response = _status(
            str(marker.get("status")),
            run_id=path.name,
            source=source,
            progress=marker,
            frozen_sha256=started.get("frozen_sha256"),
        )
        if (root / "invalid.json").is_file():
            invalid = _read(root / "invalid.json", root)
            if invalid.get("classification") != "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE":
                raise ValueError("unrecognized invalid marker")
            response["status"] = "INVALID"
            response["invalid_reason"] = str(invalid.get("reason", ""))[:500]
        elif marker.get("status") == "COMPLETE":
            analysis = _read(root / "analysis.json", root)
            if (
                analysis.get("schema") != PLAN_SCHEMA
                or analysis.get("classification")
                != "LOCAL_DATA_CANDIDATE_REQUIRES_REVIEW"
                or analysis.get("arms") != TOTAL_ARMS
                or analysis.get("evidence_promoted") is not False
                or analysis.get("source_commit") != source
                or analysis.get("frozen_sha256") != started.get("frozen_sha256")
            ):
                raise ValueError("completed marker lacks exact candidate analysis")
            response["candidate_analysis"] = {
                "classification": analysis["classification"],
                "all_predeclared_requirements_met": analysis[
                    "all_predeclared_requirements_met"
                ],
                "numeric_requirements_met": analysis["numeric_requirements_met"],
                "primary_inference_requirements_met": analysis[
                    "primary_inference_requirements_met"
                ],
                "evidence_promoted": False,
            }
        return response
    except (OSError, ValueError, TypeError, KeyError):
        return _status("STATUS_UNAVAILABLE", run_id=path.name)
