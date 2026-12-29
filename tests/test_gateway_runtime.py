from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import pytest

import json

from src.embodiment.gateway_runtime import (
    GatewayCondition,
    GatewayGuardError,
    GatewayLimits,
    GatewayRuntime,
    GatewayState,
)


def _preregistration() -> dict[str, Any]:
    return {
        "research_question": "RQ-GW-001",
        "hypothesis": "H-GW-001-A",
        "protocol_id": "gateway_controls_v1",
        "conditions": [
            {"id": "frozen"},
            {"id": "random"},
            {"id": "shuffle"},
            {"id": "plastic"},
        ],
        "seed_strategy": {"minimum_independent_seeds": 3, "seeds": [101, 102, 103]},
        "stopping_rule": {"ticks": 100},
        "inclusion_criteria": ["valid adapter"],
        "exclusion_criteria": ["invalid trace"],
        "primary_outcomes": ["task_accuracy"],
        "ai_authority_boundaries": {"promotion": False, "writes": False},
        "freeze": {
            "status": "FROZEN",
            "immutable_after_first_run": True,
            "human_review_required": True,
        },
    }


def _status(runtime: GatewayRuntime) -> dict[str, Any]:
    return cast(dict[str, Any], runtime.status())


def test_gateway_is_disabled_and_productive_activation_is_locked() -> None:
    runtime = GatewayRuntime()
    status = _status(runtime)
    assert runtime.state is GatewayState.DISABLED
    assert status["gateway_plasticity_allowed"] is False
    assert status["productive_gateway"] == {
        "available": False,
        "reason": "experimental_validation_incomplete",
    }


def test_controls_are_deterministic_and_plasticity_requires_frozen_contract() -> None:
    for condition in GatewayCondition:
        runtime = GatewayRuntime()
        if condition is GatewayCondition.PLASTIC:
            with pytest.raises(GatewayGuardError):
                runtime.activate(
                    condition,
                    experiment_id="EXP-GW-001",
                    seed=101,
                    experiment_mode=True,
                )
            runtime.activate(
                condition,
                experiment_id="EXP-GW-001",
                seed=101,
                preregistration=_preregistration(),
                experiment_mode=True,
            )
            assert runtime.state is GatewayState.ACTIVE_PLASTIC
        else:
            runtime.activate(
                condition,
                experiment_id="EXP-GW-001",
                seed=101,
                experiment_mode=True,
            )
            assert runtime.state.value == f"active_{condition.value}"

    first = GatewayRuntime()
    second = GatewayRuntime()
    first.activate("random", experiment_id="EXP-GW-001", seed=42, experiment_mode=True)
    second.activate("random", experiment_id="EXP-GW-001", seed=42, experiment_mode=True)
    assert first.status()["topology"] == second.status()["topology"]


def test_pause_resume_checkpoint_is_deterministic() -> None:
    first = GatewayRuntime()
    first.activate(
        "plastic",
        experiment_id="EXP-GW-002",
        seed=101,
        preregistration=_preregistration(),
        experiment_mode=True,
    )
    first.step([1.0, 0.0], [0.0, 1.0], reward=0.25)
    first.pause()
    checkpoint = first.checkpoint()
    first.resume()

    second = GatewayRuntime()
    second.restore(checkpoint)
    second.resume()
    assert first.step([1.0, 0.5], [0.25, 1.0], reward=-0.1) == second.step(
        [1.0, 0.5], [0.25, 1.0], reward=-0.1
    )


def test_structural_journal_is_bounded_and_limits_throttle() -> None:
    runtime = GatewayRuntime(
        limits=GatewayLimits(max_events_per_tick=1, max_queue_depth=1),
        journal_capacity=2,
    )
    runtime.activate("frozen", experiment_id="EXP-GW-003", seed=7, experiment_mode=True)
    runtime.pause()
    runtime.resume()
    runtime.stop()
    status = _status(runtime)
    assert len(status["journal"]) == 2
    runtime.activate("frozen", experiment_id="EXP-GW-003", seed=7, experiment_mode=True)
    status = cast(dict[str, Any], runtime.step([1.0, 1.0], [1.0, 1.0], queue_depth=2))
    assert status["metrics"]["dropped_events"] > 0
    assert status["metrics"]["throttled_ticks"] > 0


