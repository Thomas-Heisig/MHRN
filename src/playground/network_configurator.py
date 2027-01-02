"""Unified, validation-only inventory and network plan contract.

Uses the existing Core and Playground configuration authorities without
launching or changing them. Mixed-region plans are design-only until a real
cross-engine execution adapter is validated.
"""

from __future__ import annotations

import ast
import hashlib
import inspect
import json
import re
import tempfile
import textwrap
from dataclasses import asdict, fields, is_dataclass
from enum import Enum
from pathlib import Path
from typing import Any, cast, get_type_hints

import yaml

from src.config.loader import DEFAULT_CONFIG, ConfigDict, load_config
from src.config.modes import OBSERVABILITY_PROFILES, STATE_MODES
from src.core.biophysical_factory import BiophysicalNeuronConfig
from src.core.compartment_neuron import CompartmentConfig
from src.core.glia.astrocyte import AstrocyteConfig
from src.core.glia.microglia import MicrogliaConfig
from src.core.hh_neuron import HHConfig
from src.core.neural_tissue import NeuralTissueConfig, TimescaleConfig
from src.core.neuron_models import MODEL_REGISTRY
from src.core.synapse_stochastic import QuantalSynapseConfig
from src.learning.prediction_error import PredictionErrorPlasticityConfig
from src.playground.models import PlaygroundConfig
from src.playground.service import catalog as playground_catalog

from .extended_biophysics import extension_config_contract, resolve_extensions
from .fuzzy_lut_config import FuzzyLUTConfig, configuration_schema
from .native_hidden_preview import hidden_catalog, resolve_hidden
from .recurrent_preview import recurrent_catalog, resolve_recurrent
from .signal_gate_graph import catalog as signal_gate_catalog
from .signal_gate_graph import (
    compile_graph,
    example_graph,
)

EXISTING_COMPONENTS = {
    "biophysical_neuron": BiophysicalNeuronConfig,
    "compartment": CompartmentConfig,
    "astrocyte": AstrocyteConfig,
    "microglia": MicrogliaConfig,
    "hodgkin_huxley": HHConfig,
    "neural_tissue": NeuralTissueConfig,
    "timescales": TimescaleConfig,
    "quantal_synapse": QuantalSynapseConfig,
    "prediction_error_plasticity": PredictionErrorPlasticityConfig,
}

ROOT = Path(__file__).resolve().parents[2]
PROFILE_ID = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}\Z")


