"""Prospective plan verification with synthetic scores only, no learned outcome."""

from collections import Counter
from dataclasses import replace

import pytest

from src.research.d01_native_plan import (
    CONDITIONS,
    EPOCHS,
    HOLDOUT_EPISODES,
    PAIRS,
    SEEDS,
    TASKS,
    TRAIN_EPISODES,
    ArmScore,
    analyze,
    exact_sign_flip,
    holdout_cases,
    holm,
    protocol,
    random_labels,
    training_cases,
    yoked_rewards,
)


def test_frozen_plan_sizes_seeded_splits_and_no_label_leakage():
    p = protocol()
    assert p["budget"]["training_episodes"] == 57600
    assert p["budget"]["holdout_episodes"] == 8640
    for seed in (SEEDS[0], SEEDS[-1]):
        t = training_cases(seed)
        assert len(t) == TRAIN_EPISODES
        assert t == training_cases(seed)
        assert Counter((x.stimulus.a, x.stimulus.b) for x in t) == {
            pair: EPOCHS for pair in PAIRS
        }
        labels = random_labels(seed)
        assert all(Counter(stream) == {0: 40, 1: 40} for stream in labels.values())
        h = holdout_cases(seed)
        assert len(h) == HOLDOUT_EPISODES and h == holdout_cases(seed)
        assert Counter((x.a, x.b) for x in h) == {pair: 12 for pair in PAIRS}
        assert any(None in x.offsets_a or None in x.offsets_b for x in h)
        rewards = (1.0, -1.0, 0.0, 1.0) * (TRAIN_EPISODES // 4)
        y = yoked_rewards(seed, rewards)
        assert Counter(y) == Counter(rewards) and y != rewards


def fake():
    return [
        ArmScore(
            task, seed, condition, 46 if condition == "learn" else 10, 48, 48, True
        )
        for task in TASKS
        for seed in SEEDS
        for condition in CONDITIONS
    ]


def test_synthetic_analysis_exact_strict_numeric_and_holm():
    scores = fake()
    result = analyze(scores)
    assert (
        result["all_predeclared_requirements_met"]
        and result["evidence_promoted"] is False
    )
    assert len(result["primary_paired_comparisons"]) == 4
    assert exact_sign_flip((1,) * len(SEEDS)) == 1 / 4096
    assert exact_sign_flip((0,) * len(SEEDS)) == 1.0
    assert holm({"a": 0.01, "b": 0.02, "c": 0.5}) == {"a": 0.03, "b": 0.04, "c": 0.5}
    # Exactly 50% off fails user's strict <50, even with synthetic strong learner.
    idx = next(i for i, s in enumerate(scores) if s.condition == "learning-off")
    scores[idx] = replace(scores[idx], correct=24)
    assert not analyze(scores)["numeric_requirements_met"]


def test_missing_duplicate_invalid_scores_fail_closed():
    scores = fake()
    with pytest.raises(ValueError):
        analyze(scores[:-1])
    with pytest.raises(ValueError):
        analyze(scores + [scores[0]])
    with pytest.raises(ValueError):
        analyze([replace(scores[0], valid=False), *scores[1:]])
