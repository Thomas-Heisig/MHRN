import math
from dataclasses import dataclass

import pytest

from src.controller.runtime import ControllerState, RuntimeController, StepResultLike
from src.core.network import Brain5DConfig, NeuralNetwork, StepResult
from src.homeostasis import HomeostasisEngine
from src.runtime.network_execution import NativeNetworkExecution


@dataclass
class Result:
    spikes_this_tick: int = 1


class Network:
    def __init__(self) -> None:
        self._tick = 0

    @property
    def current_tick(self) -> int:
        return self._tick

    @property
    def synapse_count(self) -> int:
        return 2

    @property
    def queued_event_count(self) -> int:
        return 0

    @property
    def neuron_count(self) -> int:
        return 3

    def step(self) -> Result:
        self._tick += 1
        return Result()


def test_operator_can_run_exact_ticks() -> None:
    controller = RuntimeController(Network())
    telemetry = controller.run_ticks(5)
    assert telemetry.tick == 5
    assert telemetry.spikes_this_batch == 5
    assert controller.state == ControllerState.IDLE


def test_alpha5_runtime_aliases_preserve_bounded_execution() -> None:
    controller = RuntimeController(Network(), max_manual_ticks=10)

    assert controller.single_step().tick == 1
    assert controller.run_loop(9).tick == 10
    with pytest.raises(ValueError):
        controller.run_ticks(11)


def test_runtime_clock_reports_target_and_realtime_ratio() -> None:
    controller = RuntimeController(Network(), target_hz=1000.0)
    telemetry = controller.run_ticks(2)

    assert telemetry.target_hz == 1000.0
    assert telemetry.ticks_per_second > 0.0
    assert telemetry.simulation_speed_ratio == telemetry.ticks_per_second / 1000.0
    assert telemetry.tick_latency_ms >= 0.0
    assert telemetry.jitter_ms >= 0.0
    assert telemetry.runtime_mode in {"TARGETED", "COMPUTE LIMITED"}
    assert telemetry.tick_profile is not None


def test_runtime_clock_none_is_unlimited_max_mode() -> None:
    telemetry = RuntimeController(Network()).run_ticks(1)

    assert telemetry.target_hz is None
    assert telemetry.runtime_mode == "MAX"


def test_runtime_profile_exposes_all_full_stack_phase_slots() -> None:
    controller = RuntimeController(Network())
    controller.add_hook(
        lambda _tick, _result: controller.record_phase("learning", 1.25)
    )
    telemetry = controller.run_ticks(1)

    assert telemetry.tick_profile is not None
    assert math.isclose(
        telemetry.tick_profile["learning"], 1.25, rel_tol=1e-6, abs_tol=1e-12
    )
    assert telemetry.tick_profile["homeostasis"] == 0.0
    assert telemetry.tick_profile["structural"] == 0.0
    assert telemetry.tick_profile["embodiment"] == 0.0
    assert telemetry.tick_profile["neural_symbiosis_msba"] == 0.0
    assert telemetry.tick_profile["dashboard_telemetry"] == 0.0
    assert telemetry.tick_profile["storage"] == 0.0

    with pytest.raises(ValueError, match="unknown runtime profile phase"):
        controller.record_phase("unknown", 1.0)


@pytest.mark.parametrize(
    "with_regulator,with_hook",
    [(False, False), (True, False), (False, True), (True, True)],
)
def test_native_batch_preserves_per_tick_homeostasis_and_hook_order(
    with_regulator: bool, with_hook: bool
) -> None:
    class BatchedNetwork(Network):
        def __init__(self) -> None:
            super().__init__()
            self.regulation = 0
            self.observed_regulation: list[int] = []
            self.batch_calls = 0

        def step(self) -> Result:
            self.observed_regulation.append(self.regulation)
            return super().step()

        def step_batch(self, count: int) -> tuple[Result, ...]:
            self.batch_calls += 1
            return tuple(self.step() for _ in range(count))

    class Regulator:
        enabled = True

        def __init__(self, network: BatchedNetwork) -> None:
            self.network = network

        def update(self, _result: StepResultLike) -> None:
            self.network.regulation += 1

    network = BatchedNetwork()
    controller = RuntimeController(
        network, homeostasis=Regulator(network) if with_regulator else None
    )
    observed_ticks: list[int] = []
    if with_hook:
        controller.add_hook(lambda tick, _result: observed_ticks.append(tick))
    controller.run_ticks(3)

    assert network.observed_regulation == ([0, 1, 2] if with_regulator else [0, 0, 0])
    assert observed_ticks == ([1, 2, 3] if with_hook else [])
    assert network.batch_calls == int(not with_regulator and not with_hook)


def test_native_boundary_preserves_real_network_results_hooks_and_homeostasis(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    network = NeuralNetwork(Brain5DConfig(dimensions=(1, 1, 1, 1, 1)))
    neuron_id = network.add_neuron((0, 0, 0, 0, 0))
    homeostasis = HomeostasisEngine(network, {"homeostasis": {"enabled": True}})
    homeostasis.attach()
    network_results: list[StepResult] = []
    network.add_post_step_hook(network_results.append)
    controller = RuntimeController(network)
    pre_ticks: list[tuple[int, int]] = []
    observed: list[tuple[int, StepResult, int]] = []
    execution_ticks: list[int] = []
    original_step = NativeNetworkExecution.step

    def tracked_step(execution: NativeNetworkExecution, tick: int) -> StepResultLike:
        execution_ticks.append(tick)
        return original_step(execution, tick)

    monkeypatch.setattr(NativeNetworkExecution, "step", tracked_step)

    def pre_tick(tick: int) -> None:
        pre_ticks.append((tick, homeostasis.stats.updates))
        network.inject_current(neuron_id, 100.0)

    def post_tick(tick: int, result: StepResult) -> None:
        observed.append((tick, result, homeostasis.stats.updates))

    controller.add_pre_hook(pre_tick)
    controller.add_hook(post_tick)
    telemetry = controller.run_ticks(3)

    assert execution_ticks == [0, 1, 2]
    assert pre_ticks == [(0, 0), (1, 1), (2, 2)]
    assert [tick for tick, _, _ in observed] == [1, 2, 3]
    assert [updates for _, _, updates in observed] == [1, 2, 3]
    assert all(
        result is network_results[i] for i, (_, result, _) in enumerate(observed)
    )
    assert [result.tick for _, result, _ in observed] == [0, 1, 2]
    assert telemetry.tick == network.current_tick == 3


def test_native_boundary_rejects_inconsistent_step_and_batch() -> None:
    class BrokenStepNetwork(Network):
        def step(self) -> Result:
            return Result()

    controller = RuntimeController(BrokenStepNetwork())
    with pytest.raises(RuntimeError, match="did not advance exactly one tick"):
        controller.run_ticks(1)

    class BrokenBatchNetwork(Network):
        def step_batch(self, count: int) -> tuple[Result, ...]:
            return tuple(self.step() for _ in range(count - 1))

    controller = RuntimeController(BrokenBatchNetwork())
    with pytest.raises(RuntimeError, match="incomplete or inconsistent run"):
        controller.run_ticks(3)


def test_native_boundary_uses_network_replaced_by_runtime_restore() -> None:
    original = Network()
    restored = Network()
    restored.step()
    controller = RuntimeController(original)
    controller.network = restored

    telemetry = controller.run_ticks(1)

    assert controller.network is restored
    assert original.current_tick == 0
    assert restored.current_tick == telemetry.tick == 2
