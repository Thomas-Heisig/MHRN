"""Engineering fixtures only. No scientific runner or Brian2 invocation."""

from __future__ import annotations

import copy
import gzip
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from src.research import eval003_precision_authority as auth
from src.research import eval003_precision_contract as c
from src.research.engineering_supervisor import supervise_eval003_condition
from src.research.eval003_precision_analysis import classify
from src.research.protocol_registry import load_operational_protocols

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_plan_and_registration() -> None:
    prereg = c.exact_prereg(ROOT / "research")
    assert c.file_digest(prereg) == c.PREREG_SHA256
    assert (
        c.PLAN_SHA256
        == "709fe3a596945548b5652c601262a0e7e1cff99ab13a298739da5e3f682c118a"
    )
    assert c.SEEDS == tuple(range(930301, 930313))
    assert c.TICKS == 1000 and c.CELLS == 5 and c.STATES == 64
    row = next(
        x
        for x in load_operational_protocols(ROOT / "research")
        if x["id"] == c.PROTOCOL
    )
    assert row["research_question"] == c.QUESTION
    assert row["local_authorization_required"] is True
    assert row["adapter_validated"] is False
    assert row["scientific_evidence"] is False
    auth.check_seed_collisions(ROOT)


@pytest.mark.parametrize(
    "seeds,ticks",
    [
        (list(c.SEEDS[:-1]), 1000),
        (list(reversed(c.SEEDS)), 1000),
        (list(c.SEEDS), 999),
        (list(c.SEEDS), 1001),
    ],
)
def test_budget_rejects_changes(seeds: list[int], ticks: int) -> None:
    with pytest.raises(ValueError):
        c.validate_budget(seeds, ticks)


def test_input_only_fixtures() -> None:
    c.validate_budget(c.SEEDS, c.TICKS)
    for seed in c.SEEDS:
        states = c.local_states(seed)
        assert len(states) == 64
        assert states[:6] == [list(row) for row in c.FIXED_STATES]
        assert len(c.currents(seed, c.ENVELOPES[0])) == 1000
        assert all(len(row) == 5 for row in c.currents(seed, c.ENVELOPES[1]))
    assert (
        len(
            {
                c.digest(c.json_bytes(c.currents(seed, c.ENVELOPES[1])))
                for seed in c.SEEDS
            }
        )
        == 12
    )


def test_authority_fails_closed_before_execution(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="authorization missing"):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError):
        auth.authorization_path(tmp_path, "../escape")


def test_one_use_receipt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    expected = {"source_commit": "fixture", "environment": {"test": "fixture"}}

    def frozen(_root: Path, _identifier: str) -> dict[str, Any]:
        return expected

    monkeypatch.setattr(auth, "expected_freeze", frozen)
    now = datetime.now(timezone.utc)
    receipt = {
        **expected,
        "host_scope": "THOMAS-PC",
        "gates_verified": True,
        "idle_verified": True,
        "explicit_local_launch_approved": True,
        "issued_at": (now - timedelta(seconds=1)).isoformat(),
        "expires_at": (now + timedelta(seconds=30)).isoformat(),
    }
    path = auth.authorization_path(tmp_path, "EXP-TEST")
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({**receipt, "source_commit": "wrong"}))
    with pytest.raises(ValueError, match="exact source"):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    path.write_text(
        json.dumps(
            {**receipt, "expires_at": (now - timedelta(microseconds=1)).isoformat()}
        )
    )
    with pytest.raises(ValueError, match="expired"):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    path.write_text(json.dumps(receipt))
    valid = auth.validate_authorization(tmp_path, "EXP-TEST")
    assert valid == receipt
    marker = auth.consume_authorization(tmp_path, "EXP-TEST", valid)
    assert marker.is_file()
    with pytest.raises(ValueError, match="already consumed"):
        auth.validate_authorization(tmp_path, "EXP-TEST")
    with pytest.raises(FileExistsError):
        auth.consume_authorization(tmp_path, "EXP-TEST", valid)


def test_seed_collision(tmp_path: Path) -> None:
    p = tmp_path / "research/preregistrations"
    p.mkdir(parents=True)
    (p / "other.json").write_text(json.dumps({"seed_strategy": {"seeds": [930301]}}))
    with pytest.raises(ValueError, match="seed collision"):
        auth.check_seed_collisions(tmp_path)


def fixture() -> dict[str, Any]:
    return {
        "pre_v": [[29.0], [30.0]],
        "pre_u": [[-13.0], [-13.0]],
        "post_v": [[29.0], [-65.0]],
        "post_u": [[-13.0], [-5.0]],
        "consumed_inputs": [[2.0], [5.0]],
        "interval_indices": [0, 1],
        "spikes": [[1, 0]],
    }


def test_trace_and_predecessors() -> None:
    trace = c.validated_trace(fixture(), [[2.0], [5.0]])
    assert trace["threshold_reset_mismatches"] == 0
    assert c.compare(trace, trace)["strict_free_supported"] is True
    assert c.common_predecessors([[-65.0, -13.0]], [[2.0], [5.0]], trace) == (
        [[-65.0, -13.0], [29.0, -13.0]],
        [[2.0, 5.0]],
    )
    for field, value in (
        ("consumed_inputs", [[0.0], [5.0]]),
        ("post_v", [[float("nan")], [-65.0]]),
        ("interval_indices", [1, 0]),
        ("spikes", [[2, 0]]),
    ):
        with pytest.raises(ValueError):
            c.validated_trace({**fixture(), field: value}, [[2.0], [5.0]])


