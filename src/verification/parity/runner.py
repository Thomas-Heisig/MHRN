"""Canonical comparison of bounded Builder-shaped backend results."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from src.runtime.backend import RunResult

from .contract import ParityClass, ParityResult
from .d1_spikes import exact_spike_parity
from .d2_state import max_abs_error, state_vector_parity
from .d3_behavior import exact_behavior_parity
from .fingerprint import config_fingerprint, execution_fingerprint


def _fingerprint(result: Mapping[str, Any], backend_name: str) -> str:
    config = result.get("config")
    config_map = dict(config) if isinstance(config, Mapping) else {}
    seed = int(config_map.get("seed", 0))
    ticks = max(1, int(config_map.get("ticks", 1)))
    return execution_fingerprint(
        seed=seed,
        config_hash=config_fingerprint(config_map),
        backend_name=backend_name,
        backend_version="builder-v1",
        ticks=ticks,
    )


def _backend_metric_values(result: RunResult, name: str) -> list[list[float]]:
    values_by_step: list[list[float]] = []
    for step in result.steps:
        raw = step.metrics.get(name)
        if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
            raise ValueError(f"backend metric {name!r} must be a numeric sequence")
        step_values: list[float] = []
        for value in raw:
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"backend metric {name!r} contains invalid values")
            step_values.append(float(value))
        if not step_values:
            raise ValueError(f"backend metric {name!r} must not be empty at any tick")
        values_by_step.append(step_values)
    return values_by_step


def _run_tick_error(result: RunResult) -> str | None:
    requested = result.ticks_requested
    final_tick = result.final_state.tick
    if type(requested) is not int or requested < 1:
        return "ticks_requested must be a positive integer"
    if type(final_tick) is not int or final_tick < requested:
        return "final tick cannot precede the requested run"
    if len(result.steps) != requested:
        return "step count does not match ticks_requested"
    first_tick = final_tick - requested + 1
    if any(
        type(step.tick) is not int or step.tick != first_tick + index
        for index, step in enumerate(result.steps)
    ):
        return "step ticks must be consecutive and end at the final tick"
    return None


def compare_execution_backend_runs(
    reference: RunResult,
    candidate: RunResult,
    *,
    metric_tolerances: Mapping[str, float] | None = None,
    require_non_empty: bool = True,
) -> dict[str, object]:
    """Compare canonical D1/D2 outputs from two ExecutionBackend runs.

    Backend identity is reported as provenance, not compared for equality.
    Each compared state metric must be a per-step numeric sequence with a
    fail-closed tolerance.
    """

    tolerances = (
        {"voltage": 1.0e-4, "adaptation": 1.0e-4}
        if metric_tolerances is None
        else dict(metric_tolerances)
    )
    if not tolerances:
        raise ValueError("at least one backend metric tolerance is required")
    for name, tolerance in tolerances.items():
        if (
            not isinstance(name, str)
            or not name
            or isinstance(tolerance, bool)
            or not isinstance(tolerance, (int, float))
        ):
            raise ValueError(
                "backend metric tolerances must be finite and non-negative"
            )
        try:
            finite_tolerance = math.isfinite(float(tolerance))
        except OverflowError:
            finite_tolerance = False
        if not finite_tolerance or tolerance < 0:
            raise ValueError(
                "backend metric tolerances must be finite and non-negative"
            )

    reference_ticks = tuple(step.tick for step in reference.steps)
    candidate_ticks = tuple(step.tick for step in candidate.steps)
    reference_tick_error = _run_tick_error(reference)
    candidate_tick_error = _run_tick_error(candidate)
    tick_aligned = (
        reference_tick_error is None
        and candidate_tick_error is None
        and reference.ticks_requested == candidate.ticks_requested
        and reference_ticks == candidate_ticks
        and reference.final_state.tick == candidate.final_state.tick
    )
    reference_events = tuple(
        (step.tick, neuron_id) for step in reference.steps for neuron_id in step.spikes
    )
    candidate_events = tuple(
        (step.tick, neuron_id) for step in candidate.steps for neuron_id in step.spikes
    )
    d1 = exact_spike_parity(
        reference_events,
        candidate_events,
        require_non_empty=require_non_empty,
    )

    d2_results: dict[str, object] = {}
    d2_passed = True
    for name, tolerance in tolerances.items():
        try:
            reference_values = _backend_metric_values(reference, name)
            candidate_values = _backend_metric_values(candidate, name)
            if len(reference_values) != len(candidate_values) or any(
                len(reference_step) != len(candidate_step)
                for reference_step, candidate_step in zip(
                    reference_values,
                    candidate_values,
                )
            ):
                raise ValueError(
                    f"backend metric {name!r} has mismatched per-step shapes"
                )
            state_result = state_vector_parity(
                [value for step in reference_values for value in step],
                [value for step in candidate_values for value in step],
                tolerance=float(tolerance),
            )
        except (TypeError, ValueError, OverflowError) as error:
            state_result = ParityResult(
                ParityClass.D2,
                passed=False,
                details={
                    "max_abs_error": None,
                    "tolerance": float(tolerance),
                    "failure_reason": str(error),
                },
            )
        d2_results[name] = state_result.to_mapping()
        d2_passed = d2_passed and state_result.passed

    return {
        "passed": tick_aligned and d1.passed and d2_passed,
        "tick_aligned": tick_aligned,
        "reference_tick_error": reference_tick_error,
        "candidate_tick_error": candidate_tick_error,
        "D1_spike_event_parity": d1.to_mapping(),
        "D2_state_metrics": d2_results,
        "reference_fingerprint": reference.execution_fingerprint,
        "candidate_fingerprint": candidate.execution_fingerprint,
        "scientific_evidence": False,
    }


def compare_builder_runs(
    cpu: dict[str, Any],
    gpu: dict[str, Any],
) -> dict[str, object]:
    try:
        execution = gpu["execution"]
        actual_gpu = (
            execution["neuron_backend"] in {"cuda_membrane", "cuda_pan"}
            and execution["gpu_membrane_ticks"] > 0
        )
        d1_result = exact_spike_parity(
            cpu["monitors"]["spikes"],
            gpu["monitors"]["spikes"],
        )
        digest_exact = (
            bool(cpu["monitors"]["full_spike_digest"])
            and cpu["monitors"]["full_spike_digest"]
            == gpu["monitors"]["full_spike_digest"]
        )
        d1 = d1_result.passed and digest_exact

        left = [v for row in cpu["monitors"]["state_samples"] for v in row["v"]]
        right = [v for row in gpu["monitors"]["state_samples"] for v in row["v"]]
        error = max_abs_error(left, right)

        cpu_loop = cpu["closed_loop"]
        gpu_loop = gpu["closed_loop"]
        embodied = "sandbox" in cpu or "sandbox" in gpu
        body_left = (
            cpu["sandbox"]["full_trajectory_digest"]
            if embodied and "sandbox" in cpu
            else None
        )
        body_right = (
            gpu["sandbox"]["full_trajectory_digest"]
            if embodied and "sandbox" in gpu
            else None
        )
        d3_result = exact_behavior_parity(
            reference_actions=cpu_loop["action_history"],
            candidate_actions=gpu_loop["action_history"],
            reference_targets=cpu_loop["target_history"],
            candidate_targets=gpu_loop["target_history"],
            reference_rewards=cpu_loop["reward_history"],
            candidate_rewards=gpu_loop["reward_history"],
            reference_body_digest=body_left,
            candidate_body_digest=body_right,
        )
        d3 = d3_result.passed

        pan_error: float | None = None
        synapse_error: float | None = None
        resource_error: float | None = None
        queue_error: float | None = None
        rng_exact: bool | None = None
        state_ok = True

        if "research_state" in cpu and "research_state" in gpu:
            left_state, right_state = cpu["research_state"], gpu["research_state"]
            left_edges = left_state["synapses"]["edges"]
            right_edges = right_state["synapses"]["edges"]
            topology = [(e[0], e[1], e[3]) for e in left_edges] == [
                (e[0], e[1], e[3]) for e in right_edges
            ]
            synapse_error = max_abs_error(
                [e[2] for e in left_edges], [e[2] for e in right_edges]
            )
            resource_error = max_abs_error(
                left_state["release_resources"]
                + left_state["eligibility"]
                + left_state["neuron_traces"],
                right_state["release_resources"]
                + right_state["eligibility"]
                + right_state["neuron_traces"],
            )
            queue_error = max_abs_error(
                [x for row in left_state["pending_currents"] for x in row],
                [x for row in right_state["pending_currents"] for x in row],
            )
            rng_exact = left_state["rng_state"] == right_state["rng_state"]
            state_ok = (
                topology
                and synapse_error <= 1e-12
                and resource_error <= 1e-12
                and queue_error <= 1e-12
                and rng_exact
                and left_state["last_spike"] == right_state["last_spike"]
                and left_state["eligibility_last_tick"]
                == right_state["eligibility_last_tick"]
            )

            pan_left, pan_right = left_state["pan_states"], right_state["pan_states"]
            if any(pan_left):

                def numeric(states: list[dict[str, Any]]) -> list[float]:
                    return [
                        float(value)
                        for state in states
                        for key in sorted(state)
                        for value in (
                            state[key] if isinstance(state[key], list) else [state[key]]
                        )
                    ]

                pan_error = max_abs_error(numeric(pan_left), numeric(pan_right))
                state_ok = (
                    state_ok
                    and pan_error <= 1e-12
                    and [sorted(s) for s in pan_left] == [sorted(s) for s in pan_right]
                )

        if execution["neuron_backend"] == "cuda_pan":
            state_ok = (
                state_ok
                and pan_error is not None
                and execution.get("gpu_pan_source_calls", 0)
                == execution.get("gpu_pan_feedback_calls", 0)
                and execution.get("gpu_pan_population_calls", 0)
                == execution["gpu_membrane_ticks"]
                and execution.get("gpu_neuron_trace_ticks", 0)
                == execution["gpu_membrane_ticks"]
                and execution.get("gpu_delay_consumed_ticks", 0)
                == execution["gpu_membrane_ticks"]
                and execution.get("gpu_pan_ticks", 0) == execution["gpu_membrane_ticks"]
            )

        cpu_fp = _fingerprint(cpu, "cpu")
        gpu_fp = _fingerprint(gpu, str(execution["neuron_backend"]))
        return {
            "passed": actual_gpu and d1 and error <= 1e-4 and d3 and state_ok,
            "D2_full_pan_state_max_error": pan_error,
            "D2_full_synaptic_weight_max_error": synapse_error,
            "D2_STP_eligibility_max_error": resource_error,
            "D2_pending_current_max_error": queue_error,
            "RNG_builder_state_exact": rng_exact,
            "gpu_pan_source_calls": execution.get("gpu_pan_source_calls", 0),
            "gpu_pan_population_calls": execution.get("gpu_pan_population_calls", 0),
            "gpu_neuron_trace_ticks": execution.get("gpu_neuron_trace_ticks", 0),
            "gpu_delay_consumed_ticks": execution.get("gpu_delay_consumed_ticks", 0),
            "gpu_synaptic_emissions": execution.get("gpu_synaptic_emissions", 0),
            "gpu_synaptic_plasticity_calls": execution.get(
                "gpu_synaptic_plasticity_calls", 0
            ),
            "gpu_synaptic_reward_calls": execution.get("gpu_synaptic_reward_calls", 0),
            "D1_full_spike_digest_exact": d1,
            "D2_sampled_voltage_max_error": error,
            "D3_actions_targets_rewards_exact": d3,
            "D3_full_body_trajectory_exact": (
                d3_result.details.get("body_exact") if embodied else None
            ),
            "cpu_execution_fingerprint": cpu_fp,
            "gpu_execution_fingerprint": gpu_fp,
            "gpu_membrane_ticks": execution["gpu_membrane_ticks"],
            "gpu_pan_feedback_calls": execution.get("gpu_pan_feedback_calls", 0),
            "scope": (
                "REAL_BUILDER_CUDA_PAN_SYNAPSES_RESIDENT_QUEUE_CPU_WORLD"
                if execution["neuron_backend"] == "cuda_pan"
                else "REAL_BUILDER_CUDA_MEMBRANE_CPU_SYNAPSES_AND_ENVIRONMENT"
            ),
            "full_gpu_pan": False,
            "scientific_evidence": False,
        }
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return {
            "passed": False,
            "failure_reason": str(exc),
            "scientific_evidence": False,
        }
