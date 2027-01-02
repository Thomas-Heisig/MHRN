from collections import Counter

import pytest

from src.playground.native_hidden_coincidence import (
    EDGE_COUNT,
    HIDDEN_EDGES,
    NativeStimulus,
    build_circuit,
    commit,
    feedback,
    initialize,
)
from src.playground.native_hidden_topology import (
    degree_matched_wiring,
    original_wiring,
    validate_wiring,
    wiring_digest,
)


def test_degree_matched_wiring_is_seed_deterministic_and_target_blind() -> None:
    original = original_wiring()
    a = degree_matched_wiring(12345)
    b = degree_matched_wiring(12346)
    assert a == degree_matched_wiring(12345)
    assert a != original and b != a
    assert wiring_digest(a) != wiring_digest(b)
    assert Counter(i for row in a for i in row) == Counter({i: 8 for i in range(16)})
    assert all(len(row) == len(set(row)) == 8 for row in a)
    with pytest.raises(ValueError):
        validate_wiring((tuple(range(8)),) * 16)
    with pytest.raises(ValueError):
        degree_matched_wiring(True)


def test_original_default_graph_and_explicit_original_are_identical() -> None:
    state = initialize(12345)
    a = build_circuit(state)
    b = build_circuit(state, hidden_wiring=original_wiring())
    assert a.edges == b.edges
    assert len(a.edges) == EDGE_COUNT
    assert a.weights() == b.weights() == state.weights
    stim = NativeStimulus(0, 1, (0, 0, 0, 0), (0, 0, 0, 0))
    ep_a = commit(
        state, stim, explore=True, learning=True, plasticity_scope="output_only"
    )
    ep_b = commit(
        state,
        stim,
        explore=True,
        learning=True,
        plasticity_scope="output_only",
        hidden_wiring=original_wiring(),
    )
    assert ep_a.commitment == ep_b.commitment
    assert feedback(ep_a, -1.0) == feedback(ep_b, -1.0)


def test_random_graph_real_native_edges_and_output_only_scope() -> None:
    state = initialize(12345)
    original = build_circuit(state)
    wiring = degree_matched_wiring(state.seed)
    random = build_circuit(state, hidden_wiring=wiring)
    assert random.edges[:HIDDEN_EDGES] != original.edges[:HIDDEN_EDGES]
    assert random.edges[HIDDEN_EDGES:] == original.edges[HIDDEN_EDGES:]
    assert random.weights() == state.weights
    stim = NativeStimulus(1, 0, (0, 0, 0, 0), (0, 0, 0, 0))
    ep = commit(
        state,
        stim,
        explore=True,
        learning=True,
        plasticity_scope="output_only",
        hidden_wiring=wiring,
    )
    after, _ = feedback(ep, -1.0)
    assert after.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
    probe = commit(after, stim, explore=False, learning=False, hidden_wiring=wiring)
    assert probe.circuit.weights() == after.weights
    assert probe.circuit.edges == random.edges
