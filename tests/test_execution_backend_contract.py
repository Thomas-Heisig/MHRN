"""Canonical ExecutionBackend contract tests."""

from __future__ import annotations

from collections.abc import Mapping

import pytest

from src.runtime.backend import (
    BackendCapabilities,
    BackendCheckpoint,
    BackendState,
    ExecutionBackend,
    RunResult,
    StepResult,
)
from src.verification.parity import compare_execution_backend_runs


class FakeBackend:
    def __init__(self) -> None:
        self.tick = 0

    def initialize(self, config: Mapping[str, object], seed: int) -> None:
        assert seed >= 0
        assert isinstance(config, Mapping)
        self.tick = 0

    def step(self, tick: int) -> StepResult:
        self.tick = tick + 1
        return StepResult(
            self.tick,
            (),
            f"state-{self.tick}",
            {"tick": self.tick},
        )

    def run(self, ticks: int) -> RunResult:
        steps = tuple(self.step(self.tick) for _ in range(ticks))
        return RunResult(ticks, steps, self.snapshot(), "f" * 64)

    def snapshot(self) -> BackendState:
        return BackendState(self.tick, {"tick": self.tick}, f"state-{self.tick}")

    def restore(self, state: BackendState) -> None:
        self.tick = state.tick

    def capabilities(self) -> BackendCapabilities:
        return BackendCapabilities(
            supports_recurrent=True,
            supports_plasticity=False,
            supports_pan_hyperstate=False,
            supports_structural_plasticity=False,
            max_neurons=1024,
            max_ticks=2000,
            deterministic=True,
        )


def test_fake_backend_satisfies_runtime_protocol() -> None:
    backend = FakeBackend()
    assert isinstance(backend, ExecutionBackend)
    backend.initialize({"model": "lif"}, 12345)
    result = backend.run(2)
    assert result.final_state.tick == 2
    backend.restore(BackendState(1, {"tick": 1}, "state-1"))
    assert backend.snapshot().tick == 1


def test_backend_state_rejects_opaque_non_serializable_payload() -> None:
    with pytest.raises(ValueError, match="canonical JSON-serializable"):
        BackendState(0, {"bad": object()}, "digest")


def test_backend_checkpoint_roundtrips_identity_and_execution_fingerprint() -> None:
    checkpoint = BackendCheckpoint(
        schema_version=1,
        backend_name="cpu-reference",
        backend_version="v1",
        state=BackendState(7, {"backend": "v1", "tick": 7}, "state-digest"),
        execution_fingerprint="a" * 64,
    )

    assert BackendCheckpoint.from_json(checkpoint.to_json()) == checkpoint


def test_backend_checkpoint_rejects_state_from_another_backend_version() -> None:
    with pytest.raises(ValueError, match="version mismatch"):
        BackendCheckpoint(
            schema_version=1,
            backend_name="cpu-reference",
            backend_version="v2",
            state=BackendState(7, {"backend": "v1", "tick": 7}, "state-digest"),
            execution_fingerprint="a" * 64,
        )


def _backend_run(
    *,
    spikes: tuple[int, ...] = (2,),
    voltage: tuple[float, ...] = (-64.5, -63.0),
    fingerprint: str = "a" * 64,
) -> RunResult:
    steps = (
        StepResult(1, spikes, "step-1", {"voltage": voltage, "adaptation": (0.1, 0.2)}),
        StepResult(2, (), "step-2", {"voltage": voltage, "adaptation": (0.2, 0.3)}),
    )
    final = BackendState(2, {"tick": 2}, "state-2")
    return RunResult(2, steps, final, fingerprint)


def test_execution_backend_parity_compares_d1_d2_and_keeps_fingerprints_as_provenance() -> (
    None
):
    result = compare_execution_backend_runs(
        _backend_run(fingerprint="a" * 64),
        _backend_run(voltage=(-64.50001, -63.0), fingerprint="b" * 64),
    )

    assert result["passed"] is True
    assert result["tick_aligned"] is True
    assert result["reference_fingerprint"] != result["candidate_fingerprint"]


def test_execution_backend_parity_fails_closed_for_event_and_state_mismatch() -> None:
    result = compare_execution_backend_runs(
        _backend_run(),
        _backend_run(spikes=(1,), voltage=(-60.0, -63.0)),
    )

    assert result["passed"] is False
    d1_result = result["D1_spike_event_parity"]
    assert isinstance(d1_result, dict)
    assert d1_result["passed"] is False
    state_results = result["D2_state_metrics"]
    assert isinstance(state_results, dict)
    voltage_result = state_results["voltage"]
    assert isinstance(voltage_result, dict)
    assert voltage_result["passed"] is False


def test_execution_backend_parity_rejects_invalid_tolerances() -> None:
    for tolerance in (float("inf"), 10**1000):
        with pytest.raises(ValueError, match="tolerances"):
            compare_execution_backend_runs(
                _backend_run(),
                _backend_run(),
                metric_tolerances={"voltage": tolerance},
            )


def test_execution_backend_parity_rejects_tick_and_metric_shape_mismatches() -> None:
    reference = _backend_run()
    mismatched_tick_run = RunResult(
        3,
        reference.steps,
        BackendState(3, {"tick": 3}, "state-3"),
        reference.execution_fingerprint,
    )
    tick_result = compare_execution_backend_runs(reference, mismatched_tick_run)
    assert tick_result["passed"] is False
    assert tick_result["tick_aligned"] is False

    missing_metric_step = StepResult(1, (2,), "step-1", {})
    missing_metric_run = RunResult(
        2,
        (missing_metric_step, reference.steps[1]),
        reference.final_state,
        reference.execution_fingerprint,
    )
    metric_result = compare_execution_backend_runs(reference, missing_metric_run)
    assert metric_result["passed"] is False
    state_results = metric_result["D2_state_metrics"]
    assert isinstance(state_results, dict)
    voltage_result = state_results["voltage"]
    assert isinstance(voltage_result, dict)
    assert voltage_result["passed"] is False
