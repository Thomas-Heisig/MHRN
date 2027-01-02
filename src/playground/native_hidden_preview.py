"""Local engineering preview of the actual native Core coincidence candidate.

The topology is fixed and symmetric. This is a one-episode preview with
explicit input timings and external scalar feedback, not an experiment,
trained truth table, general Core configurator, or scientific evidence.
"""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Any, cast

from src.acceleration.cuda.recurrent.state import stable_digest
from src.playground.native_hidden_coincidence import (
    EDGE_COUNT,
    HIDDEN_EDGES,
    POPULATION,
    SCHEMA,
    TICKS,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    describe_circuit,
    feedback,
    initialize,
)

KEYS = {
    "seed",
    "episode",
    "weights",
    "a",
    "b",
    "offsets_a",
    "offsets_b",
    "explore",
    "learning",
    "scalar",
    "plasticity_scope",
}


def example_settings() -> dict[str, Any]:
    return {
        "seed": 41001,
        "episode": 0,
        "weights": None,
        "a": 0,
        "b": 1,
        "offsets_a": [0, 0, 0, 0],
        "offsets_b": [0, 0, 0, 0],
        "explore": False,
        "learning": False,
        "scalar": 0.0,
        "plasticity_scope": "all",
    }


def hidden_catalog() -> dict[str, Any]:
    descriptions = {
        "seed": "uint32, controls target-blind initialization and exploration",
        "episode": "nonnegative integer, episode-boundary state only",
        "weights": "null for seeded initialization, or all 224 weights in exact graph order",
        "a": "binary sensory rail A (not target or label)",
        "b": "binary sensory rail B (not target or label)",
        "offsets_a": "4 sensor timings, ticks 0..2 or null for omission",
        "offsets_b": "4 sensor timings, ticks 0..2 or null for omission",
        "explore": "target-blind output exploration current",
        "learning": "enable actual native eligibility and post-commit scalar update",
        "scalar": "explicit external scalar -1, 0 or +1 applied only after action; no label",
        "plasticity_scope": "all edges or output_only (fixed explicit 96 native readout edges, 128 frozen sensory edges); CPU only",
    }
    defaults = example_settings()
    topology_graph = describe_circuit(build_circuit(initialize(defaults["seed"])))
    return {
        "authority": "src.playground.native_hidden_coincidence",
        "defaults": defaults,
        "fields": {
            key: {"default": defaults[key], "description": descriptions[key]}
            for key in defaults
        },
        "topology_graph": topology_graph,
        "topology": {
            "sensors": 16,
            "coincidence": 16,
            "output": 6,
            "neurons": 38,
            "edges": EDGE_COUNT,
            "hidden_edges": HIDDEN_EDGES,
        },
        "limits": {"neurons": 38, "ticks": TICKS, "edges": EDGE_COUNT},
        "execution_status": "BOUNDED_NATIVE_CORE_EPISODE_PREVIEW",
        "scientific_evidence": False,
        "mixed_engine_execution": False,
        "gpu_preview_allowed": False,
        "scope": "Fixed generic 5D coincidence graph; all synaptic weights configurable. Not a learned topology.",
    }


def _offsets(value: object, key: str) -> list[int | None]:
    if not isinstance(value, list):
        raise ValueError(f"{key} must contain four timings")
    values = cast(list[object], value)
    if len(values) != POPULATION or any(
        x is not None and (type(x) is not int or x not in range(3)) for x in values
    ):
        raise ValueError(f"{key} must contain four timings 0..2 or null")
    return cast(list[int | None], values)


