"""Small synthetic engineering checks only; never run prospective acquisition."""

import inspect
from collections import Counter

import pytest

from scripts.examples.native_logic import autonomous_scalar_attempt as attempt
from scripts.examples.native_logic.native_logic_gate import Stimulus, decode

STIM = Stimulus(1, 0, (0, 0, 0, 0), (0, 0, 0, 0))


def test_symmetric_all_trainable_graph():
    state = attempt.initialize(42)
    circuit = attempt.build_policy(state)
    assert len(state.weights) == 96
    assert len(circuit.network.neurons) == 22
    assert sum(map(len, circuit.network.synapses.values())) == 96
    for pre in circuit.network.input_cells:
        assert {
            s.target_id for s in circuit.network.synapses[pre]
        } == circuit.network.output_cells
    assert state == attempt.initialize(42)
    assert state != attempt.initialize(43)


def test_commitment_is_label_blind_and_native(monkeypatch):
    def forbidden(*args):
        raise AssertionError("target queried during native commitment")

    monkeypatch.setattr(attempt, "expected", forbidden)
    assert set(inspect.signature(attempt.commit).parameters) == {
        "state",
        "stimulus",
        "explore",
        "learning",
    }
    state = attempt.initialize(42)
    first = attempt.commit(state, STIM, explore=True, learning=True)
    second = attempt.commit(state, STIM, explore=True, learning=False)
    assert first.commitment == second.commitment
    c = first.commitment
    assert len(c.exploration) == 6 and len(set(c.exploration)) == 6
    groups = tuple(set(rail) for rail in first.circuit.outputs)
    counted = tuple(sum(len(set(t) & group) for t in c.spikes) for group in groups)
    assert counted == c.counts
    assert c.action == decode(c.counts)
    assert all(
        set(ids) <= first.circuit.network.input_cells for ids in c.sensory_injections
    )
    different_input = attempt.commit(
        state, Stimulus(0, 1, (0,) * 4, (0,) * 4), explore=True, learning=True
    )
    assert different_input.commitment.exploration == c.exploration


def test_scalar_only_after_commit_and_controls():
    state = attempt.initialize(42)
    positive = attempt.commit(state, STIM, explore=True, learning=True)
    negative = attempt.commit(state, STIM, explore=True, learning=True)
    frozen = attempt.commit(state, STIM, explore=True, learning=False)
    sham = attempt.commit(state, STIM, explore=True, learning=True)
    zero = attempt.commit(state, STIM, explore=True, learning=True)
    assert (
        positive.commitment
        == negative.commitment
        == frozen.commitment
        == sham.commitment
        == zero.commitment
    )
    with pytest.raises(ValueError):
        attempt.feedback(positive, float("nan"))
    a, updates_a = attempt.feedback(positive, 1.0)
    b, updates_b = attempt.feedback(negative, -1.0)
    frozen_next, n = attempt.feedback(frozen, 1.0)
    sham_next, m = attempt.feedback(sham, 1.0, clear_eligibility=True)
    zero_next, z = attempt.feedback(zero, 0.0)
    assert updates_a > 0 and updates_b > 0
    assert (
        a.weights != state.weights
        and b.weights != state.weights
        and a.weights != b.weights
    )
    assert n == m == z == 0
    assert (
        frozen_next.weights == sham_next.weights == zero_next.weights == state.weights
    )
    with pytest.raises(ValueError, match="new reward"):
        attempt.feedback(positive, 1.0)


def test_counter_checkpoint_and_noise_free_evaluation():
    state = attempt.initialize(42)
    episode = attempt.commit(state, STIM, explore=True, learning=True)
    next_state, _ = attempt.feedback(episode, 1.0)
    restored = attempt.PolicyState.restore(next_state.snapshot())
    assert restored == next_state
    a = attempt.commit(next_state, STIM, explore=True, learning=True)
    b = attempt.commit(restored, STIM, explore=True, learning=True)
    assert a.commitment == b.commitment
    assert attempt.feedback(a, -1.0) == attempt.feedback(b, -1.0)
    evaluation = attempt.commit(restored, STIM, explore=False, learning=False)
    assert evaluation.commitment.exploration == ()
    assert attempt.feedback(evaluation, 0.0)[0].weights == restored.weights


def test_matched_schedule_and_yoked_counts():
    schedule = attempt.cases(123, 2)
    assert Counter((s.a, s.b) for s in schedule) == {
        (0, 0): 2,
        (0, 1): 2,
        (1, 0): 2,
        (1, 1): 2,
    }
    state, scalar_log, scalar = attempt.train("AND", "scalar", 42, 1)
    assert len(scalar_log) == state.episode == 4
    yoke = attempt.yoked_rewards(42, scalar)
    assert Counter(yoke) == Counter(scalar)
    for condition in ("learning-off", "zero", "sham", "yoked"):
        _, trace, _ = attempt.train(
            "AND", condition, 42, 1, yoke if condition == "yoked" else ()
        )
        assert [(r["a"], r["b"]) for r in trace] == [
            (r["a"], r["b"]) for r in scalar_log
        ]
        assert trace[0]["before"] == scalar_log[0]["before"]
    with pytest.raises(ValueError, match="complete matched"):
        attempt.train("AND", "yoked", 42, 1)


def test_output_guard_refuses_other_repositories_and_canonical_paths(tmp_path):
    own = tmp_path / "own"
    own.mkdir()
    other = tmp_path / "another"
    other.mkdir()
    (other / ".git").mkdir()
    canonical = tmp_path / "external" / "DATA"
    canonical.mkdir(parents=True)
    evidence = tmp_path / "EVID"
    evidence.mkdir()
    valid = tmp_path / "fresh.json"
    assert attempt.external_output(valid, own) == valid
    for target in (
        own / "out.json",
        other / "out.json",
        canonical / "out.json",
        evidence / "out.json",
    ):
        with pytest.raises(ValueError, match="noncanonical"):
            attempt.external_output(target, own)
    valid.touch()
    with pytest.raises(ValueError, match="noncanonical"):
        attempt.external_output(valid, own)
