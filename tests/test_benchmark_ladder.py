from __future__ import annotations

import json
from typing import Literal, TypedDict

import pytest

from scripts.benchmark_ladder import run_tier
from scripts.benchmark_plastic_network import assess_stability, run_benchmark


class _TopologyReplayBenchmarkOptions(TypedDict):
    neuron_count: int
    synapse_count: int
    epochs: int
    memory_budget_bytes: int
    plasticity_mode: Literal["off"]


def test_scaling_tier_reports_neuron_and_synapse_profile() -> None:
    report = run_tier(
        neuron_count=100,
        ticks=2,
        seed=42,
        connections_per_neuron=2,
    )

    assert report["neurons"] == 100
    assert report["synapses"] > 0
    assert report["connections_per_neuron_requested"] == 2
    assert report["build_seconds"] >= 0
    assert report["initialization_seconds"] >= 0
    assert report["construction_seconds"] == pytest.approx(
        report["build_seconds"] + report["initialization_seconds"], abs=1e-6
    )
    assert report["simulation_only_seconds"] >= 0
    assert report["codegen_seconds"] is None
    assert report["semantic_parity"] == "not_applicable_scaling_workload"
    assert report["ticks_per_second"] > 0
    assert report["neurons_per_second"] > 0
    assert report["synapses_per_second"] > 0


def test_plastic_scale_benchmark_runs_bounded_learning_and_reports_stability() -> None:
    report = run_benchmark(
        neuron_count=40,
        synapse_count=80,
        epochs=2,
        seed=7,
        memory_budget_bytes=2 * 1024**2,
        stability_interval=1,
    )

    assert report["neurons"] == 40
    assert report["synapses"] == 80
    assert report["learning_stats"]["reward_weight_updates"] > 0
    assert report["estimated_synapse_candidate_visits_per_second"] > 0
    assert report["final_weights_finite"] is True
    assert report["final_out_of_bounds_weights"] == 0
    assert report["stability_invariants_passed"] is True
    assert 0 <= report["final_at_lower_bound_fraction"] <= 1
    assert report["workload"]["reward_per_epoch"] == 1.0
    assert len(report["benchmark_source_sha256"]) == 64
    assert "firing_rate_homeostasis" in report["workload"]["mechanisms_excluded"]
    assert "cpu" in report
    assert report["stage3_target_range"]["lower_bound_covered"] is False


def test_plastic_scale_benchmark_refuses_excessive_memory_estimate() -> None:
    import pytest

    with pytest.raises(ValueError, match="exceeds memory budget"):
        run_benchmark(
            neuron_count=40,
            synapse_count=80,
            epochs=1,
            memory_budget_bytes=1,
        )


def test_plastic_scale_off_control_keeps_weights_and_reports_activity() -> None:
    report = run_benchmark(
        neuron_count=40,
        synapse_count=80,
        epochs=8,
        seed=7,
        memory_budget_bytes=2 * 1024**2,
        stability_interval=2,
        plasticity_mode="off",
    )

    assert report["learning_stats"]["updates"] == 0
    assert report["learning_stats"]["reward_weight_updates"] == 0
    assert report["final_weights_finite"] is True
    assert report["functional_activity_passed"] is True
    assert report["weight_diversity_required"] is False
    assert report["stability_invariants_passed"] is True


def test_symmetric_stdp_heterogeneous_profile_distinguishes_synapses() -> None:
    report = run_benchmark(
        neuron_count=40,
        synapse_count=80,
        epochs=8,
        seed=7,
        memory_budget_bytes=2 * 1024**2,
        stability_interval=2,
        plasticity_mode="symmetric",
    )

    assert report["workload"]["stdp"]["a_minus"] == report["workload"]["stdp"]["a_plus"]
    assert report["final_weights_finite"] is True
    assert report["final_at_lower_bound_fraction"] < 1.0
    assert report["stability_snapshots"][-1]["weight_variance"] > 1e-12
    assert report["weight_diversity_passed"] is True


def test_numeric_bounds_do_not_mistake_zero_weight_collapse_for_functional_stability() -> (
    None
):
    assessment = assess_stability(
        [
            {
                "finite_weights": True,
                "out_of_bounds_weights": 0,
                "active_weight_fraction": 0.0,
                "weight_variance": 0.0,
            }
        ],
        final_epoch_source_spikes=1,
        final_epoch_target_spikes=1,
        weight_diversity_required=False,
    )

    assert assessment["numeric_stability_passed"] is True
    assert assessment["functional_activity_passed"] is False
    assert assessment["stability_invariants_passed"] is False


def test_benchmark_seed_replays_topology_and_changes_it_across_seeds() -> None:
    shared: _TopologyReplayBenchmarkOptions = {
        "neuron_count": 40,
        "synapse_count": 80,
        "epochs": 1,
        "memory_budget_bytes": 2 * 1024**2,
        "plasticity_mode": "off",
    }
    first = run_benchmark(seed=42, **shared)
    replay = run_benchmark(seed=42, **shared)
    independent = run_benchmark(seed=43, **shared)

    assert first["topology_sha256"] == replay["topology_sha256"]
    assert first["topology_sha256"] != independent["topology_sha256"]


def test_upper_stage3_point_requires_explicit_host_authorization() -> None:
    with pytest.raises(ValueError, match="upper-host-authorization"):
        run_benchmark(
            neuron_count=100_000,
            synapse_count=10_000_000,
            epochs=1,
            memory_budget_bytes=30 * 1024**3,
        )


def test_upper_stage3_point_rejects_not_authorized_contract(tmp_path) -> None:
    contract = tmp_path / "host.json"
    contract.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "status": "NOT_AUTHORIZED",
                "execution": {"authorized": False},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="not granted"):
        run_benchmark(
            neuron_count=100_000,
            synapse_count=10_000_000,
            epochs=1,
            memory_budget_bytes=30 * 1024**3,
            upper_host_authorization=contract,
        )
