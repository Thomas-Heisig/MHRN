"""Synthetic engineering and mathematical fixtures, never a scientific plan run."""

from dataclasses import asdict
from fractions import Fraction
from pathlib import Path

import pytest

from src.research import gen001_v2_execution as execution
from src.research import gen001_v2_plan as review
from src.research.generalization_episode_v2 import (
    ARMS,
    HOLDOUT_SCALES,
    evaluate_engineering_fixture,
)
from tests.test_generalization_episode_v2 import tiny_config, tiny_plan


def tiny_events() -> tuple[list[dict[str, object]], dict[str, object]]:
    plan = tiny_plan()
    arms, decision = evaluate_engineering_fixture(tiny_config(), plan)
    events = [
        {"role": "baseline", "arm": None, "observation": asdict(record)}
        for record in arms["learning_on"].baseline
    ]
    for arm in ARMS:
        a = arms[arm]
        events.extend(
            {"role": "training", "arm": arm, "observation": asdict(row)}
            for row in a.training
        )
        events.extend(
            {"role": "evaluated", "arm": arm, "observation": asdict(row)}
            for row in a.evaluated
        )
        events.append(
            {"role": "diagnostic", "arm": arm, "observation": asdict(a.diagnostic)}
        )
    return events, decision


def test_independent_raw_reducer_matches_tiny_native_fixture_only() -> None:
    events, decision = tiny_events()
    actual = execution.reduce_engineering_fixture_events(
        tiny_config(), tiny_plan(), events
    )
    assert actual == decision
    assert actual["scientific_evidence"] is False
    with pytest.raises(ValueError, match="incomplete or excess"):
        execution.reduce_engineering_fixture_events(
            tiny_config(), tiny_plan(), events[:-1]
        )
    first = events[0]["observation"]
    assert isinstance(first, dict)
    first["config_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="configuration mismatch"):
        execution.reduce_engineering_fixture_events(tiny_config(), tiny_plan(), events)


def test_no_consumed_owner_authority_means_no_execution(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def deny(*args: object, **kwargs: object) -> None:
        raise PermissionError("no reviewed owner authority")

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("native core must not be reached")

    monkeypatch.setattr(execution, "verify_consumed_authorization", deny)
    monkeypatch.setattr(execution, "_evaluate_seed_core", forbidden)
    with pytest.raises(PermissionError, match="owner authority"):
        execution.evaluate_authorized_seed(
            tmp_path, "EXP-FIXTURE", {}, 95101, lambda _event: None
        )


def test_exact_integer_sign_flip_and_threshold_tail_with_ties() -> None:
    assert execution.exact_sign_flip([1] * 20) == Fraction(1, 2**20)
    assert execution.exact_sign_flip([0] * 20) == Fraction(1)
    assert execution.exact_threshold_win([1] * 16 + [0] * 4) == Fraction(6196, 2**20)
    assert execution.exact_threshold_win([0] * 20) == Fraction(1)
    assert execution.holm_adjust(
        [Fraction(1, 100), Fraction(2, 100), Fraction(1, 2)]
    ) == (Fraction(3, 100), Fraction(4, 100), Fraction(1, 2))


def fixture_report(
    seed: int, treatment: int = 6, control: int = 4
) -> dict[str, object]:
    # Fabricated integer data-only input for arithmetic regression, no model.
    return {
        "seed": seed,
        "status": "valid",
        "plan_sha256": review.review_plan(seed).manifest_sha256(),
        "native_weight_change": True,
        "scientific_evidence": False,
        "holdout_counts": [
            {
                "scale": scale,
                "arms": {
                    arm: {
                        "baseline_correct": 2,
                        "correct": treatment if arm == "learning_on" else control,
                        "family_correct": (
                            [3, 3]
                            if arm == "learning_on" and treatment == 6
                            else [2, 2]
                        ),
                    }
                    for arm in ARMS
                },
            }
            for scale in HOLDOUT_SCALES
        ],
    }


def test_incomplete_cohort_retains_valid_subset_without_benchmark_or_pvalues() -> None:
    result = execution.aggregate_seed_reports(
        {95101: fixture_report(95101)}, {95102: "synthetic invalid"}
    )
    assert result["valid_seed_count"] == 1
    assert result["not_run_seeds"] == list(range(95103, 95121))
    assert result["descriptive_benchmark_met"] is None
    assert result["sensitivity"] is None
    assert result["confirmatory_inference"] is False


def test_complete_synthetic_arithmetic_conditional_only_and_both_controls() -> None:
    reports = {seed: fixture_report(seed) for seed in review.SEEDS}
    result = execution.aggregate_seed_reports(reports, {})
    assert result["cohort_complete"] is True
    assert result["descriptive_benchmark_met"] is True
    assert result["confirmatory_inference"] is False
    assert result["scientific_evidence"] is False
    assert result["sensitivity"]["conditional_only"] is True
    assert len(result["sensitivity"]["comparisons"]) == 6
    # One control catches up at all scales. Never report relative benchmark.
    for row in reports.values():
        for scale in row["holdout_counts"]:
            scale["arms"]["sham_replay"] = {
                "baseline_correct": 2,
                "correct": 6,
                "family_correct": [3, 3],
            }
    result = execution.aggregate_seed_reports(reports, {})
    assert result["descriptive_benchmark_met"] is False


def test_tiny_failed_teacher_retains_actual_prefix_without_result() -> None:
    from dataclasses import replace

    from src.research.generalization_episode_v2 import (
        EpisodeIntegrityError,
        observe_episode,
    )

    plan = replace(tiny_plan(), teacher_current=1.0)
    with pytest.raises(EpisodeIntegrityError, match="teacher failed") as caught:
        observe_episode(
            tiny_config(),
            plan,
            plan.partition("train")[0],
            (0.05,) * 8,
            arm="learning_on",
        )
    partial = caught.value.partial
    assert partial["episode_id"] == "t0"
    assert len(partial["trace_prefix"]) == plan.teacher_tick + 1
    assert partial["trace_prefix"][-1]["delivered_teacher"] == (0, 1.0)
    assert partial["reward_submission"] is None
    assert len(partial["trace_prefix_sha256"]) == 64
