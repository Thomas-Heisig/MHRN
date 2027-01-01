"""Tests exercise the existing validators without starting simulations."""

from dataclasses import fields

import pytest

from src.playground.fuzzy_lut_config import FuzzyLUTConfig
from src.playground.models import PlaygroundConfig
from src.playground.network_configurator import (
    configuration_catalog,
    validate_network_plan,
    validate_profile,
)


def test_catalog_is_derived_from_actual_config_contracts():
    catalog = configuration_catalog()
    engines = catalog["engines"]
    assert set(engines["playground"]["fields"]) == {
        item.name for item in fields(PlaygroundConfig)
    }
    assert set(engines["fuzzy_lut"]["schema"]["properties"]) == {
        item.name for item in fields(FuzzyLUTConfig)
    }
    assert len(engines["core"]["neuron_models"]) >= 2
    assert len(engines["playground"]["registries"]["topologies"]) >= 27
    assert catalog["execution_allowed"] is False


def test_profile_uses_existing_validators_and_reports_dropped_core_options():
    core = validate_profile(
        "core",
        {
            "dimensions": [2, 2, 2, 2, 2],
            "initial_neurons": 5,
            "simulation": {"ticks": 99},
        },
    )
    assert "simulation.ticks" in core["unresolved"]
    assert core["execution_allowed"] is False
    playground = validate_profile("playground", {})
    assert playground["effective"]["neuron_model"] == PlaygroundConfig().neuron_model
    assert "neural_io_input_payload" not in playground["effective"]
    with pytest.raises(ValueError):
        validate_profile("playground", {"invented": 1})
    with pytest.raises(ValueError):
        validate_profile("playground", {"neural_io_input_payload": "secret"})


def test_free_declarative_plan_validates_distinct_regions_and_causal_links():
    plan = {
        "regions": [
            {"id": "input", "engine": "playground", "settings": {}},
            {"id": "memory", "engine": "fuzzy_lut", "settings": {"dimensions": 4}},
        ],
        "connections": [
            {
                "source": "input",
                "target": "memory",
                "rule": "one_to_one",
                "budget": 4,
                "delay_ticks": 1,
            }
        ],
    }
    receipt = validate_network_plan(plan)
    assert receipt["status"] == "MIXED_ENGINE_DESIGN_ONLY"
    assert receipt["execution_allowed"] is False
    assert receipt == validate_network_plan(plan)
    plan["connections"][0]["delay_ticks"] = 0
    with pytest.raises(ValueError):
        validate_network_plan(plan)


def test_existing_biophysical_and_new_extensions_in_central_plan():
    plan = {
        "regions": [
            {
                "id": "cell",
                "engine": "playground",
                "settings": {},
                "model_parameters": {"a": 0.03},
            },
            {"id": "memory", "engine": "fuzzy_lut", "settings": {"dimensions": 4}},
        ],
        "connections": [],
        "components": {
            "astrocyte": {"enabled": True, "calcium_decay": 0.9},
            "compartment": {"enabled": True, "dendritic_nonlinearity": "nmda_plateau"},
        },
        "extensions": {"neuromodulators": {"dopamine": {"enabled": True}}},
    }
    result = validate_network_plan(plan)
    assert result["components"]["astrocyte"]["enabled"]
    assert result["extensions"]["neuromodulators"]["dopamine"]["enabled"]
    assert "model_parameters" in result["regions"]["cell"]
    assert result["execution_allowed"] is False
    plan["components"]["astrocyte"]["invented"] = 1
    with pytest.raises(ValueError):
        validate_network_plan(plan)


def test_gate_graph_as_central_network_region():
    from src.playground.network_configurator import validate_network_plan
    from src.playground.signal_gate_graph import example_graph

    graph = example_graph()
    r = validate_network_plan(
        {
            "regions": [
                {"id": "gate_cluster", "engine": "signal_gate", "settings": graph}
            ],
            "connections": [],
        }
    )
    assert r["regions"]["gate_cluster"]["effective"] == graph
    assert not r["execution_allowed"]
