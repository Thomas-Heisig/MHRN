"""Lossless CPU PAN state-only continuation candidate (not a frozen contract).

This deliberately excludes live membrane dynamics, synapse queues, growth,
CUDA and controller state. A prescribed input schedule owns time and membrane
values. It calls the existing PANRuntime, without duplicating its equations.
"""

from __future__ import annotations

import hashlib
import json
import math
import struct
from dataclasses import asdict, fields
from typing import Any, cast

from src.homeostasis.pan_contract import (
    PAN_CONTRACT_ID,
    PAN_CONTRACT_STATUS,
    PAN_STATE_FIELDS,
    PAN_UPDATE_ORDER,
    PANFormulaParameters,
    validate_pan_state_mapping,
)
from src.playground.pan.runtime import PANRuntime

VERSION = 1
SCHEMA = "mhrn-pan-cpu-state-only-checkpoint-v1"
ORDER = ("feedback_projection", "prescribed_input", *PAN_UPDATE_ORDER, "cursor")
CONFIG_KEYS = (
    "n_neurons",
    "dimensions",
    "seed",
    "dt_ms",
    "closed_loop",
    "coordinates",
    "degree",
    "feedback_gain",
    "health_decay",
    "apoptosis_threshold",
    "feedback_delay",
    "feedback_source",
    "feedback_target",
    "feedback_nonlinearity",
    "feedback_threshold",
    "feedback_saturation",
    "formula_parameters",
)
RUNTIME_KEYS = (
    "feedback_weights",
    "random_target_mask",
    "population_vector",
    "feedback_history",
    "feedback_abs_total",
    "feedback_samples",
    "apoptosis_events",
)
STATE_KEYS = (*PAN_STATE_FIELDS, "v", "pan_threshold")
PACK_KEYS = (
    "schema",
    "version",
    "contract_id",
    "contract_status",
    "update_order",
    "config",
    "config_digest",
    "input_sha256",
    "input_length",
    "tick",
    "cursor",
    "states",
    "runtime",
    "state_digest",
)
MAX_NEURONS = 1024
MAX_INPUT_TICKS = 100_000


def _mapping(value: object, keys: tuple[str, ...], name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a mapping")
    data = cast(dict[str, Any], value)
    if set(data) != set(keys):
        raise ValueError(f"{name} fields do not match exact version")
    return data


def _list(value: object, name: str, length: int | None = None) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list")
    result = cast(list[object], value)
    if length is not None and len(result) != length:
        raise ValueError(f"{name} length mismatch")
    return result


def _float(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} must be finite") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    if isinstance(value, int) and int(result) != value:
        raise ValueError(f"{name} integer cannot be represented exactly as binary64")
    return result


def _integer(value: object, name: str, low: int = 0, high: int = 2**63 - 1) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not low <= value <= high
    ):
        raise ValueError(f"{name} integer out of range")
    return value


