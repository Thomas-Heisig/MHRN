"""Engineering fixtures only; no experiment, trained model or scientific score."""

from __future__ import annotations

import math

import pytest

from src.playground.native_credit_allocation import allocate, allocated_feedback
from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    MAX_WEIGHT,
    TICKS,
    NativeStimulus,
    commit,
    feedback,
    initialize,
)
from src.playground.native_hidden_topology import original_wiring


def test_activity_shuffled_same_within_state_budget_no_amplification() -> None:
    masses = (4.0, 3.0, 6.0, 11.0)
    x = allocate((8, 1, 6, 0), masses, 234, 3)
    assert x == allocate((8, 1, 6, 0), masses, 234, 3)
    assert x.activity_factors[-1] == x.shuffled_factors[-1] == 0.0
    assert all(0 <= f <= 1 for f in x.activity_factors + x.shuffled_factors)
    assert math.isclose(
        math.fsum(f * m for f, m in zip(x.activity_factors, masses, strict=True)),
        x.common_budget,
        rel_tol=0.0,
        abs_tol=1e-12,
    )
    assert math.isclose(
        math.fsum(f * m for f, m in zip(x.shuffled_factors, masses, strict=True)),
        x.common_budget,
        rel_tol=0.0,
        abs_tol=1e-12,
    )
    assert x.common_budget <= min(x.activity_mass, x.shuffled_mass)
    y = allocate((0, 0, 0, 0), masses, 234, 4)
    assert y.common_budget == 0 and set(y.activity_factors + y.shuffled_factors) == {
        0.0
    }
    z = allocate((0, 3, 0, 0), masses, 234, 4)
    assert z.activity_factors == z.shuffled_factors == (0.0, 1.0, 0.0, 0.0)
    with pytest.raises(ValueError):
        allocate((1, 1, 1, True), masses, 234, 4)
    with pytest.raises(ValueError):
        allocate((1, 1, 1, 1), (0.0, 1.0, float("nan"), 0.0), 234, 4)


def test_native_allocated_reward_all_ones_preserves_existing_signed_update() -> None:
    state = initialize(12345)
    stim = NativeStimulus(1, 0, (0, 0, 0, 0), (0, 0, 0, 0))
    for reward in (-1.0, 0.0, 1.0):
        a = commit(
            state,
            stim,
            explore=True,
            learning=True,
            plasticity_scope="output_only",
            hidden_wiring=original_wiring(),
        )
        b = commit(
            state,
            stim,
            explore=True,
            learning=True,
            plasticity_scope="output_only",
            hidden_wiring=original_wiring(),
        )
        assert a.commitment == b.commitment and a.engine is not None
        factors = {edge: 1.0 for edge in a.circuit.edges[HIDDEN_EDGES:]}
        with pytest.raises(ValueError):
            a.engine.set_allocated_reward(reward, TICKS - 1, {})
        assert (
            a.circuit.weights() == state.weights
            and a.engine.stats.reward_weight_updates == 0
        )
        invalid = dict(factors)
        invalid[next(iter(invalid))] = 1.01
        with pytest.raises(ValueError):
            a.engine.set_allocated_reward(reward, TICKS - 1, invalid)
        assert (
            a.circuit.weights() == state.weights
            and a.engine.stats.reward_weight_updates == 0
        )
        a.engine.set_allocated_reward(reward, TICKS - 1, factors)
        expected, updates = feedback(b, reward)
        assert (
            a.circuit.weights() == expected.weights
            and a.engine.stats.reward_weight_updates == updates
        )
        a.engine.detach()


def test_target_blind_allocated_feedback_exact_native_weight_recount() -> None:
    state = initialize(12345)
    stim = NativeStimulus(1, 0, (0, 0, 0, 0), (0, 0, 0, 0))
    a = commit(
        state,
        stim,
        explore=True,
        learning=True,
        plasticity_scope="output_only",
        hidden_wiring=original_wiring(),
    )
    b = commit(
        state,
        stim,
        explore=True,
        learning=True,
        plasticity_scope="output_only",
        hidden_wiring=original_wiring(),
    )
    assert a.commitment == b.commitment and a.engine is not None
    rate = a.engine.params.reward_learning_rate
    epsilon = a.engine.params.reward_trace_epsilon
    hidden_idx = {n: i for i, g in enumerate(a.circuit.hidden) for n in g}
    edges = a.circuit.edges[HIDDEN_EDGES:]
    after, rec = allocated_feedback(a, -1.0, "activity")
    after2, rec2 = allocated_feedback(b, 1.0, "shuffled")
    assert (
        rec.allocation == rec2.allocation
        and rec.native_eligibility == rec2.native_eligibility
    )
    for result, receipt, reward in ((after, rec, -1.0), (after2, rec2, 1.0)):
        assert result.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
        expected = tuple(
            (
                min(
                    MAX_WEIGHT,
                    max(
                        0.0,
                        w
                        + rate
                        * reward
                        * e
                        * receipt.applied_factor[hidden_idx[edge[0]]],
                    ),
                )
                if abs(e) > epsilon
                else w
            )
            for w, e, edge in zip(
                state.weights[HIDDEN_EDGES:],
                receipt.native_eligibility,
                edges,
                strict=True,
            )
        )
        assert result.weights[HIDDEN_EDGES:] == expected
        assert (
            receipt.actual_weight_l1_change <= receipt.predicted_unclamped_mass + 1e-9
        )
        assert math.isclose(
            receipt.predicted_unclamped_mass,
            receipt.allocation.common_budget * rate,
            rel_tol=0.0,
            abs_tol=1e-10,
        )
    with pytest.raises(ValueError):
        allocated_feedback(a, -1.0, "activity")
    zero = commit(
        state, stim, explore=True, learning=True, plasticity_scope="output_only"
    )
    result, receipt = allocated_feedback(zero, 0.0, "activity")
    assert (
        result.weights == state.weights
        and receipt.updates == 0
        and receipt.actual_weight_l1_change == 0
    )