def test_raw_hash_and_invalid_diagnostics(tmp_path: Path) -> None:
    p = tmp_path / "raw.gz"
    sha = c.write_raw(p, fixture())
    assert c.read_raw(p, sha) == fixture()
    with pytest.raises(ValueError, match="hash mismatch"):
        c.read_raw(p, "0" * 64)
    with pytest.raises(FileExistsError):
        c.write_raw(p, {})
    out = tmp_path / "failed.gz"
    c.failure_observation(out, {"v": float("inf")})
    data = json.loads(gzip.open(out, "rb").read())
    assert data["scientific_evidence"] is False
    assert data["observations"]["v"] == {"NONFINITE": "inf"}


def test_classifier_does_not_promote_or_weaken() -> None:
    shared = {"native_exact_helper_disagreement_count": 0, "local_supported": True}
    local = [{**shared, "edge_control_pass": True} for _ in c.SEEDS]
    replay = [dict(shared) for _ in range(24)]
    free: list[dict[str, Any]] = [
        {
            **shared,
            "native_threshold_reset_mismatches": 0,
            "brian_threshold_reset_mismatches": 0,
            "strict_free_supported": True,
            "envelope": env,
            "per_cell": [],
        }
        for env in c.ENVELOPES
        for _ in c.SEEDS
    ]
    ctrl = [
        {
            **shared,
            "native_self_repeat_bit_exact": True,
            "ordered_scalar_bit_exact": True,
            "phase_shift_guard_detected": True,
        }
        for _ in range(24)
    ]
    result = classify(local, free, replay, ctrl)
    assert result[c.HYPOTHESES[1]]["decision"] == "INCONCLUSIVE"
    assert result["scientific_evidence"] is False
    diverged = copy.deepcopy(free)
    diverged[0].update(
        strict_free_supported=False,
        per_cell=[{"diverged": True, "initial_small_error_precedes_divergence": True}],
    )
    assert (
        classify(local, diverged, replay, ctrl)[c.HYPOTHESES[1]]["decision"]
        == "SUPPORTS_BOUNDED_DIAGNOSIS"
    )
    ctrl[0]["phase_shift_guard_detected"] = False
    assert (
        classify(local, diverged, replay, ctrl)[c.HYPOTHESES[1]]["decision"]
        == "NO_SUPPORT"
    )
    with pytest.raises(ValueError, match="incomplete"):
        classify(local[:-1], free, replay, ctrl)


def test_supervisor_does_not_accept_arbitrary_command(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="fixed EVAL003-V2 worker"):
        supervise_eval003_condition(
            ["not-the-worker"], cwd=tmp_path, log_path=tmp_path / "log", environment={}
        )
    assert not list(tmp_path.iterdir())


def test_integrated_catalog_preserves_local_authorization_and_no_batch(
    tmp_path: Path,
) -> None:
    from src.dashboard.experiment_workflow import (
        ExperimentWorkflowService,
        WorkflowValidationError,
    )

    catalog = ExperimentWorkflowService(ROOT / "research").catalog()
    protocols = catalog["protocols"]
    assert isinstance(protocols, list)
    contract = next(
        item
        for item in protocols
        if isinstance(item, dict) and item.get("id") == c.PROTOCOL
    )
    assert isinstance(contract, dict)
    assert contract["local_authorization_required"] is True
    assert contract["batch_governance_eligible"] is False
    assert contract["default_seed_expression"] == ",".join(
        str(seed) for seed in c.SEEDS
    )
    questions = catalog["questions"]
    assert isinstance(questions, list)
    question = next(
        item
        for item in questions
        if isinstance(item, dict) and item.get("id") == c.QUESTION
    )
    assert isinstance(question, dict)
    assert (
        question["execution_status"]
        == "REVIEW_READY_LOCAL_SOURCE_ENVIRONMENT_AUTHORIZATION_REQUIRED"
    )
    # Local DATA or an existing source-bound interpretation is compatible
    # with a fresh one-use execution guard. Never assume a maintained Research
    # checkout is empty, and never infer EVID from completion.
    from src.research.catalog_answers import (
        catalog_answers,
        catalog_data_candidates,
        catalog_working_answers,
    )
    from src.research.registry import ResearchRegistry

    research = ROOT / "research"
    registry = ResearchRegistry(research / "registry").load_all()
    expected = catalog_working_answers(research, registry)
    expected.update(catalog_data_candidates(research, registry))
    expected.update(catalog_answers(research, registry))
    projection = expected.get(c.QUESTION)
    if projection is None:
        assert question["answer_state"] == "unknown"
        assert question["answer_evidence_ids"] == []
    else:
        assert all(question[key] == value for key, value in projection.items())
        if projection["answer_state"] == "bounded_working_answer":
            assert question["answer_evidence_ids"] == []
            assert question["answer_human_review_recorded"] is False
    service = ExperimentWorkflowService(tmp_path)
    # This guard is exercised before any registry, authorization or output access.
    with pytest.raises(WorkflowValidationError, match="no batch"):
        service._run_registered_batch(
            {"protocols": [c.PROTOCOL]}, {}
        )  # pyright: ignore[reportPrivateUsage]
    assert not list(tmp_path.iterdir())