def test_gateway_checkpoint_persists_and_restores(tmp_path: Path) -> None:
    path = tmp_path / "gateway.json"
    runtime = GatewayRuntime()
    runtime.activate(
        "random", experiment_id="EXP-GW-004", seed=42, experiment_mode=True
    )
    runtime.persist(path)
    restored = GatewayRuntime.load(path)
    assert restored.status() == runtime.status()


def test_functional_plastic_protocol_is_registered_but_not_authorized() -> None:
    root = Path(__file__).resolve().parents[1]
    prereg = json.loads(
        (
            root
            / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json"
        ).read_text(encoding="utf-8")
    )
    freeze = json.loads(
        (
            root
            / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json"
        ).read_text(encoding="utf-8")
    )
    catalog = json.loads(
        (
            root
            / "research/protocols/catalog-completion.operational.json"
        ).read_text(encoding="utf-8")
    )
    entry = next(
        item
        for item in catalog["protocols"]
        if item["id"] == "gateway_plastic_functional_r1"
    )
    assert prereg["research_question"] == "RQ-GW-001"
    assert prereg["hypothesis"] == "H-GW-001-A"
    assert len(prereg["seed_strategy"]["seeds"]) == 12
    assert len(prereg["fixed_input_frames"]) == 4
    assert prereg["stopping_rule"]["maximum_ticks"] == 64
    assert prereg["freeze"]["execution_authorized"] is False
    assert entry["execution_kind"] == "functional_experiment"
    assert entry["direct_test_of_hypothesis"] is True
    assert entry["scientific_evidence"] is False
    assert entry["automatic_evidence_promotion"] is False
    assert freeze["freeze_status"] == "REVIEW_READY_NOT_FROZEN"
    assert freeze["execution_authorized"] is False


def test_functional_plastic_runner_fails_closed_without_authorization() -> None:
    from src.research.experiment_suite import run_gateway_plastic_functional

    with pytest.raises(ValueError, match="not frozen|not authorized"):
        run_gateway_plastic_functional({}, seeds=(2101,), ticks=64)


def test_gateway_rq_programme_is_complete_and_fail_closed() -> None:
    root = Path(__file__).resolve().parents[1]
    prereg = json.loads(
        (
            root
            / "research/preregistrations/gateway_rq_programme_r1.json"
        ).read_text(encoding="utf-8")
    )
    freeze = json.loads(
        (
            root
            / "research/preregistrations/gateway_rq_programme_r1.freeze.json"
        ).read_text(encoding="utf-8")
    )
    catalog = json.loads(
        (
            root
            / "research/protocols/catalog-completion.operational.json"
        ).read_text(encoding="utf-8")
    )
    entry = next(
        item
        for item in catalog["protocols"]
        if item["id"] == "gateway_rq_programme_r1"
    )
    assert set(prereg["research_questions"]) == {
        "RQ-GW-001",
        "RQ-GW-002",
        "RQ-GW-003",
        "RQ-GW-004",
        "RQ-GW-005",
        "RQ-GW-006",
        "RQ-GW-007",
    }
    assert len(prereg["seed_strategy"]["seeds"]) >= 12
    assert prereg["analysis_plan"]["human_review_required"] is True
    assert prereg["execution_authorized"] is False
    assert prereg["automatic_evidence_promotion"] is False
    assert entry["execution_kind"] == "functional_experiment"
    assert entry["direct_test_of_hypothesis"] is True
    assert freeze["freeze_status"] == "REVIEW_READY_NOT_FROZEN"
    assert freeze["execution_authorized"] is False


def test_gateway_rq_programme_runner_fails_closed_before_review() -> None:
    from src.research.experiment_suite import run_gateway_rq_programme

    with pytest.raises(ValueError, match="not frozen|not authorized"):
        run_gateway_rq_programme({}, seeds=tuple(range(2201, 2213)), ticks=64)
