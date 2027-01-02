"""Engineering fixtures with sentinel seeds; no formal V9 evaluation."""

from collections import Counter
from dataclasses import replace

import pytest

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    HiddenPolicyState,
    initialize,
)
from src.research import d01_native_plan as base
from src.research import d01_v9_observed_spike_buffer_plan as p
from src.research import d01_v9_observed_spike_buffer_runner as runner


def test_v9_plan_schedule_and_gain() -> None:
    assert base.digest(p.protocol()) == runner.PLAN_SHA
    assert (p.N_ARMS, p.TRAIN, p.HOLDOUT) == (96, 640, 144)
    assert p.protocol()["budget"]["ticks"] == 1128960
    for seed in p.SEEDS:
        train = [p.availability(x.stimulus) for x in p.training(seed)]
        assert Counter(train) == {1.0: 320, 4.0 / 3.0: 160, 2.0: 160}
        assert Counter(p.shuffled_gains(seed, "train")) == Counter(train)
        assert Counter(p.shuffled_gains(seed, "holdout")) == {
            1.0: 48,
            4.0 / 3.0: 48,
            2.0: 48,
        }
        assert all(len(p.heldout(seed, h)) == 48 for h in p.SPLITS)
    assert p.gain("fixed-high", p.training(p.SEEDS[0])[0].stimulus, 1.0) == 2.0


def fixture(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[
    HiddenPolicyState, base.TrainingCase, dict[tuple[int, int], tuple[int, ...]]
]:
    seed = 99999221
    monkeypatch.setattr(p, "SEEDS", (seed, seed + 1))
    i = 4 * 81
    return (
        replace(initialize(seed), episode=i),
        p.training(seed)[i],
        p.random_labels(seed),
    )


def test_v9_native_observed_spikes_and_feedback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    state, case, labels = fixture(monkeypatch)
    assert p.availability(case.stimulus) == 2.0
    effective = runner.effective_state(state, 2.0)
    assert effective.weights[:HIDDEN_EDGES] == (120.0,) * HIDDEN_EDGES
    assert effective.weights[HIDDEN_EDGES:] == state.weights[HIDDEN_EDGES:]
    after, raw = runner.train_row(state, case, "partial-1", "matched", labels, (), 1.0)
    assert after.episode == state.episode + 1
    assert after.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
    assert raw["gain"] == 2.0 and raw["effective_state_sha256"] != raw["before"]
    assert raw["acquisition"]["ticks"] == 3
    observed, acq = runner.acquire(state, case.stimulus, "partial-1")
    assert p.availability(observed) == 2.0
    assert observed == runner.reconstruct_observed(acq["inputs"], tuple(acq["spikes"]))
    with pytest.raises(ValueError):
        runner.reconstruct_observed(acq["inputs"], ((), (), ()))
    assert all(x[0] >= HIDDEN_EDGES for x in raw["reward_weight_deltas"])
    with pytest.raises(ValueError):
        runner.effective_state(state, 3.0)


def test_v9_no_learning_or_persistent_gain(monkeypatch: pytest.MonkeyPatch) -> None:
    state, case, labels = fixture(monkeypatch)
    after, raw = runner.train_row(
        state, case, "partial-1", "learning-off", labels, (), 1.0
    )
    assert after.weights == state.weights
    assert raw["native_reward_updates"] == 0 and raw["reward"] == 0.0
    other, r = runner.train_row(
        state, case, "partial-1", "shuffled-dose", labels, (), 4.0 / 3.0
    )
    assert r["gain"] == 4.0 / 3.0
    assert other.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]


def test_v9_analysis_fail_closed() -> None:
    scores = [
        p.Score(v, s, a, h, 0, 0, 48)
        for v, a in p.MATRIX
        for s in p.SEEDS
        for h in p.SPLITS
    ]
    changes = {s: 320 for s in p.SEEDS}
    assert p.analyze(scores, changes)["all_primary_requirements_met"] is False
    with pytest.raises(ValueError):
        p.analyze(scores[:-1], changes)
