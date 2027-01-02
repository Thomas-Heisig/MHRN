"""Tiny technical fixture only; no formal factorial seed or task accuracy."""

import gzip
import json

import pytest

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    OUTPUT_EDGES,
    POPULATION,
    HiddenPolicyState,
    NativeStimulus,
    initialize,
)
from src.research import d01_factorial_runner as r
from src.research import d01_native_plan as b


def test_factorial_training_tie_penalty_and_scope_are_native():
    s = HiddenPolicyState(12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES)
    case = b.TrainingCase(0, NativeStimulus(0, 1, (0,) * POPULATION, (0,) * POPULATION))
    labels = b.random_labels(12345)
    nominal, n = r.training_row(s, case, "XOR", "learn", "output_only", 0.0, labels, ())
    negative, p = r.training_row(
        s, case, "XOR", "learn", "output_only", -1.0, labels, ()
    )
    assert r.applied_reward("learn", 1, None, -1.0, None, None) == -1
    assert n["commitment"] == p["commitment"]
    assert p["commitment"]["action"] is None
    assert p["commitment"]["output_counts"] == [3, 3]
    assert n["native_reward_updates"] == 0 and nominal.weights == s.weights
    assert p["applied_scalar"] == -1 and p["native_reward_updates"] == 24
    assert negative.weights != s.weights
    assert negative.weights[:HIDDEN_EDGES] == s.weights[:HIDDEN_EDGES]


def test_factorial_off_zero_and_holdout_do_not_mutate():
    s = HiddenPolicyState(12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES)
    case = b.TrainingCase(0, NativeStimulus(0, 1, (0,) * POPULATION, (0,) * POPULATION))
    labels = b.random_labels(12345)
    for scope in ("all", "output_only"):
        for cond in ("learning-off", "zero"):
            after, row = r.training_row(s, case, "AND", cond, scope, -1.0, labels, ())
            assert (
                row["native_reward_updates"] == 0
                and row["applied_scalar"] == 0
                and after.weights == s.weights
            )
        hold = r.holdout_row(s, case.stimulus, "AND", scope, 0)
        assert (
            hold["native_reward_updates"] == 0
            and not hold["learning"]
            and hold["state_before_sha256"] == hold["state_after_sha256"]
        )


def test_factorial_raw_fixture_recount_rejects_tampering(tmp_path, monkeypatch):
    # Synthetic engineering fixture, not a preregistered seed or measurement.
    seed = 12345
    state = initialize(seed)
    stim = NativeStimulus(0, 1, (0,) * POPULATION, (0,) * POPULATION)
    case = b.TrainingCase(0, stim)
    monkeypatch.setattr(r.f, "SEEDS", (seed,))
    monkeypatch.setattr(b, "training_cases", lambda _: (case,))
    monkeypatch.setattr(b, "holdout_cases", lambda _: (stim,) * 48)
    monkeypatch.setattr(b, "TRAIN_EPISODES", 1)
    after, row = r.training_row(
        state, case, "XOR", "zero", "output_only", -1.0, b.random_labels(seed), ()
    )
    rows = [r.header("XOR", seed, "zero", "output_only", -1.0, state), row]
    rows.extend(r.holdout_row(after, stim, "XOR", "output_only", i) for i in range(48))
    path = tmp_path / "engineering.jsonl.gz"

    def write():
        with gzip.open(path, "wt", encoding="utf-8") as file:
            for item in rows:
                file.write(json.dumps(item) + "\n")

    write()
    score, rewards = r.recount_arm(path, "XOR", seed, "zero", "output_only", -1.0, ())
    assert score.correct == sum(int(x["correct"]) for x in rows[2:])
    assert score.covered == sum(int(x["covered"]) for x in rows[2:])
    assert after.weights == state.weights and len(rewards) == 1
    row["external_true_target_after_commit"] = 0
    write()
    with pytest.raises(ValueError, match="external reward mismatch"):
        r.recount_arm(path, "XOR", seed, "zero", "output_only", -1.0, ())
