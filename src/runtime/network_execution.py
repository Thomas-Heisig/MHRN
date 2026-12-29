"""Native network execution boundary for the canonical runtime."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, cast


class StepResultLike(Protocol):
    """Minimal native step result required by runtime control."""

    @property
    def spikes_this_tick(self) -> int: ...


class RuntimeNetworkLike(Protocol):
    """Network state and tick operations used by native execution."""

    @property
    def current_tick(self) -> int: ...

    @property
    def synapse_count(self) -> int: ...

    @property
    def queued_event_count(self) -> int: ...

    @property
    def neuron_count(self) -> int: ...

    def step(self) -> StepResultLike: ...


class NativeNetworkExecution:
    """Advance the existing network while preserving its native results and hooks.

    This is an execution boundary, not a complete ExecutionBackend: the native
    network's data-only snapshot and restore contract is not yet integrated.
    """

    def __init__(self, network: RuntimeNetworkLike) -> None:
        self.network = network

    @property
    def current_tick(self) -> int:
        return self.network.current_tick

    @property
    def supports_batch(self) -> bool:
        return callable(getattr(self.network, "step_batch", None))

    def step(self, tick: int) -> StepResultLike:
        if tick != self.current_tick:
            raise RuntimeError("native execution tick does not match network state")
        result = self.network.step()
        if self.current_tick != tick + 1:
            raise RuntimeError("native network did not advance exactly one tick")
        return result

    def run(self, ticks: int) -> tuple[StepResultLike, ...]:
        if type(ticks) is not int or ticks < 1:
            raise ValueError("ticks must be a positive int")
        batch_step = getattr(self.network, "step_batch", None)
        if not callable(batch_step):
            raise RuntimeError("native network does not support batch execution")
        start_tick = self.current_tick
        typed_batch_step = cast(Callable[[int], tuple[StepResultLike, ...]], batch_step)
        results = typed_batch_step(ticks)
        if len(results) != ticks or self.current_tick != start_tick + ticks:
            raise RuntimeError(
                "native network returned an incomplete or inconsistent run"
            )
        return results
