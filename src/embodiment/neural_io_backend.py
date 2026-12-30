"""Backend-neutral, bounded neural-I/O execution for one boundary frame."""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Sequence
from dataclasses import replace
from typing import Protocol, cast, runtime_checkable

from src.runtime.backend import (
    AtomicLiveRewardExecutionBackend,
    BackendState,
    ExecutionBackend,
    LiveInputExecutionBackend,
    NeuralIOExecutionBackend,
    StepResult,
)

from .neural_io_codecs import decode_output, encode_input
from .neural_io_contracts import (
    BoundaryFrame,
    CodecStreamState,
    DecodeResult,
    PopulationLayout,
)

_SESSION_STATE_KIND = "bounded_backend_neural_io_v1"


def _digest(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _backend_state_digest(state: BackendState) -> str:
    return _digest(
        {
            "tick": state.tick,
            "payload": dict(state.payload),
            "state_digest": state.state_digest,
        }
    )


def is_bounded_neural_io_state(continuation: CodecStreamState) -> bool:
    """Identify session continuations carried by the codec stream format."""
    return continuation.state_payload.get("kind") == _SESSION_STATE_KIND


def validate_neural_io_backend_binding(
    continuation: CodecStreamState, backend_state: BackendState
) -> None:
    """Validate a bounded session cursor and its exact backend snapshot."""
    continuation.to_json()
    payload = continuation.state_payload
    if (
        set(payload)
        != {
            "kind",
            "session_fingerprint",
            "backend_state_sha256",
            "start_tick",
            "duration_ticks",
            "completed_ticks",
            "output_counts",
        }
        or payload.get("kind") != _SESSION_STATE_KIND
    ):
        raise ValueError("invalid bounded neural-I/O session state")
    start = payload["start_tick"]
    duration = payload["duration_ticks"]
    completed = payload["completed_ticks"]
    counts = payload["output_counts"]
    fingerprint = payload["session_fingerprint"]
    backend_digest = payload["backend_state_sha256"]
    if (
        type(start) is not int
        or start < 0
        or type(duration) is not int
        or type(completed) is not int
        or not 1 <= completed <= duration
        or not isinstance(counts, list)
        or any(
            type(count) is not int or not 0 <= count <= completed for count in counts
        )
        or type(fingerprint) is not str
        or len(fingerprint) != 64
        or any(character not in "0123456789abcdef" for character in fingerprint)
        or type(backend_digest) is not str
    ):
        raise ValueError("invalid bounded neural-I/O session state")
    if continuation.last_tick != start + completed - 1:
        raise ValueError("neural-I/O session tick mismatch")
    if backend_state.tick != start + completed or (
        _backend_state_digest(backend_state) != backend_digest
    ):
        raise ValueError("neural-I/O backend state mismatch")


@runtime_checkable
class BackendTickController(Protocol):
    """Controller surface for synchronous live-input ticks."""

    @property
    def backend(self) -> ExecutionBackend | None: ...

    def run_live_input_tick(
        self,
        tick: int,
        currents: Sequence[float],
        *,
        expected_backend: LiveInputExecutionBackend | None = None,
        reward: float | None = None,
    ) -> StepResult: ...


class BackendNeuralIOSession:
    """Project one encoded frame onto an initialized live-input backend.

    The caller controls each step and must serialize all access to the backend.
    Each step replaces its complete external-current row.
    """

    def __init__(
        self,
        backend: NeuralIOExecutionBackend,
        *,
        boundary: BoundaryFrame,
        input_layout: PopulationLayout,
        output_layout: PopulationLayout,
        input_codec: str,
        output_decoder: str,
        window_ticks: int,
        duration_ticks: int,
        input_current: float,
        controller: BackendTickController | None = None,
        continuation: CodecStreamState | None = None,
    ) -> None:
        if not isinstance(cast(object, backend), NeuralIOExecutionBackend):
            raise TypeError("backend must implement NeuralIOExecutionBackend")
        if controller is not None:
            if not isinstance(cast(object, controller), BackendTickController):
                raise TypeError("controller must implement BackendTickController")
            if controller.backend is not backend:
                raise ValueError("controller and session must use the same backend")
        if not backend.capabilities().supports_live_external_input:
            raise ValueError("backend does not support live external input")
        if (
            type(window_ticks) is not int
            or type(duration_ticks) is not int
            or not 1 <= window_ticks <= duration_ticks
        ):
            raise ValueError("window and duration must be positive bounded ticks")
        backend_state = backend.snapshot()
        completed = 0
        start_tick = backend_state.tick
        if continuation is not None:
            if not isinstance(cast(object, continuation), CodecStreamState):
                raise TypeError("continuation must be a CodecStreamState")
            validate_neural_io_backend_binding(continuation, backend_state)
            saved_start = continuation.state_payload["start_tick"]
            saved_completed = continuation.state_payload["completed_ticks"]
            if type(saved_start) is not int or type(saved_completed) is not int:
                raise ValueError("invalid bounded neural-I/O session state")
            start_tick = saved_start
            completed = saved_completed
        remaining = backend.remaining_ticks()
        if (
            type(remaining) is not int
            or remaining < 0
            or completed > duration_ticks
            or duration_ticks - completed > remaining
        ):
            raise ValueError("session duration exceeds remaining backend ticks")
        if isinstance(input_current, bool) or not isinstance(
            cast(object, input_current), (int, float)
        ):
            raise ValueError("input_current must be finite")
        try:
            current = float(input_current)
        except OverflowError as exc:
            raise ValueError("input_current must be finite") from exc
        if not math.isfinite(current):
            raise ValueError("input_current must be finite")

        neuron_ids = backend.neuron_ids_in_dense_order()
        if (
            type(neuron_ids) is not tuple
            or not neuron_ids
            or any(
                type(neuron_id) is not int or neuron_id < 0 for neuron_id in neuron_ids
            )
            or len(set(neuron_ids)) != len(neuron_ids)
        ):
            raise ValueError("backend neuron IDs must be unique non-negative integers")
        dense_by_id = {neuron_id: dense for dense, neuron_id in enumerate(neuron_ids)}
        for layout in (input_layout, output_layout):
            if (
                not layout.neuron_order
                or len(set(layout.neuron_order)) != len(layout.neuron_order)
                or any(type(neuron_id) is not int for neuron_id in layout.neuron_order)
                or any(
                    neuron_id not in dense_by_id for neuron_id in layout.neuron_order
                )
            ):
                raise ValueError("I/O layout must contain distinct backend neuron IDs")
        if set(input_layout.neuron_order) & set(output_layout.neuron_order):
            raise ValueError("input and output populations must not overlap")
        dt_ms_value = backend.time_step_ms()
        if isinstance(dt_ms_value, bool) or not isinstance(
            cast(object, dt_ms_value), (int, float)
        ):
            raise ValueError("backend time step must be positive and finite")
        try:
            dt_ms = float(dt_ms_value)
        except OverflowError as exc:
            raise ValueError("backend time step must be positive and finite") from exc
        if not math.isfinite(dt_ms) or dt_ms <= 0:
            raise ValueError("backend time step must be positive and finite")
        if (
            type(start_tick) is not int
            or start_tick < 0
            or type(boundary.admitted_tick) is not int
            or boundary.admitted_tick != start_tick
        ):
            raise ValueError("boundary admitted_tick must equal the backend tick")

        codec, frame = encode_input(
            boundary=boundary,
            codec_id=input_codec,
            layout=input_layout,
            window_ticks=window_ticks,
        )
        decode_output(
            decoder_id=output_decoder,
            layout=output_layout,
            spike_counts=[0] * output_layout.population_size,
            ticks=duration_ticks,
            dt_ms=float(dt_ms),
        )
        session_fingerprint = _digest(
            {
                "boundary": boundary.public_metadata(),
                "input_layout": input_layout.to_json(),
                "output_layout": output_layout.to_json(),
                "codec": codec.to_json(),
                "input_event_sha256": frame.event_sha256,
                "output_decoder": output_decoder,
                "duration_ticks": duration_ticks,
                "input_current": current,
                "neuron_ids": neuron_ids,
                "dt_ms": dt_ms,
            }
        )
        output_counts: list[int] = [0] * output_layout.population_size
        if continuation is not None:
            saved_counts = continuation.state_payload["output_counts"]
            if (
                continuation.stream_id != boundary.stream_id
                or continuation.last_sequence != boundary.sequence
                or continuation.codec_contract_sha256 != codec.contract_sha256
                or continuation.state_payload["session_fingerprint"]
                != session_fingerprint
                or continuation.state_payload["duration_ticks"] != duration_ticks
                or not isinstance(saved_counts, list)
                or len(saved_counts) != output_layout.population_size
            ):
                raise ValueError("neural-I/O session identity mismatch")
            output_counts = []
            for count in saved_counts:
                if type(count) is not int:
                    raise ValueError("invalid bounded neural-I/O session state")
                output_counts.append(count)
        self.backend = backend
        self.controller = controller
        self.codec_contract = codec
        self.input_spike_frame = frame
        self.output_layout = output_layout
        self.output_decoder = output_decoder
        self._neuron_ids = neuron_ids
        self._dt_ms = float(dt_ms)
        self._start_tick = start_tick
        self._duration_ticks = duration_ticks
        self._completed = completed
        self._input_current = current
        self._stream_id = boundary.stream_id
        self._sequence = boundary.sequence
        self._session_fingerprint = session_fingerprint
        self._expected_backend_digest = _backend_state_digest(backend_state)
        self._input_positions = tuple(
            dense_by_id[node] for node in input_layout.neuron_order
        )
        self._output_positions = {
            neuron_id: channel
            for channel, neuron_id in enumerate(output_layout.neuron_order)
        }
        self._output_counts = output_counts
        self._events: dict[int, list[int]] = {}
        for event in frame.events:
            self._events.setdefault(frame.start_tick + event.tick_offset, []).append(
                self._input_positions[event.source_channel]
            )

    @property
    def output_counts(self) -> tuple[int, ...]:
        return tuple(self._output_counts)

    def step(self, *, reward: float | None = None) -> StepResult:
        """Advance one tick and collect spikes; None preserves its configured reward."""
        if self._completed >= self._duration_ticks:
            raise ValueError("neural-I/O session duration exhausted")
        tick = self._start_tick + self._completed
        backend_state = self.backend.snapshot()
        if backend_state.tick != tick:
            raise RuntimeError("backend tick changed outside neural-I/O session")
        if _backend_state_digest(backend_state) != self._expected_backend_digest:
            raise RuntimeError("backend state changed outside neural-I/O session")
        if (
            self.backend.neuron_ids_in_dense_order() != self._neuron_ids
            or self.backend.time_step_ms() != self._dt_ms
        ):
            raise RuntimeError("backend identity mapping or time step changed")
        currents = [0.0] * len(self._neuron_ids)
        for position in self._events.get(tick, ()):
            currents[position] += self._input_current
        if self.controller is None:
            if reward is None:
                self.backend.set_external_tick(tick, currents)
            else:
                if (
                    not isinstance(self.backend, AtomicLiveRewardExecutionBackend)
                    or not self.backend.capabilities().supports_live_reward_input
                ):
                    raise RuntimeError(
                        "backend does not support atomic live reward input"
                    )
                self.backend.set_live_tick(tick, currents, reward)
                if self.backend.get_reward_tick(tick) != reward:
                    raise RuntimeError("backend live reward changed before step")
            result = self.backend.step(tick)
        else:
            if self.controller.backend is not self.backend:
                raise RuntimeError("controller no longer uses the session backend")
            if reward is None:
                result = self.controller.run_live_input_tick(
                    tick, currents, expected_backend=self.backend
                )
            else:
                result = self.controller.run_live_input_tick(
                    tick, currents, expected_backend=self.backend, reward=reward
                )
        if (
            type(result.tick) is not int
            or result.tick != tick + 1
            or len(set(result.spikes)) != len(result.spikes)
            or any(type(neuron_id) is not int for neuron_id in result.spikes)
            or any(neuron_id not in self._neuron_ids for neuron_id in result.spikes)
        ):
            raise RuntimeError("backend returned an invalid neural-I/O step")
        backend_state = self.backend.snapshot()
        if backend_state.tick != tick + 1:
            raise RuntimeError("backend returned an invalid neural-I/O state")
        for neuron_id in result.spikes:
            channel = self._output_positions.get(neuron_id)
            if channel is not None:
                self._output_counts[channel] += 1
        self._completed += 1
        self._expected_backend_digest = _backend_state_digest(backend_state)
        return result

    def snapshot(self) -> CodecStreamState:
        """Capture a continuation bound to the exact current backend snapshot."""
        if self._completed == 0:
            raise RuntimeError("cannot snapshot before the first completed tick")
        state = self.backend.snapshot()
        if _backend_state_digest(state) != self._expected_backend_digest:
            raise RuntimeError("backend state changed outside neural-I/O session")
        if (
            self.backend.neuron_ids_in_dense_order() != self._neuron_ids
            or self.backend.time_step_ms() != self._dt_ms
        ):
            raise RuntimeError("backend identity mapping or time step changed")
        return CodecStreamState.create(
            stream_id=self._stream_id,
            codec_contract_sha256=self.codec_contract.contract_sha256,
            last_sequence=self._sequence,
            last_tick=self._start_tick + self._completed - 1,
            state_payload={
                "kind": _SESSION_STATE_KIND,
                "session_fingerprint": self._session_fingerprint,
                "backend_state_sha256": self._expected_backend_digest,
                "start_tick": self._start_tick,
                "duration_ticks": self._duration_ticks,
                "completed_ticks": self._completed,
                "output_counts": list(self._output_counts),
            },
        )

    def decode(self) -> DecodeResult:
        """Decode observed egress activity without performing an actuator action."""
        if self._completed == 0:
            raise RuntimeError("cannot decode before the first completed tick")
        decoded = decode_output(
            decoder_id=self.output_decoder,
            layout=self.output_layout,
            spike_counts=self._output_counts,
            ticks=self._completed,
            dt_ms=self._dt_ms,
        )
        return replace(
            decoded,
            start_tick=self._start_tick,
            end_tick=self._start_tick + self._completed - 1,
        )
