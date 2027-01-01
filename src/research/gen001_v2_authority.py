"""One-use, owner-issued local authority for the prospective GEN001 V2 plan.

This module cannot issue approval or register a study. A plan/fixture/green test
is not an authorization. All actual launch permissions are outside Git.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, cast

import psutil

from src.ci_provenance import valid_ci_receipt
from src.dashboard.gate_a_receipt import (
    CI_ARTIFACT_PATH,
    NODE_RECEIPT_PATH,
    REQUIRED_TEST_NODES_BY_FILE,
    load_node_receipt,
)
from src.dashboard.verification import evaluate_test_baseline

AUTH_SCHEMA = "MHRN_GEN001_V2_LOCAL_AUTHORIZATION_V1"
CONSUMED_SCHEMA = "MHRN_GEN001_V2_LOCAL_CONSUMPTION_V1"
PROTOCOL = "learning_generalization_episode_v2"
ID_PATTERN = re.compile(r"EXP-[A-Za-z0-9][A-Za-z0-9_-]{0,59}")
GIB = 1024**3
FLAGS = (
    "gates_verified",
    "idle_verified",
    "explicit_local_launch_approved",
    "reviewed_prospective_plan_approved",
)
WORKER_ENVIRONMENT = {
    "CUDA_VISIBLE_DEVICES": "",
    "OMP_NUM_THREADS": "4",
    "OPENBLAS_NUM_THREADS": "4",
    "MKL_NUM_THREADS": "4",
    "NUMEXPR_NUM_THREADS": "4",
    "PYTHONDONTWRITEBYTECODE": "1",
}
LIMITS = {
    "minimum_host_available_bytes": 4 * GIB,
    "minimum_free_disk_bytes": 4 * GIB,
    "worker_max_rss_bytes": 8 * GIB,
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def json_bytes(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        check=True,
        timeout=30,
    ).stdout


def _safe_path(root: Path, path: Path) -> Path:
    root = root.resolve(strict=True)
    require(path.is_relative_to(root), "unsafe local path")
    require(path.resolve().is_relative_to(root), "unsafe local path target")
    for component in (path, *path.parents):
        if component.is_relative_to(root):
            require(
                not component.is_symlink() and not component.is_junction(),
                "unsafe local path link",
            )
    return path


def authorization_path(root: Path, experiment_id: str) -> Path:
    require(
        ID_PATTERN.fullmatch(experiment_id) is not None, "unsafe experiment identifier"
    )
    root = root.resolve(strict=True)
    return _safe_path(
        root,
        root / "artifacts" / "gen001-v2" / "authorization" / (experiment_id + ".json"),
    )


def _consumed_path(root: Path, experiment_id: str) -> Path:
    return _safe_path(
        root, authorization_path(root, experiment_id).with_suffix(".consumed.json")
    )


def _host() -> None:
    require(
        platform.system() == "Windows" and platform.node().upper() == "THOMAS-PC",
        "GEN001-V2 requires the approved THOMAS-PC Windows host",
    )
    require(
        platform.python_implementation() == "CPython"
        and sys.byteorder == "little"
        and sys.float_info.mant_dig == 53
        and sys.float_info.radix == 2,
        "unsupported local numerical environment",
    )


def environment() -> dict[str, Any]:
    _host()
    return {
        "system": platform.system(),
        "machine_node": platform.node(),
        "machine": platform.machine(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "numpy": importlib.metadata.version("numpy"),
        "psutil": importlib.metadata.version("psutil"),
        "byteorder": sys.byteorder,
        "worker_environment": dict(WORKER_ENVIRONMENT),
    }


def source_files(root: Path) -> dict[str, str]:
    root = root.resolve(strict=True)
    names = (
        _git(
            root,
            "ls-files",
            "-z",
            "--",
            "src/",
            "scripts/",
            "configs/",
            "research/proposals/PROPOSED-GEN001-V2-review.json",
            "research/protocols/",
            "research/preregistrations/",
            "research/registry/",
            "research/schemas/",
            "pyproject.toml",
            "requirements.txt",
        )
        .decode("utf-8")
        .split("\0")
    )
    result: dict[str, str] = {}
    for name in sorted(filter(None, names)):
        path = _safe_path(root, root / name)
        require(path.is_file(), f"missing source input: {name}")
        result[name] = digest(path.read_bytes())
    require(
        "research/proposals/PROPOSED-GEN001-V2-review.json" in result
        and "src/research/gen001_v2_plan.py" in result
        and "src/research/gen001_v2_authority.py" in result
        and "src/research/generalization_episode_v2.py" in result
        and "src/research/gen001_v2_local.py" in result
        and "src/research/gen001_v2_execution.py" in result,
        "prospective source is not tracked",
    )
    return result


def git_source(root: Path) -> str:
    root = root.resolve(strict=True)
    actual = Path(_git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve(
        strict=True
    )
    require(root == actual, "not the repository root")
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    require(re.fullmatch(r"[0-9a-f]{40}", head) is not None, "unverifiable git head")
    require(
        not _git(root, "status", "--porcelain", "--untracked-files=normal").strip(),
        "source checkout is not clean",
    )
    # No tracked launch permissions, including consumed markers.
    require(
        not _git(root, "ls-files", "--", "artifacts/gen001-v2/authorization/"),
        "authorization directory must be outside Git",
    )
    return head


def _gate_document(
    root: Path, relative: str, max_bytes: int
) -> tuple[dict[str, Any], str]:
    path = _safe_path(root, root / relative)
    require(
        path.is_file() and path.stat().st_size <= max_bytes,
        "missing or oversized gate receipt",
    )
    raw = path.read_bytes()
    require(len(raw) <= max_bytes, "oversized gate receipt")
    value: object = json.loads(raw, object_pairs_hook=_pairs)
    require(isinstance(value, dict), "invalid gate receipt object")
    return cast(dict[str, Any], value), digest(raw)


def _gate_section(doc: dict[str, Any], key: str) -> dict[str, Any]:
    value: object = doc.get(key)
    require(isinstance(value, dict), f"missing gate receipt section: {key}")
    return cast(dict[str, Any], value)


def gate_receipt(root: Path) -> dict[str, Any]:
    """Use actual source-bound CI receipts, not an operator's green assertion alone."""
    ev = evaluate_test_baseline(root)
    require(
        ev.available
        and not ev.stale
        and ev.passed > 0
        and ev.failed == 0
        and ev.collection_errors == 0
        and bool(ev.current_tree_digest),
        "current source-bound test baseline is not verified",
    )
    nodes = load_node_receipt(root)
    required_nodes = tuple(
        node for group in REQUIRED_TEST_NODES_BY_FILE.values() for node in group
    )
    status, _ = nodes.evaluate(required_nodes)
    require(
        nodes.state == "ready" and status == "passed",
        "source-bound Gate A node receipt is not verified",
    )
    prefixes = (
        "tests/test_gen001_v2_",
        "tests/test_generalization_episode_v2.py::",
        "tests/test_empirical_campaign_runner_resolution.py::",
    )
    gen_nodes: dict[str, str] = {}
    for prefix in prefixes:
        group = {
            node: outcome
            for node, outcome in nodes.nodes.items()
            if node.startswith(prefix)
        }
        require(
            bool(group) and all(outcome == "passed" for outcome in group.values()),
            f"GEN001-V2 engineering fixtures are absent or not passed in the verified node receipt: {prefix}",
        )
        gen_nodes.update(group)

    phase, phase_sha = _gate_document(root, CI_ARTIFACT_PATH, 1024**2)
    baseline, baseline_sha = _gate_document(root, NODE_RECEIPT_PATH, 16 * 1024**2)
    freeze = _gate_section(phase, "source_freeze")
    ci = _gate_section(phase, "continuous_integration")
    refresh = _gate_section(phase, "verification_refresh")
    phase_baseline = _gate_section(phase, "baseline")
    gates = _gate_section(phase, "scientific_gate")
    commit = ev.tested_commit
    require(
        phase.get("status") == "verified"
        and freeze.get("tested_tree_digest")
        == ev.current_tree_digest
        == ev.tested_tree_digest
        and baseline.get("tested_tree_digest") == ev.current_tree_digest
        and freeze.get("commit")
        == commit
        == baseline.get("tested_commit")
        == refresh.get("source_commit")
        and refresh.get("proof_status") == "generated"
        and valid_ci_receipt(ci, commit),
        "verified phase source/CI receipt binding mismatch",
    )
    node_digest: object = baseline.get("node_receipt_sha256")
    require(
        isinstance(node_digest, str)
        and re.fullmatch(r"[0-9a-f]{64}", node_digest) is not None
        and phase_baseline.get("gate_a_node_receipt_sha256") == node_digest
        and phase_baseline.get("artifact") == NODE_RECEIPT_PATH
        and phase_baseline.get("passed") == ev.passed
        and phase_baseline.get("failed") == ev.failed
        and phase_baseline.get("skipped") == ev.skipped
        and phase_baseline.get("collection_errors") == ev.collection_errors,
        "phase and actual test/node receipt mismatch",
    )
    require(
        gates.get("overall") == "passed", "scoped scientific gate status is not passed"
    )
    scoped_counts: dict[str, dict[str, Any]] = {}
    for gate in ("gate_a", "gate_b", "gate_c"):
        counts = _gate_section(gates, gate)
        total = counts.get("total")
        passed = counts.get("passed")
        require(
            type(total) is int
            and type(passed) is int
            and total > 0
            and passed == total,
            f"scoped scientific gate incomplete: {gate}",
        )
        scoped_counts[gate] = {"passed": passed, "total": total}
    # The scoped engineering proof can legitimately be green while global
    # release readiness is not authorized (e.g. Linux-only verification).
    readiness = phase.get("release_readiness")
    require(readiness in ("ready", "not_ready"), "unknown release readiness")
    require(
        _gate_document(root, CI_ARTIFACT_PATH, 1024**2)[1] == phase_sha
        and _gate_document(root, NODE_RECEIPT_PATH, 16 * 1024**2)[1] == baseline_sha,
        "gate receipts changed during verification",
    )
    return {
        "scope": "source-bound engineering tests and scoped gates; not scientific proof or global release authorization",
        "source_tree_sha256": ev.current_tree_digest,
        "tested_commit": commit,
        "baseline_sha256": baseline_sha,
        "ci_artifact_sha256": phase_sha,
        "gate_a_node_receipt_sha256": node_digest,
        "ci_run_id": ci.get("run_id"),
        "refresh_run_id": refresh.get("run_id"),
        "scoped_gate_counts": scoped_counts,
        "release_readiness_observed": readiness,
        "gen001_v2_node_outcomes": gen_nodes,
        "tests_passed": ev.passed,
    }


