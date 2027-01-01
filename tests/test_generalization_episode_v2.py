"""Engineering fixtures only: no registered GEN-001 experiment execution."""

from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.generalization_episode_v2 import (
    ARMS,
    HOLDOUT_SCALES,
    Arm,
    Episode,
    EpisodePlan,
    HoldoutScore,
    Pulse,
    classify_response,
    execute_prospective_candidate,
    observe_episode,
    proposed_plan,
    relative_holdout_improvement,
)


def tiny_plan() -> EpisodePlan:
    # Synthetic engineering test only. Six tiny cue schedules, not the draft
    # scientific families, thresholds, or proposed seed range.
    return EpisodePlan(
        seed=3,
        channels=4,
        ticks=6,
        teacher_tick=3,
        teacher_current=100.0,
        reward=1.0,
        episodes=(
            Episode("t0", "train", 0, (Pulse(0, 0, 100.0),)),
            Episode("t1", "train", 1, (Pulse(0, 1, 100.0),)),
            Episode("v0", "validation", 0, (Pulse(1, 0, 100.0),)),
            Episode("v1", "validation", 1, (Pulse(1, 1, 100.0),)),
            Episode("h0", "holdout", 0, (Pulse(0, 2, 100.0),)),
            Episode("h1", "holdout", 1, (Pulse(0, 3, 100.0),)),
        ),
    )


def tiny_config() -> dict[str, object]:
    return {
        "dimensions": [2, 2, 2, 1, 1],
        "simulation": {"dt_ms": 1.0, "max_delay": 5},
        "neuron": {"a": 0.02, "b": 0.2, "c": -65.0, "d": 8.0},
        "network": {"weight_min": 0.0, "weight_max": 1.0},
        "stdp": {"enabled": False, "min_weight": 0.0, "max_weight": 1.0},
        "eligibility": {"enabled": True, "tau_ticks": 200.0},
        "reward": {"enabled": True, "learning_rate": 0.5, "delay_ticks": 0},
        "learning_experiment": {"connection_delay_ticks": 1, "initial_weight": 0.05},
    }


def test_manifest_schedule_identity_excludes_labels_and_ids() -> None:
    plan = tiny_plan()
    plan.validate()
    old = plan.episodes[0]
    duplicate = Episode("new-label", "holdout", 1, old.pulses)
    assert duplicate.stimulus_sha256() == old.stimulus_sha256()
    with pytest.raises(ValueError, match="duplicate delivered schedule"):
        replace(plan, episodes=(*plan.episodes[:-1], duplicate)).validate()


def test_cross_scale_alias_rejected_even_when_nominal_inputs_differ() -> None:
    plan = tiny_plan()
    # Holdout 100*0.85 is the same actual delivered stimulus as train 85.
    train = Episode("t0", "train", 0, (Pulse(0, 2, 85.0),))
    with pytest.raises(ValueError, match="duplicate delivered schedule"):
        replace(plan, episodes=(train, *plan.episodes[1:])).validate()


def test_duplicate_injection_keys_and_out_of_budget_channels_fail_closed() -> None:
    plan = tiny_plan()
    bad = replace(plan.episodes[0], pulses=(Pulse(0, 0, 30.0), Pulse(0, 0, 70.0)))
    with pytest.raises(ValueError, match="duplicate channel/tick"):
        replace(plan, episodes=(bad, *plan.episodes[1:])).validate()
    bad = replace(plan.episodes[0], pulses=(Pulse(0, plan.channels, 100.0),))
    with pytest.raises(ValueError, match="cue outside"):
        replace(plan, episodes=(bad, *plan.episodes[1:])).validate()


def test_manifest_only_proposed_seeds_deterministic_class_balanced() -> None:
    # Dry schedule generation only; no simulation or scientific scores.
    manifests = []
    for seed in range(95101, 95121):
        plan = proposed_plan(seed)
        plan.validate()
        manifests.append(plan.manifest_sha256())
    assert len(set(manifests)) == 20
    assert proposed_plan(95101).manifest_sha256() == manifests[0]


def test_native_probe_records_actual_trace_and_no_teacher_or_reward() -> None:
    plan = tiny_plan()
    weights = (0.05,) * 8
    ep = plan.partition("holdout")[0]
    result = observe_episode(tiny_config(), plan, ep, weights, scale=0.85)
    assert result.cue_sha256 == ep.stimulus_sha256(0.85)
    assert result.trace[0].delivered_inputs == ((2, 85.0),)
    assert all(row.delivered_teacher is None for row in result.trace)
    assert tuple(row.tick for row in result.trace) == tuple(range(plan.ticks))
    assert result.weights_before == result.weights_after == weights
    assert result.weights_before_sha256 == result.weights_after_sha256
    assert len(result.state_before_sha256) == len(result.state_after_sha256) == 64
    assert result.state_before_sha256 != result.state_after_sha256
    assert len(result.trace_sha256) == 64
    assert result.reward_submitted is False and result.reward_weight_updates == 0
    assert result.reward_submission is None


@pytest.mark.parametrize("arm", ("learning_off", "sham_replay"))
def test_native_tiny_training_control_keeps_weights_and_matched_teacher(
    arm: Arm,
) -> None:
    plan = tiny_plan()
    weights = (0.05,) * 8
    ep = plan.partition("train")[0]
    result = observe_episode(tiny_config(), plan, ep, weights, arm=arm)
    assert result.trace[plan.teacher_tick].delivered_teacher == (0, 100.0)
    assert result.reward_submitted
    assert result.reward_submission == (plan.teacher_tick, plan.reward)
    assert result.rewards_received == (1 if arm == "sham_replay" else 0)
    assert result.reward_weight_updates == 0
    assert result.weights_before == result.weights_after == weights
    assert result.outcome == "training_teacher"


