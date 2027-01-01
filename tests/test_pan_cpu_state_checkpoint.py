"""Engineering fixtures only; no registered protocol or pilot trajectories run."""

from __future__ import annotations

import copy
import json
import math
from dataclasses import asdict

import pytest

from src.homeostasis.pan_contract import PAN_CONTRACT_STATUS, PANFormulaParameters
from src.playground.pan.state_checkpoint import (
    CPUStateContinuation,
    binary64_digest,
    schedule_sha256,
)


def fixture(dim=5):
    config = {
        "n_neurons": 2,
        "dimensions": dim,
        "seed": 1,
        "dt_ms": 1,
        "closed_loop": True,
        "coordinates": [[0, 0, 0, 0, 0], [1, 0, 0, 0, 0]],
        "degree": [1, 1],
        "feedback_gain": 0.5,
        "health_decay": 0.001,
        "apoptosis_threshold": 0.1,
        "feedback_delay": 2,
        "feedback_source": "population",
        "feedback_target": "random_subset",
        "feedback_nonlinearity": "linear",
        "feedback_threshold": 0.0,
        "feedback_saturation": 2.0,
        "formula_parameters": asdict(PANFormulaParameters()),
    }
    inputs = [
        {
            "tick": t,
            "v": [-40 if t % 2 else -65, -65],
            "spiked_neurons": [0] if t % 2 else [],
            "plasticity_active": bool(t % 2),
            "intervention": (
                {
                    "neuron": 0,
                    "pan_activity_ema": 0.99,
                    "pan_energy": 0.0,
                    "pan_health": 0.100001,
                }
                if t == 5
                else None
            ),
        }
        for t in range(10)
    ]
    return config, inputs, schedule_sha256(inputs)


@pytest.mark.parametrize("dim", [5, 10, 32])
def test_exact_cpu_roundtrip_and_continuation_fixture(dim):
    cfg, frames, binding = fixture(dim)
    uninterrupted = CPUStateContinuation(cfg, frames, binding)
    continued = CPUStateContinuation(cfg, frames, binding)
    assert uninterrupted.pack() == continued.pack()
    before = continued.pack()
    continued.restore(json.loads(json.dumps(before)))
    assert continued.pack() == before
    for _ in range(4):
        assert uninterrupted.advance_one() == continued.advance_one()
    packed = continued.pack()
    assert len(packed["runtime"]["feedback_history"]) == 4
    new = CPUStateContinuation(cfg, frames, binding)
    new.restore(json.loads(json.dumps(packed)))
    assert new.pack() == packed
    assert new.cursor == 4 and new.runtime.feedback_samples == 8
    for _ in range(6):
        assert uninterrupted.advance_one() == new.advance_one()
    assert new.pack() == uninterrupted.pack()
    assert new.pack()["runtime"]["apoptosis_events"]
    assert PAN_CONTRACT_STATUS == "DRAFT_NOT_FROZEN"


def resign(payload):
    payload.pop("state_digest", None)
    payload["state_digest"] = binary64_digest(payload)


@pytest.mark.parametrize(
    "damage",
    [
        "missing_history",
        "truncated_history",
        "wrong_version",
        "nan",
        "inf",
        "wrong_dimensions",
        "wrong_tick",
        "wrong_mask",
        "wrong_counter",
        "wrong_order",
        "wrong_id",
        "missing_threshold",
        "wrong_input",
        "wrong_config",
        "weight_digest",
    ],
)
def test_failed_restore_is_transactional(damage):
    cfg, frames, binding = fixture()
    original = CPUStateContinuation(cfg, frames, binding)
    for _ in range(4):
        original.advance_one()
    before = original.pack()
    bad = copy.deepcopy(before)
    if damage == "missing_history":
        del bad["runtime"]["feedback_history"]
    elif damage == "truncated_history":
        bad["runtime"]["feedback_history"].pop()
    elif damage == "wrong_version":
        bad["version"] = 0
    elif damage == "nan":
        bad["states"][0]["v"] = float("nan")
    elif damage == "inf":
        bad["runtime"]["feedback_weights"][0][0] = float("inf")
    elif damage == "wrong_dimensions":
        bad["states"][0]["pan_x_hd"].append(0.0)
    elif damage == "wrong_tick":
        bad["tick"] += 1
    elif damage == "wrong_mask":
        bad["runtime"]["random_target_mask"][0] = 1
    elif damage == "wrong_counter":
        bad["runtime"]["feedback_samples"] += 1
    elif damage == "wrong_order":
        bad["update_order"].reverse()
    elif damage == "wrong_id":
        bad["states"][0]["pan_neuron_id"] = 1
    elif damage == "missing_threshold":
        del bad["states"][0]["pan_threshold"]
    elif damage == "wrong_input":
        bad["input_sha256"] = "0" * 64
    elif damage == "wrong_config":
        bad["config"]["feedback_gain"] = 0.25
    elif damage == "weight_digest":
        bad["runtime"]["feedback_weights"][0][0] += 1e-10
    if damage not in {"nan", "inf", "weight_digest"}:
        resign(bad)
    with pytest.raises(ValueError):
        original.restore(bad)
    assert original.pack() == before


def test_binary64_signed_zero_and_tiny_difference():
    assert binary64_digest(0.0) != binary64_digest(-0.0)
    assert binary64_digest(1.0) != binary64_digest(math.nextafter(1.0, 2.0))
    assert binary64_digest([1.0, 2.0]) != binary64_digest([2.0, 1.0])
    assert binary64_digest({"a": 1.0, "b": 2.0}) == binary64_digest(
        {"b": 2.0, "a": 1.0}
    )


def test_detached_pack_and_inputs_and_runtime_binding():
    cfg, frames, binding = fixture()
    s = CPUStateContinuation(cfg, frames, binding)
    before = s.pack()
    detached = s.pack()
    detached["runtime"]["feedback_weights"][0][0] += 1
    frames[0]["v"][0] = 42
    cfg["coordinates"][0][0] = 1
    assert s.pack() == before
    s.runtime.feedback_gain = 0.1
    with pytest.raises(ValueError, match="Runtime configuration mutated"):
        s.pack()


def test_input_binding_rejects_malformed_schedule():
    cfg, frames, binding = fixture()
    frames[0]["tick"] = 1
    with pytest.raises(ValueError):
        CPUStateContinuation(cfg, frames, binding)
    with pytest.raises(ValueError):
        CPUStateContinuation(cfg, frames, schedule_sha256(frames))


def test_independent_data_only_validation_detects_bad_receipts():
    from src.playground.pan.state_trace_validation import (
        assert_identical_trace,
        verify_trace,
    )

    cfg, frames, binding = fixture()
    model = CPUStateContinuation(cfg, frames, binding)
    initial = model.pack()
    rows = [model.advance_one() for _ in frames]
    verify_trace(initial, rows, frames, binding, initial["config_digest"])
    assert_identical_trace(rows, copy.deepcopy(rows))
    modified = copy.deepcopy(rows)
    modified[2]["feedback_currents"][0] += 1e-10
    with pytest.raises(ValueError, match="Feedback projection mismatch"):
        verify_trace(initial, modified, frames, binding, initial["config_digest"])
    with pytest.raises(ValueError, match="trajectories differ"):
        assert_identical_trace(rows, modified)
    modified = copy.deepcopy(rows)
    modified[0]["input_frame"]["spiked_neurons"] = [0]
    with pytest.raises(ValueError, match="Input receipt mismatch"):
        verify_trace(initial, modified, frames, binding, initial["config_digest"])