def plan_binding(root: Path) -> dict[str, Any]:
    from . import gen001_v2_plan as plan

    package = plan.review_package()
    require(
        plan.load_exact_review_package(root) == package,
        "checked-in proposal does not match exact review package",
    )
    require(plan.PROTOCOL == PROTOCOL, "proposal protocol mismatch")
    # Bind both the plan's documented hash and this module's exact canonical
    # representation; the owner reviews the same complete package of schedules.
    package_hash = plan.package_sha256()
    require(
        re.fullmatch(r"[0-9a-f]{64}", package_hash) is not None,
        "invalid proposed package digest",
    )
    return {
        "package_sha256": package_hash,
        "canonical_review_package_sha256": digest(json_bytes(package)),
        "frozen_config_sha256": digest(json_bytes(plan.frozen_config())),
        "budget": {
            "seeds": list(plan.SEEDS),
            "ticks_per_episode": plan.TICKS,
            "maximum_episodes": plan.MAX_EPISODES,
            "maximum_ticks": plan.MAX_TICKS,
            "timeout_seconds": plan.TIMEOUT_SECONDS,
            "maximum_raw_bytes": plan.MAX_RAW_BYTES,
        },
    }


def expected_freeze(root: Path, experiment_id: str) -> dict[str, Any]:
    """Inspect the exact proposed freeze. Does not approve, write or execute."""
    root = root.resolve(strict=True)
    authorization_path(root, experiment_id)
    env = environment()
    require(
        Path(__file__).resolve().parents[2] == root,
        "loaded authority is not from requested source checkout",
    )
    source_commit = git_source(root)
    sources = source_files(root)
    gates = gate_receipt(root)
    plan = plan_binding(root)
    # Prevent a mixed source snapshot if an update happened during inspection.
    require(
        git_source(root) == source_commit, "source changed during freeze inspection"
    )
    return {
        "schema": AUTH_SCHEMA,
        "protocol": PROTOCOL,
        "experiment_id": experiment_id,
        "source_commit": source_commit,
        "source_sha256": digest(json_bytes(sources)),
        "plan": plan,
        "scope": "single prospective owner-reviewed GEN001-V2 campaign, not registered evidence",
        "gate_receipt": gates,
        "environment": env,
        "limits": dict(LIMITS),
    }


