"""Engineering-only fixtures, no formal V7 scientific seed execution."""

from dataclasses import replace

import pytest

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    HiddenPolicyState,
    initialize,
)
from src.research import d01_native_plan as base
from src.research import d01_v7_severe_exposure_plan as p
from src.research import d01_v7_severe_exposure_runner as runner


def test_v7_plan_complete_fixed_matrix_and_splits() -> None:
    assert base.digest(p.protocol()) == runner.PLAN_SHA
    assert p.N_ARMS == 108 and p.TRAIN == 640 and p.HOLDOUT == 144
    assert p.protocol()["budget"]["ticks"] == 1016064
    assert len(set(p.SEEDS)) == 12
    for s in p.SEEDS:
        assert len(p.training(s)) == len(p.training(s, False)) == 640
        assert sum(x.stimulus.offsets_a.count(None) == 2 for x in p.training(s)) == 160
        assert all(x.stimulus.offsets_a.count(None) < 2 for x in p.training(s, False))
        assert all(len(p.heldout(s, h)) == 48 for h in p.SPLITS)
        assert p.donor(s) != s


def fixture(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[
    HiddenPolicyState, base.TrainingCase, dict[tuple[int, int], tuple[int, ...]]
]:
    seed = 99999201
    monkeypatch.setattr(p, "SEEDS", (seed, seed + 1))
    state = replace(initialize(seed), episode=7)
    return state, p.training(seed)[7], p.random_labels(seed)


def test_v7_native_window_scaling_and_frozen_scope(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    state, case, labels = fixture(monkeypatch)
    after, raw, counts = runner.train_row(
        state, case, "partial-1", "closed", labels, (), (), (0,) * 16
    )
    assert after.episode == 8 and counts == (0,) * 16
    window = raw["scaling"]
    assert len(window["rows"]) == HIDDEN_EDGES
    assert window["factors"] == [p.PARAMS.factor(x) for x in window["counts"]]
    assert any(x[3] != x[4] for x in window["rows"])
    assert all(x[0] < HIDDEN_EDGES for x in window["rows"])
    assert all(x[0] >= HIDDEN_EDGES for x in raw["reward_weight_deltas"])
    assert all(after.weights[int(x[0])] == float(x[4]) for x in window["rows"])


def test_v7_yoked_factors_are_replayed_and_fixed_is_inert(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    state, case, labels = fixture(monkeypatch)
    fixed, raw, _ = runner.train_row(
        state, case, "partial-1", "native", labels, (), (), (0,) * 16
    )
    assert fixed.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
    no_severe, _, _ = runner.train_row(
        state, case, "partial-1", "native-no-severe", labels, (), (), (0,) * 16
    )
    assert no_severe.weights == fixed.weights
    assert raw["scaling"]["factors"] == [1.0] * 16
    open_state, row, _ = runner.train_row(
        state, case, "partial-1", "open-yoked", labels, (), ((0.75,) * 16,), (0,) * 16
    )
    assert row["scaling"]["factors"] == [0.75] * 16
    assert row["scaling"]["factor_donor"] == state.seed + 1
    assert open_state.weights[:HIDDEN_EDGES] == tuple(
        0.75 * x for x in state.weights[:HIDDEN_EDGES]
    )
    assert open_state.weights[HIDDEN_EDGES:] == fixed.weights[HIDDEN_EDGES:]


def test_v7_analysis_missing_or_failed_seed() -> None:
    scores = [
        p.Score(v, s, a, h, 0, 0, 48)
        for v, a in p.MATRIX
        for s in p.SEEDS
        for h in p.SPLITS
    ]
    changes = {s: 1 for s in p.SEEDS}
    assert p.analyze(scores, changes)["all_primary_requirements_met"] is False
    with pytest.raises(ValueError):
        p.analyze(scores[:-1], changes)
