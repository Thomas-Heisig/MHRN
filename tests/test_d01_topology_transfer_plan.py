import pytest

from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as plan


def test_d01v3_frozen_seed_design_and_stronger_dropout() -> None:
    assert plan.N_ARMS == 720 and plan.TRAIN_COUNT == 230400
    assert plan.HOLDOUT_COUNT == 69120 and set(plan.SEEDS).isdisjoint(base.SEEDS)
    for seed in plan.SEEDS:
        a = plan.holdout_cases(seed, "A")
        b = plan.holdout_cases(seed, "B")
        assert a == base.holdout_cases(seed) and len(b) == 48
        assert all(x.offsets_a.count(None) == x.offsets_b.count(None) == 1 for x in b)
        assert len({(x.a, x.b) for x in b}) == 4
    a = plan.protocol()
    assert a["budget"]["ticks"] == 3594240 and a["evidence_promoted"] is False
    assert a == plan.protocol()


def test_d01v3_analysis_requires_both_holdouts_and_primary_not_best_variant() -> None:
    rows = [
        plan.Score(
            plan.name(t, p),
            task,
            seed,
            cond,
            split,
            48 if cond == "learn" and (t, p) != ("original", "output_only") else 0,
            48 if cond == "learn" and (t, p) != ("original", "output_only") else 0,
        )
        for t, p in plan.VARIANTS
        for task in base.TASKS
        for seed in plan.SEEDS
        for cond in base.CONDITIONS
        for split in plan.SPLITS
    ]
    out = plan.analyze(rows)
    assert (
        out["all_primary_requirements_met"] is False
        and len(out["secondary_holm_p"]) == 6
    )
    with pytest.raises(ValueError):
        plan.analyze(rows[:-1])
