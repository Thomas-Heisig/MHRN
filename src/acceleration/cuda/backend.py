"""ExecutionBackend facade for the bounded Wave-4 CUDA reference."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from src.runtime.backend import (
    BackendCapabilities,
    BackendState,
    ExecutionBackend,
    RunResult,
    StepResult,
)
from src.verification.parity import config_fingerprint, execution_fingerprint

from .plasticity.contracts import PLASTICITY_SEMANTICS
from .recurrent.backend import execute_recurrent
from .recurrent.state import (
    canonical_float,
    canonical_int,
    get_reward_tick_config,
    logical_spike_ids,
    neuron_ids_in_dense_order,
    prefix_inputs,
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
    set_external_tick_config,
    set_live_tick_config,
    set_reward_tick_config,
    stable_digest,
    step_payload,
    validate_checkpoint,
    validate_recurrent_outputs,
)


class CUDABackend:
    """Bounded replay adapter over the hardware-verified recurrent kernel."""

    backend_name = "cuda"
    backend_version = "wave4-bounded-replay-v1"

    def __init__(self) -> None:
        self._config: dict[str, object] | None = None
        self._seed = 0
        self._tick = 0

    def initialize(self, config: Mapping[str, object], seed: int) -> None:
        inputs = recurrent_inputs_from_mapping(config, seed=seed)
        self._config = recurrent_inputs_to_mapping(inputs)
        self._seed = seed
        self._tick = 0

    def _require_config(self) -> dict[str, object]:
        if self._config is None:
            raise RuntimeError("backend is not initialized")
        return self._config

    def _execute_prefix(self, total_ticks: int) -> Mapping[str, object]:
        config = self._require_config()
        inputs = recurrent_inputs_from_mapping(config, seed=self._seed)
        result = execute_recurrent(prefix_inputs(inputs, total_ticks))
        outputs = result.get("outputs")
        if not isinstance(outputs, Mapping):
            raise RuntimeError("CUDA recurrent execution returned no outputs")
        return outputs

    def _step_from_outputs(
        self, outputs: Mapping[str, object], tick: int
    ) -> StepResult:
        config = self._require_config()
        payload = step_payload(
            outputs,
            tick=tick,
            n_neurons=canonical_int(config["n_neurons"], field="n_neurons"),
        )
        spikes_raw = payload["spikes"]
        if not isinstance(spikes_raw, list):
            raise ValueError("spike payload must be a list")
        spikes = logical_spike_ids(spikes_raw, config)
        return StepResult(
            tick=tick + 1,
            spikes=spikes,
            state_digest=stable_digest(payload),
            metrics={
                "voltage": payload["voltage"],
                "adaptation": payload["adaptation"],
                "spike_count": len(spikes),
            },
        )

    def set_external_tick(self, tick: int, currents: Sequence[float]) -> None:
        """Inject one live input row without changing CUDA kernel semantics."""

        if tick != self._tick:
            raise ValueError("live external input tick must equal continuation cursor")
        set_external_tick_config(self._require_config(), tick=tick, currents=currents)

    def set_reward_tick(self, tick: int, reward: float) -> None:
        """Set the reward for the next bounded replay tick."""
        if type(tick) is not int or tick != self._tick:
            raise ValueError("live reward tick must equal continuation cursor")
        set_reward_tick_config(self._require_config(), tick=tick, reward=reward)

    def set_live_tick(
        self, tick: int, currents: Sequence[float], reward: float
    ) -> None:
        """Prepare currents and reward together for the next replay tick."""
        if type(tick) is not int or tick != self._tick:
            raise ValueError("live input tick must equal continuation cursor")
        set_live_tick_config(
            self._require_config(), tick=tick, currents=currents, reward=reward
        )

    def get_reward_tick(self, tick: int) -> float:
        """Read back the reward configured for the next replay tick."""
        if type(tick) is not int or tick != self._tick:
            raise ValueError("live reward tick must equal continuation cursor")
        return get_reward_tick_config(self._require_config(), tick=tick)

    def neuron_ids_in_dense_order(self) -> tuple[int, ...]:
        return neuron_ids_in_dense_order(self._require_config())

    def time_step_ms(self) -> float:
        return canonical_float(self._require_config()["dt_ms"], field="dt_ms")

    def remaining_ticks(self) -> int:
        return (
            canonical_int(self._require_config()["ticks"], field="ticks") - self._tick
        )

    def step(self, tick: int) -> StepResult:
        if tick != self._tick:
            raise ValueError("tick must equal the backend continuation cursor")
        config = self._require_config()
        if tick >= canonical_int(config["ticks"], field="ticks"):
            raise ValueError("configured tick limit reached")
        outputs = self._execute_prefix(tick + 1)
        validate_recurrent_outputs(
            outputs,
            n_neurons=canonical_int(config["n_neurons"], field="n_neurons"),
            ticks=tick + 1,
        )
        result = self._step_from_outputs(outputs, tick)
        self._tick = tick + 1
        return result

    def run(self, ticks: int) -> RunResult:
        if type(ticks) is not int or ticks < 1:
            raise ValueError("ticks must be a positive int")
        config = self._require_config()
        total = self._tick + ticks
        if total > canonical_int(config["ticks"], field="ticks"):
            raise ValueError("requested run exceeds configured tick limit")
        start = self._tick
        outputs = self._execute_prefix(total)
        validate_recurrent_outputs(
            outputs,
            n_neurons=canonical_int(config["n_neurons"], field="n_neurons"),
            ticks=total,
        )
        steps = tuple(
            self._step_from_outputs(outputs, tick) for tick in range(start, total)
        )
        self._tick = total
        return RunResult(
            ticks_requested=ticks,
            steps=steps,
            final_state=self.snapshot(),
            execution_fingerprint=execution_fingerprint(
                seed=self._seed,
                config_hash=config_fingerprint(config),
                backend_name=self.backend_name,
                backend_version=self.backend_version,
                ticks=total,
            ),
        )

    def snapshot(self) -> BackendState:
        config = self._require_config()
        payload: dict[str, Any] = {
            "backend": self.backend_version,
            "seed": self._seed,
            "tick": self._tick,
            "config": deepcopy(config),
            "replay_required": True,
        }
        return BackendState(
            tick=self._tick,
            payload=payload,
            state_digest=stable_digest(payload),
        )

    def restore(self, state: BackendState) -> None:
        raw_config, raw_seed = validate_checkpoint(state, self.backend_version)
        self.initialize(raw_config, raw_seed)
        self._tick = state.tick

    def capabilities(self) -> BackendCapabilities:
        return BackendCapabilities(
            supports_recurrent=True,
            supports_plasticity=True,
            supports_pan_hyperstate=False,
            supports_structural_plasticity=False,
            max_neurons=4096,
            max_ticks=2000,
            max_edges=65536,
            deterministic=True,
            plasticity_semantics=PLASTICITY_SEMANTICS,
            execution_mode="BOUNDED_REPLAY_REFERENCE",
            supports_live_external_input=True,
            supports_live_reward_input=True,
        )


def execution_backend_contract_check() -> bool:
    backend: ExecutionBackend = CUDABackend()
    return isinstance(backend, ExecutionBackend)
