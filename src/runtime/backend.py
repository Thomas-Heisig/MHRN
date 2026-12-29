"""Backend-neutral execution contract for canonical MHRN runtimes."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol, cast, runtime_checkable


def _assert_json_serializable(value: object, *, field: str) -> None:
    try:
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be canonical JSON-serializable") from exc


@dataclass(frozen=True, slots=True)
class BackendCapabilities:
    """Declared execution features and bounded limits of one backend."""

    supports_recurrent: bool
    supports_plasticity: bool
    supports_pan_hyperstate: bool
    supports_structural_plasticity: bool
    max_neurons: int
    max_ticks: int
    deterministic: bool
    max_edges: int | None = None
    plasticity_semantics: str = "NOT_SUPPORTED"
    execution_mode: str = "GENERAL"
    supports_live_external_input: bool = False
    supports_live_reward_input: bool = False

    def __post_init__(self) -> None:
        if self.max_neurons < 1:
            raise ValueError("max_neurons must be >= 1")
        if self.max_ticks < 1:
            raise ValueError("max_ticks must be >= 1")
        if self.max_edges is not None and self.max_edges < 0:
            raise ValueError("max_edges must be >= 0 when declared")
        if not self.plasticity_semantics:
            raise ValueError("plasticity_semantics must not be empty")
        if not self.execution_mode:
            raise ValueError("execution_mode must not be empty")

    def to_mapping(self) -> dict[str, object]:
        return {
            "supports_recurrent": self.supports_recurrent,
            "supports_plasticity": self.supports_plasticity,
            "supports_pan_hyperstate": self.supports_pan_hyperstate,
            "supports_structural_plasticity": self.supports_structural_plasticity,
            "max_neurons": self.max_neurons,
            "max_ticks": self.max_ticks,
            "max_edges": self.max_edges,
            "deterministic": self.deterministic,
            "plasticity_semantics": self.plasticity_semantics,
            "execution_mode": self.execution_mode,
            "supports_live_external_input": self.supports_live_external_input,
            "supports_live_reward_input": self.supports_live_reward_input,
        }


@dataclass(frozen=True, slots=True)
class BackendState:
    """Backend-neutral continuation state.

    The payload must be data-only and canonical-JSON serializable. Opaque
    device pointers, CUDA handles and process-local object identities are
    forbidden.
    """

    tick: int
    payload: Mapping[str, object]
    state_digest: str

    def __post_init__(self) -> None:
        if self.tick < 0:
            raise ValueError("tick must be >= 0")
        if not self.state_digest:
            raise ValueError("state_digest must not be empty")
        _assert_json_serializable(dict(self.payload), field="payload")


@dataclass(frozen=True, slots=True)
class BackendCheckpoint:
    """Integrity-bound backend identity, continuation state and run fingerprint."""

    schema_version: int
    backend_name: str
    backend_version: str
    state: BackendState
    execution_fingerprint: str

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("unsupported backend checkpoint schema")
        if (
            type(self.backend_name) is not str
            or not self.backend_name.strip()
            or type(self.backend_version) is not str
            or not self.backend_version.strip()
        ):
            raise ValueError("backend name and version must not be empty")
        if (
            type(self.execution_fingerprint) is not str
            or len(self.execution_fingerprint) != 64
            or any(
                character not in "0123456789abcdef"
                for character in self.execution_fingerprint
            )
        ):
            raise ValueError("execution_fingerprint must be lowercase SHA-256")
        if not isinstance(self.state, BackendState):
            raise ValueError("backend checkpoint state must be BackendState")
        payload_backend = self.state.payload.get("backend")
        if payload_backend is not None and payload_backend != self.backend_version:
            raise ValueError("backend checkpoint state version mismatch")

    def to_json(self) -> dict[str, object]:
        """Return a data-only checkpoint representation."""

        return {
            "schema_version": self.schema_version,
            "backend_name": self.backend_name,
            "backend_version": self.backend_version,
            "state": {
                "tick": self.state.tick,
                "payload": dict(self.state.payload),
                "state_digest": self.state.state_digest,
            },
            "execution_fingerprint": self.execution_fingerprint,
        }

    @classmethod
    def from_json(cls, value: object) -> "BackendCheckpoint":
        """Parse a persisted backend checkpoint with strict shape checks."""

        fields = {
            "schema_version",
            "backend_name",
            "backend_version",
            "state",
            "execution_fingerprint",
        }
        if not isinstance(value, dict):
            raise ValueError("backend checkpoint must be an object")
        raw = cast(dict[str, object], value)
        if set(raw) != fields:
            raise ValueError("backend checkpoint fields are invalid")
        state_value = raw["state"]
        if not isinstance(state_value, dict):
            raise ValueError("backend checkpoint state must be an object")
        state_raw = cast(dict[str, object], state_value)
        if set(state_raw) != {"tick", "payload", "state_digest"}:
            raise ValueError("backend checkpoint state fields are invalid")
        payload_value = state_raw["payload"]
        if not isinstance(payload_value, dict):
            raise ValueError("backend checkpoint payload must be an object")
        payload_object = cast(dict[object, object], payload_value)
        if any(type(key) is not str for key in payload_object):
            raise ValueError("backend checkpoint payload keys must be strings")
        tick = state_raw["tick"]
        state_digest = state_raw["state_digest"]
        schema_version = raw["schema_version"]
        backend_name = raw["backend_name"]
        backend_version = raw["backend_version"]
        fingerprint = raw["execution_fingerprint"]
        if (
            type(tick) is not int
            or not isinstance(state_digest, str)
            or type(schema_version) is not int
            or not isinstance(backend_name, str)
            or not isinstance(backend_version, str)
            or not isinstance(fingerprint, str)
        ):
            raise ValueError("backend checkpoint field types are invalid")
        backend_state = BackendState(
            tick=tick,
            payload=cast(dict[str, object], payload_value),
            state_digest=state_digest,
        )
        return cls(
            schema_version=schema_version,
            backend_name=backend_name,
            backend_version=backend_version,
            state=backend_state,
            execution_fingerprint=fingerprint,
        )


@dataclass(frozen=True, slots=True)
class StepResult:
    """One canonical backend step result."""

    tick: int
    spikes: tuple[int, ...]
    state_digest: str
    metrics: Mapping[str, object]

    def __post_init__(self) -> None:
        if self.tick < 0:
            raise ValueError("tick must be >= 0")
        if not self.state_digest:
            raise ValueError("state_digest must not be empty")
        if any(spike < 0 for spike in self.spikes):
            raise ValueError("spike neuron ids must be >= 0")
        _assert_json_serializable(dict(self.metrics), field="metrics")


@dataclass(frozen=True, slots=True)
class RunResult:
    """Bounded backend run result."""

    ticks_requested: int
    steps: tuple[StepResult, ...]
    final_state: BackendState
    execution_fingerprint: str

    def __post_init__(self) -> None:
        if self.ticks_requested < 1:
            raise ValueError("ticks_requested must be >= 1")
        if len(self.steps) > self.ticks_requested:
            raise ValueError("steps cannot exceed ticks_requested")
        if not self.execution_fingerprint:
            raise ValueError("execution_fingerprint must not be empty")


@runtime_checkable
class ExecutionBackend(Protocol):
    """Backend-neutral execution surface consumed by MHRN runtime control."""

    def initialize(self, config: Mapping[str, object], seed: int) -> None:
        """Initialize from a data-only configuration and deterministic seed."""
        ...

    def step(self, tick: int) -> StepResult:
        """Advance exactly one canonical tick."""
        ...

    def run(self, ticks: int) -> RunResult:
        """Advance a bounded number of ticks."""
        ...

    def snapshot(self) -> BackendState:
        """Capture backend-neutral continuation state."""
        ...

    def restore(self, state: BackendState) -> None:
        """Restore a previously captured backend-neutral state."""
        ...

    def capabilities(self) -> BackendCapabilities:
        """Return declared capabilities and bounded limits."""
        ...


@runtime_checkable
class LiveInputExecutionBackend(ExecutionBackend, Protocol):
    """ExecutionBackend extension for deterministic per-tick external input."""

    def set_external_tick(self, tick: int, currents: Sequence[float]) -> None:
        """Set external currents for exactly the current continuation tick."""
        ...


@runtime_checkable
class LiveRewardExecutionBackend(LiveInputExecutionBackend, Protocol):
    """Optional live reward input for the backend's current continuation tick."""

    def set_reward_tick(self, tick: int, reward: float) -> None:
        """Replace the reward consumed by the next backend step."""
        ...

    def get_reward_tick(self, tick: int) -> float:
        """Return the configured reward for the next backend step."""
        ...


@runtime_checkable
class AtomicLiveRewardExecutionBackend(LiveRewardExecutionBackend, Protocol):
    """Validate currents and reward together; callers must serialize access."""

    def set_live_tick(
        self, tick: int, currents: Sequence[float], reward: float
    ) -> None:
        """Validate both inputs before changing either one."""
        ...


@runtime_checkable
class NeuralIOExecutionBackend(LiveInputExecutionBackend, Protocol):
    """Live backend exposing logical neuron IDs in current dense-state order."""

    def neuron_ids_in_dense_order(self) -> tuple[int, ...]:
        """Return the logical ID corresponding to each current vector slot."""
        ...

    def time_step_ms(self) -> float:
        """Return the physical duration of one backend tick in milliseconds."""
        ...

    def remaining_ticks(self) -> int:
        """Return the number of ticks available before the configured limit."""
        ...