def test_teacher_cannot_be_applied_to_holdout() -> None:
    plan = tiny_plan()
    with pytest.raises(ValueError, match="teacher only"):
        observe_episode(
            tiny_config(),
            plan,
            plan.partition("holdout")[0],
            (0.05,) * 8,
            arm="learning_on",
        )


def test_output_scoring_exclusive_target_not_any_spike() -> None:
    assert classify_response(0, []) == "no_output"
    assert classify_response(0, [1]) == "wrong_output"
    assert classify_response(0, [0, 1]) == "multiple_outputs"
    assert classify_response(0, [0, 0]) == "correct"


def scores(on: float, off: float, sham: float) -> dict[Arm, tuple[HoldoutScore, ...]]:
    acc = {"learning_on": on, "learning_off": off, "sham_replay": sham}
    return {
        arm: tuple(HoldoutScore(scale, 0.25, acc[arm]) for scale in HOLDOUT_SCALES)
        for arm in ARMS
    }


def test_diagnostic_success_cannot_turn_failed_holdout_into_generalization() -> None:
    observed = relative_holdout_improvement(
        scores(0.25, 0.25, 0.25), diagnostic_correct=True
    )
    assert observed["diagnostic_correct"] is True
    assert observed["paired_holdout_relative_improvement"] is False
    assert observed["scientific_evidence"] is False


def test_paired_holdout_must_beat_both_controls_and_every_scale() -> None:
    assert (
        relative_holdout_improvement(scores(0.75, 0.25, 0.75), diagnostic_correct=True)[
            "paired_holdout_relative_improvement"
        ]
        is False
    )
    assert (
        relative_holdout_improvement(scores(0.75, 0.25, 0.5), diagnostic_correct=False)[
            "paired_holdout_relative_improvement"
        ]
        is True
    )
    rows = scores(0.75, 0.25, 0.5)
    rows["learning_on"] = (
        HoldoutScore(1.0, 0.25, 0.75),
        HoldoutScore(0.85, 0.25, 0.75),
        HoldoutScore(1.15, 0.25, 0.25),
    )
    assert (
        relative_holdout_improvement(rows, diagnostic_correct=True)[
            "paired_holdout_relative_improvement"
        ]
        is False
    )


def test_draft_formal_entry_hard_fails() -> None:
    with pytest.raises(PermissionError, match="DRAFT_NOT_PREREGISTERED"):
        execute_prospective_candidate()


def test_exact_proposed_seed_runtime_refuses_even_primitive_entry() -> None:
    plan = proposed_plan(95101)
    with pytest.raises(PermissionError, match="DRAFT_NOT_PREREGISTERED"):
        observe_episode(tiny_config(), plan, plan.partition("holdout")[0], (0.05,) * 40)


def test_tiny_paired_native_trace_fixture_and_independent_reducer() -> None:
    from src.research.generalization_episode_v2 import (
        evaluate_engineering_fixture,
        reduce_observed_seed,
    )

    # Six tiny synthetic fixture episodes, not the proposed scientific plan.
    # Assert integrity only, NOT any accuracy or learned outcome.
    plan = tiny_plan()
    arms, decision = evaluate_engineering_fixture(tiny_config(), plan)
    assert tuple(arms) == ARMS
    assert decision == reduce_observed_seed(plan, arms)
    assert decision["scientific_evidence"] is False
    assert all(len(a.training) == 2 and len(a.evaluated) == 8 for a in arms.values())
    for a in arms.values():
        assert all(
            r.weights_before == r.weights_after == a.frozen_weights for r in a.evaluated
        )
        assert all(not r.reward_submitted for r in a.evaluated)
    assert (
        arms["learning_off"].frozen_weights
        == arms["sham_replay"].frozen_weights
        == (0.05,) * 8
    )
    # A forged diagnostic/per-episode summary cannot supersede the actual native trace.
    on = arms["learning_on"]
    record = on.evaluated[-1]
    wrong_summary = "wrong_output" if record.outcome == "correct" else "correct"
    forged = replace(record, outcome=wrong_summary)
    with pytest.raises(ValueError, match="outcome does not match native response"):
        reduce_observed_seed(
            plan,
            {
                **arms,
                "learning_on": replace(on, evaluated=(*on.evaluated[:-1], forged)),
            },
        )
    # A nominally distinct episode ID cannot hide a different actual input schedule.
    sham = arms["sham_replay"]
    malformed = replace(sham.training[0], cue_sha256="0" * 64)
    with pytest.raises(ValueError, match="cue digest mismatch"):
        reduce_observed_seed(
            plan,
            {
                **arms,
                "sham_replay": replace(sham, training=(malformed, *sham.training[1:])),
            },
        )


def test_proposal_remains_unregistered_and_unapproved() -> None:
    import json
    from pathlib import Path

    from src.research.protocol_registry import OPERATIONAL_RUNNERS

    plan = json.loads(Path("research/proposals/PROPOSED-GEN001-V2.json").read_text())
    assert plan["status"] == "DRAFT_NOT_PREREGISTERED"
    assert (
        plan["execution_authorized"] is False and plan["scientific_evidence"] is False
    )
    assert plan["proposed_protocol_id"] not in OPERATIONAL_RUNNERS
    assert "execute_prospective_candidate" not in OPERATIONAL_RUNNERS.values()
