"""Read-only progress from synthetic immutable markers; no experiment launched."""

import json

from src.dashboard.d01_local_progress import TOTAL_ARMS, local_d01_progress
from src.research.d01_native_runner import RUN_SCHEMA


def write(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def test_live_progress_reads_only_configured_path(tmp_path, monkeypatch):
    monkeypatch.delenv("MHRN_D01_LIVE_PATH", raising=False)
    assert local_d01_progress()["status"] == "NOT_CONFIGURED"
    root = tmp_path / "EXP-LOCAL-D01-test"
    monkeypatch.setenv("MHRN_D01_LIVE_PATH", str(root))
    assert local_d01_progress()["status"] == "NOT_STARTED"
    root.mkdir()
    (root / "progress").mkdir()
    write(
        root / "started.json",
        {
            "schema": RUN_SCHEMA,
            "source": {"commit": "synthetic"},
            "frozen_sha256": "a" * 64,
        },
    )
    assert local_d01_progress()["status"] == "STARTING"
    marker = {
        "schema": RUN_SCHEMA,
        "classification": "PROGRESS_NOT_OUTCOME",
        "status": "TRAINING",
        "completed_arms": 0,
        "completed_training_episodes": 40,
        "completed_holdout_episodes": 0,
    }
    write(root / "progress" / "00000001.json", marker)
    write(root / "progress" / "00000002.tmp", {"invalid": "unfinished"})
    result = local_d01_progress()
    assert (
        result["status"] == "TRAINING"
        and result["progress"]["completed_training_episodes"] == 40
    )
    assert result["launch_allowed"] is False and result["scientific_evidence"] is False
    write(
        root / "invalid.json",
        {
            "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
            "reason": "test-only",
        },
    )
    assert local_d01_progress()["status"] == "INVALID"


def test_complete_without_exact_analysis_fails_closed(tmp_path, monkeypatch):
    root = tmp_path / "EXP-LOCAL-D01-test"
    root.mkdir()
    (root / "progress").mkdir()
    monkeypatch.setenv("MHRN_D01_LIVE_PATH", str(root))
    write(
        root / "started.json",
        {
            "schema": RUN_SCHEMA,
            "source": {"commit": "synthetic"},
            "frozen_sha256": "a" * 64,
        },
    )
    write(
        root / "progress" / "00000001.json",
        {
            "schema": RUN_SCHEMA,
            "classification": "PROGRESS_NOT_OUTCOME",
            "status": "COMPLETE",
            "completed_arms": TOTAL_ARMS,
            "completed_training_episodes": 57600,
            "completed_holdout_episodes": 8640,
        },
    )
    assert local_d01_progress()["status"] == "STATUS_UNAVAILABLE"
