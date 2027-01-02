"""One-use CPU-only A0 authorization, independent of all other study receipts."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil

from src.dashboard.gate_a_receipt import load_node_receipt
from src.research import a0_comparison as a0

# Reuse only independently verified read-only engineering source/CI/environment
# checks. No GEN001 authorization, scientific runner or plan can authorize A0.
from src.research.gen001_v2_authority import (
    environment,
    gate_receipt,
    git_source,
    source_files,
)

SCHEMA = "MHRN_A0_CPU_LOCAL_AUTHORIZATION_V1"
CONSUMED = "MHRN_A0_CPU_LOCAL_CONSUMED_V1"
ID_PATTERN = re.compile(r"EXP-[A-Za-z0-9][A-Za-z0-9_-]{0,59}")
FLAGS = (
    "reviewed_exact_plan_approved",
    "explicit_cpu_only_launch_approved",
    "idle_verified",
    "gates_verified",
)
LIMITS = {
    "max_arms": a0.MAX_ARMS,
    "max_arm_seconds": a0.ARM_TIMEOUT,
    "max_stage_seconds": a0.STAGE_TIMEOUT,
    "max_arm_raw_bytes": a0.MAX_ARM_RAW,
    "max_stage_raw_bytes": a0.MAX_STAGE_RAW,
    "max_rss_bytes": 8 * a0.GIB,
    "min_available_ram_bytes": 4 * a0.GIB,
    "min_free_disk_bytes": 8 * a0.GIB,
}
REQUIRED_NODES = (
    "tests/test_a0_comparison.py::test_exact_plan_and_552_cpu_arms",
    "tests/test_a0_comparison.py::test_tiny_native_and_playground_receipts",
    "tests/test_a0_comparison.py::test_reducer_rejects_mutated_or_partial_trace",
    "tests/test_a0_comparison.py::test_nan_is_preserved_as_invalid",
    "tests/test_a0_comparison.py::test_disjoint_authorization_and_no_retry",
    "tests/test_a0_comparison.py::test_failed_arm_stops_campaign",
    "tests/test_a0_comparison.py::test_synthetic_seed_worker_and_raw_readback",
    "tests/test_a0_comparison.py::test_raw_budget_and_alias_failure_remain_visible",
    "tests/test_a0_comparison.py::test_exact_supervisor_and_windows_redirector",
    "tests/test_a0_comparison.py::test_immutable_monitor_timeout_and_invalid_marker",
    "tests/test_a0_comparison.py::test_immutable_monitor_concurrent_552_marker_pairs",
)


def safe(root: Path, path: Path) -> Path:
    root = root.resolve(strict=True)
    a0.require(
        path.is_relative_to(root) and path.resolve().is_relative_to(root),
        "unsafe local path",
    )
    for p in (path, *path.parents):
        if p.is_relative_to(root):
            a0.require(
                not p.is_symlink() and not p.is_junction(), "unsafe linked local path"
            )
    return path


def authorization_path(root: Path, identifier: str) -> Path:
    a0.require(ID_PATTERN.fullmatch(identifier) is not None, "unsafe A0 experiment ID")
    root = root.resolve(strict=True)
    return safe(
        root, root / "artifacts/a0-cpu-v1/authorization" / (identifier + ".json")
    )


def read_object(path: Path, max_bytes: int = 512 * 1024) -> dict[str, Any]:
    a0.require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= max_bytes,
        "missing or oversized A0 receipt",
    )
    raw = path.read_bytes()
    a0.require(len(raw) <= max_bytes, "oversized A0 receipt")
    return a0.decode(raw)


def write_exclusive(path: Path, value: object) -> None:
    raw = a0.json_bytes(value) + b"\n"
    a0.require(len(raw) <= 16 * 1024**2, "receipt byte budget exceeded")
    with path.open("xb") as file:
        file.write(raw)
        file.flush()
        os.fsync(file.fileno())


def expected_freeze(root: Path, identifier: str) -> dict[str, Any]:
    root = root.resolve(strict=True)
    authorization_path(root, identifier)
    # environment() checks CPython/Windows/THOMAS-PC and exact numeric environment.
    env = environment()
    commit = git_source(root)
    tracked = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "--",
            "artifacts/a0-cpu-v1/authorization/",
        ],
        capture_output=True,
        check=True,
        timeout=20,
    ).stdout
    a0.require(not tracked, "A0 authorization directory must be untracked")
    arms = a0.reviewed_arms(root)
    sources = source_files(root)
    a0.require(
        all(
            name in sources
            for name in (
                "src/research/a0_comparison.py",
                "src/research/a0_comparison_authority.py",
                "src/research/a0_comparison_local.py",
            )
        ),
        "A0 adapter is not source-bound",
    )
    gates = gate_receipt(root)
    nodes = load_node_receipt(root)
    status, _ = nodes.evaluate(REQUIRED_NODES)
    a0.require(
        nodes.state == "ready" and status == "passed",
        "A0-specific CI receipt is not verified",
    )
    test_path = safe(root, root / "tests/test_a0_comparison.py")
    a0.require(test_path.is_file(), "A0 tests unavailable")
    metadata = a0.profile_metadata()  # initial states only, no membrane step
    a0.require(git_source(root) == commit, "source changed during local inspection")
    return {
        "schema": SCHEMA,
        "protocol": a0.PROTOCOL,
        "experiment_id": identifier,
        "package_sha256": a0.PACKAGE_SHA256,
        "arm_identity_sha256": a0.digest([arm.identity() for arm in arms]),
        "profiles": metadata,
        "profiles_sha256": a0.digest(metadata),
        "seeds": list(a0.SEEDS),
        "source_commit": commit,
        "source_sha256": a0.digest(sources),
        "test_source_sha256": a0.file_digest(test_path),
        "gate_receipt": gates,
        "a0_test_nodes": list(REQUIRED_NODES),
        "environment": env,
        "limits": dict(LIMITS),
        "scope": "A0 matched CPU membrane comparison only; no GPU, calibration, PAN, learning, registered experiment or evidence",
    }


def check_resources(root: Path) -> None:
    a0.require(
        psutil.virtual_memory().available >= LIMITS["min_available_ram_bytes"],
        "insufficient host RAM",
    )
    a0.require(
        shutil.disk_usage(root).free >= LIMITS["min_free_disk_bytes"],
        "insufficient disk reserve",
    )


def _date(value: object) -> datetime:
    a0.require(isinstance(value, str), "authorization timestamp missing")
    parsed = datetime.fromisoformat(str(value))
    a0.require(parsed.tzinfo is not None, "authorization timestamp needs timezone")
    return parsed.astimezone(timezone.utc)


def _window(raw: dict[str, Any], now: datetime) -> None:
    issued, expires = _date(raw.get("issued_at")), _date(raw.get("expires_at"))
    a0.require(
        issued <= now < expires and 0 < (expires - issued).total_seconds() <= 1800,
        "A0 authorization expired or too broad",
    )


def _match(raw: dict[str, Any], expected: dict[str, Any]) -> None:
    a0.require(
        set(raw) == set(expected) | {"host_scope", "issued_at", "expires_at", *FLAGS}
        and all(raw.get(key) == value for key, value in expected.items()),
        "A0 receipt source/plan/budget mismatch",
    )
    a0.require(
        raw.get("host_scope") == "THOMAS-PC"
        and all(raw.get(flag) is True for flag in FLAGS),
        "A0 specific local owner approval/gates/idle missing",
    )


def validate(root: Path, identifier: str) -> dict[str, Any]:
    path = authorization_path(root, identifier)
    raw = read_object(path)
    a0.require(
        not path.with_suffix(".consumed.json").exists(),
        "A0 authorization already consumed",
    )
    _match(raw, expected_freeze(root, identifier))
    _window(raw, datetime.now(timezone.utc))
    check_resources(root)
    return raw


def consume(root: Path, identifier: str, expected: dict[str, Any]) -> Path:
    check = validate(root, identifier)
    path = authorization_path(root, identifier)
    a0.require(
        check == expected == read_object(path),
        "A0 owner receipt changed before consumption",
    )
    now = datetime.now(timezone.utc)
    _window(check, now)
    marker = safe(root, path.with_suffix(".consumed.json"))
    write_exclusive(
        marker,
        {
            "schema": CONSUMED,
            "experiment_id": identifier,
            "authorization_sha256": a0.file_digest(path),
            "source_commit": expected["source_commit"],
            "consumed_at": now.isoformat(),
        },
    )
    return marker


def verify_consumed(root: Path, identifier: str, expected: dict[str, Any]) -> None:
    path = authorization_path(root, identifier)
    marker = read_object(safe(root, path.with_suffix(".consumed.json")))
    raw = read_object(path)
    a0.require(raw == expected, "owner receipt changed after consumption")
    _match(raw, expected_freeze(root, identifier))
    a0.require(
        marker
        == {
            "schema": CONSUMED,
            "experiment_id": identifier,
            "authorization_sha256": a0.file_digest(path),
            "source_commit": expected["source_commit"],
            "consumed_at": marker.get("consumed_at"),
        },
        "missing exact consumed A0 receipt",
    )
    consumed_at = _date(marker.get("consumed_at"))
    _window(raw, consumed_at)
    a0.require(
        consumed_at <= datetime.now(timezone.utc), "future consumption timestamp"
    )
    for key, value in expected["environment"]["worker_environment"].items():
        a0.require(os.environ.get(key) == value, "CPU worker environment mismatch")