def _hash(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def _flatten(value: dict[str, Any], prefix: str = "") -> set[str]:
    result = set()
    for key, item in value.items():
        name = f"{prefix}.{key}" if prefix else key
        if isinstance(item, dict) and item:
            result.update(_flatten(item, name))
        else:
            result.add(name)
    return result


def _core_template_keys() -> dict[str, list[str]]:
    templates = {}
    for path in sorted((ROOT / "configs").rglob("*")):
        if path.suffix not in (".yaml", ".yml"):
            continue
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            templates[path.relative_to(ROOT).as_posix()] = sorted(_flatten(raw))
    return templates


def _core_declared_fields() -> dict[str, str]:
    result = {}
    for name, annotation in get_type_hints(ConfigDict).items():
        if hasattr(annotation, "__annotations__"):
            for key, child in get_type_hints(annotation).items():
                result[f"{name}.{key}"] = str(child)
        else:
            result[name] = str(annotation)
    return result


def _playground_validator_choices() -> dict[str, list[str]]:
    """Extract explicit string-enum checks from the current real validator."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(PlaygroundConfig.validate)))
    options: dict[str, set[str]] = {}
    for node in ast.walk(tree):
        if (
            not isinstance(node, ast.Compare)
            or len(node.ops) != 1
            or not isinstance(node.ops[0], ast.NotIn)
        ):
            continue
        left = node.left
        right = node.comparators[0]
        if (
            isinstance(left, ast.Attribute)
            and isinstance(left.value, ast.Name)
            and left.value.id == "self"
            and isinstance(right, (ast.Set, ast.Tuple, ast.List))
            and all(
                isinstance(item, ast.Constant) and isinstance(item.value, str)
                for item in right.elts
            )
        ):
            options.setdefault(left.attr, set()).update(
                cast(str, item.value)
                for item in right.elts
                if isinstance(item, ast.Constant)
            )
    return {key: sorted(values) for key, values in options.items()}


SELECTORS = {
    "neuron_model": "models",
    "synapse_model": "synapses",
    "plasticity_rule": "plasticity",
    "topology": "topologies",
    "stimulus": "stimuli",
    "readout": "readouts",
}


def _component_descriptor(cls: type[Any]) -> dict[str, Any]:
    instance = cls()
    properties = {}
    for item in fields(cls):
        value = getattr(instance, item.name)
        if isinstance(value, Enum):
            properties[item.name] = {
                "default": value.value,
                "choices": [v.value for v in type(value)],
            }
        elif is_dataclass(value):
            properties[item.name] = _component_descriptor(type(value))
        else:
            properties[item.name] = {"default": value, "type": str(item.type)}
    return {
        "source": cls.__module__,
        "fields": properties,
        "execution_status": "EXISTING_STANDALONE_OR_SIDECAR; INTEGRATION_PREFLIGHT_REQUIRED",
    }


def _resolve_component(cls: type[Any], settings: dict[str, Any]) -> Any:
    settings = _mapping(settings, cls.__name__)
    instance = cls()
    known = {item.name for item in fields(cls)}
    if set(settings) - known:
        raise ValueError(
            f"unknown {cls.__name__} config keys: {sorted(set(settings) - known)}"
        )
    output: dict[str, Any] = {}
    for key, value in settings.items():
        default = getattr(instance, key)
        if isinstance(default, Enum):
            output[key] = type(default)(value)
        elif is_dataclass(default):
            output[key] = _resolve_component(type(default), value)
        elif isinstance(default, bool):
            if type(value) is not bool:
                raise ValueError(f"{key} must be Boolean")
            output[key] = value
        elif type(default) is int:
            if type(value) is not int:
                raise ValueError(f"{key} must be integer")
            output[key] = value
        elif isinstance(default, float):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{key} must be numeric")
            _hash(value)
            output[key] = value
        else:
            output[key] = value
    return cls(**output)


def validate_components(settings: dict[str, Any]) -> dict[str, Any]:
    if set(settings) - set(EXISTING_COMPONENTS):
        raise ValueError("unknown existing biophysical component")
    return {
        name: asdict(_resolve_component(EXISTING_COMPONENTS[name], config))
        for name, config in settings.items()
    }


def configuration_catalog() -> dict[str, Any]:
    """Discover the actual types and registries; no hardware probing or writes."""
    pg = playground_catalog()
    defaults = PlaygroundConfig()
    annotations = get_type_hints(PlaygroundConfig)
    pg_fields = {}
    explicit_choices = _playground_validator_choices()
    for field in fields(PlaygroundConfig):
        definition = {
            "type": str(annotations[field.name]),
            "default": getattr(defaults, field.name),
        }
        if field.name in SELECTORS:
            definition["choices"] = pg[SELECTORS[field.name]]
        elif field.name in explicit_choices:
            definition["choices"] = [
                {
                    "name": choice,
                    "executable": True,
                    "execution_status": "VALIDATOR_ACCEPTS; compatibility preflight",
                }
                for choice in explicit_choices[field.name]
            ]
        if field.name == "closed_loop_preset":
            from src.playground.closed_loop import CLOSED_LOOP_PRESETS

            definition["choices"] = [{"name": "custom", "executable": True}] + [
                {
                    "name": name,
                    "executable": True,
                    "execution_status": "PRESET; validate resolved fields",
                }
                for name in CLOSED_LOOP_PRESETS
            ]
        if field.name == "neural_io_input_payload":
            definition["transient_only"] = True
        pg_fields[field.name] = definition
    return {
        "schema_version": 1,
        "execution_allowed": False,
        "scientific_evidence": False,
        "engines": {
            "core": {
                "authority": "src.config.loader.load_config",
                "declared": _core_declared_fields(),
                "defaults": DEFAULT_CONFIG,
                "template_keys": _core_template_keys(),
                "neuron_models": [item.to_dict() for item in MODEL_REGISTRY.values()],
                "state_modes": STATE_MODES,
                "observability_profiles": OBSERVABILITY_PROFILES,
            },
            "playground": {
                "authority": "PlaygroundConfig.from_mapping",
                "fields": pg_fields,
                "registries": pg,
            },
            "native_recurrent": recurrent_catalog(),
            "native_hidden": hidden_catalog(),
            "binary_lut": {
                "authority": "ConfidenceLUT",
                "fields": {
                    "input_bits": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 8,
                        "default": 4,
                    },
                    "projection": {"type": "integer array or null", "default": None},
                    "on_threshold": {"type": "integer", "default": 130},
                    "off_threshold": {"type": "integer", "default": 125},
                },
                "execution_status": "LOCAL_REFERENCE_ONLY",
            },
            "signal_gate": {
                "authority": "signal_gate_graph.compile_graph",
                "defaults": example_graph(),
                "execution_status": "CPU_REFERENCE_ONLY",
            },
            "fuzzy_lut": {
                "authority": "FuzzyLUTConfig.from_mapping",
                "schema": configuration_schema(),
                "execution_status": "LOCAL_REFERENCE_ONLY",
            },
        },
        "existing_component_contracts": {
            name: _component_descriptor(cls)
            for name, cls in EXISTING_COMPONENTS.items()
        },
        "experimental_extension_contract": extension_config_contract(),
        "signal_gate_contract": signal_gate_catalog(),
        "network_plan": {
            "regions": {
                "id": "unique name",
                "engine": [
                    "core",
                    "playground",
                    "binary_lut",
                    "fuzzy_lut",
                    "signal_gate",
                    "native_recurrent",
                    "native_hidden",
                ],
                "settings": "engine-specific validated object",
            },
            "connections": {
                "source": "region id",
                "target": "region id",
                "rule": ["random", "one_to_one", "all_to_all", "explicit"],
                "budget": "positive integer",
                "delay_ticks": "positive integer",
                "edges": "explicit pairs of indices when rule=explicit",
            },
            "status": "MIXED_ENGINE_DESIGN_ONLY",
        },
    }


def _mapping(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict) or any(type(key) is not str for key in value):
        raise ValueError(f"{label} must be a string-keyed object")
    return value


def validate_profile(engine: str, settings: dict[str, Any]) -> dict[str, Any]:
    """Return a draft receipt, not authority to execute a simulation."""
    settings = _mapping(settings, "settings")
    _hash(settings)  # Reject NaN and non-JSON values before resolution.
    unresolved: list[str] = []
    inactive: dict[str, str] = {}
    if engine == "core":
        # Delegate to the actual existing YAML loader, on a private temporary file.
        with tempfile.TemporaryDirectory(prefix="mhrn-config-check-") as directory:
            path = Path(directory) / "config.yaml"
            path.write_text(yaml.safe_dump(settings), encoding="utf-8")
            resolved = dict(load_config(path))
        unresolved = sorted(_flatten(settings) - _flatten(resolved))
        # Recognize the documented topology.input compatibility translation.
        unresolved = [
            key
            for key in unresolved
            if not (
                key.startswith("topology.input.")
                and key.replace("topology.input.", "topology_input.", 1)
                in _flatten(resolved)
            )
        ]
        for section in (
            "diagnostics",
            "homeostasis",
            "self_organization",
            "eligibility",
            "storage",
            "dashboard",
        ):
            if section in settings:
                inactive[section] = (
                    "pass-through; subsystem compatibility needs separate check"
                )
    elif engine == "playground":
        known = {item.name for item in fields(PlaygroundConfig)}
        if set(settings) - known:
            raise ValueError(
                f"unknown Playground settings: {sorted(set(settings) - known)}"
            )
        if "neural_io_input_payload" in settings:
            raise ValueError(
                "raw neural I/O payload must use separate transient input channel"
            )
        instance = PlaygroundConfig.from_mapping(settings)
        resolved = instance.to_dict()
        specs = cast(dict[str, Any], playground_catalog())
        for field, registry in SELECTORS.items():
            entry = next(
                (
                    item
                    for item in specs[registry]
                    if item["name"] == getattr(instance, field)
                ),
                None,
            )
            if entry is None:
                raise ValueError(f"unknown {field}")
            if not entry.get("executable", False):
                unresolved.append(f"{field}: catalog-only, no execution adapter")
        if instance.neuron_backend != "cpu":
            unresolved.append("neuron_backend: hardware and parity preflight required")
    elif engine == "native_hidden":
        resolved = resolve_hidden(settings)
        inactive["mixed_runtime"] = (
            "fixed 5D coincidence graph; one native Core engineering episode only"
        )
    elif engine == "native_recurrent":
        resolved = resolve_recurrent(settings)
        inactive["mixed_runtime"] = "bounded independent recurrent preview only"
    elif engine == "binary_lut":
        from .lut_reference import ConfidenceLUT

        if set(settings) - {
            "input_bits",
            "projection",
            "on_threshold",
            "off_threshold",
        }:
            raise ValueError("unknown binary LUT settings")
        values = dict(settings)
        if values.get("projection") is not None:
            values["projection"] = tuple(values["projection"])
        lut = ConfidenceLUT(**values)
        resolved = {
            key: getattr(lut, key)
            for key in ("input_bits", "projection", "on_threshold", "off_threshold")
        }
    elif engine == "signal_gate":
        gate_receipt = compile_graph(settings)
        resolved = gate_receipt["config"]
        inactive["mixed_runtime"] = (
            "CPU gate reference only; native connections need adapter"
        )
    elif engine == "fuzzy_lut":
        cfg = FuzzyLUTConfig.from_mapping(settings)
        resolved = cfg.settings()
        inactive = cfg.inactive_fields()
    else:
        raise ValueError("unsupported engine")
    return {
        "engine": engine,
        "effective": resolved,
        "resolved_sha256": _hash({"engine": engine, "settings": resolved}),
        "unresolved": unresolved,
        "inactive_or_unverified": inactive,
        "execution_allowed": False,
        "status": "NEEDS_RESOLUTION" if unresolved else "VALIDATED_DESIGN_ONLY",
        "scientific_evidence": False,
    }


def validate_network_plan(plan: dict[str, Any]) -> dict[str, Any]:
    plan = _mapping(plan, "network plan")
    if not {"regions", "connections"} <= set(plan) or set(plan) - {
        "regions",
        "connections",
        "components",
        "extensions",
    }:
        raise ValueError("network plan requires regions and connections")
    if not isinstance(plan["regions"], list) or not plan["regions"]:
        raise ValueError("at least one region required")
    if not isinstance(plan["connections"], list):
        raise ValueError("connections must be an array")
    components = validate_components(_mapping(plan.get("components", {}), "components"))
    extensions = (
        resolve_extensions(_mapping(plan["extensions"], "extensions"))
        if "extensions" in plan
        else {}
    )
    regions = {}
    for raw in plan["regions"]:
        region = _mapping(raw, "region")
        if not {"id", "engine", "settings"} <= set(region) or set(region) - {
            "id",
            "engine",
            "settings",
            "components",
            "extensions",
            "model_parameters",
        }:
            raise ValueError("region requires id, engine and settings")
        identifier = region["id"]
        if (
            not isinstance(identifier, str)
            or not PROFILE_ID.fullmatch(identifier)
            or identifier in regions
        ):
            raise ValueError("invalid or duplicate region id")
        profile = validate_profile(region["engine"], region["settings"])
        if "components" in region:
            profile["components"] = validate_components(
                _mapping(region["components"], "region components")
            )
        if "extensions" in region:
            profile["extensions"] = resolve_extensions(
                _mapping(region["extensions"], "region extensions")
            )
        if "model_parameters" in region:
            if region["engine"] != "playground":
                raise ValueError(
                    "model_parameters is a Playground design-only override"
                )
            available = next(
                item
                for item in cast(dict[str, Any], playground_catalog())["models"]
                if item["name"] == profile["effective"]["neuron_model"]
            )["parameters"]
            overrides = _mapping(region["model_parameters"], "model_parameters")
            if set(overrides) - set(available):
                raise ValueError("unknown neuron model parameters for selected model")
            if any(type(value) not in (int, float) for value in overrides.values()):
                raise ValueError("model parameter values must be numeric")
            _hash(overrides)
            profile["model_parameters"] = {**available, **overrides}
            profile["unresolved"].append(
                "model_parameters: direct runtime override adapter required"
            )
        regions[identifier] = profile
    links = []
    for raw in plan["connections"]:
        edge = _mapping(raw, "connection")
        required = {"source", "target", "rule", "budget", "delay_ticks"}
        if not required <= set(edge) or set(edge) - (required | {"edges"}):
            raise ValueError("connection has missing or unknown properties")
        if edge["source"] not in regions or edge["target"] not in regions:
            raise ValueError("connection refers to unknown region")
        if edge["rule"] not in ("random", "one_to_one", "all_to_all", "explicit"):
            raise ValueError("unknown declarative connection rule")
        if any(
            type(edge[key]) is not int or edge[key] < 1
            for key in ("budget", "delay_ticks")
        ):
            raise ValueError("positive budget and causal tick delay required")
        if edge["rule"] == "explicit":
            entries = edge.get("edges")
            if not isinstance(entries, list) or len(entries) != edge["budget"]:
                raise ValueError("explicit edges must match budget")
            if any(
                not isinstance(pair, list)
                or len(pair) != 2
                or any(type(index) is not int or index < 0 for index in pair)
                for pair in entries
            ):
                raise ValueError("explicit edges require nonnegative integer pairs")
            if len({tuple(pair) for pair in entries}) != len(entries):
                raise ValueError("duplicate explicit edge")
        elif "edges" in edge:
            raise ValueError("explicit edge list is inapplicable to this rule")
        links.append(edge)
    preview_allowed = (
        len(regions) == 1
        and not links
        and not components
        and not extensions
        and all(
            profile["engine"] in {"native_recurrent", "native_hidden"}
            and not profile.get("components")
            and not profile.get("extensions")
            and not profile["unresolved"]
            for profile in regions.values()
        )
    )
    preview_kind = next(iter(regions.values()))["engine"] if preview_allowed else None
    return {
        "schema_version": 1,
        "regions": regions,
        "connections": links,
        "local_preview_allowed": preview_allowed,
        "local_preview_kind": preview_kind,
        "components": components,
        "extensions": extensions,
        "plan_sha256": _hash(
            {
                "regions": regions,
                "connections": links,
                "components": components,
                "extensions": extensions,
            }
        ),
        "status": (
            "VALIDATED_RECURRENT_PREVIEW"
            if preview_kind == "native_recurrent"
            else (
                "VALIDATED_NATIVE_CORE_PREVIEW"
                if preview_kind == "native_hidden"
                else "MIXED_ENGINE_DESIGN_ONLY"
            )
        ),
        "execution_allowed": False,
        "scientific_evidence": False,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--catalog", action="store_true")
    modes.add_argument("--plan", type=Path)
    modes.add_argument("--profile", type=Path)
    args = parser.parse_args()
    if args.catalog:
        result = configuration_catalog()
    elif args.plan:
        result = validate_network_plan(
            json.loads(args.plan.read_text(encoding="utf-8"))
        )
    else:
        raw = json.loads(args.profile.read_text(encoding="utf-8"))
        result = validate_profile(raw["engine"], raw["settings"])
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
