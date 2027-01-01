"""Optional, bounded V84-style native CPU associative model.

This is an episode-boundary prototype, not a released scientific result.  It
carries learned synaptic weights, not a live network/RNG/eligibility checkpoint.
A probe never attaches a learning engine or supplies a teacher/reward.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal, cast

import yaml

from src.core import NeuralNetwork, Synapse
from src.learning import LearningEngine

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = "configs/learning_experiment.yaml"
CONFIG_SHA256 = "6f6cd457caf6216c286fee47ef03b529a0b496ed2dd53ee96b85d3b51e7b3a1c"
MODEL_TYPE = "mhrn_native_associative"
V84_SOURCE_COMMIT = "cd2f242636b85256c2de35467c7a684fa70f7309"
V84_PROTOCOL_SHA256 = "7b9f08d49c72cebb899da9dea0c9771d05680275ed7b4f94e3e4c77f072206ad"
CHECKPOINT_SCHEMA = "mhrn-associative-episode-checkpoint-v1"
DIMENSIONS = (2, 4, 48, 1, 1)
INPUT_COUNT = 192
OUTPUT_COUNT = 4
WEIGHT_COUNT = INPUT_COUNT * OUTPUT_COUNT
INITIAL_WEIGHT = 0.05
PULSE_CURRENT = 100.0
PROBE_TICKS = 6
TEACHER_TICK = 5
WEIGHT_LAYOUT = "input-major, output-minor: index=input_index*4+output_index"
MAX_JSON_BYTES = 3_000_000
TRAIN_CONDITIONS = ("on", "off", "sham")
TrainingCondition = Literal["on", "off", "sham"]
ProbeStatus = Literal["unique", "silent", "multiple"]


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: object) -> bytes:
    """Canonical JSON encoding for model artifacts and source locks."""
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")


def json_digest(value: object) -> str:
    return _sha(json_bytes(value))


def _read_bounded(path: Path) -> bytes:
    with path.open("rb") as handle:
        raw = handle.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"JSON file exceeds {MAX_JSON_BYTES} bytes")
    return raw


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_object(raw: bytes) -> dict[str, Any]:
    value: object = json.loads(raw, object_pairs_hook=_no_duplicates)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    result = cast(dict[str, Any], value)
    # Reject NaN/Infinity even if they occur in unrelated metadata.
    json_bytes(result)
    return result


def _digest_string(value: object, label: str, length: int = 64) -> str:
    if (
        not isinstance(value, str)
        or len(value) != length
        or any(c not in "0123456789abcdef" for c in value)
    ):
        raise ValueError(f"{label} must be a lowercase hexadecimal digest")
    return value


def _bounded_int(value: object, label: str, upper: int, lower: int = 0) -> int:
    if (
        not isinstance(value, int)
        or isinstance(value, bool)
        or not lower <= value <= upper
    ):
        raise ValueError(f"{label} must be an integer in [{lower}, {upper}]")
    return value


def encode_mask(indices: Iterable[int], *, allow_empty: bool = True) -> tuple[int, ...]:
    """Validate sparse binary input indices, without learning or class lookup."""
    result: set[int] = set()
    for index in indices:
        index = _bounded_int(index, "Input index", INPUT_COUNT - 1)
        if index in result:
            raise ValueError("Duplicate input index")
        result.add(index)
    if not allow_empty and not result:
        raise ValueError("Training requires at least one active input")
    return tuple(sorted(result))


def _weights(value: object) -> tuple[float, ...]:
    if not isinstance(value, (tuple, list)):
        raise ValueError(f"Expected {WEIGHT_COUNT} synaptic weights")
    sequence = cast(tuple[object, ...] | list[object], value)
    if len(sequence) != WEIGHT_COUNT:
        raise ValueError(f"Expected {WEIGHT_COUNT} synaptic weights")
    result: list[float] = []
    for weight in sequence:
        if (
            not isinstance(weight, (int, float))
            or isinstance(weight, bool)
            or type(weight) not in (int, float)
        ):
            raise ValueError("Weights must be numeric, not booleans")
        # Range-check before converting to float (very large integers cannot
        # overflow the conversion).
        if not 0.0 <= weight <= 1.0:
            raise ValueError("Weights must be finite and in [0, 1]")
        number = float(weight)
        if not math.isfinite(number):
            raise ValueError("Weights must be finite and in [0, 1]")
        result.append(number)
    return tuple(result)


def _mapping(value: object) -> tuple[int, ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError("Class mapping must contain four output indices")
    sequence = cast(list[object] | tuple[object, ...], value)
    if len(sequence) != OUTPUT_COUNT:
        raise ValueError("Class mapping must contain four output indices")
    result = tuple(_bounded_int(i, "Output index", OUTPUT_COUNT - 1) for i in sequence)
    if set(result) != set(range(OUTPUT_COUNT)):
        raise ValueError("Class mapping must be a permutation of output indices")
    return result


def _fixed_config() -> dict[str, Any]:
    raw = (ROOT / CONFIG_PATH).read_bytes()
    if _sha(raw) != CONFIG_SHA256:
        raise ValueError("V84 learning configuration differs from its fixed source")
    config = cast(dict[str, Any], yaml.safe_load(raw))
    config.update(dimensions=list(DIMENSIONS), initial_neurons=0)
    config["network"]["weight_max"] = 1.0
    return config


def _source_identity() -> str:
    """Fingerprint actual Python source bytes and the fixed input configuration.

    Git HEAD is insufficient for a dirty checkout or source archive.  All source
    Python files participate so code changes fail closed, even outside the core.
    """
    sources = {
        file.relative_to(ROOT).as_posix(): _sha(file.read_bytes())
        for file in sorted((ROOT / "src").rglob("*.py"))
    }
    sources[CONFIG_PATH] = _sha((ROOT / CONFIG_PATH).read_bytes())
    # Schema and model behavior are part of the executable fingerprint.
    if "src/research/associative_model.py" not in sources:
        raise ValueError("Prototype requires the checked source tree")
    return json_digest(sources)


@dataclass(frozen=True, slots=True)
class ProbeResult:
    status: ProbeStatus
    predicted_output: int | None
    predicted_class: int | None
    output_indices: tuple[int, ...]
    # One row per native core step; repeated spikes of one output remain unique.
    output_spikes_by_tick: tuple[tuple[int, ...], ...]
    steps: int
    weights_sha256: str


@dataclass(frozen=True, slots=True)
class TrainingReceipt:
    """Teaching diagnostics, never an inference score."""

    condition: TrainingCondition
    teacher_class: int
    teacher_output: int
    steps: int
    reward_weight_updates: int
    changed_weights: int
    before_sha256: str
    after_sha256: str


@dataclass(frozen=True, slots=True)
class ModelState:
    training_seed: int
    class_to_output: tuple[int, ...]
    weights: tuple[float, ...]
    training_episodes_since_creation: int = 0
    reward_weight_updates_since_creation: int = 0


def _new_native(
    seed: int, weights: tuple[float, ...], condition: TrainingCondition | None
) -> tuple[NeuralNetwork, list[int], list[int], list[Synapse], dict[str, Any]]:
    config = _fixed_config()
    if condition == "off":
        config["eligibility"]["enabled"] = False
        config["reward"]["enabled"] = False
    network = NeuralNetwork(config, random.Random(seed))
    inputs = [
        network.add_neuron((0, group, index, 0, 0))
        for group in range(OUTPUT_COUNT)
        for index in range(48)
    ]
    outputs = [network.add_neuron((1, index, 0, 0, 0)) for index in range(OUTPUT_COUNT)]
    links: list[Synapse] = []
    for source in inputs:
        for target in outputs:
            if not network.connect(source, target, weights[len(links)], 1):
                raise RuntimeError("Native edge construction failed")
            links.append(network.synapses[source][-1])
    if tuple(link.weight for link in links) != weights:
        raise RuntimeError("Native edge construction altered model weights")
    network.input_cells = set(inputs)
    network.output_cells = set(outputs)
    return network, inputs, outputs, links, config


def _episode(
    state: ModelState,
    mask: tuple[int, ...],
    teacher_output: int | None = None,
    condition: TrainingCondition | None = None,
) -> tuple[tuple[float, ...], tuple[tuple[int, ...], ...], int]:
    """One fresh dynamical state; carry only native synaptic weights."""
    if (teacher_output is None) != (condition is None):
        raise ValueError("Teaching condition and target must occur together")
    network, inputs, outputs, links, config = _new_native(
        state.training_seed, state.weights, condition
    )
    learning: LearningEngine | None = None
    if teacher_output is not None:
        learning = LearningEngine(network, config)
        learning.attach()
    active_inputs = {inputs[index] for index in mask}
    rows: list[tuple[int, ...]] = []
    updates = 0
    try:
        network.inject_current_batch({cell: PULSE_CURRENT for cell in active_inputs})
        for tick in range(PROBE_TICKS):
            if teacher_output is not None and tick == TEACHER_TICK:
                network.inject_current(outputs[teacher_output], PULSE_CURRENT)
            result = network.step()
            spikes = set(result.spike_ids)
            if result.tick != tick:
                raise RuntimeError("Native tick mismatch")
            if tick == 0 and not active_inputs <= spikes:
                raise RuntimeError("Not all active input pulses spiked")
            if (
                teacher_output is not None
                and tick == TEACHER_TICK
                and outputs[teacher_output] not in spikes
            ):
                raise RuntimeError("Native teacher pulse did not spike")
            rows.append(tuple(i for i, cell in enumerate(outputs) if cell in spikes))
        if learning is not None:
            if condition == "sham":
                learning.reset_state()
            learning.set_reward(1.0, TEACHER_TICK)
            updates = learning.stats.reward_weight_updates
    finally:
        if learning is not None:
            learning.detach()

    weights = _weights([link.weight for link in links])
    if condition in (None, "off", "sham") and (weights != state.weights or updates):
        raise RuntimeError("Frozen/control episode mutated synaptic weights")
    return weights, tuple(rows), updates


def _prediction(
    rows: tuple[tuple[int, ...], ...], mapping: tuple[int, ...], weights_sha256: str
) -> ProbeResult:
    indices = tuple(sorted({index for row in rows for index in row}))
    status: ProbeStatus = (
        "unique" if len(indices) == 1 else "multiple" if indices else "silent"
    )
    prediction = indices[0] if status == "unique" else None
    return ProbeResult(
        status,
        prediction,
        mapping.index(prediction) if prediction is not None else None,
        indices,
        rows,
        len(rows),
        weights_sha256,
    )


class NativeAssociativeModel:
    """Reusable functional blocks, opt-in and separate from the active runtime."""

    def __init__(
        self,
        *,
        seed: int = 840001,
        class_to_output: Iterable[int] = range(OUTPUT_COUNT),
        competition: str = "none",
    ) -> None:
        if competition != "none":
            # Core stores nonnegative weights and delivers their raw amplitudes.
            # FAST_SPIKING is not an implemented signed inhibitory transmission.
            raise NotImplementedError(
                "Native inhibitory competition is not implemented"
            )
        self._source_sha256 = _source_identity()
        _fixed_config()
        self._state = ModelState(
            _bounded_int(seed, "Seed", 2**63 - 1),
            _mapping(tuple(class_to_output)),
            (INITIAL_WEIGHT,) * WEIGHT_COUNT,
        )
        self._provenance: dict[str, Any] = {"origin": "untrained_initial_weights"}

    @property
    def state(self) -> ModelState:
        return self._state

    def train(
        self,
        mask: Iterable[int],
        teacher_class: int,
        *,
        condition: TrainingCondition = "on",
    ) -> TrainingReceipt:
        """One fully observed supervised native reward-modulated episode."""
        encoded = encode_mask(mask, allow_empty=False)
        teacher_class = _bounded_int(teacher_class, "Teacher class", OUTPUT_COUNT - 1)
        if condition not in TRAIN_CONDITIONS:
            raise ValueError("Unknown training condition")
        before = self._state
        target = before.class_to_output[teacher_class]
        weights, _, updates = _episode(before, encoded, target, condition)
        receipt = TrainingReceipt(
            condition,
            teacher_class,
            target,
            PROBE_TICKS,
            updates,
            sum(old != new for old, new in zip(before.weights, weights, strict=True)),
            json_digest(before.weights),
            json_digest(weights),
        )
        self._state = ModelState(
            before.training_seed,
            before.class_to_output,
            weights,
            before.training_episodes_since_creation + 1,
            before.reward_weight_updates_since_creation + updates,
        )
        return receipt

    def predict(self, mask: Iterable[int]) -> ProbeResult:
        """No teacher, reward, lookup, argmax, or learning on the probe."""
        encoded = encode_mask(mask)
        before = self._state
        weights, rows, updates = _episode(before, encoded)
        if updates or weights != before.weights or self._state != before:
            raise RuntimeError("Inference changed persistent model state")
        return _prediction(rows, before.class_to_output, json_digest(before.weights))

    def _payload(self) -> dict[str, Any]:
        return {
            "schema": CHECKPOINT_SCHEMA,
            "model_type": MODEL_TYPE,
            "scientific_evidence": False,
            "source_sha256": self._source_sha256,
            "config_sha256": CONFIG_SHA256,
            "dimensions": DIMENSIONS,
            "weight_layout": WEIGHT_LAYOUT,
            "competition": "none_native_inhibition_unavailable",
            "state": asdict(self._state),
            "weights_sha256": json_digest(self._state.weights),
            "provenance": _parse_object(json_bytes(self._provenance)),
        }

    def inspect(self) -> dict[str, Any]:
        """Actual model diagnostics, not accuracy or external peer review."""
        payload = self._payload()
        payload.pop("state")
        return {
            **payload,
            "training_seed": self._state.training_seed,
            "class_to_output": self._state.class_to_output,
            "input_count": INPUT_COUNT,
            "output_count": OUTPUT_COUNT,
            "weight_count": WEIGHT_COUNT,
            "weight_min": min(self._state.weights),
            "weight_max": max(self._state.weights),
            "changed_from_initial_weights": sum(
                value != INITIAL_WEIGHT for value in self._state.weights
            ),
            "training_episodes_since_creation": self._state.training_episodes_since_creation,
            "reward_weight_updates_since_creation": self._state.reward_weight_updates_since_creation,
        }

    def save(self, path: Path) -> str:
        """Never overwrite a prior artifact; persist only episode-boundary state."""
        if _source_identity() != self._source_sha256:
            raise ValueError("The source changed since the model was created or loaded")
        payload = self._payload()
        digest = json_digest(payload)
        raw = json_bytes({"payload": payload, "payload_sha256": digest}) + b"\n"
        with path.open("xb") as handle:
            handle.write(raw)
        return _sha(raw)

    @classmethod
    def load(cls, path: Path) -> NativeAssociativeModel:
        envelope = _parse_object(_read_bounded(path))
        raw_payload: object = envelope.get("payload")
        if not isinstance(raw_payload, dict):
            raise ValueError("Checkpoint payload checksum mismatch")
        payload = cast(dict[str, Any], raw_payload)
        if json_digest(payload) != _digest_string(
            envelope.get("payload_sha256"), "Checkpoint payload SHA-256"
        ):
            raise ValueError("Checkpoint payload checksum mismatch")
        if (
            payload.get("schema") != CHECKPOINT_SCHEMA
            or payload.get("model_type") != MODEL_TYPE
            or payload.get("scientific_evidence") is not False
            or payload.get("config_sha256") != CONFIG_SHA256
            or payload.get("dimensions") != list(DIMENSIONS)
            or payload.get("weight_layout") != WEIGHT_LAYOUT
            or payload.get("competition") != "none_native_inhibition_unavailable"
        ):
            raise ValueError("Unsupported or incompatible checkpoint schema")
        raw_state: object = payload.get("state")
        if not isinstance(raw_state, dict):
            raise ValueError("Missing checkpoint state")
        state = cast(dict[str, Any], raw_state)
        model = cls(
            seed=_bounded_int(state.get("training_seed"), "Seed", 2**63 - 1),
            class_to_output=_mapping(state.get("class_to_output")),
        )
        if model._source_sha256 != payload.get("source_sha256"):
            raise ValueError("Checkpoint source identity differs from running source")
        weights = _weights(state.get("weights"))
        if json_digest(weights) != _digest_string(
            payload.get("weights_sha256"), "Weights SHA-256"
        ):
            raise ValueError("Weights checksum mismatch")
        model._state = ModelState(
            model.state.training_seed,
            model.state.class_to_output,
            weights,
            _bounded_int(
                state.get("training_episodes_since_creation"),
                "Training count",
                2**63 - 1,
            ),
            _bounded_int(
                state.get("reward_weight_updates_since_creation"),
                "Reward updates",
                2**63 - 1,
            ),
        )
        provenance = payload.get("provenance")
        if not isinstance(provenance, dict):
            raise ValueError("Invalid provenance")
        model._provenance = cast(dict[str, Any], provenance)
        return model

    @classmethod
    def import_v84(
        cls, path: Path, source_lock: Path, *, artifact_sha256: str
    ) -> NativeAssociativeModel:
        """Import the operator's schema-1 V84 export only on byte-matched source.

        The operator's externally recorded artifact SHA-256 is mandatory.  This
        does not independently establish provenance or scientific evidence.
        """
        raw = _read_bounded(path)
        if _sha(raw) != _digest_string(artifact_sha256, "Expected artifact SHA-256"):
            raise ValueError("V84 artifact checksum mismatch")
        export = _parse_object(raw)
        fixed = {
            "schema_version": 1,
            "model_type": MODEL_TYPE,
            "dimensions": list(DIMENSIONS),
            "input_count": INPUT_COUNT,
            "output_count": OUTPUT_COUNT,
            "weight_layout": WEIGHT_LAYOUT,
            "initial_weight": INITIAL_WEIGHT,
            "weight_min": 0.0,
            "weight_max": 1.0,
            "delay_ticks": 1,
            "input_pulse_current": PULSE_CURRENT,
            "input_pulse_tick": 0,
            "probe_ticks": PROBE_TICKS,
            "teacher_tick_for_training_only": TEACHER_TICK,
            "config_sha256": CONFIG_SHA256,
        }
        if any(export.get(k) != v for k, v in fixed.items()):
            raise ValueError("V84 export does not match the fixed model contract")
        source_commit = _digest_string(export.get("source_commit"), "Source commit", 40)
        protocol_sha = _digest_string(export.get("protocol_sha256"), "Protocol SHA-256")
        if source_commit != V84_SOURCE_COMMIT or protocol_sha != V84_PROTOCOL_SHA256:
            raise ValueError("V84 export source/protocol is not the fixed version")
        shared_inputs = _bounded_int(
            export.get("shared_active_inputs"), "Shared active inputs", 48
        )
        training_count = _bounded_int(
            export.get("training_presentations_per_class"), "Training presentations", 24
        )
        if shared_inputs not in (0, 12, 24) or training_count != 24:
            raise ValueError("V84 export training dose/overlap does not match protocol")
        raw_patterns: object = export.get("training_patterns")
        if not isinstance(raw_patterns, list):
            raise ValueError("V84 export must identify its four training patterns")
        patterns = cast(list[object], raw_patterns)
        if len(patterns) != OUTPUT_COUNT:
            raise ValueError("V84 export must identify its four training patterns")
        encoded: list[tuple[int, ...]] = []
        for pattern in patterns:
            if not isinstance(pattern, list):
                raise ValueError("V84 export must identify its four training patterns")
            encoded.append(encode_mask(cast(list[int], pattern), allow_empty=False))
        if any(len(pattern) != 48 for pattern in encoded) or any(
            len(set(a) & set(b)) != shared_inputs
            for i, a in enumerate(encoded)
            for b in encoded[:i]
        ):
            raise ValueError("V84 training pattern size/overlap mismatch")
        # Exact byte identities are stronger than merely trusting a commit label.
        lock = _parse_object(_read_bounded(source_lock))
        if json_digest(lock) != _digest_string(
            export.get("source_lock_sha256"), "Source lock SHA-256"
        ):
            raise ValueError("Source lock checksum mismatch")
        required = {
            p.relative_to(ROOT).as_posix()
            for folder in ("src/core", "src/learning")
            for p in (ROOT / folder).rglob("*.py")
        }
        required.add(CONFIG_PATH)
        if not required <= lock.keys():
            raise ValueError("Source lock does not cover the native core/learning code")
        for relative, expected in lock.items():
            file = ROOT / relative
            if (
                not relative
                or "\\" in relative
                or Path(relative).is_absolute()
                or Path(relative).as_posix() != relative
                or ".." in Path(relative).parts
                or not file.resolve().is_relative_to(ROOT)
                or not file.is_file()
                or _sha(file.read_bytes())
                != _digest_string(expected, "Source file SHA-256")
            ):
                raise ValueError(f"V84 source-lock mismatch: {relative}")
        weights = _weights(export.get("weights"))
        if json_digest(weights) != _digest_string(
            export.get("weights_sha256"), "V84 weights SHA-256"
        ):
            raise ValueError("V84 weights checksum mismatch")
        model = cls(
            seed=_bounded_int(export.get("training_seed"), "V84 seed", 840012, 840001),
            class_to_output=_mapping(export.get("class_to_output")),
        )
        model._state = ModelState(
            model.state.training_seed, model.state.class_to_output, weights
        )
        model._provenance = {
            "origin": "operator_supplied_v84_schema_1",
            "artifact_sha256": artifact_sha256,
            "original_source_commit": source_commit,
            "original_source_lock_sha256": json_digest(lock),
            "original_protocol_sha256": protocol_sha,
            "original_model_id": str(export.get("model_id", "")),
            "training_presentations_per_class": training_count,
            "shared_active_inputs": shared_inputs,
            "note": "Original reward update totals are not inferred.",
        }
        return model
