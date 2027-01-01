"""Engineering only: selective native CPU updates, no learned-task outcome."""

from dataclasses import replace
from typing import cast

import pytest

from src.learning.learning_engine import LearningEngine, parse_plasticity_scope
from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    OUTPUT_EDGES,
    POPULATION,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    feedback,
)
from src.storage.checkpoint import CheckpointNetworkLike, capture_runtime_checkpoint
from src.storage.core_restore import restore_learning_state


def test_output_only_mask_native_spikes_and_updates() -> None:
    state = HiddenPolicyState(
        12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES
    )
    cue = NativeStimulus(0, 1, (0,) * POPULATION, (0,) * POPULATION)
    full = commit(state, cue, explore=False, learning=True)
    masked = commit(
        state, cue, explore=False, learning=True, plasticity_scope="output_only"
    )
    assert (
        full.commitment == masked.commitment
        and full.circuit.weights() == masked.circuit.weights() == state.weights
    )
    assert masked.engine is not None
    keys = masked.engine.plasticity_scope_manifest()["keys"]
    assert isinstance(keys, list) and len(cast(list[object], keys)) == OUTPUT_EDGES
    for a, b in masked.circuit.edges[:HIDDEN_EDGES]:
        assert (
            not masked.engine.is_plastic(a, b)
            and masked.engine.get_eligibility(a, b, 11) == 0
        )
    after, change = feedback(masked, 1.0)
    assert (
        after.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
        and after.weights[HIDDEN_EDGES:] != state.weights[HIDDEN_EDGES:]
    )
    assert change == sum(
        x != y for x, y in zip(state.weights, after.weights, strict=True)
    )
    all_after, all_change = feedback(full, 1.0)
    assert (
        all_after.weights[:HIDDEN_EDGES] != state.weights[:HIDDEN_EDGES]
        and all_change > change
    )
    assert all_after.weights[HIDDEN_EDGES:] == after.weights[HIDDEN_EDGES:]


def test_scope_fails_closed_invalid_or_absent_ids() -> None:
    assert parse_plasticity_scope({}) is None
    assert parse_plasticity_scope({"plasticity_scope": {"mode": "all"}}) is None
    assert (
        parse_plasticity_scope({"plasticity_scope": {"mode": "explicit", "keys": []}})
        == frozenset()
    )
    for keys in (
        [[1, "2"]],
        [["01", "2"]],
        [["1", "2"], ["1", "2"]],
        [[str(2**64), "2"]],
    ):
        with pytest.raises(ValueError):
            parse_plasticity_scope(
                {"plasticity_scope": {"mode": "explicit", "keys": keys}}
            )
    circuit = build_circuit(
        HiddenPolicyState(12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES)
    )
    with pytest.raises(ValueError, match="absent edge"):
        LearningEngine(
            circuit.network,
            {"plasticity_scope": {"mode": "explicit", "keys": [["0", str(2**64 - 1)]]}},
        )


def test_scoped_trace_restore_and_corrupted_frozen_edge_rejected() -> None:
    state = HiddenPolicyState(
        12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES
    )
    cue = NativeStimulus(0, 1, (0,) * POPULATION, (0,) * POPULATION)
    a = commit(state, cue, explore=False, learning=True, plasticity_scope="output_only")
    b = commit(state, cue, explore=False, learning=True, plasticity_scope="output_only")
    assert a.engine is not None and b.engine is not None
    traces, rewards = a.engine.checkpoint_state()
    checkpoint = capture_runtime_checkpoint(
        cast(CheckpointNetworkLike, a.circuit.network),
        learning_states=traces,
        pending_rewards=rewards,
    )
    b.engine.reset_state()
    restore_learning_state(b.engine, checkpoint)
    assert b.engine.checkpoint_state() == a.engine.checkpoint_state()
    records = list(checkpoint.learning_state)
    i = next(
        i
        for i, row in enumerate(records)
        if not b.engine.is_plastic(row.pre_id, row.target_id)
    )
    records[i] = replace(records[i], eligibility_value=0.1)
    with pytest.raises(ValueError, match="frozen edge"):
        restore_learning_state(
            b.engine, replace(checkpoint, learning_state=tuple(records))
        )
    assert b.engine.checkpoint_state() == a.engine.checkpoint_state()
    assert feedback(a, -1.0) == feedback(b, -1.0)
