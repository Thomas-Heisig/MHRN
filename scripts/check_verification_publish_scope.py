"""Diagnose and enforce the existing verification-refresh publication boundary.

Only the original seven generated files may be committed. Inventory reports
paths and types, never file contents. A sealed artifact bundle may preserve the
seven intended public receipts when a later Git publication guard fails.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

ALLOWED = frozenset(
    {
        "tests/test_baseline.json",
        "research/generated/verification/determinism_infrastructure.json",
        "research/generated/verification/phase_b_gate_status.json",
        "research/generated/verification/restore_determinism.json",
        "research/generated/verification/single_listener.json",
        "research/generated/verification/structural_e2e.json",
        "research/generated/verification/structural_live_loop.json",
    }
)


def _git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=root)


def _paths(raw: bytes) -> list[str]:
    return sorted(os.fsdecode(path) for path in raw.split(b"\0") if path)


def inspect(root: Path) -> dict[str, Any]:
    """Read-only repository path inventory; no cleanup or staging."""
    root = root.resolve()
    # Inspect index and worktree separately as well as against HEAD. A staged
    # unauthorized change must not be hidden by an unstaged restore to HEAD.
    staged = set(
        _paths(
            _git(root, "diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD")
        )
    )
    unstaged = set(_paths(_git(root, "diff", "--no-renames", "--name-only", "-z")))
    changed = (
        set(_paths(_git(root, "diff", "--no-renames", "--name-only", "-z", "HEAD")))
        | staged
        | unstaged
    )
    untracked = _paths(_git(root, "ls-files", "--others", "--exclude-standard", "-z"))
    tracked = set(_paths(_git(root, "ls-files", "-z", "--", *sorted(ALLOWED))))
    invalid: dict[str, str] = {}
    for relative in sorted(ALLOWED):
        path = root / relative
        if relative not in tracked:
            invalid[relative] = "not tracked"
        elif path.is_symlink() or not path.resolve().is_relative_to(root):
            invalid[relative] = "symlink or outside repository"
        elif not path.is_file():
            invalid[relative] = "missing or not regular file"
    return {
        "changed_allowed": sorted(changed & ALLOWED),
        "staged_paths": sorted(staged),
        "unstaged_paths": sorted(unstaged),
        "unexpected_changed": sorted(changed - ALLOWED),
        "untracked": untracked,
        "invalid_allowed": invalid,
        "publication_scope_clean": not (changed - ALLOWED or untracked or invalid),
    }


def stage_verified_outputs(root: Path) -> None:
    report = inspect(root)
    print(json.dumps({"stage": "publication_guard", **report}, ensure_ascii=True))
    if not report["publication_scope_clean"]:
        raise ValueError("Unexpected changes during verification; no commit is allowed")
    changed = report["changed_allowed"]
    if changed:
        _git(root, "add", "--", *changed)


def retain_verified_outputs(root: Path, destination: Path) -> str:
    """Preserve exactly the intended public receipt files, not unrelated data.

    This bundle is a diagnostic copy, not permission to commit. The workflow
    invokes it only after successful native tests, CI revalidation and gate
    evaluation. A bad scope still fails separately in stage_verified_outputs.
    """
    root = root.resolve()
    resolved_destination = destination.resolve()
    if (
        not destination.is_absolute()
        or resolved_destination.is_relative_to(root)
        or destination.exists()
        or destination.is_symlink()
    ):
        raise ValueError(
            "Receipt bundle must be a new absolute directory outside the checkout"
        )
    inventory = inspect(root)
    if inventory["invalid_allowed"]:
        raise ValueError(
            "Cannot retain missing, untracked or unsafe verification output"
        )
    payloads = {
        relative: (root / relative).read_bytes() for relative in sorted(ALLOWED)
    }
    manifest = {
        "schema_version": 1,
        "classification": "verified_engineering_receipts_pending_git_publication",
        "source_commit": _git(root, "rev-parse", "HEAD").decode("ascii").strip(),
        "publication_scope_clean": inventory["publication_scope_clean"],
        "files": {
            relative: {
                "sha256": hashlib.sha256(data).hexdigest(),
                "size_bytes": len(data),
            }
            for relative, data in payloads.items()
        },
    }
    destination.mkdir(mode=0o700, parents=False, exist_ok=False)
    for relative, data in payloads.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as writer:
            writer.write(data)
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    with (destination / "receipt-bundle-manifest.json").open("xb") as writer:
        writer.write(manifest_bytes)
    return hashlib.sha256(manifest_bytes).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--inspect", metavar="STAGE")
    group.add_argument("--stage", action="store_true")
    group.add_argument("--retain-verified-output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.inspect is not None:
            print(
                json.dumps({"stage": args.inspect, **inspect(root)}, ensure_ascii=True)
            )
        elif args.stage:
            stage_verified_outputs(root)
        else:
            print(
                "Staged receipt bundle manifest SHA256: "
                + retain_verified_outputs(root, args.retain_verified_output)
            )
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Verification publication guard: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
