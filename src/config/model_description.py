"""Optional validation-only model and unit contract. No equation execution.

Canonical dynamics continue to use src.core.neuron_models. This separate
boundary accepts a small data-only AST, verifies dimensions, and issues a hash
receipt. It neither evaluates expressions nor creates or activates a model.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

import yaml

from .loader import ConfigDict, load_config

Dimension = tuple[int, int, int, int]  # voltage, current, seconds, discrete ticks
DIMENSIONLESS: Final[Dimension] = (0, 0, 0, 0)
TIME: Final[Dimension] = (0, 0, 1, 0)
MAX_BYTES = 131_072
MAX_CONFIG_BYTES = 1_048_576
MAX_NODES = 512
MAX_DEPTH = 16
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,31}\Z")
_MODEL_ID = re.compile(r"[a-z][a-z0-9.-]{1,63}\Z")
_VERSION = re.compile(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}\Z")


@dataclass(frozen=True, slots=True)
class Unit:
    dimensions: Dimension
    scale_si: float


# Electrical dimensions expressed in a voltage/current/time basis. A tick is
# deliberately independent of physical time; no implicit dt conversion.
UNITS: Final[Mapping[str, Unit]] = {
    "1": Unit(DIMENSIONLESS, 1.0),
    "s": Unit(TIME, 1.0),
    "ms": Unit(TIME, 1e-3),
    "us": Unit(TIME, 1e-6),
    "Hz": Unit((0, 0, -1, 0), 1.0),
    "kHz": Unit((0, 0, -1, 0), 1e3),
    "V": Unit((1, 0, 0, 0), 1.0),
    "mV": Unit((1, 0, 0, 0), 1e-3),
    "A": Unit((0, 1, 0, 0), 1.0),
    "uA": Unit((0, 1, 0, 0), 1e-6),
    "nA": Unit((0, 1, 0, 0), 1e-9),
    "pA": Unit((0, 1, 0, 0), 1e-12),
    "Ohm": Unit((1, -1, 0, 0), 1.0),
    "kOhm": Unit((1, -1, 0, 0), 1e3),
    "MOhm": Unit((1, -1, 0, 0), 1e6),
    "F": Unit((-1, 1, 1, 0), 1.0),
    "uF": Unit((-1, 1, 1, 0), 1e-6),
    "nF": Unit((-1, 1, 1, 0), 1e-9),
    "pF": Unit((-1, 1, 1, 0), 1e-12),
    "S": Unit((-1, 1, 0, 0), 1.0),
    "mS": Unit((-1, 1, 0, 0), 1e-3),
    "uS": Unit((-1, 1, 0, 0), 1e-6),
    "nS": Unit((-1, 1, 0, 0), 1e-9),
    "tick": Unit((0, 0, 0, 1), 1.0),
}


@dataclass(frozen=True, slots=True)
class ValidationReceipt:
    model_id: str
    version: str
    sha256: str
    states: tuple[tuple[str, str], ...]
    parameters: tuple[tuple[str, str], ...]
    inputs: tuple[tuple[str, str], ...]
    equation_count: int
    expression_nodes: int
    execution_allowed: bool = False
    scientific_evidence: bool = False


def _object(value: object, context: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{context} must be a JSON object")
    result = cast(dict[object, object], value)
    if any(not isinstance(key, str) for key in result):
        raise ValueError(f"{context} keys must be strings")
    return cast(dict[str, object], result)


def _list(value: object, context: str, minimum: int, maximum: int) -> list[object]:
    if not isinstance(value, list):
        raise ValueError(f"{context} must be an array")
    result = cast(list[object], value)
    if not minimum <= len(result) <= maximum:
        raise ValueError(f"{context} count must be {minimum}..{maximum}")
    return result


def _exact(value: dict[str, object], fields: set[str], context: str) -> None:
    if value.keys() != fields:
        raise ValueError(f"{context}: unsupported/missing fields")


def _number(value: object, context: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{context} must be a finite number (not boolean)")
    number = cast(int | float, value)
    # Reject huge integer/float values before conversion or unit multiplication.
    if not -1e15 <= number <= 1e15:
        raise ValueError(f"{context} exceeds finite contract bounds +/-1e15")
    return float(number)


def _unit(value: object, context: str) -> tuple[str, Unit]:
    if not isinstance(value, str) or value not in UNITS:
        raise ValueError(f"{context}: unsupported unit")
    return value, UNITS[value]


def _name(value: object, context: str) -> str:
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise ValueError(f"{context}: invalid symbol name")
    return value


def _dimension(a: Dimension, b: Dimension, sign: int = 1) -> Dimension:
    result = (
        a[0] + sign * b[0],
        a[1] + sign * b[1],
        a[2] + sign * b[2],
        a[3] + sign * b[3],
    )
    if any(abs(exponent) > 16 for exponent in result):
        raise ValueError("Expression dimension exceeds exponent limit")
    return result


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(_value: str) -> object:
    raise ValueError("Non-finite JSON number")


def load_json_contract(path: str | Path) -> object:
    """Read a bounded UTF-8 JSON artifact, rejecting duplicate/non-finite data."""
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Model/units JSON exceeds 128 KiB")
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, RecursionError) as exc:
        raise ValueError("Invalid or excessively nested UTF-8 JSON") from exc


class _ExpressionValidator:
    def __init__(self, symbols: Mapping[str, Unit]) -> None:
        self.symbols = symbols
        self.nodes = 0

    def validate(self, expression: object, depth: int = 0) -> Dimension:
        self.nodes += 1
        if self.nodes > MAX_NODES or depth > MAX_DEPTH:
            raise ValueError("Expression exceeds complexity bounds")
        expr = _object(expression, "expression")
        op = expr.get("op")
        if not isinstance(op, str):
            raise ValueError("Expression op must be a restricted string")
        if op == "ref":
            _exact(expr, {"op", "name"}, "ref")
            name = _name(expr["name"], "reference")
            if name not in self.symbols:
                raise ValueError(f"Unknown symbol: {name}")
            return self.symbols[name].dimensions
        if op == "const":
            _exact(expr, {"op", "value", "unit"}, "const")
            _number(expr["value"], "constant")
            return _unit(expr["unit"], "constant")[1].dimensions
        if op in {"neg", "exp", "log"}:
            _exact(expr, {"op", "arg"}, op)
            dimensions = self.validate(expr["arg"], depth + 1)
            if op != "neg" and dimensions != DIMENSIONLESS:
                raise ValueError(f"{op} requires a dimensionless operand")
            return dimensions
        if op == "pow":
            _exact(expr, {"op", "base", "exponent"}, op)
            exponent = expr["exponent"]
            if type(exponent) is not int or not -3 <= exponent <= 3:
                raise ValueError("pow exponent must be an integer -3..3")
            base = self.validate(expr["base"], depth + 1)
            power = exponent
            if power < 0 and _constant_zero(expr["base"]):
                raise ValueError("Zero constant raised to negative power")
            result = (
                base[0] * power,
                base[1] * power,
                base[2] * power,
                base[3] * power,
            )
            if any(abs(x) > 16 for x in result):
                raise ValueError("Expression dimension exceeds exponent limit")
            return result
        if op in {"add", "sub", "mul", "div"}:
            _exact(expr, {"op", "left", "right"}, op)
            left = self.validate(expr["left"], depth + 1)
            right = self.validate(expr["right"], depth + 1)
            if op in {"add", "sub"}:
                if left != right:
                    raise ValueError(f"Dimension mismatch in {op}")
                return left
            if op == "div" and _constant_zero(expr["right"]):
                raise ValueError("Division by zero constant")
            return _dimension(left, right, 1 if op == "mul" else -1)
        raise ValueError("Unsupported expression operator; no arbitrary code")


def _constant_zero(value: object) -> bool:
    expr = _object(value, "expression")
    return expr.get("op") == "const" and _number(expr.get("value"), "constant") == 0


def validate_model_description(value: object) -> ValidationReceipt:
    """Check schema, values/ranges, symbol table and derivative dimensions only."""
    model = _object(value, "model")
    _exact(
        model,
        {
            "format",
            "schema_version",
            "model_id",
            "version",
            "execution_policy",
            "time_unit",
            "states",
            "parameters",
            "inputs",
            "equations",
        },
        "model",
    )
    if (
        model["format"] != "mhrn.model-description"
        or type(model["schema_version"]) is not int
        or model["schema_version"] != 1
        or model["execution_policy"] != "validation-only"
    ):
        raise ValueError("Unsupported model contract/policy")
    model_id = model["model_id"]
    version = model["version"]
    if (
        not isinstance(model_id, str)
        or not _MODEL_ID.fullmatch(model_id)
        or not isinstance(version, str)
        or not _VERSION.fullmatch(version)
    ):
        raise ValueError("Invalid model ID or semantic version")
    if _unit(model["time_unit"], "time unit")[1].dimensions != TIME:
        raise ValueError("Derivative time unit must be physical time (not tick)")
    symbols: dict[str, Unit] = {}
    metadata: dict[str, tuple[tuple[str, str], ...]] = {}
    for group, minimum, maximum, value_key in (
        ("states", 1, 16, "initial"),
        ("parameters", 0, 32, "value"),
        ("inputs", 0, 16, None),
    ):
        entries: list[tuple[str, str]] = []
        for item in _list(model[group], group, minimum, maximum):
            row = _object(item, group)
            _exact(
                row,
                {"name", "unit", "min", "max"} | ({value_key} if value_key else set()),
                group,
            )
            name = _name(row["name"], group)
            if name in symbols:
                raise ValueError(f"Duplicate symbol: {name}")
            unit_name, unit = _unit(row["unit"], group)
            lower, upper = _number(row["min"], f"{name} min"), _number(
                row["max"], f"{name} max"
            )
            if lower > upper:
                raise ValueError(f"Invalid range: {name}")
            if value_key and not lower <= _number(row[value_key], name) <= upper:
                raise ValueError(f"Value outside declared range: {name}")
            symbols[name] = unit
            entries.append((name, unit_name))
        metadata[group] = tuple(entries)
    validator = _ExpressionValidator(symbols)
    targets: set[str] = set()
    states = {name for name, _ in metadata["states"]}
    for item in _list(model["equations"], "equations", len(states), len(states)):
        equation = _object(item, "equation")
        _exact(equation, {"kind", "target", "expression"}, "equation")
        target = _name(equation["target"], "derivative target")
        if (
            equation["kind"] != "derivative"
            or target not in states
            or target in targets
        ):
            raise ValueError(
                "Each state requires exactly one derivative; no other writes"
            )
        targets.add(target)
        actual = validator.validate(equation["expression"])
        expected = _dimension(symbols[target].dimensions, TIME, -1)
        if actual != expected:
            raise ValueError(f"Derivative dimension mismatch: {target}")
    return ValidationReceipt(
        model_id,
        version,
        _digest(model),
        metadata["states"],
        metadata["parameters"],
        metadata["inputs"],
        len(targets),
        validator.nodes,
    )


@dataclass(frozen=True, slots=True)
class ConfigUnitField:
    unit: str
    minimum: float
    inclusive_minimum: bool
    integral: bool = False
    fixed: float | None = None


# Deliberately only unit semantics already documented by the core. Raw voltage,
# gain/current/weights are NOT assigned speculative SI meanings here.
CONFIG_FIELDS: Final[Mapping[str, ConfigUnitField]] = {
    "simulation.dt_ms": ConfigUnitField("ms", 0, False, fixed=1.0),
    "simulation.max_delay": ConfigUnitField("tick", 1, True, integral=True),
    "neuron.lif_tau_m_ms": ConfigUnitField("ms", 0, False),
    "neuron.refractory_ticks": ConfigUnitField("tick", 0, True, integral=True),
    "stdp.tau_plus": ConfigUnitField("tick", 0, False),
    "stdp.tau_minus": ConfigUnitField("tick", 0, False),
    "reward.delay_ticks": ConfigUnitField("tick", 0, True, integral=True),
}


@dataclass(frozen=True, slots=True)
class ConfigurationUnitReceipt:
    declaration_sha256: str
    checked_fields: tuple[tuple[str, float, str], ...]
    execution_allowed: bool = False


def validate_configuration_units(
    config: object, declaration: object
) -> ConfigurationUnitReceipt:
    """Validate explicitly supplied legacy config fields against unit sidecar.

    This is comparison only: conversion verifies equality; it never replaces
    values or modifies canonical configuration/learning semantics.
    """
    raw = _object(config, "configuration")
    sidecar = _object(declaration, "configuration unit declaration")
    _exact(sidecar, {"format", "schema_version", "bindings"}, "configuration units")
    if (
        sidecar["format"] != "mhrn.configuration-units"
        or type(sidecar["schema_version"]) is not int
        or sidecar["schema_version"] != 1
    ):
        raise ValueError("Unsupported configuration unit contract")
    seen: set[str] = set()
    checked: list[tuple[str, float, str]] = []
    for item in _list(sidecar["bindings"], "bindings", 1, len(CONFIG_FIELDS)):
        binding = _object(item, "binding")
        _exact(binding, {"path", "value", "unit"}, "binding")
        path = binding["path"]
        if not isinstance(path, str) or path not in CONFIG_FIELDS or path in seen:
            raise ValueError("Unknown or duplicate unit-bound configuration path")
        seen.add(path)
        rule = CONFIG_FIELDS[path]
        _, declared_unit = _unit(binding["unit"], path)
        target_unit = UNITS[rule.unit]
        if declared_unit.dimensions != target_unit.dimensions:
            raise ValueError(f"Configuration dimension mismatch: {path}")
        quantity = _number(binding["value"], path)
        converted = quantity * declared_unit.scale_si / target_unit.scale_si
        group, key = path.split(".")
        section = _object(raw.get(group), group)
        configured = _number(section.get(key), path)
        if not math.isclose(converted, configured, rel_tol=1e-12, abs_tol=0.0):
            raise ValueError(f"Declared value does not equal configured value: {path}")
        if (
            configured < rule.minimum
            or (not rule.inclusive_minimum and configured == rule.minimum)
            or (rule.integral and not configured.is_integer())
            or (rule.fixed is not None and configured != rule.fixed)
        ):
            raise ValueError(
                f"Configuration value violates existing model range: {path}"
            )
        checked.append((path, configured, rule.unit))
    return ConfigurationUnitReceipt(_digest(sidecar), tuple(sorted(checked)))


def _check_yaml_keys(original: bytes) -> None:
    """Reject ambiguous duplicate or merge keys before ordinary safe loading."""
    root = yaml.compose(original, Loader=yaml.SafeLoader)
    if root is None:
        return
    stack: list[yaml.Node] = [root]
    visited: set[int] = set()
    while stack:
        node = stack.pop()
        if id(node) in visited:
            continue
        visited.add(id(node))
        if isinstance(node, yaml.MappingNode):
            seen: set[str] = set()
            for key, value in node.value:
                if (
                    not isinstance(key, yaml.ScalarNode)
                    or key.tag == "tag:yaml.org,2002:merge"
                ):
                    raise ValueError(
                        "Complex or merged YAML keys are unsupported at the unit boundary"
                    )
                if key.value in seen:
                    raise ValueError("Duplicate YAML key at the unit boundary")
                seen.add(key.value)
                stack.append(value)
        elif isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)


def load_unit_checked_config(
    config_path: str | Path, declaration_path: str | Path
) -> tuple[ConfigDict, ConfigurationUnitReceipt]:
    """Explicit alternative to load_config for sidecar-aware operator tooling.

    Validate raw fields first (before legacy coercion), use existing loader,
    verify file identity did not change, then validate the merged result too.
    No default loader or execution path is changed.
    """
    path = Path(config_path)
    with path.open("rb") as handle:
        original = handle.read(MAX_CONFIG_BYTES + 1)
    if len(original) > MAX_CONFIG_BYTES:
        raise ValueError("Configuration exceeds 1 MiB")
    declaration = load_json_contract(declaration_path)
    _check_yaml_keys(original)
    raw: object = yaml.safe_load(original)
    receipt = validate_configuration_units(raw, declaration)
    config = load_config(path)
    with path.open("rb") as handle:
        if handle.read(MAX_CONFIG_BYTES + 1) != original:
            raise ValueError("Configuration changed during validation")
    if validate_configuration_units(dict(config), declaration) != receipt:
        raise ValueError("Configuration coercion changed a unit-bound field")
    return config, receipt
