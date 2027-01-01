"""Bounded local CPU execution of an explicit recurrent configuration.

This adapter executes the existing Wave-4 reference backend, not a new simulator.
It is an engineering preview, not a scientific run, mixed-engine runtime, or a
claim that the draft plasticity semantics match the general native Core.
"""

from __future__ import annotations

from dataclasses import asdict, fields
from hashlib import sha256
from pathlib import Path
from typing import Any, cast

from src.acceleration.cuda.plasticity.contracts import REFERENCE_PLASTICITY_RULE_VERSION
from src.acceleration.cuda.plasticity.reference import SynapseConfig
from src.acceleration.cuda.recurrent import (
    SUPPORTED_MODELS,
    CPUReferenceBackend,
    RecurrentInputs,
    cpu_recurrent_reference,
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
)
from src.acceleration.cuda.recurrent.config import cuda_reference_model_profile
from src.acceleration.cuda.recurrent.state import (
    stable_digest,
    validate_recurrent_outputs,
)

MAX_NEURONS = 32
MAX_TICKS = 64
MAX_EDGES = 256
CONFIG_KEYS = {field.name for field in fields(RecurrentInputs)} | {
    "topology_identity_version",
}


def example_settings() -> dict[str, Any]:
    """Two connected cells, explicit external drive and causal synaptic delay."""
    inputs = RecurrentInputs(
        n_neurons=2,
        ticks=8,
        offsets=(0, 0, 1),
        sources=(0,),
        delays=(1,),
        weights=(400.0,),
        external=(400.0, 0.0) + (0.0,) * 14,
        voltage=(-65.0, -65.0),
        adaptation=(0.0, 0.0),
    )
    return {"seed": 12345, **recurrent_inputs_to_mapping(inputs)}


def recurrent_catalog() -> dict[str, Any]:
    defaults = example_settings()
    descriptions = {
        "seed": "uint32; shared with synaptic RNG",
        "n_neurons": "number of neurons, 1..32",
        "ticks": "number of ticks, 1..64",
        "offsets": "incoming CSR row offsets; length n_neurons + 1",
        "sources": "dense source index for each incoming edge",
        "delays": "causal edge delays, 1..64 ticks",
        "weights": "initial edge weights in reference model units",
        "external": "tick-major external current, ticks * n_neurons values",
        "voltage": "initial membrane state per neuron, reference model units",
        "adaptation": "initial adaptation state per neuron",
        "model": "fixed reference model profile",
        "dt_ms": "integration time step, (0,1] ms",
        "synapses": "null for static; object for draft plasticity contract",
        "rewards": "one scalar per tick when plasticity is enabled, else empty",
        "neuron_ids": "optional uint64 logical identities as decimal strings; use with edge_ids",
        "edge_ids": "optional uint64 edge identities as decimal strings; use with neuron_ids",
        "topology_identity_version": "explicit identity schema version",
    }
    schema: dict[str, dict[str, Any]] = {
        key: {"default": defaults.get(key), "description": descriptions[key]}
        for key in sorted(CONFIG_KEYS | {"seed"})
    }
    schema["model"]["choices"] = [
        {"name": name, "executable": True} for name in sorted(SUPPORTED_MODELS)
    ]
    return {
        "authority": "src.acceleration.cuda.recurrent.CPUReferenceBackend",
        "defaults": defaults,
        "fields": schema,
        "model_profiles": {
            name: dict(cuda_reference_model_profile(name).parameters)
            for name in sorted(SUPPORTED_MODELS)
        },
        "synapse_defaults": {
            k: v for k, v in asdict(SynapseConfig()).items() if v is not None
        },
        "synapse_rule_versions": [REFERENCE_PLASTICITY_RULE_VERSION],
        "limits": {"neurons": MAX_NEURONS, "ticks": MAX_TICKS, "edges": MAX_EDGES},
        "execution_status": "BOUNDED_CPU_REPLAY_PREVIEW",
        "scientific_evidence": False,
        "mixed_engine_execution": False,
        "gpu_preview_allowed": False,
    }


def _wire_to_backend(config: dict[str, Any]) -> dict[str, Any]:
    """Decode decimal identity strings losslessly; reject unsafe browser numbers."""
    result = dict(config)
    for field in ("neuron_ids", "edge_ids"):
        if field not in result:
            continue
        raw = result[field]
        if not isinstance(raw, list):
            raise ValueError(f"{field} must be an array")
        converted = []
        for value in raw:
            if type(value) is str and value.isascii() and value.isdecimal():
                if len(value) > 20 or (len(value) > 1 and value.startswith("0")):
                    raise ValueError(
                        f"{field} requires canonical decimal uint64 strings"
                    )
                number = int(value)
            elif type(value) is int and 0 <= value <= 2**53 - 1:
                number = value
            else:
                raise ValueError(
                    f"{field} requires exact decimal strings above 2**53-1"
                )
            if not 0 <= number < 2**64:
                raise ValueError(f"{field} outside uint64 range")
            converted.append(number)
        result[field] = converted
    return result


def _backend_to_wire(config: dict[str, Any]) -> dict[str, Any]:
    result = dict(config)
    for field in ("neuron_ids", "edge_ids"):
        if field in result:
            result[field] = [str(value) for value in result[field]]
    return result


