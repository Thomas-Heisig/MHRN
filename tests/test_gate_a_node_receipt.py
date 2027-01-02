"""Gate A regression tests use explicitly synthetic receipt fixtures only."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

import pytest

from src.dashboard.gate_a_receipt import (
    BASELINE_COMMAND,
    REQUIRED_TEST_NODES_BY_FILE,
    _validate_node_receipt,  # pyright: ignore[reportPrivateUsage]
    junit_node_results,
    receipt_digest,
    validate_node_receipt,
)

ROOT = Path(__file__).resolve().parents[1]
PHASE = ROOT / "research/generated/verification/phase_b_gate_status.json"
TREE = "a" * 64
SCOPE = "b" * 64
NODE = "tests/test_example.py::test_pass"
OPTIONAL = "tests/test_b5d_storage.py::test_large_storage_50k_neurons"


def _fixture() -> tuple[dict[str, Any], dict[str, Any]]:
    # Borrow the immutable existing CI schema solely as a test fixture.
    phase = json.loads(PHASE.read_text(encoding="utf-8"))
    commit = phase["source_freeze"]["commit"]
    phase["source_freeze"]["tested_tree_digest"] = TREE
    receipt = {
        "schema_version": 1,
        "tested_commit": commit,
        "tested_tree_digest": TREE,
        "scope_digest": SCOPE,
        "clean_input": True,
        "source_unchanged_during_run": True,
        "command": BASELINE_COMMAND,
        "selection": "complete tests/; no filters or ignored paths",
        "junit_sha256": "c" * 64,
        "nodes": [
            {"node_id": NODE, "outcome": "passed", "skip_reason": ""},
            {"node_id": OPTIONAL, "outcome": "skipped", "skip_reason": "opt-in only"},
        ],
    }
    digest = receipt_digest(receipt)
    baseline = {
        "schema_version": 3,
        "tested_commit": commit,
        "tested_tree_digest": TREE,
        "source_unchanged_during_run": True,
        "full_suite": {
            "command": BASELINE_COMMAND,
            "status": "passed",
            "exit_code": 0,
            "passed": 1,
            "failed": 0,
            "errors": 0,
            "skipped": 1,
            "xfailed": 0,
            "xpassed": 0,
        },
        "full_collection": {
            "status": "passed",
            "collected": 2,
            "collection_errors": 0,
        },
        "node_receipt": receipt,
        "node_receipt_sha256": digest,
    }
    phase["baseline"].update(
        gate_a_node_receipt_sha256=digest,
        passed=1,
        failed=0,
        skipped=1,
        collection_errors=0,
    )
    return baseline, phase


def _evaluate(baseline, phase, **overrides):
    args = {"current_tree": TREE, "current_scope": SCOPE, "source_stale": False}
    args.update(overrides)
    return validate_node_receipt(baseline, phase, **args)


def _redigest(baseline: dict[str, Any]) -> None:
    baseline["node_receipt_sha256"] = receipt_digest(baseline["node_receipt"])


def test_scoped_valid_receipt_requires_only_actual_passed_nodes() -> None:
    baseline, phase = _fixture()
    ev = _evaluate(baseline, phase)
    assert ev.evaluate((NODE,))[0] == "passed"
    assert ev.evaluate((NODE, OPTIONAL))[0] == "pending"
    assert ev.evaluate(("tests/test_missing.py::test_unexecuted",))[0] == "pending"
    assert OPTIONAL not in REQUIRED_TEST_NODES_BY_FILE["tests/test_b5d_storage.py"]
    assert sum(map(len, REQUIRED_TEST_NODES_BY_FILE.values())) == 110


def test_absent_old_or_unbound_receipts_are_pending() -> None:
    baseline, phase = _fixture()
    for b, p in (
        (None, phase),
        ({"full_suite": {"passed": 999}}, phase),
        (baseline, None),
    ):
        assert _evaluate(b, p).evaluate((NODE,))[0] == "pending"


@pytest.mark.parametrize(
    "overrides",
    [
        {"current_tree": "d" * 64},
        {"current_scope": "d" * 64},
        {"source_stale": True},
    ],
)
def test_stale_tree_or_scope_never_passes(overrides) -> None:
    baseline, phase = _fixture()
    assert _evaluate(baseline, phase, **overrides).evaluate((NODE,))[0] == "stale"


@pytest.mark.parametrize(
    "kind",
    [
        "changed_node",
        "rehashed_node",
        "bad_ci",
        "bad_count",
        "filtered",
        "duplicate",
        "unclean",
    ],
)
def test_tampering_invalidates_receipt(kind: str) -> None:
    baseline, phase = _fixture()
    if kind in {"changed_node", "rehashed_node"}:
        baseline["node_receipt"]["nodes"][0][
            "node_id"
        ] = "tests/test_fake.py::test_fake"
        if kind == "rehashed_node":
            _redigest(baseline)
    elif kind == "bad_ci":
        phase["continuous_integration"]["conclusion"] = "failure"
    elif kind == "bad_count":
        baseline["full_suite"]["passed"] = 10
    elif kind == "filtered":
        baseline["node_receipt"]["command"] += " --ignore=tests/core"
        _redigest(baseline)
    elif kind == "duplicate":
        baseline["node_receipt"]["nodes"].append(
            copy.deepcopy(baseline["node_receipt"]["nodes"][0])
        )
        _redigest(baseline)
    else:
        baseline["node_receipt"]["clean_input"] = False
        _redigest(baseline)
    ev = _evaluate(baseline, phase)
    assert ev.evaluate((NODE,))[0] == "pending"
    assert ev.evaluate(("tests/test_fake.py::test_fake",))[0] == "pending"


def test_failed_node_is_not_a_pass_for_other_criteria() -> None:
    baseline, phase = _fixture()
    row = baseline["node_receipt"]["nodes"][0]
    row["outcome"] = "failed"
    baseline["full_suite"].update(passed=0, failed=1, exit_code=1, status="failed")
    baseline["full_collection"]["status"] = "failed"
    _redigest(baseline)
    ev = _evaluate(baseline, phase)
    assert ev.evaluate((NODE,))[0] == "failed"
    assert ev.evaluate((OPTIONAL,))[0] == "pending"


def test_junit_extracts_exact_node_outcome_and_skip_reason() -> None:
    xml = ElementTree.fromstring("""<testsuites><testsuite>
        <testcase><properties><property name="mhrn_node_id" value="tests/test_a.py::TestA::test_ok[a.b]"/></properties></testcase>
        <testcase><properties><property name="mhrn_node_id" value="tests/test_a.py::test_skip"/></properties><skipped type="pytest.skip" message="hardware required"/></testcase>
        <testcase><properties><property name="mhrn_node_id" value="tests/test_a.py::test_fail"/></properties><failure/></testcase>
        <testcase><properties><property name="mhrn_node_id" value="tests/test_a.py::test_xpass"/><property name="mhrn_unexpected_pass" value="true"/></properties></testcase>
        </testsuite></testsuites>""")
    rows = {r["node_id"]: r for r in junit_node_results(xml)}
    assert rows["tests/test_a.py::TestA::test_ok[a.b]"]["outcome"] == "passed"
    assert rows["tests/test_a.py::test_skip"]["skip_reason"] == "hardware required"
    assert rows["tests/test_a.py::test_fail"]["outcome"] == "failed"
    assert rows["tests/test_a.py::test_xpass"]["outcome"] == "xpassed"


def test_junit_missing_duplicate_and_ambiguous_node_fail_closed() -> None:
    no_id = "<testsuite><testcase name='test_forged'/></testsuite>"
    testcase = "<testcase><properties><property name='mhrn_node_id' value='tests/test_a.py::test_1'/></properties></testcase>"
    for xml in (
        no_id,
        f"<testsuite>{testcase}{testcase}</testsuite>",
        f"<testsuite>{testcase.replace('</testcase>', '<failure/><error/></testcase>')}</testsuite>",
    ):
        with pytest.raises(ValueError):
            junit_node_results(ElementTree.fromstring(xml))


def test_actual_pytest_plugin_exports_node_names_and_rejects_filter(
    tmp_path: Path,
) -> None:
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_export.py").write_text(
        "import pytest\n"
        "def test_success(): pass\n"
        "@pytest.mark.skip(reason='physical device')\n"
        "def test_skip(): pass\n"
        "@pytest.mark.xfail(reason='expected')\n"
        "def test_xpass(): pass\n",
        encoding="utf-8",
    )
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_PLUGINS", None)
    report = tmp_path / "junit.xml"
    command = [
        sys.executable,
        "-m",
        "pytest",
        "tests/",
        "-q",
        "-p",
        "scripts.baseline_nodeids",
    ]
    result = subprocess.run(
        [*command, f"--junitxml={report}"],
        env=env,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    rows = {
        r["node_id"]: r for r in junit_node_results(ElementTree.parse(report).getroot())
    }
    assert rows["tests/test_export.py::test_success"]["outcome"] == "passed"
    assert rows["tests/test_export.py::test_skip"]["skip_reason"].startswith(
        "physical device"
    )
    assert rows["tests/test_export.py::test_xpass"]["outcome"] == "xpassed"
    filtered = subprocess.run(
        [*command, "-k", "test_success"],
        env=env,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert filtered.returncode != 0
    assert "complete unfiltered tests/" in filtered.stderr


@pytest.mark.parametrize(
    "payload",
    [
        [],
        42,
        None,
        {"full_suite": []},
        {"full_suite": {"passed": "100", "failed": 0}},
        {"full_suite": {"passed": True, "failed": 0}},
        {"full_suite": {"passed": 10, "failed": -1}},
        {"full_suite": {"passed": 10, "failed": 0}, "full_collection": "invalid"},
        {"verified_subset": {"passed": 0, "failed": 0, "errors": "invalid"}},
        {"full_suite": {"passed": 10, "failed": 0}, "tested_tree_digest": []},
        {"full_collection": {"collection_errors": 0}},
        {"full_suite": {"passed": 0, "failed": 0, "skipped": 0}},
        {"full_suite": {"passed": 0, "failed": 0, "skipped": 99}},
    ],
)
def test_malformed_aggregate_baseline_is_unavailable_not_green(
    tmp_path: Path, payload
) -> None:
    from src.dashboard.verification import evaluate_test_baseline, read_test_baseline

    path = tmp_path / "tests/test_baseline.json"
    path.parent.mkdir()
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert read_test_baseline(tmp_path) is None
    ev = evaluate_test_baseline(tmp_path)
    assert not ev.available and ev.stale and ev.collection_errors == 1


def test_legacy_and_modern_aggregate_formats_remain_readable(tmp_path: Path) -> None:
    from src.dashboard.verification import evaluate_test_baseline

    path = tmp_path / "tests/test_baseline.json"
    path.parent.mkdir()
    for payload in (
        {"verified_subset": {"passed": 2, "failed": 0, "skipped": 1}},
        {
            "full_suite": {"passed": 2, "failed": 0, "skipped": 1},
            "full_collection": {"collection_errors": 0},
        },
    ):
        path.write_text(json.dumps(payload), encoding="utf-8")
        ev = evaluate_test_baseline(tmp_path)
        assert ev.available and ev.passed == 2 and ev.skipped == 1


def test_collection_failure_remains_explicit_diagnostic(tmp_path: Path) -> None:
    from src.dashboard.verification import evaluate_test_baseline

    path = tmp_path / "tests/test_baseline.json"
    path.parent.mkdir()
    path.write_text(
        json.dumps(
            {
                "full_suite": {"passed": 0, "failed": 0, "skipped": 0},
                "full_collection": {"collection_errors": 1},
            }
        ),
        encoding="utf-8",
    )
    ev = evaluate_test_baseline(tmp_path)
    assert ev.available and ev.collection_errors == 1


def test_local_display_receipt_does_not_authorize_any_canonical_gate() -> None:
    baseline, _ = _fixture()
    local = _validate_node_receipt(
        baseline,
        None,
        current_tree=TREE,
        current_scope=SCOPE,
        source_stale=False,
        local_display_only=True,
    )
    assert local.state == "local_verified"
    assert local.nodes == {NODE: "passed", OPTIONAL: "skipped"}
    assert local.evaluate((NODE,))[0] != "passed"
    assert _evaluate(baseline, None).evaluate((NODE,))[0] == "pending"
    stale = _validate_node_receipt(
        baseline,
        None,
        current_tree="d" * 64,
        current_scope=SCOPE,
        source_stale=False,
        local_display_only=True,
    )
    assert stale.state == "stale" and not stale.nodes
    baseline["full_suite"]["passed"] = 999
    bad = _validate_node_receipt(
        baseline,
        None,
        current_tree=TREE,
        current_scope=SCOPE,
        source_stale=False,
        local_display_only=True,
    )
    assert bad.state == "pending" and not bad.nodes
