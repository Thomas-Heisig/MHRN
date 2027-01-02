from collections import Counter

import pytest

from src.research import d01_native_plan as base
from src.research import d01_readout_recruitment_plan as plan
from src.research import d01_topology_transfer_plan as v3


def test_v4a_budget_and_matched_prefix() -> None:
    assert plan.N_ARMS == 360
    assert plan.TRAIN_COUNT == 172800
    assert plan.HOLDOUT_COUNT == 34560
    assert set(plan.SEEDS).isdisjoint(base.SEEDS + v3.SEEDS)
    for seed in plan.SEEDS:
        short = plan.training_cases(seed, 80)
        long = plan.training_cases(seed, 160)
        assert short == base.training_cases(seed) == long[:320]
        assert len(long) == 640
        for budget in plan.BUDGETS:
            assert set(plan.random_labels(seed, budget)) == set(base.PAIRS)
            for labels in plan.random_labels(seed, budget).values():
                assert Counter(labels) == {0: budget // 2, 1: budget // 2}
            reference = (-1.0, 0.0, 1.0) * (budget * 4 // 3) + (0.0,) * (budget * 4 % 3)
            assert Counter(plan.yoked_rewards(seed, budget, reference)) == Counter(
                reference
            )
        a, b = (plan.holdout_cases(seed, split) for split in plan.SPLITS)
        assert a == base.holdout_cases(seed)
        assert all(x.offsets_a.count(None) == x.offsets_b.count(None) == 1 for x in b)
    assert plan.protocol()["budget"]["ticks"] == 2488320
    assert plan.protocol() == plan.protocol()


def test_v4a_no_cherry_picking_and_silence_distinct() -> None:
    scores = [
        plan.Score(
            b,
            t,
            s,
            c,
            h,
            48 if c == "learn" and b == 80 else 0,
            48 if c == "learn" and b == 80 else 0,
            0,
        )
        for b in plan.BUDGETS
        for t in base.TASKS
        for s in plan.SEEDS
        for c in base.CONDITIONS
        for h in plan.SPLITS
    ]
    result = plan.analyze(scores)
    assert not result["all_primary_requirements_met"]
    assert len(result["primary_holm_p"]) == 4 and len(result["secondary_holm_p"]) == 2
    assert not result["evidence_promoted"]
    with pytest.raises(ValueError):
        plan.analyze(scores[:-1])
    with pytest.raises(ValueError):
        plan.analyze(scores[:-1] + [scores[0]])
    with pytest.raises(ValueError):
        plan.Score(160, "AND", 41401, "learn", "A", 47, 48, 1)
