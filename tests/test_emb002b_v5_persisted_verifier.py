"""Regression coverage for immutable EMB-002-B V5 source provenance."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.verify_emb002b_transition_v5 import (
    EXP_ID,
    FROZEN_SOURCE_PATHS,
    verify_frozen_source_hashes,
)

ROOT = Path(__file__).resolve().parents[1]


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def test_source_freeze_checks_historical_bytes_not_current_checkout(
    tmp_path: Path,
) -> None:
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "config", "user.name", "Source Freeze Test")
    _git(tmp_path, "config", "core.autocrlf", "false")
    hashes = {}
    for key, path in FROZEN_SOURCE_PATHS.items():
        file = tmp_path / path
        file.parent.mkdir(parents=True, exist_ok=True)
        data = (key + "\n").encode()
        file.write_bytes(data)
        hashes[key] = hashlib.sha256(data).hexdigest()
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "frozen")
    frozen = _git(tmp_path, "rev-parse", "HEAD")

    source = tmp_path / FROZEN_SOURCE_PATHS["canonical_embodiment_source"]
    source.write_bytes(b"later runtime revision\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-qm", "later")

    verify_frozen_source_hashes(frozen, hashes, tmp_path)
    for key in FROZEN_SOURCE_PATHS:
        wrong_hashes = {**hashes, key: "0" * 64}
        with pytest.raises(AssertionError, match=key):
            verify_frozen_source_hashes(frozen, wrong_hashes, tmp_path)
    with pytest.raises(AssertionError, match="invalid source freeze commit"):
        verify_frozen_source_hashes("HEAD", hashes, tmp_path)
    with pytest.raises(subprocess.CalledProcessError):
        verify_frozen_source_hashes("0" * 40, hashes, tmp_path)


def test_persisted_v5_verification_keeps_pending_evidence_boundary() -> None:
    # Hosted CI fetches complete Git history. Do not silently skip missing
    # historical source objects or rewrite the archived experiment output.
    result = subprocess.run(
        [sys.executable, "scripts/verify_emb002b_transition_v5.py"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    receipt = json.loads(result.stdout)
    assert receipt["experiment_id"] == EXP_ID
    assert receipt["run_count"] == 192
    assert receipt["integrity"] is True
    assert receipt["human_review_status"] == "PENDING"
    assert receipt["scientific_evidence"] is False
