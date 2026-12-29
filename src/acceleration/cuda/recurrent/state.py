"""Serialization helpers for the bounded recurrent backend."""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, fields, replace

from src.runtime.backend import BackendState
from src.runtime.topology_identity import TOPOLOGY_IDENTITY_VERSION

from ..plasticity.reference import SynapseConfig
from .backend import RecurrentInputs, _bounded_number, validate_recurrent_inputs


def stable_digest(value: object) -> str:
    encoded = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def canonical_int(value: object, *, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field} must be an integer")
    return value


def validate_checkpoint(
    state: BackendState, backend_version: str
) -> tuple[Mapping[str, object], int]:
    """Validate integrity and continuation bounds before mutating a backend."""
    payload = dict(state.payload)
    if stable_digest(payload) != state.state_digest:
        raise ValueError("checkpoint digest mismatch")
    if payload.get("backend") != backend_version:
        raise ValueError("checkpoint backend version mismatch")
    tick = canonical_int(state.tick, field="checkpoint tick")
    payload_tick = canonical_int(payload.get("tick"), field="checkpoint payload tick")
    if tick != payload_tick:
        raise ValueError("checkpoint tick mismatch")
    raw_config = payload.get("config")
    raw_seed = payload.get("seed")
    if not isinstance(raw_config, Mapping) or type(raw_seed) is not int:
        raise ValueError("checkpoint is missing canonical config/seed")
    limit = canonical_int(raw_config.get("ticks"), field="checkpoint ticks")
    if not 0 <= tick <= limit:
        raise ValueError("checkpoint tick exceeds configured limit")
    return raw_config, raw_seed