def check_resources(root: Path) -> None:
    require(
        psutil.virtual_memory().available >= LIMITS["minimum_host_available_bytes"],
        "insufficient available host memory",
    )
    require(
        shutil.disk_usage(root).free >= LIMITS["minimum_free_disk_bytes"],
        "insufficient free disk",
    )


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        require(key not in result, "duplicate authorization field")
        result[key] = value
    return result


def _read_object(path: Path) -> tuple[dict[str, Any], str]:
    require(
        path.is_file()
        and not path.is_symlink()
        and not path.is_junction()
        and path.stat().st_size <= 262144,
        "local authorization missing, unsafe or too large",
    )
    raw = path.read_bytes()
    require(len(raw) <= 262144, "local authorization too large")
    value: object = json.loads(raw, object_pairs_hook=_pairs)
    require(isinstance(value, dict), "invalid local authorization object")
    return cast(dict[str, Any], value), digest(raw)


def _date(value: object) -> datetime:
    require(isinstance(value, str), "authorization timestamp missing")
    parsed = datetime.fromisoformat(cast(str, value))
    require(parsed.tzinfo is not None, "authorization timestamp lacks timezone")
    return parsed.astimezone(timezone.utc)


def _window(raw: dict[str, Any], now: datetime) -> None:
    issued, expires = _date(raw.get("issued_at")), _date(raw.get("expires_at"))
    require(
        issued <= now < expires and 0 < (expires - issued).total_seconds() <= 1800,
        "local authorization expired or too broad",
    )


