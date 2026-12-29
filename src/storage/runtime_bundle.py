"""Versioned runtime bundle for checkpoint and deterministic continuation.

RuntimeCheckpoint V5 binds exact network state to a canonical topology
signature. RuntimeBundle V5 can bind codec-stream and backend continuation
state alongside memory/world-model and deterministic Experience Engine state
without rewriting older checkpoint files.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from src.embodiment.neural_io_backend import (
    is_bounded_neural_io_state,
    validate_neural_io_backend_binding,
)
from src.embodiment.neural_io_contracts import CodecStreamState
from src.memory.layer import MemoryWorldModel, MemoryWorldModelError
from src.memory.neural_episodic import (
    NeuralEpisodicMemory,
    NeuralEpisodicMemoryError,
)
from src.profiles import BehaviorProfile
from src.runtime.backend import BackendCheckpoint

from .checkpoint import (
    RuntimeCheckpoint,
    read_runtime_checkpoint,
    write_runtime_checkpoint,
)


class RuntimeBundleError(ValueError):
    """Raised when a runtime/cognition bundle is incomplete or inconsistent."""


def _validate_io_backend_binding(
    codec_stream_state: CodecStreamState | None,
    backend_checkpoint: BackendCheckpoint | None,
) -> None:
    if codec_stream_state is None or not is_bounded_neural_io_state(
        codec_stream_state
    ):
        return
    if backend_checkpoint is None:
        raise RuntimeBundleError("neural-I/O session requires a backend checkpoint")
    try:
        validate_neural_io_backend_binding(codec_stream_state, backend_checkpoint.state)
    except ValueError as error:
        raise RuntimeBundleError("neural-I/O backend checkpoint mismatch") from error


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@dataclass(frozen=True, slots=True)
class RuntimeBundle:
    """Restored, mutually bound runtime and cognition state."""

    checkpoint: RuntimeCheckpoint
    cognition: MemoryWorldModel
    manifest_path: Path
    behavior_profile: BehaviorProfile | None = None
    neural_memory: NeuralEpisodicMemory | None = None
    learning_config: dict[str, Any] | None = None
    last_attempted_tick: int | None = None
    experience_state: dict[str, Any] | None = None
    codec_stream_state: CodecStreamState | None = None
    backend_checkpoint: BackendCheckpoint | None = None


def write_runtime_bundle(
    directory: Path,
    checkpoint: RuntimeCheckpoint,
    cognition: MemoryWorldModel,
    *,
    behavior_profile: BehaviorProfile | None = None,
    neural_memory: NeuralEpisodicMemory | None = None,
    learning_config: dict[str, Any] | None = None,
    last_attempted_tick: int | None = None,
    experience_state: dict[str, Any] | None = None,
    codec_stream_state: CodecStreamState | None = None,
    backend_checkpoint: BackendCheckpoint | None = None,
    name: str = "runtime",
) -> Path:
    """Write a new integrity-bound runtime bundle.

    Individual state formats remain owned by their existing modules. The
    manifest binds exact bytes and run identity; it never edits a legacy file in
    place. Callers should write into a new directory for each durable snapshot.
    """

    if not name or Path(name).name != name:
        raise RuntimeBundleError("bundle name must be one safe path component")
    if last_attempted_tick is not None and (
        type(last_attempted_tick) is not int or last_attempted_tick < 0
    ):
        raise RuntimeBundleError("last_attempted_tick must be a non-negative integer")
    if (
        last_attempted_tick is not None
        and last_attempted_tick > checkpoint.current_tick
    ):
        raise RuntimeBundleError("experience tick exceeds runtime checkpoint tick")
    if (
        backend_checkpoint is not None
        and backend_checkpoint.state.tick != checkpoint.current_tick
    ):
        raise RuntimeBundleError(
            "backend checkpoint tick does not match runtime checkpoint tick"
        )
    _validate_io_backend_binding(codec_stream_state, backend_checkpoint)
    directory.mkdir(parents=True, exist_ok=True)
    runtime_path = directory / f"{name}.checkpoint.json"
    cognition_path = directory / f"{name}.cognition.json"
    behavior_path = directory / f"{name}.behavior.json"
    neural_memory_path = directory / f"{name}.neural-memory.json"
    experience_path = directory / f"{name}.experience.json"
    codec_stream_path = directory / f"{name}.codec-stream.json"
    backend_checkpoint_path = directory / f"{name}.backend-checkpoint.json"
    manifest_path = directory / f"{name}.bundle.json"

    if neural_memory is not None and neural_memory.run_id != cognition.run_id:
        raise RuntimeBundleError("cognition run identity mismatch")
    write_runtime_checkpoint(runtime_path, checkpoint)
    cognition.save(cognition_path)
    if behavior_profile is not None:
        behavior_profile.save(behavior_path)
    if neural_memory is not None:
        _atomic_json(neural_memory_path, neural_memory.state_dict())
    if experience_state is not None:
        _atomic_json(experience_path, experience_state)
    if codec_stream_state is not None:
        _atomic_json(codec_stream_path, codec_stream_state.to_json())
    if backend_checkpoint is not None:
        _atomic_json(backend_checkpoint_path, backend_checkpoint.to_json())

    payload = {
        "schema_version": (
            5
            if backend_checkpoint is not None
            else (
                4
                if codec_stream_state is not None
                else (3 if experience_state is not None else 2)
            )
        ),
        "owner": "mhrn.runtime_bundle",
        "runtime_file": runtime_path.name,
        "cognition_file": cognition_path.name,
        "runtime_sha256": _sha256(runtime_path),
        "cognition_sha256": _sha256(cognition_path),
        "behavior_file": (behavior_path.name if behavior_profile is not None else None),
        "behavior_sha256": (
            _sha256(behavior_path) if behavior_profile is not None else None
        ),
        "neural_memory_file": (
            neural_memory_path.name if neural_memory is not None else None
        ),
        "neural_memory_sha256": (
            _sha256(neural_memory_path) if neural_memory is not None else None
        ),
        "learning_config": learning_config,
        "last_attempted_tick": last_attempted_tick,
        "run_id": cognition.run_id,
        "runtime_tick": checkpoint.current_tick,
    }
    if codec_stream_state is not None:
        payload["codec_stream_file"] = codec_stream_path.name
        payload["codec_stream_sha256"] = _sha256(codec_stream_path)
    if backend_checkpoint is not None:
        payload["backend_checkpoint_file"] = backend_checkpoint_path.name
        payload["backend_checkpoint_sha256"] = _sha256(backend_checkpoint_path)
    if experience_state is not None:
        payload["experience_file"] = experience_path.name
        payload["experience_sha256"] = _sha256(experience_path)
    unsigned = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    payload["integrity_digest"] = hashlib.sha256(unsigned).hexdigest()
    _atomic_json(manifest_path, payload)
    return manifest_path


def read_runtime_bundle(manifest_path: Path) -> RuntimeBundle:
    """Restore only when manifest, state files and their identities agree."""

    try:
        loaded: object = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeBundleError("runtime bundle manifest could not be read") from error
    if not isinstance(loaded, dict):
        raise RuntimeBundleError("runtime bundle manifest must be an object")
    raw = cast(dict[str, Any], loaded)
    schema_version = raw.get("schema_version")
    if (
        schema_version not in {1, 2, 3, 4, 5}
        or raw.get("owner") != "mhrn.runtime_bundle"
    ):
        raise RuntimeBundleError("unsupported runtime bundle schema")

    unsigned = dict(raw)
    digest = unsigned.pop("integrity_digest", None)
    expected = hashlib.sha256(
        json.dumps(
            unsigned,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()
    if not isinstance(digest, str) or digest != expected:
        raise RuntimeBundleError("runtime bundle manifest integrity check failed")

    runtime_file = raw.get("runtime_file")
    cognition_file = raw.get("cognition_file")
    if not isinstance(runtime_file, str) or Path(runtime_file).name != runtime_file:
        raise RuntimeBundleError("invalid runtime checkpoint filename")
    if (
        not isinstance(cognition_file, str)
        or Path(cognition_file).name != cognition_file
    ):
        raise RuntimeBundleError("invalid cognition filename")

    runtime_path = manifest_path.parent / runtime_file
    cognition_path = manifest_path.parent / cognition_file
    if _sha256(runtime_path) != raw.get("runtime_sha256"):
        raise RuntimeBundleError("runtime checkpoint hash mismatch")
    if _sha256(cognition_path) != raw.get("cognition_sha256"):
        raise RuntimeBundleError("cognition state hash mismatch")

    checkpoint = read_runtime_checkpoint(runtime_path)
    try:
        cognition = MemoryWorldModel.load(cognition_path)
    except MemoryWorldModelError as error:
        raise RuntimeBundleError("cognition state could not be restored") from error

    if cognition.run_id != raw.get("run_id"):
        raise RuntimeBundleError("runtime bundle run identity mismatch")
    if checkpoint.current_tick != raw.get("runtime_tick"):
        raise RuntimeBundleError("runtime bundle tick mismatch")

    behavior_profile = None
    neural_memory = None
    learning_config = None
    last_attempted_tick = None
    experience_state = None
    codec_stream_state = None
    backend_checkpoint = None
    if schema_version in {2, 3, 4, 5}:
        last_attempted_value = raw.get("last_attempted_tick")
        if last_attempted_value is not None:
            if type(last_attempted_value) is not int or last_attempted_value < 0:
                raise RuntimeBundleError("invalid last attempted experience tick")
            last_attempted_tick = last_attempted_value
            if last_attempted_tick > checkpoint.current_tick:
                raise RuntimeBundleError(
                    "experience tick exceeds runtime checkpoint tick"
                )

        learning_config_value = raw.get("learning_config")
        if learning_config_value is not None:
            if not isinstance(learning_config_value, dict):
                raise RuntimeBundleError("invalid learning configuration")
            learning_config = cast(dict[str, Any], learning_config_value)

        behavior_file = raw.get("behavior_file")
        behavior_digest = raw.get("behavior_sha256")
        if (behavior_file is None) != (behavior_digest is None):
            raise RuntimeBundleError("incomplete behavior profile reference")
        if behavior_file is not None:
            if (
                not isinstance(behavior_file, str)
                or Path(behavior_file).name != behavior_file
            ):
                raise RuntimeBundleError("invalid behavior profile filename")
            behavior_path = manifest_path.parent / behavior_file
            if _sha256(behavior_path) != behavior_digest:
                raise RuntimeBundleError("behavior profile hash mismatch")
            try:
                behavior_profile = BehaviorProfile.load(behavior_path)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                raise RuntimeBundleError(
                    "behavior profile could not be restored"
                ) from error

        neural_file = raw.get("neural_memory_file")
        neural_digest = raw.get("neural_memory_sha256")
        if (neural_file is None) != (neural_digest is None):
            raise RuntimeBundleError("incomplete neural memory reference")
        if neural_file is not None:
            if (
                not isinstance(neural_file, str)
                or Path(neural_file).name != neural_file
            ):
                raise RuntimeBundleError("invalid neural memory filename")
            neural_path = manifest_path.parent / neural_file
            if _sha256(neural_path) != neural_digest:
                raise RuntimeBundleError("neural memory hash mismatch")
            try:
                state_object: object = json.loads(
                    neural_path.read_text(encoding="utf-8")
                )
                if not isinstance(state_object, dict):
                    raise NeuralEpisodicMemoryError(
                        "neural memory state must be an object"
                    )
                neural_memory = NeuralEpisodicMemory.from_state_dict(
                    cast(dict[str, Any], state_object)
                )
            except (OSError, ValueError, json.JSONDecodeError) as error:
                raise RuntimeBundleError(
                    "neural memory could not be restored"
                ) from error
            if neural_memory.run_id != cognition.run_id:
                raise RuntimeBundleError("cognition run identity mismatch")
        if schema_version in {3, 4, 5}:
            experience_file = raw.get("experience_file")
            experience_digest = raw.get("experience_sha256")
            if schema_version == 3 and (
                not isinstance(experience_file, str)
                or Path(experience_file).name != experience_file
                or not isinstance(experience_digest, str)
            ):
                raise RuntimeBundleError("invalid experience-state reference")
            if schema_version in {4, 5} and (
                (experience_file is None) != (experience_digest is None)
            ):
                raise RuntimeBundleError("incomplete experience-state reference")
            if experience_file is not None:
                if (
                    not isinstance(experience_file, str)
                    or Path(experience_file).name != experience_file
                    or not isinstance(experience_digest, str)
                ):
                    raise RuntimeBundleError("invalid experience-state reference")
                experience_path = manifest_path.parent / experience_file
                if _sha256(experience_path) != experience_digest:
                    raise RuntimeBundleError("experience state hash mismatch")
                try:
                    experience_object: object = json.loads(
                        experience_path.read_text(encoding="utf-8")
                    )
                except (OSError, json.JSONDecodeError) as error:
                    raise RuntimeBundleError(
                        "experience state could not be restored"
                    ) from error
                if not isinstance(experience_object, dict):
                    raise RuntimeBundleError("experience state must be an object")
                experience_state = cast(dict[str, Any], experience_object)
        if schema_version in {4, 5}:
            codec_stream_file = raw.get("codec_stream_file")
            codec_stream_digest = raw.get("codec_stream_sha256")
            if schema_version == 4 and (
                not isinstance(codec_stream_file, str)
                or Path(codec_stream_file).name != codec_stream_file
                or not isinstance(codec_stream_digest, str)
            ):
                raise RuntimeBundleError("invalid codec stream state reference")
            if schema_version == 5 and (
                (codec_stream_file is None) != (codec_stream_digest is None)
            ):
                raise RuntimeBundleError("incomplete codec stream state reference")
            if codec_stream_file is not None:
                if (
                    not isinstance(codec_stream_file, str)
                    or Path(codec_stream_file).name != codec_stream_file
                    or not isinstance(codec_stream_digest, str)
                ):
                    raise RuntimeBundleError("invalid codec stream state reference")
                codec_stream_path = manifest_path.parent / codec_stream_file
                if _sha256(codec_stream_path) != codec_stream_digest:
                    raise RuntimeBundleError("codec stream state hash mismatch")
                try:
                    codec_stream_object: object = json.loads(
                        codec_stream_path.read_text(encoding="utf-8")
                    )
                    codec_stream_state = CodecStreamState.from_json(codec_stream_object)
                except (OSError, ValueError, json.JSONDecodeError) as error:
                    raise RuntimeBundleError(
                        "codec stream state could not be restored"
                    ) from error
        if schema_version == 5:
            backend_file = raw.get("backend_checkpoint_file")
            backend_digest = raw.get("backend_checkpoint_sha256")
            if (
                not isinstance(backend_file, str)
                or Path(backend_file).name != backend_file
                or not isinstance(backend_digest, str)
            ):
                raise RuntimeBundleError("invalid backend checkpoint reference")
            backend_path = manifest_path.parent / backend_file
            if _sha256(backend_path) != backend_digest:
                raise RuntimeBundleError("backend checkpoint hash mismatch")
            try:
                backend_object: object = json.loads(
                    backend_path.read_text(encoding="utf-8")
                )
                backend_checkpoint = BackendCheckpoint.from_json(backend_object)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                raise RuntimeBundleError(
                    "backend checkpoint could not be restored"
                ) from error
            if backend_checkpoint.state.tick != checkpoint.current_tick:
                raise RuntimeBundleError(
                    "backend checkpoint tick does not match runtime checkpoint tick"
                )

    _validate_io_backend_binding(codec_stream_state, backend_checkpoint)
    return RuntimeBundle(
        checkpoint,
        cognition,
        manifest_path,
        behavior_profile,
        neural_memory,
        learning_config,
        last_attempted_tick,
        experience_state,
        codec_stream_state,
        backend_checkpoint,
    )


__all__ = [
    "RuntimeBundle",
    "RuntimeBundleError",
    "read_runtime_bundle",
    "write_runtime_bundle",
]
