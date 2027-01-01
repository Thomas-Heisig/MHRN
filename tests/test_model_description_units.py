"""Validation-only engineering fixtures, never simulated scientific results."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from src.config.loader import load_config
from src.config.model_description import (
    MAX_BYTES,
    MAX_DEPTH,
    UNITS,
    load_json_contract,
    load_unit_checked_config,
    validate_configuration_units,
    validate_model_description,
)

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "configs/examples/model-description-lif-v1.json"
SIDECAR = ROOT / "configs/examples/configuration-units-v1.json"


@pytest.fixture
def model() -> dict[str, Any]:
    return json.loads(MODEL.read_text())


def test_model_metadata_deterministic_hash_and_no_execution(
    model: dict[str, Any],
) -> None:
    receipt = validate_model_description(model)
    assert receipt.model_id == "declarative-lif-example"
    assert receipt.states == (("v", "mV"),)
    assert receipt.equation_count == 1 and receipt.expression_nodes == 9
    assert receipt.execution_allowed is False and receipt.scientific_evidence is False
    assert receipt == validate_model_description(dict(reversed(list(model.items()))))
    other = copy.deepcopy(model)
    other["parameters"][0]["value"] = -60
    assert validate_model_description(other).sha256 != receipt.sha256
    assert len(receipt.sha256) == 64
    assert UNITS["tick"].dimensions != UNITS["ms"].dimensions


@pytest.mark.parametrize(
    "mutation",
    [
        "unknown_field",
        "arbitrary_code",
        "unknown_op",
        "unknown_symbol",
        "unknown_unit",
        "wrong_derivative",
        "mismatch_sum",
        "exp_dimensional",
        "duplicate_symbol",
        "duplicate_target",
        "input_target",
        "missing_derivative",
        "wrong_version",
        "bool_version",
        "execute",
        "nonfinite",
        "out_of_range",
        "bool_initial",
        "zero_div",
        "tick_time",
        "power",
        "huge_int",
        "overdeep",
    ],
)
def test_rejects_noncanonical_unsafe_or_dimensionally_invalid_model(
    model: dict[str, Any], mutation: str
) -> None:
    expr = model["equations"][0]["expression"]
    if mutation == "unknown_field":
        model["runtime"] = True
    elif mutation == "arbitrary_code":
        model["equations"][0]["expression"] = "__import__('os').system('x')"
    elif mutation == "unknown_op":
        expr["op"] = "eval"
    elif mutation == "unknown_symbol":
        expr["right"]["name"] = "unbound"
    elif mutation == "unknown_unit":
        model["states"][0]["unit"] = "made_up"
    elif mutation == "wrong_derivative":
        model["equations"][0]["expression"] = {"op": "ref", "name": "v"}
    elif mutation == "mismatch_sum":
        expr["left"]["right"] = {"op": "ref", "name": "current"}
    elif mutation == "exp_dimensional":
        model["equations"][0]["expression"] = {
            "op": "exp",
            "arg": {"op": "ref", "name": "v"},
        }
    elif mutation == "duplicate_symbol":
        model["parameters"][0]["name"] = "v"
    elif mutation == "duplicate_target":
        model["states"].append(
            {"name": "u", "unit": "mV", "initial": 0, "min": 0, "max": 1}
        )
        model["equations"].append(copy.deepcopy(model["equations"][0]))
    elif mutation == "input_target":
        model["equations"][0]["target"] = "current"
    elif mutation == "missing_derivative":
        model["equations"] = []
    elif mutation == "wrong_version":
        model["schema_version"] = 2
    elif mutation == "bool_version":
        model["schema_version"] = True
    elif mutation == "execute":
        model["execution_policy"] = "execute"
    elif mutation == "nonfinite":
        model["parameters"][0]["value"] = float("nan")
    elif mutation == "out_of_range":
        model["states"][0]["initial"] = 1000
    elif mutation == "bool_initial":
        model["states"][0]["initial"] = False
    elif mutation == "zero_div":
        expr["right"] = {"op": "const", "value": 0, "unit": "ms"}
    elif mutation == "tick_time":
        model["time_unit"] = "tick"
    elif mutation == "power":
        model["equations"][0]["expression"] = {
            "op": "pow",
            "base": {"op": "ref", "name": "v"},
            "exponent": 100,
        }
    elif mutation == "huge_int":
        model["states"][0]["max"] = 10**400
    else:
        wrapped = expr
        for _ in range(MAX_DEPTH + 1):
            wrapped = {"op": "neg", "arg": wrapped}
        model["equations"][0]["expression"] = wrapped
    with pytest.raises(ValueError):
        validate_model_description(model)


def test_dimensionless_exp_and_electrical_units(model: dict[str, Any]) -> None:
    # exp(v/v) is dimensionless, multiply it by v/t to retain derivative units.
    expr = model["equations"][0]["expression"]
    exp = {
        "op": "exp",
        "arg": {
            "op": "div",
            "left": {"op": "ref", "name": "v"},
            "right": {"op": "const", "value": 1, "unit": "mV"},
        },
    }
    model["equations"][0]["expression"] = {"op": "mul", "left": expr, "right": exp}
    assert validate_model_description(model).equation_count == 1
    assert UNITS["MOhm"].dimensions == (1, -1, 0, 0)
    assert UNITS["pF"].dimensions == (-1, 1, 1, 0)


def test_json_boundary_rejects_duplicate_nan_size(tmp_path: Path) -> None:
    path = tmp_path / "contract.json"
    for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b"\xff", b"x" * (MAX_BYTES + 1)]:
        path.write_bytes(raw)
        with pytest.raises(ValueError):
            load_json_contract(path)


def test_config_sidecar_checks_values_without_modification() -> None:
    config_path = ROOT / "configs/poc_config.yaml"
    original = config_path.read_bytes()
    config, receipt = load_unit_checked_config(config_path, SIDECAR)
    assert config == load_config(config_path)
    assert config_path.read_bytes() == original
    assert receipt.checked_fields == (
        ("simulation.dt_ms", 1.0, "ms"),
        ("simulation.max_delay", 20.0, "tick"),
    )
    assert not receipt.execution_allowed


@pytest.mark.parametrize(
    "path,configured,quantity,unit",
    [
        ("simulation.dt_ms", 1, 1, "tick"),
        ("simulation.dt_ms", 2, 2, "ms"),
        ("simulation.dt_ms", True, 1, "ms"),
        ("simulation.dt_ms", 1, 2, "ms"),
        ("simulation.max_delay", 1.5, 1.5, "tick"),
        ("simulation.max_delay", 0, 0, "tick"),
        ("neuron.lif_tau_m_ms", -1, -1, "ms"),
        ("stdp.tau_plus", 20, 20, "ms"),
        ("neuron.lif_resistance", 1, 1, "Ohm"),
        ("reward.delay_ticks", -1, -1, "tick"),
        ("neuron.refractory_ticks", float("inf"), 1, "tick"),
    ],
)
def test_invalid_config_units_fail_closed(
    path: str, configured: object, quantity: object, unit: str
) -> None:
    group, key = path.split(".")
    side = {
        "format": "mhrn.configuration-units",
        "schema_version": 1,
        "bindings": [{"path": path, "value": quantity, "unit": unit}],
    }
    with pytest.raises(ValueError):
        validate_configuration_units({group: {key: configured}}, side)


def test_cli_contract_and_shape_schema(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from scripts.validate_model_description import main

    config = ROOT / "configs/poc_config.yaml"
    assert main([str(MODEL), "--config", str(config), "--units", str(SIDECAR)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert (
        not report["model"]["execution_allowed"]
        and not report["configuration"]["execution_allowed"]
    )
    schema = json.loads(
        (ROOT / "research/schemas/model_description_v1.schema.json").read_text()
    )
    assert set(schema["required"]) == set(json.loads(MODEL.read_text()))
    assert schema["additionalProperties"] is False
    assert set(
        schema["definitions"]["expression"]["oneOf"][1]["properties"]["unit"]["enum"]
    ) == set(UNITS)
    bad = tmp_path / "invalid.yaml"
    bad.write_text(yaml.safe_dump({"simulation": {"dt_ms": True, "max_delay": 20}}))
    with pytest.raises(ValueError):
        load_unit_checked_config(bad, SIDECAR)


def test_rejects_duplicate_yaml_and_unbounded_ast(
    model: dict[str, Any], tmp_path: Path
) -> None:
    path = tmp_path / "duplicate.yaml"
    path.write_text("simulation:\n  dt_ms: 2\n  dt_ms: 1\n  max_delay: 20\n")
    with pytest.raises(ValueError, match="Duplicate YAML key"):
        load_unit_checked_config(path, SIDECAR)
    expression = model["equations"][0]["expression"]
    for _ in range(7):
        expression = {
            "op": "add",
            "left": expression,
            "right": copy.deepcopy(expression),
        }
    model["equations"][0]["expression"] = expression
    with pytest.raises(ValueError, match="complexity bounds"):
        validate_model_description(model)
