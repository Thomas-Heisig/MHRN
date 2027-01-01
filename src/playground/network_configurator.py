"""Unified, validation-only inventory and network plan contract.

Uses the existing Core and Playground configuration authorities without
launching or changing them. Mixed-region plans are design-only until a real
cross-engine execution adapter is validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
from dataclasses import fields
from pathlib import Path
from typing import Any, get_type_hints

import yaml

from src.config.loader import ConfigDict, DEFAULT_CONFIG, load_config
from src.config.modes import OBSERVABILITY_PROFILES, STATE_MODES
from src.core.neuron_models import MODEL_REGISTRY
from src.playground.models import PlaygroundConfig
from src.playground.service import catalog as playground_catalog
from .fuzzy_lut_config import FuzzyLUTConfig, configuration_schema

ROOT = Path(__file__).resolve().parents[2]
PROFILE_ID = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}\Z")


def _hash(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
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


SELECTORS = {
    "neuron_model": "models", "synapse_model": "synapses",
    "plasticity_rule": "plasticity", "topology": "topologies",
    "stimulus": "stimuli", "readout": "readouts",
}


def configuration_catalog() -> dict[str, Any]:
    """Discover the actual types and registries; no hardware probing or writes."""
    pg = playground_catalog()
    defaults = PlaygroundConfig()
    annotations = get_type_hints(PlaygroundConfig)
    pg_fields = {}
    for field in fields(PlaygroundConfig):
        definition = {"type": str(annotations[field.name]), "default": getattr(defaults, field.name)}
        if field.name in SELECTORS:
            definition["choices"] = pg[SELECTORS[field.name]]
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
            "binary_lut": {
                "authority": "ConfidenceLUT",
                "fields": {
                    "input_bits": {"type": "integer", "minimum": 1, "maximum": 8, "default": 4},
                    "projection": {"type": "integer array or null", "default": None},
                    "on_threshold": {"type": "integer", "default": 130},
                    "off_threshold": {"type": "integer", "default": 125},
                },
                "execution_status": "LOCAL_REFERENCE_ONLY",
            },
            "fuzzy_lut": {
                "authority": "FuzzyLUTConfig.from_mapping",
                "schema": configuration_schema(),
                "execution_status": "LOCAL_REFERENCE_ONLY",
            },
        },
        "network_plan": {
            "regions": {"id": "unique name", "engine": ["core", "playground", "binary_lut", "fuzzy_lut"],
                        "settings": "engine-specific validated object"},
            "connections": {"source": "region id", "target": "region id",
                            "rule": ["random", "one_to_one", "all_to_all", "explicit"],
                            "budget": "positive integer", "delay_ticks": "positive integer",
                            "edges": "explicit pairs of indices when rule=explicit"},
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
        unresolved = [key for key in unresolved
                      if not (key.startswith("topology.input.") and
                              key.replace("topology.input.", "topology_input.", 1) in _flatten(resolved))]
        for section in ("diagnostics", "homeostasis", "self_organization", "eligibility", "storage", "dashboard"):
            if section in settings:
                inactive[section] = "pass-through; subsystem compatibility needs separate check"
    elif engine == "playground":
        known = {item.name for item in fields(PlaygroundConfig)}
        if set(settings) - known:
            raise ValueError(f"unknown Playground settings: {sorted(set(settings) - known)}")
        if "neural_io_input_payload" in settings:
            raise ValueError("raw neural I/O payload must use separate transient input channel")
        instance = PlaygroundConfig.from_mapping(settings)
        resolved = instance.to_dict()
        specs = playground_catalog()
        for field, registry in SELECTORS.items():
            entry = next((item for item in specs[registry] if item["name"] == getattr(instance, field)), None)
            if entry is None:
                raise ValueError(f"unknown {field}")
            if not entry.get("executable", False):
                unresolved.append(f"{field}: catalog-only, no execution adapter")
        if instance.neuron_backend != "cpu":
            unresolved.append("neuron_backend: hardware and parity preflight required")
    elif engine == "binary_lut":
        from .lut_reference import ConfidenceLUT
        if set(settings) - {"input_bits", "projection", "on_threshold", "off_threshold"}:
            raise ValueError("unknown binary LUT settings")
        values = dict(settings)
        if values.get("projection") is not None:
            values["projection"] = tuple(values["projection"])
        instance = ConfidenceLUT(**values)
        resolved = {key: getattr(instance, key) for key in (
            "input_bits", "projection", "on_threshold", "off_threshold"
        )}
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
    if set(plan) != {"regions", "connections"}:
        raise ValueError("network plan requires regions and connections")
    if not isinstance(plan["regions"], list) or not plan["regions"]:
        raise ValueError("at least one region required")
    if not isinstance(plan["connections"], list):
        raise ValueError("connections must be an array")
    regions = {}
    for raw in plan["regions"]:
        region = _mapping(raw, "region")
        if set(region) != {"id", "engine", "settings"}:
            raise ValueError("region requires id, engine and settings")
        identifier = region["id"]
        if not isinstance(identifier, str) or not PROFILE_ID.fullmatch(identifier) or identifier in regions:
            raise ValueError("invalid or duplicate region id")
        regions[identifier] = validate_profile(region["engine"], region["settings"])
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
        if any(type(edge[key]) is not int or edge[key] < 1 for key in ("budget", "delay_ticks")):
            raise ValueError("positive budget and causal tick delay required")
        if edge["rule"] == "explicit":
            entries = edge.get("edges")
            if not isinstance(entries, list) or len(entries) != edge["budget"]:
                raise ValueError("explicit edges must match budget")
            if any(not isinstance(pair, list) or len(pair) != 2 or
                   any(type(index) is not int or index < 0 for index in pair)
                   for pair in entries):
                raise ValueError("explicit edges require nonnegative integer pairs")
            if len({tuple(pair) for pair in entries}) != len(entries):
                raise ValueError("duplicate explicit edge")
        elif "edges" in edge:
            raise ValueError("explicit edge list is inapplicable to this rule")
        links.append(edge)
    return {
        "schema_version": 1, "regions": regions, "connections": links,
        "plan_sha256": _hash({"regions": regions, "connections": links}),
        "status": "MIXED_ENGINE_DESIGN_ONLY", "execution_allowed": False,
        "scientific_evidence": False,
    }