def resolve_recurrent(settings: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(settings, dict) or set(settings) - (CONFIG_KEYS | {"seed"}):
        raise ValueError("unrecognized recurrent settings")
    raw = {key: value for key, value in settings.items() if key != "seed"}
    seed = settings.get("seed", 12345)
    # Reject oversized requests before the reference loader materializes arrays.
    for field, limit in (("n_neurons", MAX_NEURONS), ("ticks", MAX_TICKS)):
        value = raw.get(field)
        if type(value) is not int or not 1 <= value <= limit:
            raise ValueError(f"{field} exceeds local recurrent preview limits")
    sources = raw.get("sources")
    if not isinstance(sources, list) or len(sources) > MAX_EDGES:
        raise ValueError("sources must be an array within local edge limits")
    if type(raw.get("model", "lif")) is not str:
        raise ValueError("model must be a named reference profile")
    if raw.get("synapses") is None and raw.get("rewards", []):
        raise ValueError("rewards cannot be applied to a static synapse profile")
    inputs = recurrent_inputs_from_mapping(_wire_to_backend(raw), seed=seed)
    return {"seed": seed, **_backend_to_wire(recurrent_inputs_to_mapping(inputs))}


def run_recurrent(settings: dict[str, Any]) -> dict[str, Any]:
    effective = resolve_recurrent(settings)
    seed = effective["seed"]
    config = _wire_to_backend(
        {key: value for key, value in effective.items() if key != "seed"}
    )
    inputs = recurrent_inputs_from_mapping(config, seed=seed)

    backend = CPUReferenceBackend()
    backend.initialize(config, seed)
    run = backend.run(inputs.ticks)

    # The same backend's direct scalar function exposes final synapse arrays
    # absent from StepResult. Cross-check the interface against a separate call;
    # this is not an independent implementation or scientific replication.
    raw_oracle = cpu_recurrent_reference(inputs)
    validate_recurrent_outputs(
        raw_oracle, n_neurons=inputs.n_neurons, ticks=inputs.ticks
    )
    oracle = cast(dict[str, list[float | int]], raw_oracle)
    logical_ids = backend.neuron_ids_in_dense_order()
    traces: list[dict[str, Any]] = []
    for index, step in enumerate(run.steps):
        start = index * inputs.n_neurons
        stop = start + inputs.n_neurons
        voltage = oracle["voltage"][start:stop]
        adaptation = oracle["adaptation"][start:stop]
        spikes = oracle["spikes"][start:stop]
        expected_spikes = tuple(
            sorted(i for i, spike in zip(logical_ids, spikes) if spike)
        )
        if (
            step.tick != index + 1
            or tuple(step.spikes) != expected_spikes
            or step.metrics["voltage"] != voltage
            or step.metrics["adaptation"] != adaptation
        ):
            raise ValueError("recurrent preview backend/oracle mismatch")
        traces.append(
            {
                "tick": step.tick,
                "time_ms": step.tick * inputs.dt_ms,
                "voltage": voltage,
                "adaptation": adaptation,
                "spikes": [str(neuron_id) for neuron_id in step.spikes],
                "external_current": list(inputs.external[start:stop]),
                "reward": inputs.rewards[index] if inputs.rewards else None,
                "state_digest": step.state_digest,
            }
        )

    edges: list[dict[str, Any]] = []
    for target in range(inputs.n_neurons):
        for index in range(inputs.offsets[target], inputs.offsets[target + 1]):
            edges.append(
                {
                    "index": index,
                    "edge_id": str(
                        inputs.edge_ids[index] if inputs.edge_ids else index
                    ),
                    "source": str(logical_ids[inputs.sources[index]]),
                    "target": str(logical_ids[target]),
                    "delay_ticks": inputs.delays[index],
                    "initial_weight": inputs.weights[index],
                    "final_weight": (
                        oracle["weights"][index]
                        if inputs.synapses
                        else inputs.weights[index]
                    ),
                    "eligibility": (
                        oracle["eligibility"][index] if inputs.synapses else None
                    ),
                    "available": (
                        oracle["available"][index] if inputs.synapses else None
                    ),
                }
            )

    root = Path(__file__).resolve().parents[2]
    source_files = (
        "src/playground/recurrent_preview.py",
        "src/acceleration/cuda/recurrent/backend.py",
        "src/acceleration/cuda/recurrent/reference.py",
        "src/acceleration/cuda/recurrent/state.py",
        "src/acceleration/cuda/recurrent/config.py",
        "src/acceleration/cuda/plasticity/reference.py",
        "src/runtime/determinism/rng.py",
        "src/runtime/determinism/delay_queue_contract.py",
        "src/runtime/topology_identity.py",
        "src/verification/parity/fingerprint.py",
    )
    result = {
        "source_sha256": {
            name: sha256((root / name).read_bytes()).hexdigest()
            for name in source_files
        },
        "classification": "LOCAL_RECURRENT_ENGINEERING_PREVIEW",
        "scientific_evidence": False,
        "experiment_launch": False,
        "persisted": False,
        "backend": backend.backend_name,
        "backend_version": backend.backend_version,
        "capabilities": backend.capabilities().to_mapping(),
        "effective": effective,
        "resolved_sha256": stable_digest(effective),
        "execution_fingerprint": run.execution_fingerprint,
        "final_state_digest": run.final_state.state_digest,
        "state_is_replay_checkpoint": True,
        "model_profile": dict(cuda_reference_model_profile(inputs.model).parameters),
        "units": "reference model units; dt_ms is integration time",
        "neuron_ids": [str(neuron_id) for neuron_id in logical_ids],
        "edges": edges,
        "ticks": traces,
        "spike_count": sum(len(trace["spikes"]) for trace in traces),
    }
    # Canonical serialization rejects non-finite data instead of exposing it.
    result["trace_sha256"] = stable_digest(result)
    return result
