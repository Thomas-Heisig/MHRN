"""Small, deterministic runners for the currently executable science protocols."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Mapping, cast

import yaml

from src.core import NeuralNetwork
from src.core.synapse import SynapseConfig
from src.embodiment import (
    InteroceptionFrame,
    derive_drives,
    derive_functional_state,
    derive_regulatory_state,
    normalize_vital_signals,
)
from src.embodiment.gateway_runtime import (
    GatewayCondition,
    GatewayLimits,
    GatewayRuntime,
)
from src.experiments.learning_lab import run_learning_experiment
from src.research.canonical_state import canonical_state_digest
from src.research.network_probe import NetworkImpulseProbe, NetworkResponseSignature
from src.research.temporal import (
    TemporalComparator,
    TemporalStateFrame,
    TemporalStateMemory,
)

Config = Mapping[str, Any]
Coord5D = tuple[int, int, int, int, int]


class _ProbeRuntime:
    """Adapt the real network StepResult to the probe's narrow protocol."""

    def __init__(self, network: NeuralNetwork) -> None:
        self.network = network

    def inject_current_batch(self, currents: Mapping[int, float]) -> None:
        self.network.inject_current_batch(dict(currents))

    def step(self) -> dict[str, Any]:
        return self.network.step().to_dict()


@dataclass(frozen=True, slots=True)
class ScientificRun:
    experiment_id: str
    condition: str
    seed: int
    metrics: dict[str, Any]
    state_digest_before: str
    state_digest_after: str
    runtime_error: str | None = None


def _network(
    config: Config,
    seed: int,
    *,
    recurrence: bool = False,
    dimensions: Coord5D = (3, 1, 1, 1, 1),
    random_graph: bool = False,
    coordinate_shuffle: bool = False,
) -> NeuralNetwork:
    impulse_weight = 100.0
    impulse_synapse_config = SynapseConfig(w_max=impulse_weight)
    values = dict(config)
    values["dimensions"] = list(dimensions)
    values["initial_neurons"] = 0
    values.setdefault("simulation", {})
    simulation = dict(values["simulation"])
    simulation["max_delay"] = 5
    values["simulation"] = simulation
    network = NeuralNetwork(values, random.Random(seed))
    if dimensions[0] > 2:
        relay = (1, 0, 0, 0, 0)
    elif dimensions[1] > 1:
        relay = (0, 1, 0, 0, 0)
    else:
        relay = (0, 0, 1, 0, 0)
    coordinates: list[Coord5D] = [
        (0, 0, 0, 0, 0),
        relay,
        cast(Coord5D, tuple(size - 1 for size in dimensions)),
    ]
    if coordinate_shuffle:
        random.Random(seed ^ 0x5D5D5D).shuffle(coordinates)
    neurons: list[int] = []
    for coord in coordinates:
        existing = network.get_neuron_at_coord(coord)
        neurons.append(
            existing.neuron_id if existing is not None else network.add_neuron(coord)
        )
    network.input_cells.add(neurons[0])
    network.output_cells.add(neurons[2])
    if random_graph:
        network.connect(
            neurons[0], neurons[2], impulse_weight, 1, config=impulse_synapse_config
        )
        network.connect(
            neurons[2], neurons[1], impulse_weight, 1, config=impulse_synapse_config
        )
    else:
        network.connect(
            neurons[0], neurons[1], impulse_weight, 1, config=impulse_synapse_config
        )
        network.connect(
            neurons[1], neurons[2], impulse_weight, 1, config=impulse_synapse_config
        )
    if recurrence:
        network.connect(
            neurons[2], neurons[0], impulse_weight, 1, config=impulse_synapse_config
        )
    return network


def _digest(network: NeuralNetwork) -> str:
    return canonical_state_digest(network)


def _synapses(network: NeuralNetwork) -> list[Any]:
    return [synapse for bucket in network.synapses.values() for synapse in bucket]


