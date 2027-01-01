"""Local, hash-bound reference comparison candidate; deliberately not registered."""

from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path
from typing import Any, cast

from src.core import NeuralNetwork
from src.core.neuron import NeuronConfig
from src.core.synapse import SynapseConfig
from src.research.canonical_state import canonical_state_digest
from src.research.connectome_reference import ReferenceGraph, load_reference


def _read_bound(path: Path, sha256: str) -> dict[str, Any]:
    with path.open("rb") as stream:
        raw = stream.read(8_000_001)
    if len(raw) > 8_000_000 or hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError("Reference outcome artifact size or digest mismatch")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("Reference outcome artifact must be an object")
    return cast(dict[str, Any], value)


def _parameters(raw: Any, model: str) -> dict[str, Any]:
    # Exact complete parameter set, no silent default values.
    if not isinstance(raw, dict):
        raise ValueError("Explicit complete reference neuron parameters required")
    parsed = cast(dict[str, Any], raw)
    if set(parsed) != set(NeuronConfig.isolated_reference(model).to_dict()):
        raise ValueError("Explicit complete reference neuron parameters required")
    if any(
        type(value) in (float, int) and not math.isfinite(value)
        for value in parsed.values()
    ):
        raise ValueError("Nonfinite neuron parameter")
    configuration = NeuronConfig(**parsed)
    if (
        configuration.model != NeuronConfig.isolated_reference(model).model
        or configuration.dt_ms != 1.0
    ):
        raise ValueError("Reference model or time step mismatch")
    if any(
        (
            configuration.enable_threshold_adaptation,
            configuration.enable_energy_dynamics,
            configuration.enable_traces,
            configuration.enable_homeostasis,
        )
    ):
        raise ValueError(
            "Unmatched secondary dynamics not allowed in isolated reference"
        )
    return configuration.to_dict()


def _validate_trial(trial: dict[str, Any], graph: ReferenceGraph, seed: int) -> None:
    if trial.get("seed") != seed or trial.get("split") != "heldout":
        raise ValueError("Missing exact heldout seed")
    curr_raw, spike_raw = trial.get("currents"), trial.get("spikes")
    if not isinstance(curr_raw, list) or not isinstance(spike_raw, list):
        raise ValueError("Mismatched or excessive reference timeline")
    currents = cast(list[Any], curr_raw)  # type: ignore[redundant-cast]
    spikes = cast(list[Any], spike_raw)  # type: ignore[redundant-cast]
    if not 1 <= len(currents) == len(spikes) <= 10000:
        raise ValueError("Mismatched or excessive reference timeline")
    nodes = set(graph.node_ids)
    if len(nodes) * len(currents) > 2_500_000:
        raise ValueError("Reference cell-tick budget exceeded")
    for frame, expected in zip(currents, spikes, strict=True):
        if not isinstance(frame, dict):
            raise ValueError("Malformed reference input frame")
        frame_dict = cast(dict[str, Any], frame)
        if any(
            n not in nodes
            or type(v) not in (float, int)
            or not math.isfinite(v)
            or abs(v) > 1000
            for n, v in frame_dict.items()
        ):
            raise ValueError("Malformed reference input frame")
        if not isinstance(expected, list):
            raise ValueError("Malformed reference spike frame")
        expected_list = cast(list[Any], expected)  # type: ignore[redundant-cast]
        if any(not isinstance(n, str) or n not in nodes for n in expected_list) or len(
            set(expected_list)
        ) != len(expected_list):
            raise ValueError("Malformed reference spike frame")


