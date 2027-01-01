"""Synthetic Git fixtures for verification publication scope guards."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from scripts.check_verification_publish_scope import (
    ALLOWED,
    inspect,
    retain_verified_outputs,
    stage_verified_outputs,
)


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Synthetic verification scope fixture")
    git(root, "config", "user.email", "fixture@example.invalid")
    for relative in ALLOWED:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"synthetic": true}\n', encoding="utf-8")
    (root / "unrelated.txt").write_text("original\n", encoding="utf-8")
    git(root, "add", "--", *sorted(ALLOWED), "unrelated.txt")
    git(root, "commit", "-qm", "Synthetic fixture only")
    return root


def test_clean_scope_stages_only_existing_allowed_files(repo: Path) -> None:
    relative = "tests/test_baseline.json"
    (repo / relative).write_text('{"synthetic": "updated"}\n', encoding="utf-8")
    report = inspect(repo)
    assert report["publication_scope_clean"] is True
    assert report["changed_allowed"] == [relative]
    assert not report["unexpected_changed"]
    stage_verified_outputs(repo)
    assert git(repo, "diff", "--cached", "--name-only").splitlines() == [relative]


def test_unknown_tracked_and_untracked_paths_block_before_staging(repo: Path) -> None:
    allowed = repo / "tests/test_baseline.json"
    allowed.write_text('{"synthetic": "modified"}\n', encoding="utf-8")
    (repo / "unrelated.txt").write_text("unexpected\n", encoding="utf-8")
    untracked = repo / "untracked notes.txt"
    untracked.write_text("not a receipt\n", encoding="utf-8")
    report = inspect(repo)
    assert report["publication_scope_clean"] is False
    assert report["unexpected_changed"] == ["unrelated.txt"]
    assert report["untracked"] == ["untracked notes.txt"]
    with pytest.raises(ValueError, match="no commit is allowed"):
        stage_verified_outputs(repo)
    assert git(repo, "diff", "--cached", "--name-only") == ""
    assert untracked.read_text() == "not a receipt\n"
    assert (repo / "unrelated.txt").read_text() == "unexpected\n"


def test_staged_unrelated_change_cannot_hide_behind_worktree_restore(
    repo: Path,
) -> None:
    p = repo / "unrelated.txt"
    p.write_text("staged but unauthorized\n", encoding="utf-8")
    git(repo, "add", "unrelated.txt")
    p.write_text("original\n", encoding="utf-8")
    # A HEAD-only path diff can miss this retained unauthorized staged change.
    report = inspect(repo)
    assert report["unexpected_changed"] == ["unrelated.txt"]
    assert report["staged_paths"] == ["unrelated.txt"]
    with pytest.raises(ValueError, match="no commit is allowed"):
        stage_verified_outputs(repo)
    assert git(repo, "diff", "--cached", "--name-only").splitlines() == [
        "unrelated.txt"
    ]


def test_unexpected_rename_does_not_hide_deleted_original(repo: Path) -> None:
    source = repo / "unrelated.txt"
    target = repo / "renamed.txt"
    source.rename(target)
    git(repo, "add", "-A")
    report = inspect(repo)
    assert report["unexpected_changed"] == ["renamed.txt", "unrelated.txt"]
    with pytest.raises(ValueError):
        stage_verified_outputs(repo)


def test_missing_or_symlink_receipt_fails_closed(repo: Path, tmp_path: Path) -> None:
    relative = "tests/test_baseline.json"
    target = repo / relative
    target.unlink()
    assert inspect(repo)["invalid_allowed"] == {relative: "missing or not regular file"}
    with pytest.raises(ValueError):
        stage_verified_outputs(repo)
    outside = tmp_path / "not-a-receipt.json"
    outside.write_text("outside source", encoding="utf-8")
    try:
        target.symlink_to(outside)
    except OSError:
        pytest.skip("This host does not permit symbolic link creation")
    assert inspect(repo)["invalid_allowed"] == {
        relative: "symlink or outside repository"
    }
    with pytest.raises(ValueError):
        stage_verified_outputs(repo)
    with pytest.raises(ValueError):
        retain_verified_outputs(repo, tmp_path / "bundle")
    assert not (tmp_path / "bundle").exists()
    assert outside.read_text() == "outside source"


def test_receipt_bundle_retains_only_exact_seven_public_paths(
    repo: Path, tmp_path: Path
) -> None:
    (repo / "unrelated.txt").write_text("unexpected\n", encoding="utf-8")
    (repo / "untracked.txt").write_text("not a receipt\n", encoding="utf-8")
    output = tmp_path / "bundle"
    digest = retain_verified_outputs(repo, output)
    manifest_path = output / "receipt-bundle-manifest.json"
    assert hashlib.sha256(manifest_path.read_bytes()).hexdigest() == digest
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["publication_scope_clean"] is False
    assert set(manifest["files"]) == ALLOWED
    assert manifest["source_commit"] == git(repo, "rev-parse", "HEAD").strip()
    for relative, record in manifest["files"].items():
        data = (output / relative).read_bytes()
        assert hashlib.sha256(data).hexdigest() == record["sha256"]
        assert len(data) == record["size_bytes"]
    assert {
        p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()
    } == ALLOWED | {"receipt-bundle-manifest.json"}
    with pytest.raises(ValueError):
        stage_verified_outputs(repo)
    assert git(repo, "diff", "--cached", "--name-only") == ""
