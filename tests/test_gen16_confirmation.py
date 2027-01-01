"""Independent confirmatory protocol tests; engineering only, no scheduled data."""

import itertools
import json
from collections import Counter

from src.research import d03_gain_diagnostic as d03
from src.research import gen16_confirmation as g
from src.research.d01_native_plan import digest
from src.research.gen001_v2_plan import frozen_config
from src.research.generalization_episode_v2 import (
    Episode,
    EpisodePlan,
    Pulse,
    observe_episode,
)


def test_gen16_independent_plan_and_balanced_controls() -> None:
    assert digest(d03.protocol()) == g.D03_PROTOCOL_SHA
    assert len(g.SEEDS) == 24 and not set(g.SEEDS).intersection(d03.SEEDS)
    for seed in g.SEEDS:
        plan = g.schedule(seed)
        random = g.label_control(plan)
        plan.validate()
        random.validate()
        assert all(
            a.pulses == b.pulses and a.episode_id == b.episode_id
            for a, b in zip(plan.episodes, random.episodes, strict=True)
        )
        assert random.partition("holdout") == plan.partition("holdout")
        for true in (0, 1):
            assert Counter(
                b.expected_output
                for a, b in zip(
                    plan.partition("train"), random.partition("train"), strict=True
                )
                if a.expected_output == true
            ) == {0: 6, 1: 6}
        w = tuple(i / 40 for i in range(40))
        shuffled = g.permute_weights(seed, w)
        assert w != shuffled
        for rail in (0, 1):
            assert sorted(w[rail::2]) == sorted(shuffled[rail::2])
    p = g.protocol()
    assert (
        json.loads(json.dumps(p)) == p
        and p["gain"] == 16
        and p["budget"]["episodes"] == 5280
    )


def test_gen16_exact_seed_randomization_and_thresholds() -> None:
    ds = (2, -1, 0, 3)
    expected = (
        sum(
            sum(a * b for a, b in zip(signs, ds, strict=True)) >= sum(ds)
            for signs in itertools.product((-1, 1), repeat=len(ds))
        )
        / 16
    )
    assert g.exact_signflip(ds) == expected
    rows = [
        {
            "seed": seed,
            "condition": condition,
            "scale": sc,
            "correct": 8 if condition == "learning_on" else 0,
            "wrong_output": 0,
            "multiple_outputs": 0,
            "no_output": 0 if condition == "learning_on" else 8,
        }
        for seed in g.SEEDS
        for condition in g.CONDITIONS
        for sc in g.HOLDOUT_SCALES
    ]
    result = g.analyze(rows, True)
    assert (
        result["all_predeclared_requirements_met"] and not result["evidence_promoted"]
    )
    assert not g.analyze(rows, False)["all_predeclared_requirements_met"]
    for row in rows:
        if row["condition"] == "learning_on":
            row["no_output"] = 2
            row["correct"] = 6
    assert not g.analyze(rows, True)["all_predeclared_requirements_met"]


def test_gen16_native_tiny_training_and_probe_are_separate() -> None:
    p = EpisodePlan(
        3,
        4,
        6,
        3,
        100.0,
        1.0,
        (
            Episode("t0", "train", 0, (Pulse(0, 0, 100.0),)),
            Episode("t1", "train", 1, (Pulse(0, 1, 100.0),)),
            Episode("v0", "validation", 0, (Pulse(1, 0, 100.0),)),
            Episode("v1", "validation", 1, (Pulse(1, 1, 100.0),)),
            Episode("h0", "holdout", 0, (Pulse(0, 2, 100.0),)),
            Episode("h1", "holdout", 1, (Pulse(0, 3, 100.0),)),
        ),
    )
    tr = observe_episode(
        frozen_config(), p, p.partition("train")[0], (0.05,) * 8, arm="learning_on"
    )
    assert d03.outcome(tr) == "training_teacher"
    probe = observe_episode(
        frozen_config(), p, p.partition("holdout")[0], tr.weights_after, scale=0.85
    )
    assert (
        not probe.reward_submitted
        and probe.weights_before == probe.weights_after
        and all(t.delivered_teacher is None for t in probe.trace)
    )