def resolve_hidden(settings: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(settings, dict) or set(settings) - KEYS:
        raise ValueError("unrecognized native coincidence settings")
    effective = {**example_settings(), **settings}
    for key, limit in (("seed", 2**32 - 1), ("episode", 10**9)):
        value = effective[key]
        if type(value) is not int or not 0 <= value <= limit:
            raise ValueError(f"{key} outside bounded integer range")
    for key in ("a", "b"):
        if type(effective[key]) is not int or effective[key] not in (0, 1):
            raise ValueError(f"{key} must be a binary sensory rail")
    for key in ("explore", "learning"):
        if type(effective[key]) is not bool:
            raise ValueError(f"{key} must be a boolean")
    for key in ("offsets_a", "offsets_b"):
        effective[key] = _offsets(effective[key], key)
    if effective["plasticity_scope"] not in ("all", "output_only"):
        raise ValueError("unsupported CPU plasticity scope")
    scalar = effective["scalar"]
    if type(scalar) not in (int, float) or scalar not in (-1.0, 0.0, 1.0):
        raise ValueError("scalar must be -1, 0 or 1")
    if not effective["learning"] and scalar != 0:
        raise ValueError("nonzero scalar requires learning enabled")
    effective["scalar"] = float(scalar)
    raw = effective["weights"]
    if raw is None:
        if effective["episode"] != 0:
            raise ValueError("a later episode requires an explicit full weight state")
        weights = initialize(effective["seed"]).weights
    else:
        if not isinstance(raw, list) or len(raw) != EDGE_COUNT:
            raise ValueError(
                f"weights must be null or exactly {EDGE_COUNT} bounded values"
            )
        weights = HiddenPolicyState(
            effective["seed"], effective["episode"], tuple(raw)
        ).weights
    effective["weights"] = [float(w) for w in weights]
    return effective


def run_hidden(settings: dict[str, Any]) -> dict[str, Any]:
    effective = resolve_hidden(settings)
    state = HiddenPolicyState(
        effective["seed"], effective["episode"], tuple(effective["weights"])
    )
    sensory = NativeStimulus(
        effective["a"],
        effective["b"],
        tuple(effective["offsets_a"]),
        tuple(effective["offsets_b"]),
    )
    ep = commit(
        state,
        sensory,
        explore=effective["explore"],
        learning=effective["learning"],
        plasticity_scope=effective["plasticity_scope"],
    )
    trace = ep.commitment
    graph = describe_circuit(ep.circuit)
    synapses = cast(list[dict[str, Any]], graph["synapses"])
    eligibility = [
        (
            ep.engine.get_eligibility(pre, post, TICKS - 1)
            if ep.engine is not None
            else None
        )
        for pre, post in ep.circuit.edges
    ]
    mask = [
        ep.engine.is_plastic(pre, post) if ep.engine is not None else False
        for pre, post in ep.circuit.edges
    ]
    mask_manifest = (
        ep.engine.plasticity_scope_manifest() if ep.engine is not None else None
    )
    after, updates = feedback(ep, effective["scalar"])
    edges = [
        {
            "index": i,
            "edge_id": str(i),
            "source": syn["source"],
            "target": syn["target"],
            "delay_ticks": syn["delay_ticks"],
            "initial_weight": syn["weight"],
            "final_weight": after.weights[i],
            "eligibility": eligibility[i],
            "native_plasticity_enabled": mask[i],
            "available": None,
        }
        for i, syn in enumerate(synapses)
    ]
    traces = []
    for i in range(TICKS):
        frame = {
            "tick": i + 1,
            "time_ms": float(i + 1),
            "voltage": list(trace.voltage_trace[i]),
            "adaptation": list(trace.adaptation_trace[i]),
            "spikes": [str(nid) for nid in trace.spikes[i]],
            "external_current": list(trace.current_trace[i]),
            "reward": None,
        }
        traces.append({**frame, "trace_projection_sha256": stable_digest(frame)})
    root = Path(__file__).resolve().parents[2]
    sources = (
        "src/playground/native_hidden_preview.py",
        "src/playground/native_hidden_coincidence.py",
        "src/core/network.py",
        "src/core/neuron.py",
        "src/core/spatial_index.py",
        "src/core/synapse.py",
        "src/learning/learning_engine.py",
    )
    result: dict[str, Any] = {
        "classification": "LOCAL_NATIVE_CORE_ENGINEERING_PREVIEW",
        "scientific_evidence": False,
        "experiment_launch": False,
        "persisted": False,
        "backend": "native Core NeuralNetwork CPU + LearningEngine",
        "backend_version": SCHEMA,
        "effective": effective,
        "resolved_sha256": stable_digest(effective),
        "source_sha256": {
            name: sha256((root / name).read_bytes()).hexdigest() for name in sources
        },
        "units": "native Core model units, 1 ms integration step",
        "neuron_ids": [str(nid) for nid in trace.neuron_ids],
        "neurons": graph["neurons"],
        "edges": edges,
        "ticks": traces,
        "spike_count": sum(len(frame) for frame in trace.spikes),
        "output_counts": list(trace.output_counts),
        "hidden_counts": list(trace.hidden_counts),
        "action": trace.action,
        "post_commit_scalar": effective["scalar"],
        "weight_updates": updates,
        "native_plasticity_scope": mask_manifest,
        "plastic_edge_count": sum(mask),
        "eligibility_timing": "before scalar feedback",
        "next_episode_state": {
            "seed": after.seed,
            "episode": after.episode,
            "weights": list(after.weights),
        },
        "state_is_replay_checkpoint": False,
        "state_scope": "episode boundary weights only; not a continuous runtime checkpoint",
        "scope": "One bounded native engineering episode; no labels, trained task or accuracy.",
    }
    result["trace_sha256"] = stable_digest(result)
    return result
