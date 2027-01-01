"""Only structural and causal engineering fixtures; no trained task results."""

import pytest

from src.playground.native_hidden_coincidence import (
    EDGE_COUNT,
    HIDDEN_EDGES,
    HIDDEN_POPULATION,
    OUTPUT_EDGES,
    POPULATION,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    describe_circuit,
    feedback,
    initialize,
)


def stimulus(a, b, left=(0,) * POPULATION, right=(0,) * POPULATION):
    return NativeStimulus(a, b, left, right)


@pytest.mark.parametrize("a,b", [(0, 0), (0, 1), (1, 0), (1, 1)])
def test_generic_native_hidden_layer_is_symmetric(a, b):
    state = initialize(12345)
    ep = commit(state, stimulus(a, b), explore=False, learning=False)
    assert ep.commitment.hidden_counts == tuple(
        HIDDEN_POPULATION if i == 2 * a + b else 0 for i in range(4)
    )
    # Outputs are all initially below single-tick threshold, not a prewired truth table.
    assert ep.commitment.action is None
    assert ep.circuit.network.synapse_count == EDGE_COUNT
    assert ep.circuit.weights() == state.weights


def test_single_rail_does_not_activate_coincidence_group():
    ep = commit(
        initialize(12345),
        stimulus(1, 0, right=(None,) * POPULATION),
        explore=False,
        learning=False,
    )
    assert ep.commitment.hidden_counts == (0, 0, 0, 0)


def test_native_signed_reward_is_post_commit_and_learning_off_is_immutable():
    # Deliberately supra-threshold readout weights for a technical fixture only.
    # Both output populations fire; no task label or outcome is being learned.
    state = HiddenPolicyState(
        12345, 0, (60.0,) * HIDDEN_EDGES + (100.0,) * OUTPUT_EDGES
    )
    positive = commit(state, stimulus(0, 1), explore=False, learning=True)
    negative = commit(state, stimulus(0, 1), explore=False, learning=True)
    zero = commit(state, stimulus(0, 1), explore=False, learning=True)
    off = commit(state, stimulus(0, 1), explore=False, learning=False)
    assert (
        positive.commitment == negative.commitment == zero.commitment == off.commitment
    )
    assert (
        positive.commitment.output_counts[0] > 0
        and positive.commitment.output_counts[1] > 0
    )
    assert all(
        ep.circuit.weights() == state.weights for ep in (positive, negative, zero, off)
    )
    p, pcount = feedback(positive, 1.0)
    n, ncount = feedback(negative, -1.0)
    z, zcount = feedback(zero, 0.0)
    o, ocount = feedback(off, 1.0)
    assert pcount > 0 and ncount > 0
    assert (
        p.weights != n.weights
        and p.weights != state.weights
        and n.weights != state.weights
    )
    assert z.weights == o.weights == state.weights and zcount == ocount == 0
    with pytest.raises(ValueError):
        feedback(positive, 1.0)


def test_episode_checkpoint_preserves_weight_order_and_rng():
    s = initialize(12345)
    assert HiddenPolicyState.restore(s.snapshot()) == s
    assert build_circuit(s).weights() == s.weights
    first = commit(s, stimulus(0, 0), explore=True, learning=True)
    second = commit(
        HiddenPolicyState.restore(s.snapshot()),
        stimulus(0, 0),
        explore=True,
        learning=True,
    )
    assert first.commitment == second.commitment
    assert feedback(first, 0.0) == feedback(second, 0.0)


def test_native_graph_trace_reports_actual_core_state_and_coordinates():
    ep = commit(initialize(12345), stimulus(1, 0), explore=False, learning=False)
    graph = describe_circuit(ep.circuit)
    assert len(graph["neurons"]) == 38
    assert len(graph["synapses"]) == EDGE_COUNT
    assert {node["role"] for node in graph["neurons"]} == {
        "sensor",
        "coincidence",
        "output",
    }
    trace = ep.commitment
    assert (
        len(trace.voltage_trace)
        == len(trace.adaptation_trace)
        == len(trace.current_trace)
        == 12
    )
    assert all(
        len(row) == 38
        for row in trace.voltage_trace + trace.adaptation_trace + trace.current_trace
    )
    assert trace.voltage_trace[-1] == tuple(
        ep.circuit.network.neurons[nid].v for nid in trace.neuron_ids
    )
    assert sum(trace.current_trace[0]) == 8 * 400
