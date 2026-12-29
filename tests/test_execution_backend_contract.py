"""Canonical ExecutionBackend contract tests."""

from __future__ import annotations

import threading
from collections.abc import Mapping
from typing import Never

import pytest

from src.acceleration.cuda.recurrent import (
    CPUReferenceBackend,
    recurrent_fixture,
    recurrent_inputs_to_mapping,
)
from src.controller.runtime import RuntimeController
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


def test_runtime_controller_delegates_state_advance_to_backend() -> None:
    class NetworkOnly:
        def __init__(self) -> None:
            self.current_tick = 0
            self.synapse_count = 0
            self.queued_event_count = 0
            self.neuron_count = 1
            self.step_calls = 0

        def step(self) -> Never:
            self.step_calls += 1
            raise AssertionError("network.step must not be called behind a backend")

    network = NetworkOnly()
    backend = FakeBackend()
    backend.initialize({"model": "lif"}, 12345)
    controller = RuntimeController(network, backend=backend)

    telemetry = controller.run_ticks(3)

    assert telemetry.completed_ticks == 3
    assert backend.snapshot().tick == 3
    assert network.step_calls == 0


def test_backend_hooks_observe_each_intermediate_state() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 1

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = FakeBackend()
    controller = RuntimeController(Network(), backend=backend)
    observed: list[tuple[int, int, int, tuple[int, ...]]] = []
    controller.add_hook(
        lambda tick, result: observed.append(
            (tick, backend.tick, result.tick, result.spike_ids)
        )
    )

    controller.run_ticks(3)

    assert observed == [(1, 1, 0, ()), (2, 2, 1, ()), (3, 3, 2, ())]


def test_backend_snapshot_errors_are_not_hidden() -> None:
    class BrokenBackend(FakeBackend):
        def snapshot(self) -> BackendState:
            raise RuntimeError("snapshot failed")

    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 1

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    with pytest.raises(RuntimeError, match="snapshot failed"):
        RuntimeController(Network(), backend=BrokenBackend())


def test_backend_rejects_incomplete_run() -> None:
    class IncompleteBackend(FakeBackend):
        def run(self, ticks: int) -> RunResult:
            return RunResult(ticks, (), self.snapshot(), "f" * 64)

    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 1

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    controller = RuntimeController(Network(), backend=IncompleteBackend())
    with pytest.raises(RuntimeError, match="incomplete or inconsistent"):
        controller.run_ticks(3)
    assert controller.telemetry.completed_ticks == 0


def test_backend_rejects_unintegrated_network_homeostasis() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 1

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    class Homeostasis:
        enabled = True

        def update(self, _result: object) -> None:
            pass

    with pytest.raises(ValueError, match="homeostasis is not supported"):
        RuntimeController(Network(), Homeostasis(), backend=FakeBackend())


def test_cpu_backend_controller_restore_and_per_tick_hooks() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    backend = CPUReferenceBackend()
    backend.initialize(config, 12345)
    controller = RuntimeController(Network(), backend=backend)
    seen: list[tuple[int, int]] = []
    controller.add_pre_hook(lambda tick: seen.append((tick, backend.snapshot().tick)))
    checkpoint = controller.snapshot_backend()
    controller.run_ticks(3)
    first = controller.snapshot_backend()
    controller.restore_backend(checkpoint)
    controller.run_ticks(3)

    assert seen == [(0, 0), (1, 1), (2, 2)] * 2
    assert controller.snapshot_backend() == first
    assert controller.telemetry.tick == 3


def test_controller_live_input_tick_validates_before_advancement() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend)
    before = backend.snapshot()
    with pytest.raises(RuntimeError, match="does not match backend state"):
        controller.run_live_input_tick(1, [0.0] * 8)
    with pytest.raises(ValueError, match="finite"):
        controller.run_live_input_tick(0, [float("nan")] * 8)
    assert backend.snapshot() == before
    assert controller.telemetry.completed_ticks == 0

    result = controller.run_live_input_tick(0, [0.0] * 8)
    assert result.tick == controller.telemetry.tick == 1
    assert controller.telemetry.completed_ticks == 1


def test_controller_live_input_uses_step_and_checks_backend_identity() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    class StepOnlyBackend(CPUReferenceBackend):
        def run(self, ticks: int) -> RunResult:
            raise AssertionError("live input must use step, not run")

    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    backend = StepOnlyBackend()
    backend.initialize(config, 12345)
    other = StepOnlyBackend()
    other.initialize(config, 12345)
    controller = RuntimeController(Network(), backend=backend)
    before = backend.snapshot()
    with pytest.raises(RuntimeError, match="does not match backend state"):
        controller.run_live_input_tick(0, [0.0] * 8, expected_backend=other)
    assert backend.snapshot() == before
    result = controller.run_live_input_tick(0, [0.0] * 8, expected_backend=backend)
    assert result.tick == 1


def test_controller_live_input_hooks_allow_other_threads_to_read_telemetry() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend)
    observed: list[bool] = []

    def hook(_tick: int) -> None:
        finished = threading.Event()
        reader = threading.Thread(target=lambda: (controller.telemetry, finished.set()))
        reader.start()
        observed.append(finished.wait(timeout=1))
        reader.join(timeout=1)

    controller.add_pre_hook(hook)
    controller.run_live_input_tick(0, [0.0] * 8)
    assert observed == [True]