def _mean(values: list[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def _relative_drift(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    baseline = max(abs(_mean(values)), 1e-12)
    return abs(values[-1] - values[0]) / baseline


def run_sustained_stability(
    config: Config,
    seeds: tuple[int, ...] = tuple(range(42, 52)),
    ticks: int = 100_000,
) -> list[ScientificRun]:
    """Measure long-horizon activity and numerical/topological stability.

    Each seed has a no-input control and a fixed tonic-drive condition. The
    complete spike-count trace is retained; window summaries provide the
    preregistered stability statistics without replacing raw observations.
    """
    if ticks < 1_000:
        raise ValueError("sustained stability requires at least 1,000 ticks")
    window_ticks = 1_000
    burn_in_ticks = min(10_000, ticks // 10)
    drive_current = 50.0
    runs: list[ScientificRun] = []
    for seed in seeds:
        for condition in ("no_input_control", "tonic_drive"):
            network = _network(config, seed)
            before = _digest(network)
            source = min(network.input_cells)
            initial_neurons = len(network.neurons)
            initial_synapses = len(_synapses(network))
            spikes_per_tick: list[int] = []
            mean_v_per_tick: list[float] = []
            window_spikes: list[int] = []
            window_mean_v: list[float] = []
            current_window_spikes = 0
            current_window_v: list[float] = []
            runtime_error: str | None = None
            for tick in range(1, ticks + 1):
                if condition == "tonic_drive":
                    network.inject_current_batch({source: drive_current})
                try:
                    result = network.step()
                except Exception as exc:  # recorded as a scientific run failure
                    runtime_error = f"{type(exc).__name__}: {exc}"
                    break
                values = [float(neuron.v) for neuron in network.neurons.values()]
                spike_count = len(result.spike_ids)
                spikes_per_tick.append(spike_count)
                mean_v = _mean(values)
                mean_v_per_tick.append(mean_v)
                current_window_spikes += spike_count
                current_window_v.append(mean_v)
                if tick % window_ticks == 0:
                    window_spikes.append(current_window_spikes)
                    window_mean_v.append(_mean(current_window_v))
                    current_window_spikes = 0
                    current_window_v = []
            if runtime_error is None and current_window_v:
                window_spikes.append(current_window_spikes)
                window_mean_v.append(_mean(current_window_v))

            synapses = _synapses(network)
            neuron_values = [float(neuron.v) for neuron in network.neurons.values()]
            weights = [float(synapse.weight) for synapse in synapses]
            burn_window = min(len(window_spikes), burn_in_ticks // window_ticks)
            observed_spike_windows = window_spikes[burn_window:]
            mean_spikes = _mean([float(value) for value in observed_spike_windows])
            spike_cv = (
                statistics.pstdev(observed_spike_windows) / mean_spikes
                if mean_spikes > 0 and len(observed_spike_windows) > 1
                else 0.0
            )
            finite_state = all(
                math.isfinite(value) for value in (*neuron_values, *weights)
            )
            topology_unchanged = (
                len(network.neurons) == initial_neurons
                and len(synapses) == initial_synapses
            )
            if condition == "tonic_drive":
                stability_pass = (
                    runtime_error is None
                    and finite_state
                    and topology_unchanged
                    and mean_spikes > 0
                    and spike_cv <= 0.25
                    and _relative_drift(
                        [float(value) for value in observed_spike_windows]
                    )
                    <= 0.25
                )
            else:
                stability_pass = (
                    runtime_error is None and finite_state and topology_unchanged
                )
            metrics = {
                "ticks_requested": ticks,
                "ticks_executed": len(spikes_per_tick),
                "window_ticks": window_ticks,
                "burn_in_ticks": burn_in_ticks,
                "drive_current": drive_current if condition == "tonic_drive" else 0.0,
                "spikes_per_tick": spikes_per_tick,
                "mean_v_per_tick": mean_v_per_tick,
                "window_spike_counts": window_spikes,
                "window_mean_v": window_mean_v,
                "post_burn_in_window_count": len(observed_spike_windows),
                "post_burn_in_mean_spikes": mean_spikes,
                "post_burn_in_spike_cv": spike_cv,
                "post_burn_in_spike_relative_drift": _relative_drift(
                    [float(value) for value in observed_spike_windows]
                ),
                "finite_state": finite_state,
                "topology_unchanged": topology_unchanged,
                "neuron_v_min": min(neuron_values) if neuron_values else 0.0,
                "neuron_v_max": max(neuron_values) if neuron_values else 0.0,
                "weight_min": min(weights) if weights else 0.0,
                "weight_max": max(weights) if weights else 0.0,
                "stability_pass": stability_pass,
            }
            runs.append(
                ScientificRun(
                    "EXP-SNN-001",
                    condition,
                    seed,
                    metrics,
                    before,
                    _digest(network),
                    runtime_error,
                )
            )
    return runs


def run_ping(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    ticks: int = 8,
) -> list[ScientificRun]:
    """Measure reproducible impulse responses for exactly the requested tick window."""
    runs: list[ScientificRun] = []
    for seed in seeds:
        for recurrence in (False, True):
            network = _network(config, seed, recurrence=recurrence)
            before = _digest(network)
            source = min(network.input_cells)
            signature: NetworkResponseSignature = NetworkImpulseProbe(
                source_neuron=source,
                current=100.0,
                max_ticks=ticks,
                min_ticks=ticks,
                state_digest=lambda: _digest(network),
            ).run(_ProbeRuntime(network))
            runs.append(
                ScientificRun(
                    "EXP-PING-0001",
                    "recurrence_on" if recurrence else "recurrence_off",
                    seed,
                    {"ticks_requested": ticks, **signature.to_dict()},
                    before,
                    _digest(network),
                )
            )
    for condition in ("recurrence_off", "recurrence_on"):
        condition_runs = [run for run in runs if run.condition == condition]
        sequence_keys = {
            json.dumps(run.metrics.get("spike_sequence", []), sort_keys=True)
            for run in condition_runs
        }
        reproducible = len(sequence_keys) == 1 and bool(condition_runs)
        digest = hashlib.sha256(
            next(iter(sequence_keys), "").encode("utf-8")
        ).hexdigest()
        for index, run in enumerate(runs):
            if run.condition != condition:
                continue
            runs[index] = ScientificRun(
                run.experiment_id,
                run.condition,
                run.seed,
                {
                    **run.metrics,
                    "spike_sequence_digest": digest,
                    "reproducible_across_seeds": reproducible,
                    "reproducibility_sample_count": len(condition_runs),
                },
                run.state_digest_before,
                run.state_digest_after,
                run.runtime_error,
            )
    return runs


def run_ping_v2(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    ticks: int = 8,
) -> list[ScientificRun]:
    """Run recurrence treatments as identical replica pairs per seed."""
    runs: list[ScientificRun] = []
    for seed in seeds:
        for recurrence in (False, True):
            for replica in ("replica_a", "replica_b"):
                network = _network(config, seed, recurrence=recurrence)
                before = _digest(network)
                source = min(network.input_cells)
                signature = NetworkImpulseProbe(
                    source_neuron=source,
                    current=100.0,
                    max_ticks=ticks,
                    min_ticks=ticks,
                    state_digest=lambda: _digest(network),
                ).run(_ProbeRuntime(network))
                runs.append(
                    ScientificRun(
                        "EXP-PING-0001-v2",
                        f"{'recurrence_on' if recurrence else 'recurrence_off'}_{replica}",
                        seed,
                        {"ticks_requested": ticks, **signature.to_dict()},
                        before,
                        _digest(network),
                    )
                )
    return runs


def run_time(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    tick_counts: tuple[int, ...] = (100, 1_000, 10_000, 100_000, 1_000_000),
    ticks: int = 1_000_000,
) -> list[ScientificRun]:
    """Calibrate wall-clock throughput up to and including the requested tick count."""
    runs: list[ScientificRun] = []
    selected_tick_counts = tuple(count for count in tick_counts if count <= ticks)
    if ticks not in selected_tick_counts:
        selected_tick_counts = (*selected_tick_counts, ticks)
    selected_tick_counts = tuple(sorted(set(selected_tick_counts)))
    for seed in seeds:
        for run_ticks in selected_tick_counts:
            network = _network(config, seed)
            before = _digest(network)
            started = time.perf_counter()
            for _ in range(run_ticks):
                network.step()
            duration = time.perf_counter() - started
            runs.append(
                ScientificRun(
                    "EXP-TIME-0001",
                    str(run_ticks),
                    seed,
                    {
                        "ticks": run_ticks,
                        "ticks_requested": ticks,
                        "duration_seconds": duration,
                        "ticks_per_second": (
                            run_ticks / duration if duration > 0 else 0.0
                        ),
                    },
                    before,
                    _digest(network),
                )
            )
    return runs


def run_5d(
    config: Config,
    seeds: tuple[int, ...] = tuple(range(30)),
    ticks: int = 8,
) -> list[ScientificRun]:
    """Compare the same controlled chain embedded in dimensional spaces."""
    dimensions = {
        "1d": (3, 1, 1, 1, 1),
        "2d": (2, 2, 1, 1, 1),
        "3d": (2, 2, 2, 1, 1),
        "5d": (2, 2, 2, 2, 2),
        "5d_shuffled": (2, 2, 2, 2, 2),
        "random_graph": (2, 2, 2, 2, 2),
    }
    runs: list[ScientificRun] = []
    for seed in seeds:
        for condition, shape in dimensions.items():
            network = _network(
                config,
                seed,
                dimensions=shape,
                random_graph=condition == "random_graph",
                coordinate_shuffle=condition == "5d_shuffled",
            )
            before = _digest(network)
            signature = NetworkImpulseProbe(
                source_neuron=min(network.input_cells),
                current=100.0,
                max_ticks=ticks,
                min_ticks=ticks,
                state_digest=lambda: _digest(network),
            ).run(_ProbeRuntime(network))
            runs.append(
                ScientificRun(
                    "EXP-5D-0001",
                    condition,
                    seed,
                    {
                        "dimensions": list(shape),
                        "control": (
                            "dimension_shuffled"
                            if condition == "5d_shuffled"
                            else "matched_embedding"
                        ),
                        "ticks_requested": ticks,
                        **signature.to_dict(),
                    },
                    before,
                    _digest(network),
                )
            )
    return runs


def run_regulation(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    experiment_telemetry: Callable[[int], Mapping[str, Any]] | None = None,
) -> list[ScientificRun]:
    """Measure bounded regulation outputs under pressure and unknown inputs.

    ``experiment_telemetry`` is opt-in so live host observations never become
    hidden inputs to the deterministic baseline conditions.
    """
    del config
    readings_by_condition: dict[str, dict[str, Any]] = {
        "nominal": {
            "cpu_percent": 20.0,
            "memory_percent": 30.0,
            "temperature_c": 40.0,
            "network_up": True,
        },
        "chronic_pressure": {
            "cpu_percent": 95.0,
            "memory_percent": 92.0,
            "temperature_c": 90.0,
            "network_up": False,
        },
        "telemetry_unknown": {},
    }
    if experiment_telemetry is not None:
        readings_by_condition["host_telemetry"] = dict(experiment_telemetry(0))
    runs: list[ScientificRun] = []
    for seed in seeds:
        for condition, readings in readings_by_condition.items():
            frame = InteroceptionFrame(seed, normalize_vital_signals(readings))
            drives = derive_drives(frame)
            regulatory = derive_regulatory_state(frame)
            functional = derive_functional_state(frame)
            runs.append(
                ScientificRun(
                    "EXP-REG-0001",
                    condition,
                    seed,
                    {
                        "drives": drives.to_json(),
                        "regulatory_state": regulatory.to_json(),
                        "functional_state": functional.to_json(),
                        **(
                            {
                                "experiment_telemetry": {
                                    "source": "injected_host_provider",
                                    "tick": 0,
                                    "raw_readings": readings,
                                    "signals": [
                                        signal.to_json() for signal in frame.signals
                                    ],
                                    "missing_values_are_unknown": True,
                                }
                            }
                            if condition == "host_telemetry"
                            else {}
                        ),
                    },
                    "",
                    "",
                )
            )
    return runs


def run_temporal(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    ticks: int = 8,
) -> list[ScientificRun]:
    """Compare retained fast/medium/slow references for the requested tick window."""
    if ticks < 1:
        raise ValueError("ticks must be positive")
    runs: list[ScientificRun] = []
    for seed in seeds:
        network = _network(config, seed)
        before = _digest(network)
        memory = TemporalStateMemory(
            horizons={"fast": 2, "medium": 4, "slow": 6},
            capacity=max(32, min(ticks + 1, 4096)),
        )
        comparator = TemporalComparator()
        comparisons: list[dict[str, Any]] = []
        total_spikes = 0
        for _ in range(ticks):
            result = network.step()
            total_spikes += len(result.spike_ids)
            frame = TemporalStateFrame.from_mapping(
                network.current_tick,
                _digest(network),
                {
                    "mean_v": sum(neuron.v for neuron in network.neurons.values())
                    / len(network.neurons),
                    "spikes_this_tick": float(len(result.spike_ids)),
                    "synapse_count": float(network.synapse_count),
                },
            )
            for horizon in memory.horizons:
                comparisons.append(
                    comparator.compare(
                        frame, memory.reference(frame.tick, horizon), horizon=horizon
                    ).to_dict()
                )
            memory.append(frame)
        runs.append(
            ScientificRun(
                "EXP-TEMP-0001",
                "fast_medium_slow",
                seed,
                {
                    "ticks_requested": ticks,
                    "ticks_executed": ticks,
                    "total_spikes": total_spikes,
                    "comparisons": comparisons,
                    "novelty": "not_registered",
                    "prediction_error": "not_available",
                },
                before,
                _digest(network),
            )
        )
    return runs


def run_stdp(
    config: Config, seeds: tuple[int, ...] = (42, 43, 44)
) -> list[ScientificRun]:
    """Run the existing productive LearningEngine path for independent seeds."""
    runs: list[ScientificRun] = []
    for seed in seeds:
        values = dict(config)
        values["seed"] = seed
        result = run_learning_experiment(values)
        runs.append(
            ScientificRun(
                "EXP-STDP-0002",
                "productive_reward_stdp",
                seed,
                asdict(result),
                "",
                "",
            )
        )
    return runs


def run_learning_repeat(
    config: Config, seeds: tuple[int, ...] = (42, 43, 44)
) -> list[ScientificRun]:
    """Compare learning-on, learning-off and sham-replay controls."""
    runs: list[ScientificRun] = []
    for seed in seeds:
        for condition in ("learning_on", "learning_off", "sham_replay"):
            values = dict(config)
            values["seed"] = seed
            result = run_learning_experiment(values, condition=condition)
            runs.append(
                ScientificRun(
                    "EXP-STDP-0002",
                    condition,
                    seed,
                    {
                        "success_before": result.baseline_target_spiked,
                        "success_after": result.trained_target_spiked,
                        "p_success_before": float(result.baseline_target_spiked),
                        "p_success_after": float(result.trained_target_spiked),
                        "after_greater_than_before": result.trained_target_spiked
                        and not result.baseline_target_spiked,
                        "initial_mean_weight": result.initial_mean_weight,
                        "final_mean_weight": result.final_mean_weight,
                        "mean_weight_delta": result.mean_weight_delta,
                        "rewards_received": result.rewards_received,
                        "reward_weight_updates": result.reward_weight_updates,
                        "train_trial_count": result.train_trial_count,
                        "validation_trial_count": result.validation_trial_count,
                        "holdout_trial_count": result.holdout_trial_count,
                        "protocol_id": result.protocol_id,
                        "protocol_version": result.protocol_version,
                    },
                    "",
                    "",
                )
            )
    return runs


def run_learning(
    config: Config, seeds: tuple[int, ...] = (42, 43, 44)
) -> list[ScientificRun]:
    """Run the registered full-stack LearningEngine experiment from the operator workflow."""
    runs: list[ScientificRun] = []
    for seed in seeds:
        values = dict(config)
        values["seed"] = seed
        result = run_learning_experiment(values)
        runs.append(
            ScientificRun(
                "EXP-LEARN-0001",
                "operator_learning_run",
                seed,
                asdict(result),
                "",
                "",
            )
        )
    return runs


def run_gateway_rq_programme(
    config: Config,
    seeds: tuple[int, ...] = tuple(range(2201, 2213)),
    ticks: int = 64,
) -> list[ScientificRun]:
    """Run the registered Gateway RQ programme when human/execution gates pass."""
    root = Path(__file__).resolve().parents[2]
    prereg = root / "research/preregistrations/gateway_rq_programme_r1.json"
    freeze = root / "research/preregistrations/gateway_rq_programme_r1.freeze.json"
    if not prereg.is_file() or not freeze.is_file():
        raise ValueError("Gateway RQ programme artifacts are missing")
    prereg_payload = cast(dict[str, Any], json.loads(prereg.read_text(encoding="utf-8")))
    freeze_payload = cast(dict[str, Any], json.loads(freeze.read_text(encoding="utf-8")))
    if freeze_payload.get("freeze_status") != "FROZEN":
        raise ValueError("Gateway RQ programme is not frozen")
    if freeze_payload.get("execution_authorized") is not True:
        raise ValueError("Gateway RQ programme execution is not authorized")
    if freeze_payload.get("human_review", {}).get("status") != "approved":
        raise ValueError("Gateway RQ programme human review is required")
    if len(seeds) < 12 or len(set(seeds)) != len(seeds):
        raise ValueError("Gateway RQ programme requires at least 12 unique seeds")
    if ticks != int(prereg_payload["maximum_ticks"]):
        raise ValueError("Gateway RQ programme tick count must match freeze")

    frames = tuple(
        tuple(float(value) for value in frame)
        for frame in prereg_payload["fixed_input_frames"]
    )
    seed_metrics: dict[int, dict[str, dict[str, float]]] = {}
    runs: list[ScientificRun] = []
    for seed in seeds:
        seed_metrics[seed] = {}
        for condition in GatewayCondition:
            runtime = GatewayRuntime(
                limits=GatewayLimits(
                    max_events_per_tick=256,
                    max_spikes_per_tick=256,
                    max_queue_depth=256,
                    max_latency_ms=100.0,
                    max_memory_bytes=16 * 1024 * 1024,
                )
            )
            runtime.activate(
                condition,
                experiment_id="EXP-GW-RESEARCH-PROGRAMME-R1",
                seed=seed,
                experiment_mode=True,
                preregistration={
                    "research_question": "RQ-GW-001",
                    "hypothesis": "H-GW-001-A",
                    "protocol_id": "gateway_rq_programme_r1",
                    "conditions": [
                        {"id": "frozen"},
                        {"id": "random"},
                        {"id": "shuffle"},
                        {"id": "plastic"},
                    ],
                    "seed_strategy": {"minimum_independent_seeds": 12},
                    "stopping_rule": {"ticks": 64},
                    "inclusion_criteria": ["complete frame sequence"],
                    "exclusion_criteria": ["missing frame", "runtime error"],
                    "primary_outcomes": ["paired_reward_weighted_acceptance"],
                    "ai_authority_boundaries": {"promotion": False},
                    "freeze": {
                        "status": "FROZEN",
                        "immutable_after_first_run": True,
                        "human_review_required": True,
                    },
                },
            )
            before = hashlib.sha256(
                json.dumps(runtime.status(), sort_keys=True).encode("utf-8")
            ).hexdigest()
            reward_weighted = 0.0
            absolute_reward = 0.0
            resource_violations = 0
            runtime_error: str | None = None
            stop_reason = "complete_frozen_input_frames"
            for tick in range(ticks):
                frame = frames[tick % len(frames)]
                reward = 1.0 if tick % 8 < 4 else -0.25
                try:
                    status = runtime.step(
                        source_activity=[frame[0], frame[1]],
                        target_activity=[frame[1], frame[2]],
                        reward=reward,
                        queue_depth=tick % 17,
                        latency_ms=1.0 + (tick % 5) * 0.25,
                        memory_bytes=1024 * (1 + tick % 32),
                    )
                except Exception as exc:
                    runtime_error = f"{type(exc).__name__}: {exc}"
                    stop_reason = "runtime_error"
                    break
                metrics = cast(dict[str, Any], status["metrics"])
                gateway_events = int(metrics["gateway_events"])
                dropped = int(metrics["dropped_events"])
                reward_weighted += max(0, gateway_events - dropped) * reward
                absolute_reward += abs(reward)
                if status["resource_mode"] != "normal":
                    resource_violations += 1
                    stop_reason = "resource_limit"
                    break
            after = hashlib.sha256(
                json.dumps(runtime.status(), sort_keys=True).encode("utf-8")
            ).hexdigest()
            final = runtime.status()
            final_metrics = cast(dict[str, Any], final["metrics"])
            score = reward_weighted / absolute_reward if absolute_reward else 0.0
            outcomes = {
                "reward_weighted_acceptance": score,
                "plasticity_updates": float(final_metrics["plasticity_updates"]),
                "structural_changes": float(final_metrics["structural_changes"]),
                "resource_limit_violations": float(resource_violations),
            }
            seed_metrics[seed][condition.value] = outcomes
            runs.append(
                ScientificRun(
                    "EXP-GW-RESEARCH-PROGRAMME-R1",
                    condition.value,
                    seed,
                    {
                        "ticks_executed": runtime.tick,
                        "stop_reason": stop_reason,
                        **{key: value for key, value in outcomes.items()},
                        "scientific_evidence": False,
                        "automatic_evidence_promotion": False,
                        "human_review_status": "PENDING",
                    },
                    before,
                    after,
                    runtime_error,
                )
            )

    for rq_index, rq in enumerate(prereg_payload["research_questions"], start=1):
        differences: dict[str, list[float]] = {}
        for control in ("frozen", "random", "shuffle"):
            differences[control] = [
                seed_metrics[seed]["plastic"]["reward_weighted_acceptance"]
                - seed_metrics[seed][control]["reward_weighted_acceptance"]
                for seed in seeds
            ]
        bootstrap = random.Random(prereg_payload["analysis_plan"]["bootstrap_seed"])
        comparisons: dict[str, dict[str, float]] = {}
        for control, values in differences.items():
            resamples = []
            for _ in range(20_000):
                sample = [values[bootstrap.randrange(len(values))] for _ in values]
                resamples.append(sum(sample) / len(sample))
            resamples.sort()
            lower = resamples[int(0.025 * len(resamples))]
            comparisons[control] = {
                "lower_95_bound": lower,
                "mean_difference": sum(values) / len(values),
            }
        runs.append(
            ScientificRun(
                "EXP-GW-RESEARCH-PROGRAMME-R1",
                f"statistical_comparison:{rq}",
                0,
                {
                    "comparisons": comparisons,
                    "bootstrap_resamples": 20_000,
                    "human_review_status": "PENDING",
                    "scientific_evidence": False,
                    "automatic_evidence_promotion": False,
                },
                "",
                "",
                None,
            )
        )
    return runs


def run_gateway_plastic_functional(
    config: Config,
    seeds: tuple[int, ...] = tuple(range(2101, 2113)),
    ticks: int = 64,
) -> list[ScientificRun]:
    """Execute the frozen, independent-seed Gateway Plastic functional protocol.

    This runner deliberately fails closed unless an immutable R1 freeze and
    separate execution authorization exist. It produces exploratory DATA only
    and never promotes EVID.
    """
    root = Path(__file__).resolve().parents[2]
    freeze_path = (
        root
        / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json"
    )
    prereg_path = (
        root
        / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json"
    )
    if not freeze_path.is_file():
        raise ValueError("Gateway Plastic R1 freeze artifact is missing")
    if not prereg_path.is_file():
        raise ValueError("Gateway Plastic R1 preregistration is missing")
    freeze = cast(dict[str, Any], json.loads(freeze_path.read_text(encoding="utf-8")))
    prereg = cast(dict[str, Any], json.loads(prereg_path.read_text(encoding="utf-8")))
    if freeze.get("freeze_status") != "FROZEN":
        raise ValueError("Gateway Plastic R1 is not frozen")
    if freeze.get("execution_authorized") is not True:
        raise ValueError("Gateway Plastic R1 execution is not authorized")
    if freeze.get("automatic_evidence_promotion") is not False:
        raise ValueError("Gateway Plastic R1 cannot promote evidence")
    if ticks != 64:
        raise ValueError("Gateway Plastic R1 requires exactly 64 frozen ticks")
    if len(seeds) < 12 or len(set(seeds)) != len(seeds):
        raise ValueError("Gateway Plastic R1 requires at least 12 unique seeds")

    frames = (
        (1.0, 0.25, 0.5),
        (0.5, 1.0, 0.25),
        (0.25, 0.5, 1.0),
        (1.0, 0.75, 0.5),
    )
    frozen_prereg = dict(prereg)
    frozen_prereg["freeze"] = {
        "status": "FROZEN",
        "immutable_after_first_run": True,
        "human_review_required": True,
    }
    runs: list[ScientificRun] = []
    for seed in seeds:
        for condition in GatewayCondition:
            runtime = GatewayRuntime(
                limits=GatewayLimits(
                    max_events_per_tick=256,
                    max_spikes_per_tick=256,
                    max_queue_depth=256,
                    max_latency_ms=100.0,
                    max_memory_bytes=16 * 1024 * 1024,
                )
            )
            runtime.activate(
                condition,
                experiment_id="EXP-GW-PLASTIC-R1",
                seed=seed,
                preregistration=frozen_prereg,
                experiment_mode=True,
            )
            before = hashlib.sha256(
                json.dumps(runtime.status(), sort_keys=True, ensure_ascii=True).encode(
                    "utf-8"
                )
            ).hexdigest()
            weighted_acceptance = 0.0
            reward_total = 0.0
            resource_violations = 0
            runtime_error: str | None = None
            stop_reason = "complete_frozen_input_frames"
            for tick in range(ticks):
                frame = frames[tick % len(frames)]
                reward = (1.0 if tick % 8 < 4 else -0.25)
                try:
                    status = runtime.step(
                        source_activity=[frame[0], frame[1]],
                        target_activity=[frame[1], frame[2]],
                        reward=reward,
                        queue_depth=(tick % 17),
                        latency_ms=(1.0 + (tick % 5) * 0.25),
                        memory_bytes=1024 * (1 + tick % 32),
                    )
                except Exception as exc:
                    runtime_error = f"{type(exc).__name__}: {exc}"
                    stop_reason = "runtime_error"
                    break
                metrics = cast(dict[str, Any], status["metrics"])
                gateway_events = int(metrics["gateway_events"])
                dropped = int(metrics["dropped_events"])
                accepted = max(0, gateway_events - dropped)
                weighted_acceptance += accepted * reward
                reward_total += abs(reward)
                if status["resource_mode"] != "normal":
                    resource_violations += 1
                    stop_reason = "resource_limit"
                    break
            after = hashlib.sha256(
                json.dumps(runtime.status(), sort_keys=True, ensure_ascii=True).encode(
                    "utf-8"
                )
            ).hexdigest()
            ticks_executed = runtime.tick
            score = (
                weighted_acceptance / reward_total
                if reward_total > 0
                else 0.0
            )
            final_status = runtime.status()
            runs.append(
                ScientificRun(
                    experiment_id="EXP-GW-PLASTIC-R1",
                    condition=f"{condition.value}",
                    seed=seed,
                    metrics={
                        "ticks_executed": ticks_executed,
                        "fixed_frame_repeat": 16,
                        "reward_weighted_acceptance": float(score),
                        "plasticity_updates": int(
                            cast(dict[str, Any], final_status["metrics"])[
                                "plasticity_updates"
                            ]
                        ),
                        "resource_limit_violations": resource_violations,
                        "stop_reason": stop_reason,
                        "scientific_evidence": False,
                        "automatic_evidence_promotion": False,
                    },
                    state_digest_before=before,
                    state_digest_after=after,
                    runtime_error=runtime_error,
                )
            )
    return runs


def run_all(
    config: Config,
    seeds: tuple[int, ...] = (42, 43, 44),
    ticks: int = 1_000,
) -> list[ScientificRun]:
    """Run every registered science-suite runner under one traceable protocol."""
    groups = (
        ("ping", run_ping(config, seeds=seeds, ticks=ticks)),
        ("temporal", run_temporal(config, seeds=seeds, ticks=ticks)),
        ("stdp", run_stdp(config, seeds=seeds)),
        ("learning", run_learning_repeat(config, seeds=seeds)),
        ("time", run_time(config, seeds=seeds, ticks=ticks)),
        ("5d", run_5d(config, seeds=seeds, ticks=ticks)),
        ("regulation", run_regulation(config, seeds=seeds)),
    )
    return [
        ScientificRun(
            run.experiment_id,
            f"{group}:{run.condition}",
            run.seed,
            run.metrics,
            run.state_digest_before,
            run.state_digest_after,
            run.runtime_error,
        )
        for group, group_runs in groups
        for run in group_runs
    ]


def write_data(path: Path, runs: list[ScientificRun]) -> None:
    """Write deterministic run records as one JSON document."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([asdict(run) for run in runs], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _load(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError("configuration root must be a mapping")
    return cast(dict[str, Any], loaded)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/learning_experiment.yaml")
    parser.add_argument(
        "--output", default="research/generated/data/science_suite.json"
    )
    parser.add_argument("--ticks", type=int, default=1_000)
    args = parser.parse_args()
    config = _load(Path(args.config))
    started = time.perf_counter()
    runs = run_all(config, ticks=args.ticks)
    write_data(Path(args.output), runs)
    print(
        json.dumps(
            {
                "runs": len(runs),
                "ticks_requested": args.ticks,
                "duration_seconds": time.perf_counter() - started,
                "output": args.output,
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
