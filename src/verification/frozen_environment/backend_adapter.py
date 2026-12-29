"""Canonical FE-3 bridge between FrozenWorldSession and ExecutionBackend."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from src.embodiment.models import ActionCommand, JSONValue
from src.embodiment.msba import SymbolFrame
from src.embodiment.neural_io_contracts import BoundaryFrame, canonical_payload_bytes
from src.experience.frozen_environment import (
    FreezeMode,
    FrozenEnvironmentManifest,
    FrozenEnvironmentTrace,
    FrozenWorldAdapter,
    FrozenWorldSession,
    canonical_digest,
)
from src.runtime.backend import (
    AtomicLiveRewardExecutionBackend,
    LiveInputExecutionBackend,
    LiveRewardExecutionBackend,
    StepResult,
)
from src.verification.parity import (
    config_fingerprint,
    exact_frozen_environment_parity,
    execution_fingerprint,
)

from .acceptance import FEAcceptanceResult, WorldFactory

LiveBackendFactory = Callable[[], LiveInputExecutionBackend]


@dataclass(frozen=True, slots=True)
class FE3BackendRun:
    """One backend-driven causal FE-3 trajectory with explicit provenance."""

    trace: FrozenEnvironmentTrace
    backend_name: str
    backend_version: str
    input_fingerprint: str
    final_state_digest: str
    execution_fingerprint: str
    reward_inputs: tuple[float, ...] | None = None
    pending_final_reward: float | None = None

    def to_mapping(self) -> dict[str, object]:
        result: dict[str, object] = {
            "backend_name": self.backend_name,
            "backend_version": self.backend_version,
            "manifest_sha256": self.trace.manifest_sha256,
            "trace_sha256": self.trace.trace_sha256,
            "input_fingerprint": self.input_fingerprint,
            "final_state_digest": self.final_state_digest,
            "execution_fingerprint": self.execution_fingerprint,
        }
        if self.reward_inputs is not None:
            result["reward_inputs"] = list(self.reward_inputs)
            result["pending_final_reward"] = self.pending_final_reward
            result["reward_timing"] = "WORLD_T_TO_BACKEND_T_PLUS_1"
        return result


def build_deterministic_target_backend_config(ticks: int) -> dict[str, object]:
    """Return the bounded two-neuron FE-3 acceptance network."""

    if type(ticks) is not int or not 1 <= ticks <= 2000:
        raise ValueError("ticks must be an integer in [1,2000]")
    return {
        "n_neurons": 2,
        "ticks": ticks,
        "offsets": [0, 0, 0],
        "sources": [],
        "delays": [],
        "weights": [],
        "external": [0.0] * (ticks * 2),
        "voltage": [-65.0, -65.0],
        "adaptation": [0.0, 0.0],
        "model": "lif",
        "dt_ms": 1.0,
        "synapses": None,
        "rewards": [],
    }


def _state_int(state: Mapping[str, JSONValue], field: str) -> int:
    value = state.get(field)
    if type(value) is not int:
        raise ValueError(f"{field} must be an integer")
    return value


def deterministic_target_currents(
    state: Mapping[str, JSONValue],
) -> tuple[float, float]:
    """Encode target direction as a deterministic two-neuron current row."""

    position = _state_int(state, "position")
    target = _state_int(state, "target")
    if position < target:
        return (400.0, 0.0)
    if position > target:
        return (0.0, 400.0)
    return (0.0, 0.0)


def deterministic_target_boundary_frame(
    state: Mapping[str, JSONValue],
    *,
    tick: int,
) -> BoundaryFrame:
    """Serialize exact world sensor state into the canonical boundary plane."""

    payload, content_type = canonical_payload_bytes(dict(state))
    symbol = SymbolFrame(
        payload=payload,
        codec="fe3-deterministic-target-state-v1",
        sequence=tick,
        provenance="FROZEN_ENVIRONMENT_FE3",
    )
    return BoundaryFrame(
        schema_version=1,
        frame_id=f"fe3-target-state-{tick}",
        stream_id="fe3-target-state",
        sequence=tick,
        direction="input",
        kind="sensor",
        content_type=content_type,
        schema_id="deterministic-target-state-v1",
        symbol_frame=symbol,
        correlation_id=f"fe3-target-{tick}",
        priority=0,
        source_id="deterministic-target-v1",
        provenance="FROZEN_ENVIRONMENT_FE3",
        arrival_time_ns=None,
        admitted_tick=tick,
    )


def _decode_target_action(tick: int, step: StepResult) -> ActionCommand:
    spikes = set(step.spikes)
    if (
        len(spikes) != len(step.spikes)
        or any(type(neuron_id) is not int for neuron_id in step.spikes)
        or not spikes.issubset({0, 1})
    ):
        raise RuntimeError("FE-3 action decoder received invalid neuron IDs")
    if 0 in spikes and 1 in spikes:
        raise RuntimeError("FE-3 action decoder received conflicting left/right spikes")
    action = "right" if 0 in spikes else "left" if 1 in spikes else "hold"
    return ActionCommand("target-actuator", tick, action)


def run_fe3_backend_trace(
    manifest: FrozenEnvironmentManifest,
    world_factory: WorldFactory,
    backend_factory: LiveBackendFactory,
    *,
    seed: int = 12345,
    reward_feedback: bool = False,
    backend_config: Mapping[str, object] | None = None,
) -> FE3BackendRun:
    """Run one causal sensor -> backend -> action -> world FE-3 trajectory."""

    if manifest.mode is not FreezeMode.FE3_FULL_DETERMINISTIC_LIVE_LOOP:
        raise ValueError("backend FE-3 requires an FE-3 manifest")
    if manifest.environment_id != "deterministic-target-v1":
        raise ValueError("first backend FE-3 adapter supports deterministic-target-v1")
    if not manifest.sensor_schedule:
        raise ValueError("FE-3 manifest requires a non-empty sensor schedule")
    if manifest.sensor_schedule != tuple(range(len(manifest.sensor_schedule))):
        raise ValueError(
            "first backend FE-3 adapter requires a zero-based contiguous schedule"
        )
    if type(reward_feedback) is not bool:
        raise ValueError("reward_feedback must be a boolean")
    if (backend_config is None) != (not reward_feedback):
        raise ValueError("live reward feedback requires an explicit backend config")

    world: FrozenWorldAdapter = world_factory()
    session = FrozenWorldSession(manifest, world)
    session.begin()

    backend = backend_factory()
    if not isinstance(backend, LiveInputExecutionBackend):
        raise TypeError("backend does not implement LiveInputExecutionBackend")
    if not backend.capabilities().supports_live_external_input:
        raise RuntimeError("backend does not declare live external input support")
    reward_backend: LiveRewardExecutionBackend | None = None
    if reward_feedback:
        if (
            not isinstance(backend, LiveRewardExecutionBackend)
            or not backend.capabilities().supports_live_reward_input
        ):
            raise RuntimeError("backend does not support live reward input")
        reward_backend = backend

    base_config = (
        build_deterministic_target_backend_config(len(manifest.sensor_schedule))
        if backend_config is None
        else dict(backend_config)
    )
    if (
        type(base_config.get("n_neurons")) is not int
        or base_config["n_neurons"] != 2
        or type(base_config.get("ticks")) is not int
        or base_config["ticks"] != len(manifest.sensor_schedule)
        or (
            "neuron_ids" in base_config
            and base_config["neuron_ids"] not in ([0, 1], (0, 1))
        )
    ):
        raise ValueError("FE-3 backend config must use two dense action neurons")
    if reward_feedback:
        synapses = base_config.get("synapses")
        if (
            not isinstance(synapses, Mapping)
            or synapses.get("reward_modulated") is not True
            or type(synapses.get("rule_version")) is not str
            or not synapses["rule_version"].strip()
        ):
            raise ValueError(
                "live reward requires versioned reward-modulated plasticity"
            )
        rewards = base_config.get("rewards")
        if (
            not isinstance(rewards, (list, tuple))
            or len(rewards) != len(manifest.sensor_schedule)
            or any(type(value) not in (int, float) or value != 0 for value in rewards)
        ):
            raise ValueError("live reward backend config must start with zero rewards")
    backend.initialize(base_config, seed)
    live_rows: list[list[float]] = []
    live_rewards: list[float] = []
    pending_reward = 0.0

    for tick in manifest.sensor_schedule:
        sensor_state = dict(world.snapshot_state())
        currents = deterministic_target_currents(sensor_state)
        frame = deterministic_target_boundary_frame(sensor_state, tick=tick)
        if reward_backend is not None:
            if isinstance(reward_backend, AtomicLiveRewardExecutionBackend):
                reward_backend.set_live_tick(tick, currents, pending_reward)
            else:
                reward_backend.set_reward_tick(tick, pending_reward)
                backend.set_external_tick(tick, currents)
            configured_reward = reward_backend.get_reward_tick(tick)
            if (
                isinstance(configured_reward, bool)
                or not isinstance(configured_reward, (int, float))
                or configured_reward != pending_reward
            ):
                raise RuntimeError("FE-3 backend did not retain the live reward")
            live_rewards.append(pending_reward)
        else:
            backend.set_external_tick(tick, currents)
        step = backend.step(tick)
        if step.tick != tick + 1 or backend.snapshot().tick != tick + 1:
            raise RuntimeError("FE-3 backend returned an inconsistent tick")
        action = _decode_target_action(tick, step)
        observation = session.step(action, boundary_frames=(frame,))
        pending_reward = observation.reward
        live_rows.append(list(currents))

    trace = session.trace()
    snapshot = backend.snapshot()
    input_contract: dict[str, object] = {
        "base_config_sha256": config_fingerprint(base_config),
        "live_external_rows": live_rows,
        "manifest_sha256": manifest.manifest_sha256,
    }
    if reward_backend is not None:
        input_contract["live_rewards"] = live_rewards
        input_contract["reward_timing"] = "WORLD_T_TO_BACKEND_T_PLUS_1"
    input_fingerprint = canonical_digest(input_contract)
    backend_name = str(getattr(backend, "backend_name", type(backend).__name__))
    backend_version = str(getattr(backend, "backend_version", "unknown"))
    return FE3BackendRun(
        trace=trace,
        backend_name=backend_name,
        backend_version=backend_version,
        input_fingerprint=input_fingerprint,
        final_state_digest=snapshot.state_digest,
        execution_fingerprint=execution_fingerprint(
            seed=seed,
            config_hash=input_fingerprint,
            backend_name=backend_name,
            backend_version=backend_version,
            ticks=len(manifest.sensor_schedule),
        ),
        reward_inputs=tuple(live_rewards) if reward_backend is not None else None,
        pending_final_reward=pending_reward if reward_backend is not None else None,
    )


def run_fe3_backend_parity(
    manifest: FrozenEnvironmentManifest,
    world_factory: WorldFactory,
    reference_backend_factory: LiveBackendFactory,
    candidate_backend_factory: LiveBackendFactory,
    *,
    seed: int = 12345,
    reward_feedback: bool = False,
    backend_config: Mapping[str, object] | None = None,
) -> FEAcceptanceResult:
    """Require exact D3c world parity for two live-input execution backends."""

    reference = run_fe3_backend_trace(
        manifest,
        world_factory,
        reference_backend_factory,
        seed=seed,
        reward_feedback=reward_feedback,
        backend_config=backend_config,
    )
    candidate = run_fe3_backend_trace(
        manifest,
        world_factory,
        candidate_backend_factory,
        seed=seed,
        reward_feedback=reward_feedback,
        backend_config=backend_config,
    )
    parity = exact_frozen_environment_parity(reference.trace, candidate.trace)
    same_inputs = reference.input_fingerprint == candidate.input_fingerprint
    details: dict[str, object] = {
        "scope": "CANONICAL_FROZEN_ENVIRONMENT_LIVE_BACKEND_D3C",
        "manifest_sha256": manifest.manifest_sha256,
        "parity": parity.to_mapping(),
        "reference": reference.to_mapping(),
        "candidate": candidate.to_mapping(),
        "live_input_fingerprint_exact": same_inputs,
        "trajectory_sha256_exact": (
            reference.trace.trace_sha256 == candidate.trace.trace_sha256
        ),
        "execution_fingerprints_equal": (
            reference.execution_fingerprint == candidate.execution_fingerprint
        ),
        "execution_fingerprint_rule": (
            "BACKEND_IDENTITY_IS_PROVENANCE; CPU/CUDA FINGERPRINTS "
            "ARE EXPECTED TO DIFFER"
        ),
        "network_d1_d2": "SEPARATE_WAVE4_ACCEPTANCE",
        "scientific_evidence": False,
    }
    if reward_feedback:
        details["reward_feedback"] = {
            "timing": "WORLD_T_TO_BACKEND_T_PLUS_1",
            "initial_reward": 0.0,
            "final_reward": "PENDING_NOT_APPLIED",
            "network_state_parity": "SEPARATE_BOUNDED_REPLAY_CHECK",
        }
    return FEAcceptanceResult(
        "FE-3-CPU-CUDA-D3C", parity.passed and same_inputs, details
    )


__all__ = [
    "FE3BackendRun",
    "LiveBackendFactory",
    "build_deterministic_target_backend_config",
    "deterministic_target_boundary_frame",
    "deterministic_target_currents",
    "run_fe3_backend_parity",
    "run_fe3_backend_trace",
]