def _bool(value: object, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be boolean")
    return value


def _choice(value: object, choices: tuple[str, ...], name: str) -> str:
    if not isinstance(value, str) or value not in choices:
        raise ValueError(f"{name} unknown")
    return value


def _sha(value: object, name: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(c not in "0123456789abcdef" for c in value)
    ):
        raise ValueError(f"{name} must be a SHA-256 digest")
    return value


def _vector(value: object, length: int, name: str) -> list[float]:
    return [_float(x, name) for x in _list(value, name, length)]


def binary64_digest(value: object) -> str:
    """Canonical typed ordered encoding; exact big-endian IEEE754 binary64.

    Objects sort their UTF-8 keys; arrays and all state vectors retain order.
    Length prefixes and type tags avoid ambiguity. Floats retain signed zero.
    """
    digest = hashlib.sha256()

    def length(n: int) -> None:
        digest.update(struct.pack(">Q", n))

    def visit(item: object) -> None:
        if item is None:
            digest.update(b"N")
        elif isinstance(item, bool):
            digest.update(b"T" if item else b"F")
        elif isinstance(item, int):
            digest.update(b"I")
            data = str(item).encode("ascii")
            length(len(data))
            digest.update(data)
        elif isinstance(item, float):
            digest.update(b"D" + struct.pack(">d", _float(item, "digest float")))
        elif isinstance(item, str):
            data = item.encode("utf-8")
            digest.update(b"S")
            length(len(data))
            digest.update(data)
        elif isinstance(item, list):
            values = cast(list[object], item)
            digest.update(b"L")
            length(len(values))
            for child in values:
                visit(child)
        elif isinstance(item, dict):
            mapping = cast(dict[object, object], item)
            if not all(isinstance(k, str) for k in mapping):
                raise ValueError("Non-string digest field")
            typed = cast(dict[str, object], mapping)
            digest.update(b"M")
            length(len(typed))
            for key in sorted(typed, key=lambda x: x.encode("utf-8")):
                visit(key)
                visit(typed[key])
        else:
            raise ValueError("Unsupported digest type")

    visit(value)
    return digest.hexdigest()


def schedule_sha256(schedule: object) -> str:
    """Same exact canonical JSON input binding used by the reviewed pilot."""
    return hashlib.sha256(
        json.dumps(
            schedule,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()


def _config(value: object) -> dict[str, Any]:
    raw = _mapping(value, CONFIG_KEYS, "config")
    n = _integer(raw["n_neurons"], "n_neurons", 1, MAX_NEURONS)
    d = _integer(raw["dimensions"], "dimensions", 5, 32)
    result: dict[str, Any] = {
        "n_neurons": n,
        "dimensions": d,
        "seed": _integer(raw["seed"], "seed"),
        "dt_ms": _float(raw["dt_ms"], "dt_ms"),
        "closed_loop": _bool(raw["closed_loop"], "closed_loop"),
        "coordinates": [
            _vector(x, 5, "coordinates")
            for x in _list(raw["coordinates"], "coordinates", n)
        ],
        "degree": [
            _integer(x, "degree", 0, max(0, n - 1))
            for x in _list(raw["degree"], "degree", n)
        ],
        "feedback_delay": _integer(raw["feedback_delay"], "feedback_delay", 0, 1024),
        "feedback_source": _choice(
            raw["feedback_source"],
            ("population", "layer", "subset", "hypervector"),
            "feedback_source",
        ),
        "feedback_target": _choice(
            raw["feedback_target"], ("all", "layer", "random_subset"), "feedback_target"
        ),
        "feedback_nonlinearity": _choice(
            raw["feedback_nonlinearity"],
            ("linear", "tanh", "sign", "clip"),
            "feedback_nonlinearity",
        ),
    }
    for key in (
        "feedback_gain",
        "health_decay",
        "apoptosis_threshold",
        "feedback_threshold",
        "feedback_saturation",
    ):
        result[key] = _float(raw[key], key)
        if result[key] < 0:
            raise ValueError(f"{key} must be nonnegative")
    if result["dt_ms"] <= 0 or result["apoptosis_threshold"] > 1:
        raise ValueError("Invalid dt or apoptosis threshold")
    formula_keys = tuple(field.name for field in fields(PANFormulaParameters))
    raw_formula = _mapping(
        raw["formula_parameters"], formula_keys, "formula_parameters"
    )
    formula: dict[str, Any] = {
        key: (
            _integer(raw_formula[key], key, 1)
            if key == "neuromodulation_period_ticks"
            else _float(raw_formula[key], key)
        )
        for key in formula_keys
    }
    PANFormulaParameters(**formula)
    result["formula_parameters"] = formula
    return result


def _inputs(schedule: object, n: int, expected_sha: str) -> list[dict[str, Any]]:
    raw = _list(schedule, "input schedule")
    if not 1 <= len(raw) <= MAX_INPUT_TICKS or schedule_sha256(raw) != _sha(
        expected_sha, "input_sha256"
    ):
        raise ValueError("Input schedule length/hash mismatch")
    result: list[dict[str, Any]] = []
    for tick, item in enumerate(raw):
        frame = _mapping(
            item,
            ("tick", "v", "spiked_neurons", "plasticity_active", "intervention"),
            "input frame",
        )
        if _integer(frame["tick"], "input tick") != tick:
            raise ValueError("Input tick order mismatch")
        spikes = [
            _integer(i, "spike id", 0, n - 1)
            for i in _list(frame["spiked_neurons"], "spike ids")
        ]
        if len(set(spikes)) != len(spikes):
            raise ValueError("Duplicate input spike")
        event: dict[str, Any] | None = None
        if frame["intervention"] is not None:
            event_raw = _mapping(
                frame["intervention"],
                ("neuron", "pan_activity_ema", "pan_energy", "pan_health"),
                "intervention",
            )
            event = {
                "neuron": _integer(event_raw["neuron"], "intervention neuron", 0, n - 1)
            }
            for key in ("pan_activity_ema", "pan_energy", "pan_health"):
                event[key] = _float(event_raw[key], key)
                if not 0 <= event[key] <= 1:
                    raise ValueError("Intervention outside unit range")
        result.append(
            {
                "tick": tick,
                "v": _vector(frame["v"], n, "v"),
                "spiked_neurons": spikes,
                "plasticity_active": _bool(
                    frame["plasticity_active"], "plasticity_active"
                ),
                "intervention": event,
            }
        )
    return result


def _state(value: object, n_id: int, d: int) -> dict[str, Any]:
    raw = _mapping(value, STATE_KEYS, "neuron state")
    result: dict[str, Any] = {
        key: _float(raw[key], key)
        for key in STATE_KEYS
        if key not in {"pan_alive", "pan_neuron_id", "pan_x_hd"}
    }
    result["pan_alive"] = _bool(raw["pan_alive"], "pan_alive")
    result["pan_neuron_id"] = _integer(raw["pan_neuron_id"], "pan_neuron_id")
    if result["pan_neuron_id"] != n_id:
        raise ValueError("Neuron state order mismatch")
    result["pan_x_hd"] = _vector(raw["pan_x_hd"], d, "pan_x_hd")
    validate_pan_state_mapping(result, dimensions=d)
    return result


class CPUStateContinuation:
    """Bounded PAN-only adapter. No canonical evidence or experiment runner."""

    def __init__(
        self,
        config: dict[str, Any],
        schedule: list[dict[str, Any]],
        input_sha256: str,
        *,
        initial_v: float = -65.0,
        pan_threshold: float = -50.0,
    ) -> None:
        self.config = _config(config)
        self.input_sha256 = _sha(input_sha256, "input_sha256")
        self._config_digest = binary64_digest(self.config)
        self._input_binding = self.input_sha256
        self._schedule = _inputs(schedule, self.config["n_neurons"], self.input_sha256)
        self._schedule_digest = binary64_digest(self._schedule)
        self.cursor = 0
        self.runtime = self._new_runtime(self.config)
        self.states: list[dict[str, Any]] = [
            {
                "v": _float(initial_v, "initial v"),
                "pan_threshold": _float(pan_threshold, "pan_threshold"),
            }
            for _ in range(self.config["n_neurons"])
        ]
        self.runtime.initialize(self.states)

    @staticmethod
    def _new_runtime(config: dict[str, Any]) -> PANRuntime:
        args = {
            k: v for k, v in config.items() if k not in {"dt_ms", "formula_parameters"}
        }
        runtime = PANRuntime(**args)
        runtime.formula_parameters = PANFormulaParameters(
            **config["formula_parameters"]
        )
        return runtime

    def advance_one(self) -> dict[str, Any]:
        """Exactly one prescribed state-only update, no membrane or synapse simulation."""
        self._check_bindings()
        if self.cursor >= len(self._schedule):
            raise ValueError("Input schedule exhausted")
        frame = self._schedule[self.cursor]
        feedback_vector = self.runtime.feedback_vector()
        feedback_currents = self.runtime.feedback_currents()
        for state, v in zip(self.states, frame["v"], strict=True):
            state["v"] = v
        intervention = frame["intervention"]
        if intervention is not None:
            state = self.states[cast(int, intervention["neuron"])]
            for key in ("pan_activity_ema", "pan_energy", "pan_health"):
                state[key] = intervention[key]
        tick = self.cursor
        self.runtime.update(
            tick=tick,
            dt_ms=self.config["dt_ms"],
            states=self.states,
            spiked_neurons=frame["spiked_neurons"],
            plasticity_active=frame["plasticity_active"],
        )
        self.cursor += 1
        snapshot = self.pack()
        return {
            "tick": tick,
            "input_cursor": self.cursor,
            "input_frame": {
                **frame,
                "v": list(frame["v"]),
                "spiked_neurons": list(frame["spiked_neurons"]),
                "intervention": (
                    dict(intervention) if intervention is not None else None
                ),
            },
            "feedback_vector": feedback_vector,
            "feedback_currents": feedback_currents,
            "state_digest": snapshot["state_digest"],
            "state": snapshot,
            "scientific_evidence": False,
        }

    def _check_bindings(self) -> None:
        if (
            self.input_sha256 != self._input_binding
            or binary64_digest(self._schedule) != self._schedule_digest
        ):
            raise ValueError("Prescribed input mutated")
        current: dict[str, Any] = {}
        for key in CONFIG_KEYS:
            if key == "formula_parameters":
                current[key] = asdict(self.runtime.formula_parameters)
            elif key in {"seed", "dt_ms"}:
                current[key] = self.config[key]
            else:
                current[key] = getattr(self.runtime, key)
        if (
            binary64_digest(_config(current)) != self._config_digest
            or binary64_digest(_config(self.config)) != self._config_digest
        ):
            raise ValueError("Runtime configuration mutated")

    def pack(self) -> dict[str, Any]:
        """Return detached state, preserving all continuation-critical fields."""
        self._check_bindings()
        r = self.runtime
        payload: dict[str, Any] = {
            "schema": SCHEMA,
            "version": VERSION,
            "contract_id": PAN_CONTRACT_ID,
            "contract_status": PAN_CONTRACT_STATUS,
            "update_order": list(ORDER),
            "config": _config(self.config),
            "config_digest": binary64_digest(_config(self.config)),
            "input_sha256": self.input_sha256,
            "input_length": len(self._schedule),
            "tick": self.cursor,
            "cursor": self.cursor,
            "states": [_state(s, i, r.dimensions) for i, s in enumerate(self.states)],
            "runtime": {
                "feedback_weights": [list(x) for x in r.feedback_weights],
                "random_target_mask": list(r.random_target_mask),
                "population_vector": list(r.population_vector),
                "feedback_history": [list(x) for x in r.feedback_history],
                "feedback_abs_total": r.feedback_abs_total,
                "feedback_samples": r.feedback_samples,
                "apoptosis_events": [dict(x) for x in r.apoptosis_events],
            },
        }
        payload["state_digest"] = binary64_digest(payload)
        # Reject malformed internal state too, not only external checkpoint.
        self._validated(
            payload,
            self.input_sha256,
            binary64_digest(self.config),
            len(self._schedule),
        )
        return payload

    @staticmethod
    def _validated(
        payload: object, expected_input: str, expected_config: str, expected_length: int
    ) -> dict[str, Any]:
        raw = _mapping(payload, PACK_KEYS, "checkpoint")
        if (
            raw["schema"] != SCHEMA
            or _integer(raw["version"], "version") != VERSION
            or raw["contract_id"] != PAN_CONTRACT_ID
            or raw["contract_status"] != PAN_CONTRACT_STATUS
            or raw["update_order"] != list(ORDER)
        ):
            raise ValueError("Checkpoint version or contract mismatch")
        config = _config(raw["config"])
        if (
            binary64_digest(config) != _sha(expected_config, "expected config")
            or raw["config_digest"] != expected_config
        ):
            raise ValueError("Configuration digest mismatch")
        if (
            raw["input_sha256"] != _sha(expected_input, "expected input")
            or _integer(raw["input_length"], "input_length", 1, MAX_INPUT_TICKS)
            != expected_length
        ):
            raise ValueError("Input binding mismatch")
        cursor = _integer(raw["cursor"], "cursor", 0, expected_length)
        if _integer(raw["tick"], "tick", 0, expected_length) != cursor:
            raise ValueError("Tick/input cursor mismatch")
        n, d = config["n_neurons"], config["dimensions"]
        states = [
            _state(x, i, d) for i, x in enumerate(_list(raw["states"], "states", n))
        ]
        runtime = _mapping(raw["runtime"], RUNTIME_KEYS, "runtime")
        weights = [
            _vector(x, d, "feedback_weights")
            for x in _list(runtime["feedback_weights"], "feedback_weights", n)
        ]
        mask = [
            _bool(x, "random_target_mask")
            for x in _list(runtime["random_target_mask"], "random_target_mask", n)
        ]
        population = _vector(runtime["population_vector"], d, "population_vector")
        history = [
            _vector(x, d, "feedback_history")
            for x in _list(
                runtime["feedback_history"],
                "feedback_history",
                min(cursor, max(2, config["feedback_delay"] + 2)),
            )
        ]
        if binary64_digest(population) != binary64_digest(
            history[-1] if history else [0.0] * d
        ):
            raise ValueError("Population/history mismatch")
        abs_total = _float(runtime["feedback_abs_total"], "feedback_abs_total")
        samples = _integer(runtime["feedback_samples"], "feedback_samples")
        if (
            abs_total < 0
            or samples != (cursor * n if config["closed_loop"] else 0)
            or (not samples and abs_total != 0)
        ):
            raise ValueError("Feedback counter mismatch")
        event_ids: set[int] = set()
        events: list[dict[str, Any]] = []
        last = (-1, -1)
        for value in _list(runtime["apoptosis_events"], "apoptosis_events"):
            e = _mapping(value, ("tick", "neuron_id", "health"), "apoptosis event")
            tick = _integer(e["tick"], "event tick", 0, max(0, cursor - 1))
            i = _integer(e["neuron_id"], "event neuron", 0, n - 1)
            health = _float(e["health"], "event health")
            if (
                not cursor
                or (tick, i) <= last
                or i in event_ids
                or states[i]["pan_alive"]
                or not 0 <= health <= config["apoptosis_threshold"]
            ):
                raise ValueError("Invalid apoptosis log")
            last = (tick, i)
            event_ids.add(i)
            events.append({"tick": tick, "neuron_id": i, "health": health})
        if event_ids != {i for i, s in enumerate(states) if not s["pan_alive"]}:
            raise ValueError("Apoptosis log/state mismatch")
        normalized = {
            **raw,
            "config": config,
            "states": states,
            "runtime": {
                "feedback_weights": weights,
                "random_target_mask": mask,
                "population_vector": population,
                "feedback_history": history,
                "feedback_abs_total": abs_total,
                "feedback_samples": samples,
                "apoptosis_events": events,
            },
        }
        observed = _sha(normalized.pop("state_digest"), "state_digest")
        if binary64_digest(normalized) != observed:
            raise ValueError("Complete binary64 state digest mismatch")
        normalized["state_digest"] = observed
        return normalized

    def restore(self, checkpoint: object) -> None:
        """Validate all state in detached candidate before replacing any live field."""
        self._check_bindings()
        validated = self._validated(
            checkpoint,
            self.input_sha256,
            binary64_digest(self.config),
            len(self._schedule),
        )
        runtime = self._new_runtime(validated["config"])
        for key in RUNTIME_KEYS:
            setattr(runtime, key, validated["runtime"][key])
        # Only commit after successful validation and fresh construction.
        self.runtime = runtime
        self.states = validated["states"]
        self.cursor = validated["cursor"]
