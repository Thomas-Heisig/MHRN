"""Checkpoint capture and restore for bounded recurrent replay backends."""

from __future__ import annotations

from copy import deepcopy
from typing import Protocol

from src.runtime.backend import BackendCheckpoint, BackendState
from src.verification.parity.fingerprint import (
    config_fingerprint,
    execution_fingerprint,
)

from .state import (
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
    validate_checkpoint,
)


class ReplayCheckpointBackend(Protocol):
    """Identified replay backend whose lifecycle is serialized by the caller."""

    @property
    def backend_name(self) -> str: ...

    @property
    def backend_version(self) -> str: ...

    def snapshot(self) -> BackendState: ...

    def restore(self, state: BackendState) -> None: ...


def _fingerprint(backend: ReplayCheckpointBackend, state: BackendState) -> str:
    config, seed = validate_checkpoint(state, backend.backend_version)
    if state.payload.get("replay_required") is not True:
        raise ValueError("checkpoint is not a bounded replay state")
    if state.tick < 1:
        raise ValueError("replay checkpoint requires at least one completed tick")
    inputs = recurrent_inputs_from_mapping(config, seed=seed)
    config_hash = config_fingerprint(config)
    if config_fingerprint(recurrent_inputs_to_mapping(inputs)) != config_hash:
        raise ValueError("checkpoint replay configuration is not canonical")
    return execution_fingerprint(
        seed=seed,
        config_hash=config_hash,
        backend_name=backend.backend_name,
        backend_version=backend.backend_version,
        ticks=state.tick,
    )


def capture_replay_backend_checkpoint(
    backend: ReplayCheckpointBackend,
) -> BackendCheckpoint:
    """Capture a bounded replay state and its matching execution provenance."""
    state = backend.snapshot()
    return BackendCheckpoint(
        schema_version=1,
        backend_name=backend.backend_name,
        backend_version=backend.backend_version,
        state=state,
        execution_fingerprint=_fingerprint(backend, state),
    )


def restore_replay_backend_checkpoint(
    backend: ReplayCheckpointBackend, checkpoint: BackendCheckpoint
) -> None:
    """Validate checkpoint provenance before changing the target backend."""
    if (
        checkpoint.backend_name != backend.backend_name
        or checkpoint.backend_version != backend.backend_version
    ):
        raise ValueError("replay checkpoint backend identity mismatch")
    state = BackendState(
        tick=checkpoint.state.tick,
        payload=deepcopy(dict(checkpoint.state.payload)),
        state_digest=checkpoint.state.state_digest,
    )
    if _fingerprint(backend, state) != checkpoint.execution_fingerprint:
        raise ValueError("replay checkpoint execution fingerprint mismatch")
    backend.restore(state)


__all__ = [
    "ReplayCheckpointBackend",
    "capture_replay_backend_checkpoint",
    "restore_replay_backend_checkpoint",
]
