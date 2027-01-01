"""Check actual native graph/trace semantics, not trained task accuracy."""

import pytest

from src.playground.native_hidden_preview import (
    example_settings,
    resolve_hidden,
    run_hidden,
)


def test_real_native_preview_and_episode_state():
    s = example_settings()
    out = run_hidden(s)
    assert out["classification"] == "LOCAL_NATIVE_CORE_ENGINEERING_PREVIEW"
    assert out["scientific_evidence"] is False
    assert out["persisted"] is False and out["experiment_launch"] is False
    assert len(out["neurons"]) == 38 and len(out["edges"]) == 224
    assert out["hidden_counts"] == [0, 4, 0, 0]
    assert len(out["ticks"]) == 12 and all(
        len(t["voltage"]) == 38 for t in out["ticks"]
    )
    assert sum(out["ticks"][0]["external_current"]) == 3200
    assert out["next_episode_state"]["episode"] == 1
    assert (
        out["weight_updates"] == 0
        and out["next_episode_state"]["weights"] == out["effective"]["weights"]
    )
    assert resolve_hidden(out["effective"]) == out["effective"]
    assert out["trace_sha256"] == run_hidden(s)["trace_sha256"]


def test_signed_scalar_is_post_commit_and_no_task_keys():
    s = example_settings()
    s.update({"learning": True, "weights": [60.0] * 128 + [100.0] * 96})
    zero = run_hidden(s)
    positive = run_hidden({**s, "scalar": 1})
    negative = run_hidden({**s, "scalar": -1})
    assert zero["ticks"] == positive["ticks"] == negative["ticks"]
    assert positive["weight_updates"] > 0 and negative["weight_updates"] > 0
    assert (
        positive["next_episode_state"]["weights"]
        != negative["next_episode_state"]["weights"]
    )
    assert all(t["reward"] is None for t in positive["ticks"])
    assert positive["post_commit_scalar"] == 1
    assert zero["weight_updates"] == 0
    for bad in (
        {"task": "XOR"},
        {"label": 1},
        {"a": True},
        {"offsets_b": [1] * 5},
        {"offsets_a": [0, 0, 0, 3]},
        {"scalar": 1},
        {"weights": [0] * 223},
        {"weights": [float("inf")] * 224},
        {"episode": 1},
        {"seed": -1},
    ):
        with pytest.raises(ValueError):
            run_hidden({**example_settings(), **bad})


def test_native_hidden_preview_reports_actual_plasticity_mask() -> None:
    s = example_settings()
    s.update(
        {
            "learning": True,
            "scalar": 1,
            "plasticity_scope": "output_only",
            "weights": [60.0] * 128 + [100.0] * 96,
        }
    )
    result = run_hidden(s)
    assert result["plastic_edge_count"] == 96
    assert all(
        not e["native_plasticity_enabled"] and e["initial_weight"] == e["final_weight"]
        for e in result["edges"][:128]
    )
    assert all(e["native_plasticity_enabled"] for e in result["edges"][128:])
    assert (
        result["weight_updates"] > 0
        and result["effective"]["plasticity_scope"] == "output_only"
    )
    with pytest.raises(ValueError, match="scope"):
        run_hidden({**s, "plasticity_scope": "unsupported"})