def _match(raw: dict[str, Any], expected: dict[str, Any]) -> None:
    extra = {"host_scope", "issued_at", "expires_at", *FLAGS}
    require(
        set(raw) == set(expected) | extra
        and all(raw.get(key) == value for key, value in expected.items()),
        "authorization does not match exact source/plan/environment/budget",
    )
    require(
        raw.get("host_scope") == "THOMAS-PC"
        and all(raw.get(flag) is True for flag in FLAGS),
        "local operator plan review / launch / gate / idle approval missing",
    )


def validate_authorization(root: Path, experiment_id: str) -> dict[str, Any]:
    path = authorization_path(root, experiment_id)
    raw, _ = _read_object(path)
    require(
        not _consumed_path(root, experiment_id).exists(),
        "one-use local authorization already consumed",
    )
    _match(raw, expected_freeze(root, experiment_id))
    _window(raw, datetime.now(timezone.utc))
    check_resources(root)
    return raw


def consume_authorization(
    root: Path, experiment_id: str, expected: dict[str, Any]
) -> Path:
    """Revalidate and exclusively reserve before execution. Never overwrite."""
    valid = validate_authorization(root, experiment_id)
    path = authorization_path(root, experiment_id)
    reread, raw_sha = _read_object(path)
    require(valid == reread == expected, "authorization changed before consumption")
    consumed_at = datetime.now(timezone.utc)
    _window(reread, consumed_at)
    used_path = _consumed_path(root, experiment_id)
    token = {
        "schema": CONSUMED_SCHEMA,
        "authorization_sha256": raw_sha,
        "experiment_id": experiment_id,
        "source_commit": expected["source_commit"],
        "source_sha256": expected["source_sha256"],
        "plan": expected["plan"],
        "consumed_at": consumed_at.isoformat(),
    }
    # A failed or partial write remains consumed (fail-closed); no retry/reset.
    with used_path.open("xb") as stream:
        stream.write(json_bytes(token) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    return used_path


def verify_consumed_authorization(
    root: Path, experiment_id: str, expected: dict[str, Any]
) -> None:
    """Worker check: only the valid one-use marker may outlive launch expiry."""
    actual, raw_sha = _read_object(authorization_path(root, experiment_id))
    used, _ = _read_object(_consumed_path(root, experiment_id))
    require(actual == expected, "worker authorization changed")
    _match(actual, expected_freeze(root, experiment_id))
    require(
        used
        == {
            "schema": CONSUMED_SCHEMA,
            "authorization_sha256": raw_sha,
            "experiment_id": experiment_id,
            "source_commit": expected["source_commit"],
            "source_sha256": expected["source_sha256"],
            "plan": expected["plan"],
            "consumed_at": used.get("consumed_at"),
        },
        "worker lacks exact consumed local authorization",
    )
    consumed = _date(used.get("consumed_at"))
    _window(actual, consumed)
    require(
        consumed <= datetime.now(timezone.utc), "consumption timestamp is in the future"
    )
    for key, value in WORKER_ENVIRONMENT.items():
        require(os.environ.get(key) == value, "worker resource environment mismatch")
