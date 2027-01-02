"""Engineering-only event-gate fixtures, no formal V10 data."""

from __future__ import annotations

import pytest

from src.playground.native_hidden_coincidence import (
    DRIVE,
    HIDDEN_EDGES,
    NativeStimulus,
    build_circuit,
    commit,
    initialize,
)
from src.playground.native_queued_gain import (
    commit_native_gain,
    feedback_native_gain,
    transform_queued,
)


def test_default_commit_still_12_ticks() -> None:
    state = initialize(99999231)
    stim = NativeStimulus(0, 1, (0, 0, 0, 0), (0, 0, 0, 0))
    ep = commit(state, stim, explore=False, learning=False)
    assert ep.circuit.network.current_tick == 12
    assert len(ep.commitment.spikes) == 12


def test_native_gain_observed_future_events_without_replay() -> None:
    state = initialize(99999231)
    stim = NativeStimulus(0, 1, (0, None, 1, None), (0, None, 2, None))
    seen: list[NativeStimulus] = []

    def policy(observed: NativeStimulus) -> float:
        seen.append(observed)
        return 2.0

    ep, gate = commit_native_gain(
        state, stim, explore=False, learning=False, gain_policy=policy
    )
    assert len(ep.commitment.spikes) == ep.circuit.network.current_tick == 15
    assert seen == [stim] and gate["boundary_tick"] == 3 and gate["queued"] == 32
    assert all(
        x[2] in (4, 5, 6) and x[3] == 60.0 and x[4] == 120.0 for x in gate["events"]
    )
    assert ep.circuit.weights() == state.weights


def test_native_gain_failed_gate_is_transactional() -> None:
    state = initialize(99999231)
    c = build_circuit(state, sensor_delay=4)
    net = c.network
    spikes: list[tuple[int, ...]] = []
    for tick in range(3):
        net.inject_current_batch(
            {n: DRIVE for n in c.inputs[0][0][:2] + c.inputs[1][1][:2]}
            if tick == 0
            else {}
        )
        result = net.step()
        assert result.delivered_events == 0
        spikes.append(result.spike_ids)

    def snapshot() -> list[tuple[int, int, float, int]]:
        return [
            (e.source_id, e.target_id, e.weight, e.delivery_tick)
            for slot in net.event_slots
            for e in slot
        ]

    before = snapshot()
    with pytest.raises(ValueError):
        transform_queued(c, tuple(spikes), lambda observed: 3.0)
    assert snapshot() == before
    transform_queued(c, tuple(spikes), lambda observed: 2.0)
    assert snapshot() == [(a, b, w * 2, t) for a, b, w, t in before]


def test_native_gain_reward_after_actual_commitment_preserves_afferent_weights() -> (
    None
):
    state = initialize(99999231)
    stim = NativeStimulus(1, 1, (0, None, 0, None), (0, None, 1, None))
    ep, gate = commit_native_gain(
        state, stim, explore=True, learning=True, gain_policy=lambda observed: 2.0
    )
    result, updates = feedback_native_gain(ep, 1.0)
    assert (
        result.episode == 1
        and updates >= 0
        and result.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
    )
    assert gate["gain"] == 2.0
    with pytest.raises(ValueError):
        feedback_native_gain(ep, -1.0)
