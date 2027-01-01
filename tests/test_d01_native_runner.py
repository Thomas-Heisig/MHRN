"""Engineering and synthetic proof of the D01 runner's evidence contract.

No formal training, preregistration or actual accuracy result is produced here.
"""

import gzip
import json
import xml.etree.ElementTree as ET

import pytest

from src.playground.native_hidden_coincidence import initialize
from src.research import d01_native_plan as plan
from src.research import d01_native_runner as runner


def test_record_recount_uses_native_spikes_and_sparse_weights_without_training(
    tmp_path, monkeypatch
):
    seed = plan.SEEDS[0]
    state = initialize(seed)
    case = plan.training_cases(seed)[0]
    h = plan.holdout_cases(seed)[0]
    # Reduced *test-only* zero-scalar fixture validates raw serialization.
    monkeypatch.setattr(plan, "training_cases", lambda _: (case,))
    monkeypatch.setattr(plan, "holdout_cases", lambda _: (h,))
    monkeypatch.setattr(plan, "HOLDOUT_EPISODES", 1)
    after, row = runner.training_row(
        state, case, "XOR", "zero", plan.random_labels(seed), ()
    )
    assert state.weights == after.weights and row["native_reward_updates"] == 0
    hold = runner.holdout_row(after, h, "XOR", 0)
    header = {
        "schema": runner.RUN_SCHEMA,
        "task": "XOR",
        "seed": seed,
        "condition": "zero",
        "initial_state": json.loads(state.snapshot()),
    }
    path = tmp_path / "raw.gz"

    def write(records):
        with gzip.open(path, "wt", encoding="utf-8") as f:
            for r in records:
                runner._line(f, r)

    write([header, row, hold])
    score, rewards = runner.recount_arm(path, "XOR", seed, "zero", ())
    assert score.valid and score.trials == 1 and len(rewards) == 1
    write([header, row, {**hold, "correct": not hold["correct"]}])
    with pytest.raises(ValueError, match="scoring"):
        runner.recount_arm(path, "XOR", seed, "zero", ())
    bad = {**row, "state_after_sha256": "0" * 64}
    write([header, bad, hold])
    with pytest.raises(ValueError, match="weight chain"):
        runner.recount_arm(path, "XOR", seed, "zero", ())


def test_verification_receipt_requires_actual_matching_cases_and_gates(
    tmp_path, monkeypatch
):
    identity = {"commit": "test", "tree": "test-tree", "files_sha256": {}}
    monkeypatch.setattr(runner, "source_identity", lambda: identity)
    monkeypatch.setattr(
        runner,
        "local_contract_checks",
        lambda: [{"name": "synthetic-test", "returncode": 0}],
    )
    monkeypatch.setattr(runner, "MINIMUM_TESTS", len(runner.REQUIRED_TEST_NAMES))
    suite = ET.Element(
        "testsuite",
        tests=str(len(runner.REQUIRED_TEST_NAMES)),
        errors="0",
        failures="0",
        skipped="0",
    )
    for name in runner.REQUIRED_TEST_NAMES:
        ET.SubElement(suite, "testcase", name=name)
    xml = tmp_path / "test.xml"
    ET.ElementTree(suite).write(xml)
    receipt = runner.verification_receipt(xml, "test")
    assert receipt["counts"]["passed"] == len(runner.REQUIRED_TEST_NAMES)
    assert receipt["actual_local_contract_checks"][0]["returncode"] == 0
    with pytest.raises(ValueError, match="source"):
        runner.verification_receipt(xml, "bad")
    suite.set("tests", "9999")
    ET.ElementTree(suite).write(xml)
    with pytest.raises(ValueError, match="declared counts"):
        runner.verification_receipt(xml, "test")


def test_progress_markers_are_immutable_and_exclusive(tmp_path):
    (tmp_path / "progress").mkdir()
    monitor = runner.Monitor(tmp_path, 0.0)
    monitor.record("STARTED", resource={"ram_available_bytes": 123})
    monitor.completed_training = 40
    monitor.record("TRAINING", "XOR", 41001, "learn", {"ram_available_bytes": 456})
    markers = sorted((tmp_path / "progress").glob("*.json"))
    assert len(markers) == 2
    assert json.loads(markers[0].read_text())["completed_training_episodes"] == 0
    assert json.loads(markers[1].read_text())["completed_training_episodes"] == 40
    with pytest.raises(FileExistsError):
        runner._write_once(markers[0], {"attempt": "overwrite"})


def test_freeze_is_exact_and_consumed_receipt_cannot_launch(tmp_path, monkeypatch):
    identity = {"commit": "synthetic", "tree": "synthetic", "files_sha256": {}}
    verified = {
        "schema": runner.VERIFICATION_SCHEMA,
        "source": identity,
        "junit": "synthetic.xml",
        "test_source_recorded_by_operator": "synthetic",
    }
    monkeypatch.setattr(runner, "source_identity", lambda: identity)
    monkeypatch.setattr(runner, "verification_receipt", lambda *args: verified)
    monkeypatch.setattr(runner, "_host", lambda: None)
    receipt = tmp_path / "qa.json"
    runner._write_once(receipt, verified)
    frozen = tmp_path / "frozen.json"
    frozen_sha = runner.freeze(receipt, frozen)
    assert runner.validate_frozen(frozen, frozen_sha)["source"] == identity
    with pytest.raises(ValueError, match="SHA mismatch"):
        runner.validate_frozen(frozen, "0" * 64)
    with pytest.raises(FileExistsError):
        runner.freeze(receipt, frozen)
    runner._write_once(frozen.with_suffix(".json.consumed.json"), {"test_only": True})
    out = tmp_path / "EXP-LOCAL-D01-test"
    with pytest.raises(ValueError, match="already consumed"):
        runner.run(frozen, frozen_sha, out)
    assert not out.exists()


def test_single_zero_control_fixture_writes_and_recounts_real_raw_receipt(
    tmp_path, monkeypatch
):
    seed = plan.SEEDS[0]
    case = plan.training_cases(seed)[0]
    h = plan.holdout_cases(seed)[0]
    monkeypatch.setattr(plan, "training_cases", lambda _: (case,))
    monkeypatch.setattr(plan, "holdout_cases", lambda _: (h,))
    monkeypatch.setattr(plan, "HOLDOUT_EPISODES", 1)
    monkeypatch.setattr(runner.Monitor, "resource", lambda self: {"test_only": True})
    (tmp_path / "arms").mkdir()
    (tmp_path / "progress").mkdir()
    m = runner.Monitor(tmp_path, 0.0)
    score, _ = runner.run_arm(tmp_path, "XOR", seed, "zero", (), m)
    assert score.valid and score.trials == 1
    arm = tmp_path / "arms" / f"XOR-{seed}-zero"
    assert (arm / "observations.jsonl.gz").is_file()
    assert not (arm / "observations.jsonl.gz.partial").exists()
    assert (
        json.loads((arm / "receipt.json").read_text())["classification"]
        == "LOCAL_DATA_CANDIDATE_REQUIRES_REVIEW"
    )
    assert m.completed_training == m.completed_holdout == m.completed_arms == 1
