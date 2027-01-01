"""Recurrent configurator bridge uses actual backend data, never simulated UI."""

from copy import deepcopy

import pytest

from src.dashboard.network_design_api import post_design
from src.playground.network_configurator import validate_network_plan
from src.playground.recurrent_preview import (
    example_settings,
    resolve_recurrent,
    run_recurrent,
)


def plan():
    return {
        "regions": [
            {
                "id": "network",
                "engine": "native_recurrent",
                "settings": example_settings(),
            }
        ],
        "connections": [],
    }


def test_preview_actual_delayed_spikes_and_configuration_roundtrip():
    settings = example_settings()
    assert resolve_recurrent(resolve_recurrent(settings)) == resolve_recurrent(settings)
    result = run_recurrent(settings)
    assert result["backend"] == "cpu-reference"
    assert result["scientific_evidence"] is False
    assert result["experiment_launch"] is False
    assert result["persisted"] is False
    assert result["ticks"][0]["spikes"] == ["0"]
    assert result["ticks"][1]["spikes"] == ["1"]
    assert result["spike_count"] == 2
    assert result["edges"][0]["initial_weight"] == 400
    assert result["edges"][0]["final_weight"] == 400
    assert result == run_recurrent(settings)
    disconnected = deepcopy(settings)
    disconnected["weights"] = [0]
    other = run_recurrent(disconnected)
    assert other["ticks"][1]["spikes"] == []
    assert other["trace_sha256"] != result["trace_sha256"]


def test_preview_plan_binds_validated_hash_and_rejects_mixed_plan():
    p = plan()
    receipt = validate_network_plan(p)
    assert receipt["local_preview_allowed"] is True
    assert receipt["execution_allowed"] is False
    out = post_design(
        "recurrent/trace", {"plan": p, "plan_sha256": receipt["plan_sha256"]}
    )
    assert out["plan_sha256"] == receipt["plan_sha256"]
    p["regions"][0]["settings"]["weights"] = [0]
    with pytest.raises(ValueError, match="hash"):
        post_design(
            "recurrent/trace", {"plan": p, "plan_sha256": receipt["plan_sha256"]}
        )
    p["regions"].append(
        {"id": "another", "engine": "native_recurrent", "settings": example_settings()}
    )
    receipt = validate_network_plan(p)
    assert receipt["local_preview_allowed"] is False
    with pytest.raises(ValueError, match="single"):
        post_design(
            "recurrent/trace", {"plan": p, "plan_sha256": receipt["plan_sha256"]}
        )


@pytest.mark.parametrize(
    "change",
    [
        {"n_neurons": 33},
        {"ticks": 65},
        {"seed": True},
        {"model": "invented"},
        {"unknown": 1},
        {"rewards": [0]},
        {"delays": [0]},
        {"external": [0] * 16 + [1]},
        {"weights": [float("nan")]},
    ],
)
def test_preview_invalid_configuration_fails_closed(change):
    with pytest.raises(ValueError):
        run_recurrent({**example_settings(), **change})


def test_preview_plasticity_records_actual_weight_and_eligibility():
    settings = example_settings()
    settings["weights"] = [2.0]
    settings["external"] = [400, 0, 0, 400] + [0.0] * 12
    settings["rewards"] = [0.0] * 8
    settings["synapses"] = {
        "stdp": True,
        "stp": False,
        "reward_modulated": False,
        "weight_decay": 0.0,
    }
    out = run_recurrent(settings)
    assert out["edges"][0]["final_weight"] > 2.0
    assert out["edges"][0]["eligibility"] is not None
    assert out["capabilities"]["plasticity_semantics"] != "CANONICAL"


def test_preview_preserves_uint64_identity_across_json_roundtrip():
    settings = example_settings()
    settings.update(
        neuron_ids=["18446744073709551615", "9007199254740993"],
        edge_ids=["18446744073709551614"],
        topology_identity_version=1,
    )
    settings["external"] = [400, 400] + [0.0] * 14
    out = run_recurrent(settings)
    assert out["neuron_ids"] == settings["neuron_ids"]
    assert out["ticks"][0]["spikes"] == ["9007199254740993", "18446744073709551615"]
    assert out["edges"][0]["edge_id"] == settings["edge_ids"][0]
    assert out["edges"][0]["source"] == settings["neuron_ids"][0]
    assert out["edges"][0]["target"] == settings["neuron_ids"][1]
    assert resolve_recurrent(out["effective"]) == out["effective"]
    settings["neuron_ids"] = [2**53 + 1, 0]
    with pytest.raises(ValueError, match="exact decimal"):
        run_recurrent(settings)
