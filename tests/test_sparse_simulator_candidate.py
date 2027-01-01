from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from scripts import run_sparse_simulator_benchmark as sparse


def test_sparse_preflight_default_performs_no_execution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        sparse.psutil, "virtual_memory", lambda: SimpleNamespace(available=16 * 1024**3)
    )
    monkeypatch.setattr(sparse, "run_tier", lambda *_: pytest.fail("must not execute"))
    report = sparse.run_sparse_tier(5000, memory_budget_bytes=2 * 1024**3)
    assert report["status"] == "prepared_not_executed"
    assert report["passed"] is None and report["data"] is None
    assert report["scientific_evidence"] is False


def test_sparse_preflight_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        sparse.psutil, "virtual_memory", lambda: SimpleNamespace(available=2 * 1024**3)
    )
    monkeypatch.setattr(sparse, "run_tier", lambda *_: pytest.fail("must not execute"))
    report = sparse.run_sparse_tier(
        100000, memory_budget_bytes=2 * 1024**3, execute=True
    )
    assert report["status"] == "blocked_preflight"
    with pytest.raises(ValueError, match="locked sparse"):
        sparse.run_sparse_tier(100001, memory_budget_bytes=2 * 1024**3, execute=True)


def test_sparse_executor_checks_exact_requested_tier_and_returns_no_science(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        sparse.psutil, "virtual_memory", lambda: SimpleNamespace(available=16 * 1024**3)
    )

    def fake(tier: int, ticks: int, seed: int, edges: int) -> dict[str, Any]:
        assert (tier, ticks, seed, edges) == (5000, 20, 42, 2)
        return dict(
            neurons=tier,
            synapses=10000,
            ticks=ticks,
            build_seconds=0.1,
            initialization_seconds=0.1,
            simulation_only_seconds=0.2,
            codegen_seconds=None,
            neurons_per_second=100.0,
            synapses_per_second=100.0,
            python_peak_memory_bytes=1000,
            semantic_parity="not_applicable_scaling_workload",
        )

    monkeypatch.setattr(sparse, "run_tier", fake)
    report = sparse.run_sparse_tier(5000, memory_budget_bytes=2 * 1024**3, execute=True)
    assert report["status"] == "completed" and report["passed"] is True
    assert report["automatic_evidence_promotion"] is False
    monkeypatch.setattr(sparse, "run_tier", lambda *a: {**fake(*a), "synapses": 0})
    failed = sparse.run_sparse_tier(5000, memory_budget_bytes=2 * 1024**3, execute=True)
    assert failed["status"] == "failed" and failed["passed"] is False


def test_plastic_phase_metrics_are_explicit_and_keep_legacy_observations() -> None:
    from scripts.benchmark_plastic_network import run_benchmark

    result = run_benchmark(
        neuron_count=40,
        synapse_count=80,
        epochs=8,
        seed=7,
        memory_budget_bytes=2097152,
        stability_interval=2,
    )
    assert all(
        result[field] >= 0
        for field in (
            "build_seconds",
            "initialization_seconds",
            "simulation_and_capture_seconds",
            "python_setup_peak_bytes",
        )
    )
    assert result["simulation_and_capture_seconds"] == result["simulation_seconds"]
    assert result["python_setup_peak_bytes"] == result["tracemalloc_peak_bytes"]
    assert result["codegen_seconds"] is None
    assert result["scientific_evidence"] is False
    assert result["learning_stats"]["stdp_weight_updates"] > 0