def canonical_float(value: object, *, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be numeric")
    try:
        return float(value)
    except OverflowError as exc:
        raise ValueError(f"{field} is outside the numeric range") from exc


def canonical_bool(value: object, *, field: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{field} must be a boolean")
    return value


def recurrent_inputs_to_mapping(inputs: RecurrentInputs) -> dict[str, object]:
    result: dict[str, object] = {
        "n_neurons": inputs.n_neurons,
        "ticks": inputs.ticks,
        "offsets": list(inputs.offsets),
        "sources": list(inputs.sources),
        "delays": list(inputs.delays),
        "weights": list(inputs.weights),
        "external": list(inputs.external),
        "voltage": list(inputs.voltage),
        "adaptation": list(inputs.adaptation),
        "model": inputs.model,
        "dt_ms": inputs.dt_ms,
        "rewards": list(inputs.rewards),
    }
    if inputs.synapses is None:
        result["synapses"] = None
    else:
        synapses = asdict(inputs.synapses)
        if inputs.synapses.rule_version is None:
            del synapses["rule_version"]
        result["synapses"] = synapses
    if inputs.neuron_ids is not None:
        result["neuron_ids"] = list(inputs.neuron_ids)
    if inputs.edge_ids is not None:
        result["edge_ids"] = list(inputs.edge_ids)
    if inputs.neuron_ids is not None and inputs.edge_ids is not None:
        result["topology_identity_version"] = TOPOLOGY_IDENTITY_VERSION
    return result


def _tuple_int(values: object, *, field: str) -> tuple[int, ...]:
    if not isinstance(values, (list, tuple)):
        raise ValueError(f"{field} must be a list/tuple")
    return tuple(
        canonical_int(value, field=f"{field}[{index}]")
        for index, value in enumerate(values)
    )


def _tuple_float(values: object, *, field: str) -> tuple[float, ...]:
    if not isinstance(values, (list, tuple)):
        raise ValueError(f"{field} must be a list/tuple")
    return tuple(
        canonical_float(value, field=f"{field}[{index}]")
        for index, value in enumerate(values)
    )


def recurrent_inputs_from_mapping(
    config: Mapping[str, object],
    *,
    seed: int,
) -> RecurrentInputs:
    if type(seed) is not int or not 0 <= seed <= 0xFFFFFFFF:
        raise ValueError("seed must be uint32")
    identity_fields = {"neuron_ids", "edge_ids", "topology_identity_version"}
    present_identity_fields = identity_fields.intersection(config)
    if present_identity_fields and present_identity_fields != identity_fields:
        raise ValueError(
            "topology identity version, neuron_ids and edge_ids are required together"
        )
    if present_identity_fields and (
        type(config["topology_identity_version"]) is not int
        or config["topology_identity_version"] != TOPOLOGY_IDENTITY_VERSION
    ):
        raise ValueError("unsupported topology identity version")
    raw_synapses = config.get("synapses")
    synapses: SynapseConfig | None = None
    if raw_synapses is not None:
        if not isinstance(raw_synapses, Mapping):
            raise ValueError("synapses must be a mapping or null")
        allowed_fields = {item.name for item in fields(SynapseConfig)}
        unknown_fields = [key for key in raw_synapses if key not in allowed_fields]
        if unknown_fields:
            raise ValueError(f"synapses contains unknown fields: {unknown_fields!r}")
        supplied_seed = canonical_int(
            raw_synapses.get("seed", seed), field="synapses.seed"
        )
        if supplied_seed != seed:
            raise ValueError("backend seed must match synapse seed")
        raw_rule_version = raw_synapses.get("rule_version")
        if "rule_version" in raw_synapses and not isinstance(raw_rule_version, str):
            raise ValueError("synapses.rule_version must be a string")
        synapses = SynapseConfig(
            stdp=canonical_bool(raw_synapses.get("stdp", True), field="synapses.stdp"),
            stp=canonical_bool(raw_synapses.get("stp", True), field="synapses.stp"),
            reward_modulated=canonical_bool(
                raw_synapses.get("reward_modulated", True),
                field="synapses.reward_modulated",
            ),
            seed=seed,
            rule_version=raw_rule_version,
            learning_rate=canonical_float(
                raw_synapses.get("learning_rate", 0.2),
                field="synapses.learning_rate",
            ),
            weight_decay=canonical_float(
                raw_synapses.get("weight_decay", 0.001),
                field="synapses.weight_decay",
            ),
            weight_max=canonical_float(
                raw_synapses.get("weight_max", 20.0),
                field="synapses.weight_max",
            ),
            eligibility_tau=canonical_float(
                raw_synapses.get("eligibility_tau", 100.0),
                field="synapses.eligibility_tau",
            ),
            credit_window=canonical_int(
                raw_synapses.get("credit_window", 64),
                field="synapses.credit_window",
            ),
            td_lambda=canonical_float(
                raw_synapses.get("td_lambda", 0.9),
                field="synapses.td_lambda",
            ),
            gamma=canonical_float(
                raw_synapses.get("gamma", 0.99),
                field="synapses.gamma",
            ),
        )
    try:
        inputs = RecurrentInputs(
            n_neurons=canonical_int(config["n_neurons"], field="n_neurons"),
            ticks=canonical_int(config["ticks"], field="ticks"),
            offsets=_tuple_int(config["offsets"], field="offsets"),
            sources=_tuple_int(config["sources"], field="sources"),
            delays=_tuple_int(config["delays"], field="delays"),
            weights=_tuple_float(config["weights"], field="weights"),
            external=_tuple_float(config["external"], field="external"),
            voltage=_tuple_float(config["voltage"], field="voltage"),
            adaptation=_tuple_float(config["adaptation"], field="adaptation"),
            model=str(config.get("model", "lif")),
            dt_ms=canonical_float(config.get("dt_ms", 1.0), field="dt_ms"),
            synapses=synapses,
            rewards=_tuple_float(config.get("rewards", ()), field="rewards"),
            neuron_ids=(
                _tuple_int(config["neuron_ids"], field="neuron_ids")
                if "neuron_ids" in config
                else None
            ),
            edge_ids=(
                _tuple_int(config["edge_ids"], field="edge_ids")
                if "edge_ids" in config
                else None
            ),
        )
    except KeyError as exc:
        raise ValueError(f"missing recurrent config field: {exc.args[0]}") from exc
    validate_recurrent_inputs(inputs)
    return inputs


def set_external_tick_config(
    config: dict[str, object],
    *,
    tick: int,
    currents: Sequence[float],
) -> None:
    """Replace exactly one external-current row in a canonical replay config."""

    n = canonical_int(config.get("n_neurons"), field="n_neurons")
    ticks = canonical_int(config.get("ticks"), field="ticks")
    if type(tick) is not int or not 0 <= tick < ticks:
        raise ValueError("tick is outside configured replay range")
    if len(currents) != n:
        raise ValueError("external-current row must match n_neurons")
    raw_external = config.get("external")
    if not isinstance(raw_external, (list, tuple)):
        raise ValueError("external must be a list/tuple")
    if len(raw_external) != n * ticks:
        raise ValueError("external has invalid configured shape")
    external = [
        canonical_float(value, field=f"external[{index}]")
        for index, value in enumerate(raw_external)
    ]
    row = [
        canonical_float(value, field=f"currents[{index}]")
        for index, value in enumerate(currents)
    ]
    if any(not _bounded_number(value) for value in row):
        raise ValueError("currents must be finite and in the recurrent numeric range")
    start = tick * n
    external[start : start + n] = row
    config["external"] = external


def get_reward_tick_config(config: Mapping[str, object], *, tick: int) -> float:
    """Read one reward from a reward-modulated bounded replay config."""
    ticks = canonical_int(config.get("ticks"), field="ticks")
    if type(tick) is not int or not 0 <= tick < ticks:
        raise ValueError("reward tick is outside configured replay range")
    synapses = config.get("synapses")
    if (
        not isinstance(synapses, Mapping)
        or synapses.get("reward_modulated") is not True
    ):
        raise ValueError("live reward requires reward-modulated plasticity")
    raw_rewards = config.get("rewards")
    if not isinstance(raw_rewards, (list, tuple)) or len(raw_rewards) != ticks:
        raise ValueError("rewards have invalid configured shape")
    value = canonical_float(raw_rewards[tick], field="reward")
    if not _bounded_number(value):
        raise ValueError("reward must be finite and in the recurrent numeric range")
    return value


def set_reward_tick_config(
    config: dict[str, object], *, tick: int, reward: float
) -> None:
    """Replace one reward in a reward-modulated bounded replay config."""
    get_reward_tick_config(config, tick=tick)
    raw_rewards = config["rewards"]
    if not isinstance(raw_rewards, (list, tuple)):
        raise ValueError("rewards have invalid configured shape")
    value = canonical_float(reward, field="reward")
    if not _bounded_number(value):
        raise ValueError("reward must be finite and in the recurrent numeric range")
    rewards = [
        canonical_float(item, field=f"rewards[{index}]")
        for index, item in enumerate(raw_rewards)
    ]
    rewards[tick] = value
    config["rewards"] = rewards


def set_live_tick_config(
    config: dict[str, object],
    *,
    tick: int,
    currents: Sequence[float],
    reward: float,
) -> None:
    """Validate both live inputs before changing the replay configuration."""
    updated = dict(config)
    set_external_tick_config(updated, tick=tick, currents=currents)
    set_reward_tick_config(updated, tick=tick, reward=reward)
    config["external"] = updated["external"]
    config["rewards"] = updated["rewards"]


def prefix_inputs(inputs: RecurrentInputs, ticks: int) -> RecurrentInputs:
    if not 1 <= ticks <= inputs.ticks:
        raise ValueError("prefix ticks outside configured range")
    n = inputs.n_neurons
    return replace(
        inputs,
        ticks=ticks,
        external=inputs.external[: ticks * n],
        rewards=inputs.rewards[:ticks] if inputs.synapses is not None else (),
    )


def validate_recurrent_outputs(
    outputs: Mapping[str, object], *, n_neurons: int, ticks: int
) -> None:
    """Validate the complete replay prefix before advancing its cursor."""
    for field in ("voltage", "adaptation", "spikes"):
        values = outputs.get(field)
        if not isinstance(values, list) or len(values) != n_neurons * ticks:
            raise ValueError(f"{field} output has invalid shape")
        for value in values:
            if field == "spikes":
                if canonical_int(value, field="spike output") not in (0, 1):
                    raise ValueError("recurrent spike output must contain only 0 or 1")
            elif not math.isfinite(canonical_float(value, field=f"{field} output")):
                raise ValueError("recurrent output must contain only finite state")


def step_payload(
    outputs: Mapping[str, object],
    *,
    tick: int,
    n_neurons: int,
) -> dict[str, object]:
    start, stop = tick * n_neurons, (tick + 1) * n_neurons
    voltage_raw = outputs.get("voltage")
    adaptation_raw = outputs.get("adaptation")
    spikes_raw = outputs.get("spikes")
    if not isinstance(voltage_raw, list):
        raise ValueError("voltage output must be a list")
    if not isinstance(adaptation_raw, list):
        raise ValueError("adaptation output must be a list")
    if not isinstance(spikes_raw, list):
        raise ValueError("spikes output must be a list")
    return {
        "tick": tick,
        "voltage": [
            canonical_float(value, field="voltage output")
            for value in voltage_raw[start:stop]
        ],
        "adaptation": [
            canonical_float(value, field="adaptation output")
            for value in adaptation_raw[start:stop]
        ],
        "spikes": [
            canonical_int(value, field="spike output")
            for value in spikes_raw[start:stop]
        ],
    }


def logical_spike_ids(
    spikes: Sequence[object], config: Mapping[str, object]
) -> tuple[int, ...]:
    """Map dense output positions to explicitly supplied logical neuron IDs."""

    raw_ids = config.get("neuron_ids")
    if raw_ids is None:
        return tuple(index for index, value in enumerate(spikes) if value == 1)
    ids = _tuple_int(raw_ids, field="neuron_ids")
    if len(ids) != len(spikes):
        raise ValueError("neuron_ids must match the spike output shape")
    return tuple(sorted(ids[index] for index, value in enumerate(spikes) if value == 1))


def neuron_ids_in_dense_order(config: Mapping[str, object]) -> tuple[int, ...]:
    """Return logical neuron IDs without sorting away their dense positions."""
    count = canonical_int(config.get("n_neurons"), field="n_neurons")
    raw_ids = config.get("neuron_ids")
    ids = (
        tuple(range(count))
        if raw_ids is None
        else _tuple_int(raw_ids, field="neuron_ids")
    )
    if len(ids) != count or len(set(ids)) != count:
        raise ValueError("neuron_ids must uniquely match the dense neuron shape")
    return ids
