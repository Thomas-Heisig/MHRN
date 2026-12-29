"""Verify immutable historical source provenance; never execute an experiment."""

from __future__ import annotations

import hashlib
import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest

from scripts.verify_emb002a_proprioception_v3 import (
    FROZEN_SOURCE_PATHS,
    main,
    verify_frozen_source_hashes,
)


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        [
            "git",
            "-c",
            "user.name=Frozen Provenance Test",
            "-c",
            "user.email=frozen-provenance@example.invalid",
            *args,
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout.strip()


def record(root: Path, *, omit: str | None = None) -> tuple[str, dict[str, str]]:
    git(root, "init", "--quiet")
    hashes: dict[str, str] = {}
    for key, relative in FROZEN_SOURCE_PATHS.items():
        if key == omit:
            continue
        data = f"synthetic immutable {key}\n".encode("utf-8")
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        hashes[key] = hashlib.sha256(data).hexdigest()
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "Record synthetic executed source")
    return git(root, "rev-parse", "HEAD"), hashes


def test_frozen_sources_remain_valid_after_current_source_changes(
    tmp_path: Path,
) -> None:
    commit, expected = record(tmp_path)
    for relative in FROZEN_SOURCE_PATHS.values():
        (tmp_path / relative).write_bytes(b"Later unrelated source development\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "--quiet", "-m", "Change current synthetic source")
    verify_frozen_source_hashes(tmp_path, commit, expected)
    with pytest.raises(ValueError, match="Frozen source digest mismatch"):
        verify_frozen_source_hashes(
            tmp_path, git(tmp_path, "rev-parse", "HEAD"), expected
        )


@pytest.mark.parametrize("invalid", ["HEAD", "--help", "a" * 39, "0" * 40, None])
def test_missing_or_invalid_recorded_commit_fails_closed(
    tmp_path: Path, invalid: object
) -> None:
    _, expected = record(tmp_path)
    with pytest.raises(ValueError, match="source freeze"):
        verify_frozen_source_hashes(tmp_path, invalid, expected)


def test_missing_recorded_path_fails_closed(tmp_path: Path) -> None:
    commit, expected = record(tmp_path, omit="runner_source")
    expected["runner_source"] = "0" * 64
    with pytest.raises(ValueError, match="frozen source path is unavailable"):
        verify_frozen_source_hashes(tmp_path, commit, expected)


def test_changed_or_missing_recorded_digest_fails_closed(tmp_path: Path) -> None:
    commit, expected = record(tmp_path)
    wrong: Mapping[str, object] = {**expected, "runner_source": "0" * 64}
    with pytest.raises(
        ValueError, match="Frozen source digest mismatch: runner_source"
    ):
        verify_frozen_source_hashes(tmp_path, commit, wrong)
    del expected["preregistration"]
    with pytest.raises(ValueError, match="Missing or invalid frozen source digest"):
        verify_frozen_source_hashes(tmp_path, commit, expected)


def test_actual_persisted_v3_archive_read_only() -> None:
    assert main() == 0