def _compare(
    graph: ReferenceGraph,
    trial: dict[str, Any],
    params: dict[str, Any],
    weights: list[float],
    seed: int,
) -> dict[str, Any]:
    _validate_trial(trial, graph, seed)
    if len(weights) != len(graph.edges) or any(
        type(w) not in (int, float) or not math.isfinite(w) or not 0 <= w <= 200
        for w in weights
    ):
        raise ValueError(
            "Signed or invalid synaptic weights unsupported; no silent absolute-value transformation"
        )
    net = NeuralNetwork(
        {
            "dimensions": [len(graph.node_ids), 1, 1, 1, 1],
            "initial_neurons": 0,
            "simulation": {"dt_ms": 1.0, "max_delay": 20},
            "neuron": params,
            "stdp": {"enabled": False},
        },
        random.Random(seed),
    )
    ids = {n: net.add_neuron((i, 0, 0, 0, 0)) for i, n in enumerate(graph.node_ids)}
    reverse = {i: n for n, i in ids.items()}
    for edge, w in zip(graph.edges, weights, strict=True):
        net.connect(
            ids[edge.source],
            ids[edge.target],
            w,
            edge.delay_ticks,
            config=SynapseConfig(w_max=200.0),
        )
    before = canonical_state_digest(net)
    trace: list[dict[str, list[str]]] = []
    intersection = union = 0
    exact = 0
    frames = cast(list[dict[str, float]], trial["currents"])
    expected_frames = cast(list[list[str]], trial["spikes"])
    for currents, expected_frame in zip(frames, expected_frames, strict=True):
        net.inject_current_batch({ids[n]: v for n, v in currents.items()})
        observed = {reverse[n] for n in net.step().spike_ids}
        expected = set(expected_frame)
        intersection += len(observed & expected)
        union += len(observed | expected)
        exact += int(observed == expected)
        trace.append({"observed": sorted(observed), "reference": sorted(expected)})
    return {
        "heldout_reference_agreement": intersection / union if union else None,
        "positive_event_intersection": intersection,
        "positive_event_union": union,
        "exact_frame_fraction": exact / len(trace),
        "trace": trace,
        "before": before,
        "after": canonical_state_digest(net),
    }


def reference_candidate(
    graph_path: Path,
    graph_sha256: str,
    outcome_path: Path,
    outcome_sha256: str,
    seed: int,
    condition: str,
) -> dict[str, Any]:
    """Accept only independent, explicitly bound input; provenance still needs human review."""
    if condition not in {
        "matched_lif_reference",
        "weight_shuffle",
        "transmitter_sensitivity",
        "izhikevich_model_variant",
    }:
        raise ValueError("Unknown reference arm")
    graph = load_reference(graph_path, expected_sha256=graph_sha256)
    if graph.provenance["data_kind"] != "BIOLOGICAL_REFERENCE":
        raise ValueError(
            "Synthetic graph cannot establish biological reference replication"
        )
    outcome = _read_bound(outcome_path, outcome_sha256)
    if (
        outcome.get("schema_version") != "1.0"
        or outcome.get("graph_sha256") != graph_sha256
        or outcome.get("source_id") != graph.provenance["source_id"]
        or outcome.get("dataset_version") != graph.provenance["dataset_version"]
    ):
        raise ValueError("Reference outcomes lack matching graph provenance")
    for field in (
        "reference_engine",
        "reference_engine_version",
        "reference_source_url",
        "license",
        "parameter_mapping",
    ):
        if not isinstance(outcome.get(field), str) or not outcome[field].strip():
            raise ValueError("Independent reference provenance incomplete")
    if outcome["reference_engine"].strip().lower() in {"mhrn", "brain5d"}:
        raise ValueError("Self-generated reference is not independent")
    params = _parameters(outcome.get("lif_parameters"), "lif")
    if condition == "izhikevich_model_variant":
        params = _parameters(outcome.get("izhikevich_parameters"), "izhikevich")
    weights = [edge.weight for edge in graph.edges]
    if condition == "weight_shuffle":
        random.Random(seed ^ 433).shuffle(weights)
    elif condition == "transmitter_sensitivity":
        sensitivity = outcome.get("transmitter_sensitivity_weights")
        if not isinstance(sensitivity, list):
            raise ValueError("Reviewed transmitter mapping required")
        values = cast(list[Any], sensitivity)  # type: ignore[redundant-cast]
        if any(type(w) not in (int, float) for w in values):
            raise ValueError("Reviewed transmitter mapping required")
        weights = [float(w) for w in values]
    if any(edge.weight < 0 for edge in graph.edges):
        raise ValueError("Signed biological input unsupported by this candidate")
    trials_raw = outcome.get("trials")
    if not isinstance(trials_raw, list):
        raise ValueError("Missing independent heldout trials")
    trials = cast(list[Any], trials_raw)  # type: ignore[redundant-cast]
    if any(not isinstance(t, dict) for t in trials):
        raise ValueError("Missing independent heldout trials")
    selected = [
        t
        for t in cast(list[dict[str, Any]], trials)
        if t.get("seed") == seed and t.get("split") == "heldout"
    ]
    if len(selected) != 1:
        raise ValueError("Expected one exact independent heldout trial")
    result = _compare(graph, selected[0], params, weights, seed)
    result.update(
        graph_sha256=graph_sha256,
        outcome_sha256=outcome_sha256,
        reference_engine=outcome["reference_engine"],
        agreement_definition="positive spike-event Jaccard; all-silent is undefined",
    )
    return result
