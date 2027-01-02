from dataclasses import replace

import pytest

from src.research import d01_native_plan as base
from src.research import d01_partial_topology_learning_plan as p


def test_v4c2_frozen_followup_and_selection() -> None:
    assert p.N_ARMS == 180 and p.TRAIN_COUNT == 115200 and p.HOLDOUT_COUNT == 17280
    plan = p.protocol()
    assert plan["precommitted_followup"]["task"] == "XOR"
    assert plan["precommitted_followup"]["topologies"] == [
        "original",
        "partial-1",
        "random-100",
    ]
    assert plan["precommitted_followup"]["native_ticks"] == 1589760
    for s in p.SEEDS:
        assert len(p.training_cases(s)) == 640
        assert all(len(v) == 160 and sum(v) == 80 for v in p.random_labels(s).values())
        assert sorted(p.yoke_permutation(s)) == list(range(640))
        assert len(p.holdout_cases(s, "A")) == len(p.holdout_cases(s, "B")) == 48
    with pytest.raises(ValueError):
        p.training_cases(41701)


def test_v4c2_no_cherry_picking_and_silence_distinct() -> None:
    scores = [
        p.Score(
            v,
            "XOR",
            s,
            c,
            h,
            48 if c == "learn" else 0,
            48 if c == "learn" else 0,
            0 if c == "learn" else 48,
        )
        for v in p.VARIANTS
        for s in p.SEEDS
        for c in base.CONDITIONS
        for h in p.SPLITS
    ]
    result = p.analyze(scores)
    assert result["all_primary_requirements_met"] and not result["evidence_promoted"]
    bad = [
        (
            replace(x, correct=0, covered=0, silent=48)
            if x.variant == "partial-1" and x.condition == "learn"
            else x
        )
        for x in scores
    ]
    assert not p.analyze(bad)["all_primary_requirements_met"]
    with pytest.raises(ValueError):
        p.analyze(scores[:-1] + [scores[0]])