def test_controller_cannot_start_continuous_execution_during_live_input() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend)
    failures: list[str] = []

    checkpoint = controller.snapshot_backend()

    def hook(_tick: int) -> None:
        for operation in (
            controller.start,
            lambda: controller.run_ticks(1),
            lambda: controller.restore_backend(checkpoint),
        ):
            try:
                operation()
            except RuntimeError as error:
                failures.append(str(error))

    controller.add_pre_hook(hook)
    controller.run_live_input_tick(0, [0.0] * 8)
    assert failures == [
        "a live input tick is in progress",
        "a live input tick is in progress",
        "backend initialization and restore require a stopped controller",
    ]
    assert controller.telemetry.tick == 1


def test_controller_live_input_rejects_backend_replacement_in_pre_hook() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("native network must not advance")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend)
    controller.add_pre_hook(lambda _tick: setattr(controller, "backend", None))
    with pytest.raises(RuntimeError, match="backend changed during pre-tick hooks"):
        controller.run_live_input_tick(0, [0.0] * 8)
    assert backend.snapshot().tick == 0


def test_controller_live_input_rejects_pre_hook_advancement() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend)
    controller.add_pre_hook(lambda tick: backend.step(tick))
    with pytest.raises(
        RuntimeError, match="backend tick changed during pre-tick hooks"
    ):
        controller.run_live_input_tick(0, [0.0] * 8)
    assert backend.snapshot().tick == 1
    assert controller.telemetry.completed_ticks == 0


def test_controller_live_input_rejects_continuous_execution() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 8

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(
            recurrent_fixture(n_neurons=8, ticks=4, model="lif")
        ),
        12345,
    )
    controller = RuntimeController(Network(), backend=backend, batch_size=1)
    failures: list[str] = []
    unchanged: list[bool] = []
    done = threading.Event()

    def pre_hook(tick: int) -> None:
        before = backend.snapshot()
        try:
            controller.run_live_input_tick(tick, [1.0] * 8)
        except RuntimeError as error:
            failures.append(str(error))
        finally:
            unchanged.append(backend.snapshot() == before)
            controller.stop()
            done.set()

    controller.add_pre_hook(pre_hook)
    controller.start()
    assert done.wait(timeout=3)
    assert failures == ["backend live input ticks require a stopped controller"]
    assert unchanged == [True]


def test_backend_restore_is_rejected_during_continuous_execution() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 1

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend = FakeBackend()
    controller = RuntimeController(Network(), backend=backend, batch_size=1)
    checkpoint = controller.snapshot_backend()
    done = threading.Event()
    failures: list[str] = []

    def hook(_tick: int, _result: object) -> None:
        try:
            controller.restore_backend(checkpoint)
        except RuntimeError as error:
            failures.append(str(error))
        finally:
            controller.stop()
            done.set()

    controller.add_hook(hook)
    controller.start()
    assert done.wait(timeout=3)
    assert failures == [
        "backend initialization and restore require a stopped controller"
    ]
    assert backend.tick == 1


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


@pytest.mark.parametrize(
    ("ticks_requested", "step_ticks", "final_tick"),
    [(3, (1, 2), 3), (2, (1, 1), 1), (2, (1, 3), 3), (2, (1, 2), 3)],
)
def test_execution_backend_parity_rejects_identically_incomplete_runs(
    ticks_requested: int, step_ticks: tuple[int, ...], final_tick: int
) -> None:
    steps = tuple(
        StepResult(tick, (0,), "step", {"voltage": (1.0,), "adaptation": (0.0,)})
        for tick in step_ticks
    )
    run = RunResult(
        ticks_requested, steps, BackendState(final_tick, {}, "final"), "fingerprint"
    )
    result = compare_execution_backend_runs(run, run)
    assert result["passed"] is False
    assert result["tick_aligned"] is False
    assert result["reference_tick_error"]
    assert result["candidate_tick_error"]


def test_execution_backend_parity_rejects_empty_per_tick_metric() -> None:
    steps = (
        StepResult(1, (0,), "step-1", {"voltage": (1.0,), "adaptation": (0.0,)}),
        StepResult(2, (), "step-2", {"voltage": (), "adaptation": (0.0,)}),
    )
    run = RunResult(2, steps, BackendState(2, {}, "final"), "fingerprint")
    result = compare_execution_backend_runs(run, run)
    assert result["passed"] is False
    metrics = result["D2_state_metrics"]
    assert isinstance(metrics, dict)
    voltage = metrics["voltage"]
    assert isinstance(voltage, dict)
    assert voltage["failure_reason"]


def test_execution_backend_parity_allows_matched_dynamic_metric_shapes() -> None:
    steps = (
        StepResult(1, (0,), "step-1", {"voltage": (1.0,), "adaptation": (0.0,)}),
        StepResult(2, (), "step-2", {"voltage": (1.0, 2.0), "adaptation": (0.0, 0.0)}),
    )
    run = RunResult(2, steps, BackendState(2, {}, "final"), "fingerprint")
    assert compare_execution_backend_runs(run, run)["passed"] is True


def test_execution_backend_parity_accepts_complete_continuation() -> None:
    steps = (
        StepResult(6, (0,), "step-6", {"voltage": (1.0,), "adaptation": (0.0,)}),
        StepResult(7, (), "step-7", {"voltage": (1.0,), "adaptation": (0.0,)}),
    )
    run = RunResult(2, steps, BackendState(7, {}, "final"), "fingerprint")
    assert compare_execution_backend_runs(run, run)["passed"] is True


def test_execution_backend_parity_accepts_cpu_reference_continuation() -> None:
    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    backend = CPUReferenceBackend()
    backend.initialize(config, 12345)
    backend.run(1)
    continued = backend.run(3)

    assert (
        compare_execution_backend_runs(continued, continued, require_non_empty=False)[
            "passed"
        ]
        is True
    )
