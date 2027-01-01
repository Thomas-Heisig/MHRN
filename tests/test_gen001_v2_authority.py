"""Engineering fixtures only: no science invocation or real authorization."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from src.ci_provenance import REQUIRED_JOBS
from src.dashboard.gate_a_receipt import NodeReceipt
from src.dashboard.verification import BaselineEvaluation
from src.research import gen001_v2_authority as auth


def test_missing_authority_writes_nothing_and_rejects_traversal(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="authorization missing"):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match="unsafe experiment identifier"):
        auth.authorization_path(tmp_path, "../escape")


def test_wrong_host_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(auth.platform, "system", lambda: "Windows")
    monkeypatch.setattr(auth.platform, "node", lambda: "OTHER-PC")
    with pytest.raises(ValueError, match="THOMAS-PC"):
        auth.environment()


@pytest.fixture
def owner_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, dict[str, Any]]:
    fixed = {
        "source_commit": "a" * 40,
        "source_sha256": "b" * 64,
        "plan": {"package_sha256": "c" * 64},
        "environment": {"fixture": True},
    }
    monkeypatch.setattr(auth, "expected_freeze", lambda *_: fixed)
    monkeypatch.setattr(auth, "check_resources", lambda _: None)
    now = datetime.now(timezone.utc)
    raw = {
        **fixed,
        **dict.fromkeys(auth.FLAGS, True),
        "host_scope": "THOMAS-PC",
        "issued_at": (now - timedelta(seconds=1)).isoformat(),
        "expires_at": (now + timedelta(seconds=30)).isoformat(),
    }
    path = auth.authorization_path(tmp_path, "EXP-TEST")
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(raw))
    return path, raw


@pytest.mark.parametrize(
    "mutation",
    [
        {"source_commit": "unknown"},
        {"reviewed_prospective_plan_approved": False},
        {"gates_verified": False},
        {"idle_verified": False},
        {"explicit_local_launch_approved": False},
        {"command": "unexpected"},
        {"expires_at": "2000-01-01T00:00:00Z"},
    ],
)
def test_mismatched_review_scope_never_consumed(
    tmp_path: Path, owner_fixture: tuple[Path, dict[str, Any]], mutation: dict[str, Any]
) -> None:
    path, raw = owner_fixture
    path.write_text(json.dumps({**raw, **mutation}))
    with pytest.raises(ValueError):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    assert not path.with_suffix(".consumed.json").exists()


def test_one_use_and_exact_worker_binding(
    tmp_path: Path,
    owner_fixture: tuple[Path, dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path, raw = owner_fixture
    valid = auth.validate_authorization(tmp_path, "EXP-TEST")
    assert valid == raw
    for key, value in auth.WORKER_ENVIRONMENT.items():
        monkeypatch.setenv(key, value)
    marker = auth.consume_authorization(tmp_path, "EXP-TEST", valid)
    initial = marker.read_bytes()
    auth.verify_consumed_authorization(tmp_path, "EXP-TEST", valid)
    with pytest.raises(ValueError, match="already consumed"):
        auth.consume_authorization(tmp_path, "EXP-TEST", valid)
    assert marker.read_bytes() == initial
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    with pytest.raises(ValueError, match="resource environment mismatch"):
        auth.verify_consumed_authorization(tmp_path, "EXP-TEST", valid)
    monkeypatch.setenv("OMP_NUM_THREADS", "4")
    # Semantically identical JSON with changed source bytes cannot reuse marker.
    path.write_text(json.dumps(raw, indent=2))
    with pytest.raises(ValueError, match="exact consumed local authorization"):
        auth.verify_consumed_authorization(tmp_path, "EXP-TEST", valid)


def test_duplicate_fields_rejected(
    tmp_path: Path, owner_fixture: tuple[Path, dict[str, Any]]
) -> None:
    path, raw = owner_fixture
    path.write_text(json.dumps(raw)[:-1] + ', "host_scope":"THOMAS-PC"}')
    with pytest.raises(ValueError, match="duplicate authorization field"):
        auth.validate_authorization(tmp_path, "EXP-TEST")


def test_actual_gate_requires_source_bound_node_receipts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ev = BaselineEvaluation(
        stale=True,
        available=True,
        passed=1,
        failed=0,
        skipped=0,
        collection_errors=0,
        tested_commit="a" * 40,
        current_commit="a" * 40,
        tested_tree_digest="b" * 64,
        current_tree_digest="b" * 64,
    )
    monkeypatch.setattr(auth, "evaluate_test_baseline", lambda _: ev)
    with pytest.raises(ValueError, match="test baseline is not verified"):
        auth.gate_receipt(tmp_path)
    ev.stale = False
    monkeypatch.setattr(
        auth, "load_node_receipt", lambda _: NodeReceipt("pending", "fixture", {})
    )
    with pytest.raises(ValueError, match="Gate A node receipt is not verified"):
        auth.gate_receipt(tmp_path)
    nodes = {
        node: "passed"
        for group in auth.REQUIRED_TEST_NODES_BY_FILE.values()
        for node in group
    }
    monkeypatch.setattr(
        auth, "load_node_receipt", lambda _: NodeReceipt("ready", "fixture", nodes)
    )
    with pytest.raises(ValueError, match="GEN001-V2 engineering fixtures are absent"):
        auth.gate_receipt(tmp_path)


@pytest.fixture
def scoped_gate_fixture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[dict[str, Any], dict[str, Any]]:
    tested = "a" * 40
    tree = "b" * 64
    receipt_sha = "c" * 64
    ev = BaselineEvaluation(
        stale=False,
        available=True,
        passed=3000,
        failed=0,
        skipped=70,
        collection_errors=0,
        tested_commit=tested,
        current_commit="e" * 40,
        tested_tree_digest=tree,
        current_tree_digest=tree,
    )
    monkeypatch.setattr(auth, "evaluate_test_baseline", lambda _: ev)
    nodes = {
        node: "passed"
        for group in auth.REQUIRED_TEST_NODES_BY_FILE.values()
        for node in group
    }
    nodes.update(
        {
            "tests/test_gen001_v2_authority.py::test_fixture": "passed",
            "tests/test_generalization_episode_v2.py::test_fixture": "passed",
            "tests/test_empirical_campaign_runner_resolution.py::test_fixture": "passed",
        }
    )
    monkeypatch.setattr(
        auth, "load_node_receipt", lambda _: NodeReceipt("ready", "fixture", nodes)
    )
    ci = {
        "repository": "Thomas-Heisig/MHRN",
        "workflow_name": "Continuous Integration",
        "workflow_path": ".github/workflows/ci.yml",
        "workflow": "Continuous Integration #1",
        "event": "push",
        "head_branch": "develop",
        "status": "completed",
        "conclusion": "success",
        "run_id": 1,
        "run_number": 1,
        "run_attempt": 1,
        "workflow_id": 1,
        "head_sha": tested,
        "jobs": {
            name: {
                "id": i + 1,
                "status": "completed",
                "run_id": 1,
                "run_attempt": 1,
                "head_sha": tested,
                "conclusion": "success",
            }
            for i, name in enumerate(sorted(REQUIRED_JOBS))
        },
    }
    phase = {
        "status": "verified",
        "scientific_gate": {
            "overall": "passed",
            "gate_a": {"passed": 22, "total": 22},
            "gate_b": {"passed": 24, "total": 24},
            "gate_c": {"passed": 17, "total": 17},
        },
        "source_freeze": {"commit": tested, "tested_tree_digest": tree},
        "continuous_integration": ci,
        "verification_refresh": {
            "source_commit": tested,
            "proof_status": "generated",
            "run_id": 2,
        },
        "baseline": {
            "artifact": auth.NODE_RECEIPT_PATH,
            "gate_a_node_receipt_sha256": receipt_sha,
            "passed": 3000,
            "failed": 0,
            "skipped": 70,
            "collection_errors": 0,
        },
        "release_readiness": "not_ready",
    }
    baseline = {
        "tested_commit": tested,
        "tested_tree_digest": tree,
        "node_receipt_sha256": receipt_sha,
    }
    return phase, baseline


def _write_gate_fixture(
    root: Path, phase: dict[str, Any], baseline: dict[str, Any]
) -> None:
    for relative, obj in (
        (auth.CI_ARTIFACT_PATH, phase),
        (auth.NODE_RECEIPT_PATH, baseline),
    ):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj))


def test_scoped_green_not_global_release(
    tmp_path: Path, scoped_gate_fixture: tuple[dict[str, Any], dict[str, Any]]
) -> None:
    phase, baseline = scoped_gate_fixture
    _write_gate_fixture(tmp_path, phase, baseline)
    receipt = auth.gate_receipt(tmp_path)
    assert receipt["release_readiness_observed"] == "not_ready"
    assert receipt["scoped_gate_counts"]["gate_a"] == {"passed": 22, "total": 22}
    assert receipt["gate_a_node_receipt_sha256"] == baseline["node_receipt_sha256"]
    assert "global release authorization" in receipt["scope"]


@pytest.mark.parametrize(
    "section,field,value",
    [
        ("", "status", "pending"),
        ("source_freeze", "tested_tree_digest", "0" * 64),
        ("source_freeze", "commit", "0" * 40),
        ("continuous_integration", "event", "pull_request"),
        ("continuous_integration", "conclusion", "failure"),
        ("verification_refresh", "source_commit", "0" * 40),
        ("baseline", "gate_a_node_receipt_sha256", "0" * 64),
        ("scientific_gate", "gate_b", {"passed": 23, "total": 24}),
        ("scientific_gate", "gate_c", {"passed": True, "total": True}),
        ("scientific_gate", "overall", "pending"),
    ],
)
def test_gate_phase_mismatch_fails_closed(
    tmp_path: Path,
    scoped_gate_fixture: tuple[dict[str, Any], dict[str, Any]],
    section: str,
    field: str,
    value: Any,
) -> None:
    phase, baseline = scoped_gate_fixture
    target = phase if not section else phase[section]
    target[field] = value
    _write_gate_fixture(tmp_path, phase, baseline)
    with pytest.raises(ValueError):
        auth.gate_receipt(tmp_path)


def test_missing_required_generalization_or_dispatch_node_fails(
    tmp_path: Path,
    scoped_gate_fixture: tuple[dict[str, Any], dict[str, Any]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    phase, baseline = scoped_gate_fixture
    _write_gate_fixture(tmp_path, phase, baseline)
    nodes = auth.load_node_receipt(tmp_path)
    nodes.nodes.pop("tests/test_generalization_episode_v2.py::test_fixture")
    monkeypatch.setattr(auth, "load_node_receipt", lambda _: nodes)
    with pytest.raises(ValueError, match="test_generalization_episode_v2"):
        auth.gate_receipt(tmp_path)
    nodes.nodes["tests/test_generalization_episode_v2.py::test_fixture"] = "passed"
    nodes.nodes["tests/test_empirical_campaign_runner_resolution.py::test_fixture"] = (
        "skipped"
    )
    with pytest.raises(ValueError, match="test_empirical_campaign_runner_resolution"):
        auth.gate_receipt(tmp_path)
