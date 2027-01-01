"""Contract checks for the narrow engineering-only CUDA G_ADD lowering."""

import pytest

from src.playground.signal_gate_cuda import add_graph, lower_add_graph, validate_frame


def test_exact_add_lowering_and_refusal():
    graph = add_graph()
    ptx = lower_add_graph(graph)
    assert "add.rn.f64" in ptx
    assert ".entry mhrn_c03_add" in ptx
    assert "st.global.f64" in ptx
    graph["gates"][0]["op"] = "G_MUL"
    with pytest.raises(ValueError, match="unavailable"):
        lower_add_graph(graph)


def test_typed_frame_rejects_nonfinite_and_excessive_values():
    validate_frame(-0.0, -0.0)
    validate_frame(1e-300, -1e-300)
    with pytest.raises(ValueError):
        validate_frame(float("nan"), 1.0)
    with pytest.raises(ValueError):
        validate_frame(9e11, 9e11)
    with pytest.raises(ValueError):
        validate_frame(1, 2.0)


def test_example_scalar_lowering():
    from src.playground.signal_gate_cuda import lower_scalar_graph
    from src.playground.signal_gate_graph import (
        example_graph,
        learning_example_graph,
        threshold_example_graph,
    )

    for source, expected in (
        (example_graph, 44),
        (learning_example_graph, 149),
        (threshold_example_graph, 181),
    ):
        result = lower_scalar_graph(source())
        assert result["gate_count"] == expected
        assert "__global__ void mhrn_scalar_tick" in result["source"]
        assert "state[" in result["source"]
        assert len(result["order"]) == expected


def test_scalar_lowering_unavailable_does_not_fallback():
    from src.playground.signal_gate_cuda import lower_scalar_graph

    graph = {
        "inputs": ["a"],
        "gates": [
            {
                "id": "out",
                "op": "G_TANH",
                "phase": "evaluation",
                "group": "test",
                "inputs": ["a"],
                "params": {},
            }
        ],
        "outputs": ["out"],
    }
    with pytest.raises(ValueError, match="unavailable"):
        lower_scalar_graph(graph)
