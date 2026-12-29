from __future__ import annotations

import json
import os
from collections.abc import Sequence
from dataclasses import asdict, replace
from typing import Never

import pytest

from src.acceleration.cuda import CUDABackend
from src.acceleration.cuda.plasticity.contracts import REFERENCE_PLASTICITY_RULE_VERSION
from src.acceleration.cuda.plasticity.reference import SynapseConfig
from src.acceleration.cuda.recurrent import (
    CPUReferenceBackend,
    RecurrentInputs,
    capture_replay_backend_checkpoint,
    cpu_recurrent_reference,
    execute_recurrent,
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
    recurrent_parity,
    restore_replay_backend_checkpoint,
)
from src.controller.runtime import RuntimeController
from src.embodiment.msba import SymbolFrame
from src.embodiment.neural_io_backend import BackendNeuralIOSession
from src.embodiment.neural_io_contracts import (
    BoundaryFrame,
    CodecStreamState,
    NeuralRole,
    PopulationLayout,
    canonical_payload_bytes,
)
from src.runtime.backend import NeuralIOExecutionBackend


def _stream_state() -> CodecStreamState:
    return CodecStreamState.create(
        stream_id="input-stream-1",
        codec_contract_sha256="a" * 64,
        last_sequence=7,
        last_tick=21,
        state_payload={"previous_reference": [0.25, 0.5]},
    )


def test_codec_stream_state_roundtrips_with_integrity_digest() -> None:
    state = _stream_state()

    assert CodecStreamState.from_json(state.to_json()) == state


def test_codec_stream_state_rejects_modified_payload() -> None:
    payload = _stream_state().to_json()
    payload["last_tick"] = 22

    with pytest.raises(ValueError, match="digest mismatch"):
        CodecStreamState.from_json(payload)


def test_codec_stream_state_rejects_non_finite_payload() -> None:
    with pytest.raises(ValueError, match="finite JSON"):
        CodecStreamState.create(
            stream_id="input-stream-1",
            codec_contract_sha256="a" * 64,
            last_sequence=7,
            last_tick=21,
            state_payload={"previous_reference": float("inf")},
        )


def test_codec_stream_state_detects_mutation_after_creation() -> None:
    state = _stream_state()
    state.state_payload["changed"] = True

    with pytest.raises(ValueError, match="digest mismatch"):
        state.to_json()


def _io_fixture(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    *,
    admitted_tick: int = 0,
) -> tuple[NeuralIOExecutionBackend, BoundaryFrame, PopulationLayout, PopulationLayout]:
    inputs = RecurrentInputs(
        n_neurons=3,
        ticks=4,
        offsets=(0, 1, 1, 1),
        sources=(1,),
        delays=(1,),
        weights=(400.0,),
        external=(0.0,) * 12,
        voltage=(-65.0,) * 3,
        adaptation=(0.0,) * 3,
        neuron_ids=(100, 41, 7),
        edge_ids=(12,),
    )
    backend = backend_type()
    backend.initialize(recurrent_inputs_to_mapping(inputs), 12345)
    if admitted_tick:
        backend.run(admitted_tick)
    payload, content_type = canonical_payload_bytes([1.0, 0.0])
    boundary = BoundaryFrame(
        schema_version=1,
        frame_id="test-frame",
        stream_id="test-stream",
        sequence=0,
        direction="AFFERENT",
        kind="vector",
        content_type=content_type,
        schema_id=None,
        symbol_frame=SymbolFrame(payload=payload, codec="vector_population_v1"),
        correlation_id="test-correlation",
        priority=0,
        source_id="test-source",
        provenance="TEST",
        arrival_time_ns=None,
        admitted_tick=admitted_tick,
    )
    afferent = PopulationLayout.create(
        layout_id="input",
        role=NeuralRole.AFFERENT,
        neuron_ids=(41, 7),
    )
    efferent = PopulationLayout.create(
        layout_id="output",
        role=NeuralRole.EFFERENT,
        neuron_ids=(100,),
    )
    return backend, boundary, afferent, efferent


def _io_session(
    backend: NeuralIOExecutionBackend,
    boundary: BoundaryFrame,
    afferent: PopulationLayout,
    efferent: PopulationLayout,
    **overrides: object,
) -> BackendNeuralIOSession:
    options: dict[str, object] = {
        "boundary": boundary,
        "input_layout": afferent,
        "output_layout": efferent,
        "input_codec": "vector_population_v1",
        "output_decoder": "population_rate_v1",
        "window_ticks": 2,
        "duration_ticks": 4,
        "input_current": 1000.0,
    }
    options.update(overrides)
    return BackendNeuralIOSession(backend, **options)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA test",
            ),
        ),
    ],
)
def test_backend_neural_io_maps_logical_ids_and_decodes_actual_spikes(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    backend, boundary, afferent, efferent = _io_fixture(backend_type)
    assert backend.neuron_ids_in_dense_order() == (100, 41, 7)
    session = _io_session(backend, boundary, afferent, efferent)
    with pytest.raises(RuntimeError, match="first completed"):
        session.decode()
    first = session.step()
    empty_readout = session.decode()
    assert empty_readout.status == "INSUFFICIENT_ACTIVITY"
    assert empty_readout.decoded_value is None
    steps = [first, *(session.step() for _ in range(3))]
    assert [step.spikes for step in steps] == [(41,), (100,), (), ()]
    assert session.output_counts == (1,)
    decoded = session.decode()
    assert decoded.status == "VALID"
    assert decoded.decoded_value == [250.0]
    assert (decoded.start_tick, decoded.end_tick) == (0, 3)
    final = backend.snapshot()
    with pytest.raises(ValueError, match="duration exhausted"):
        session.step()
    assert backend.snapshot() == final


def test_backend_neural_io_uses_absolute_ticks_after_prior_execution() -> None:
    backend, boundary, afferent, efferent = _io_fixture(
        CPUReferenceBackend, admitted_tick=1
    )
    session = _io_session(backend, boundary, afferent, efferent, duration_ticks=3)
    assert session.step().spikes == (41,)
    assert session.step().spikes == (100,)
    assert (session.decode().start_tick, session.decode().end_tick) == (1, 2)


def test_backend_neural_io_supports_legacy_dense_neuron_ids() -> None:
    backend, boundary, _, _ = _io_fixture(CPUReferenceBackend)
    config = backend.snapshot().payload["config"]
    assert isinstance(config, dict)
    del config["topology_identity_version"]
    del config["neuron_ids"]
    del config["edge_ids"]
    backend.initialize(config, 12345)
    afferent = PopulationLayout.create(
        layout_id="input-dense",
        role=NeuralRole.AFFERENT,
        neuron_ids=(1, 2),
    )
    efferent = PopulationLayout.create(
        layout_id="output-dense",
        role=NeuralRole.EFFERENT,
        neuron_ids=(0,),
    )
    session = _io_session(backend, boundary, afferent, efferent)
    assert session.step().spikes == (1,)
    assert session.step().spikes == (0,)
    assert session.output_counts == (1,)


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"duration_ticks": 5}, "remaining backend ticks"),
        ({"input_current": float("nan")}, "input_current"),
        ({"output_decoder": "unknown"}, "unsupported MHRN output decoder"),
    ],
)
def test_backend_neural_io_rejects_bad_configuration_before_mutation(
    overrides: dict[str, object], error: str
) -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    before = backend.snapshot()
    with pytest.raises(ValueError, match=error):
        _io_session(backend, boundary, afferent, efferent, **overrides)
    assert backend.snapshot() == before


def test_backend_neural_io_rejects_invalid_layout_and_tick() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    before = backend.snapshot()
    overlap = PopulationLayout.create(
        layout_id="overlap", role=NeuralRole.EFFERENT, neuron_ids=(41,)
    )
    with pytest.raises(ValueError, match="must not overlap"):
        _io_session(backend, boundary, afferent, overlap)
    unknown = PopulationLayout.create(
        layout_id="unknown", role=NeuralRole.EFFERENT, neuron_ids=(999,)
    )
    with pytest.raises(ValueError, match="backend neuron IDs"):
        _io_session(backend, boundary, afferent, unknown)
    with pytest.raises(ValueError, match="admitted_tick"):
        _io_session(backend, replace(boundary, admitted_tick=1), afferent, efferent)
    assert backend.snapshot() == before


def test_backend_neural_io_detects_outside_backend_advancement() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    session = _io_session(backend, boundary, afferent, efferent)
    backend.step(0)
    before = backend.snapshot()
    with pytest.raises(RuntimeError, match="outside neural-I/O session"):
        session.step()
    assert backend.snapshot() == before


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA test",
            ),
        ),
    ],
)
@pytest.mark.parametrize("with_controller", [False, True])
def test_backend_neural_io_reward_continues_through_controller_and_checkpoint(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    with_controller: bool,
) -> None:
    class Network:
        current_tick = 0
        synapse_count = 1
        queued_event_count = 0
        neuron_count = 3

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend, boundary, afferent, efferent = _io_fixture(backend_type)
    config = backend.snapshot().payload["config"]
    assert isinstance(config, dict)
    config["weights"] = [3.0]
    config["voltage"] = [-49.0, -65.0, -65.0]
    config["synapses"] = asdict(
        SynapseConfig(
            stdp=False,
            stp=False,
            weight_decay=0.0,
            rule_version=REFERENCE_PLASTICITY_RULE_VERSION,
        )
    )
    config["rewards"] = [0.0, 0.0, 0.0, 0.5]
    backend.initialize(config, 12345)
    controller = (
        RuntimeController(Network(), backend=backend) if with_controller else None
    )
    session = _io_session(backend, boundary, afferent, efferent, controller=controller)
    before = backend.snapshot()
    with pytest.raises(ValueError, match="reward"):
        session.step(reward=float("nan"))
    assert backend.snapshot() == before
    if controller is not None:
        assert controller.telemetry.completed_ticks == 0
    session.step(reward=0.0)
    session.step(reward=1.0)
    stream = session.snapshot()
    checkpoint = capture_replay_backend_checkpoint(backend)  # type: ignore[arg-type]
    expected = [session.step(reward=0.0), session.step()]
    expected_decoded = session.decode()

    restored_backend = backend_type()
    restore_replay_backend_checkpoint(restored_backend, checkpoint)
    restored_controller = (
        RuntimeController(Network(), backend=restored_backend)
        if with_controller
        else None
    )
    resumed = _io_session(
        restored_backend,
        boundary,
        afferent,
        efferent,
        controller=restored_controller,
        continuation=stream,
    )
    assert [resumed.step(reward=0.0), resumed.step()] == expected
    assert resumed.decode() == expected_decoded
    if restored_controller is not None:
        assert restored_controller.telemetry.tick == 4
    saved_config = restored_backend.snapshot().payload["config"]
    assert isinstance(saved_config, dict)
    assert saved_config["rewards"] == [0.0, 1.0, 0.0, 0.5]
    rewarded = cpu_recurrent_reference(
        recurrent_inputs_from_mapping(saved_config, seed=12345)
    )
    control = cpu_recurrent_reference(
        recurrent_inputs_from_mapping(
            {**saved_config, "rewards": [0.0] * 4}, seed=12345
        )
    )
    assert rewarded["weights"] != control["weights"]
    if backend_type is CUDABackend:
        candidate = execute_recurrent(
            recurrent_inputs_from_mapping(saved_config, seed=12345)
        )
        outputs = candidate["outputs"]
        assert isinstance(outputs, dict)
        assert recurrent_parity(rewarded, outputs)["passed"] is True


def test_backend_neural_io_rejects_unsupported_reward_without_mutation() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    session = _io_session(backend, boundary, afferent, efferent)
    before = backend.snapshot()
    with pytest.raises(ValueError, match="reward-modulated plasticity"):
        session.step(reward=1.0)
    assert backend.snapshot() == before
    assert session.step().tick == 1


@pytest.mark.parametrize("with_controller", [False, True])
def test_backend_neural_io_rejects_reward_changed_before_step(
    with_controller: bool,
) -> None:
    class DroppedRewardBackend(CPUReferenceBackend):
        def set_live_tick(
            self, tick: int, currents: Sequence[float], reward: float
        ) -> None:
            super().set_live_tick(
                tick, currents, 0.0 if not with_controller else reward
            )

    class Network:
        current_tick = 0
        synapse_count = 1
        queued_event_count = 0
        neuron_count = 3

    backend, boundary, afferent, efferent = _io_fixture(DroppedRewardBackend)
    config = backend.snapshot().payload["config"]
    assert isinstance(config, dict)
    config["synapses"] = asdict(
        SynapseConfig(rule_version=REFERENCE_PLASTICITY_RULE_VERSION)
    )
    config["rewards"] = [0.0] * 4
    backend.initialize(config, 12345)
    controller = (
        RuntimeController(Network(), backend=backend) if with_controller else None
    )
    if controller is not None:
        assert isinstance(backend, CPUReferenceBackend)
        controller.add_pre_hook(lambda tick: backend.set_reward_tick(tick, 0.0))
    session = _io_session(backend, boundary, afferent, efferent, controller=controller)
    with pytest.raises(RuntimeError, match="live reward changed"):
        session.step(reward=1.0)
    assert backend.snapshot().tick == 0


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA test",
            ),
        ),
    ],
)
@pytest.mark.parametrize("saved_steps", [1, 2])
def test_backend_neural_io_restores_session_and_delayed_output(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    saved_steps: int,
) -> None:
    backend, boundary, afferent, efferent = _io_fixture(backend_type)
    session = _io_session(backend, boundary, afferent, efferent)
    initial = [session.step().spikes for _ in range(saved_steps)]
    assert initial == [(41,), (100,)][:saved_steps]
    state = CodecStreamState.from_json(
        json.loads(json.dumps(session.snapshot().to_json()))
    )
    checkpoint = capture_replay_backend_checkpoint(backend)  # type: ignore[arg-type]
    expected_steps = [session.step() for _ in range(4 - saved_steps)]
    expected_readout = session.decode()

    restored_backend = backend_type()
    restore_replay_backend_checkpoint(restored_backend, checkpoint)
    restored = _io_session(
        restored_backend, boundary, afferent, efferent, continuation=state
    )
    assert restored.output_counts == (saved_steps - 1,)
    assert [restored.step() for _ in range(4 - saved_steps)] == expected_steps
    assert restored.output_counts == (1,)
    assert restored.decode() == expected_readout


def test_backend_neural_io_rejects_changed_backend_or_frame_on_resume() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    session = _io_session(backend, boundary, afferent, efferent)
    session.step()
    state = CodecStreamState.from_json(session.snapshot().to_json())
    with pytest.raises(ValueError, match="session identity"):
        _io_session(
            backend,
            replace(boundary, frame_id="different"),
            afferent,
            efferent,
            continuation=state,
        )
    backend.set_external_tick(1, [1.0, 0.0, 0.0])
    with pytest.raises(ValueError, match="backend state"):
        _io_session(backend, boundary, afferent, efferent, continuation=state)
    with pytest.raises(RuntimeError, match="backend state"):
        session.snapshot()


def test_backend_neural_io_rejects_invalid_continuation_counts() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    session = _io_session(backend, boundary, afferent, efferent)
    with pytest.raises(RuntimeError, match="first completed tick"):
        session.snapshot()
    session.step()
    state = session.snapshot()
    damaged = CodecStreamState.create(
        stream_id=state.stream_id,
        codec_contract_sha256=state.codec_contract_sha256,
        last_sequence=state.last_sequence,
        last_tick=state.last_tick,
        state_payload={**state.state_payload, "output_counts": [2]},
    )
    before = backend.snapshot()
    with pytest.raises(ValueError, match="session state"):
        _io_session(backend, boundary, afferent, efferent, continuation=damaged)
    assert backend.snapshot() == before


def test_backend_neural_io_restores_a_completed_session() -> None:
    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    session = _io_session(backend, boundary, afferent, efferent)
    for _ in range(4):
        session.step()
    state = session.snapshot()
    resumed = _io_session(backend, boundary, afferent, efferent, continuation=state)
    assert resumed.decode() == session.decode()
    with pytest.raises(ValueError, match="duration exhausted"):
        resumed.step()


def test_backend_neural_io_continuation_can_use_restored_controller() -> None:
    class Network:
        current_tick = 0
        synapse_count = 1
        queued_event_count = 0
        neuron_count = 3

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    controller = RuntimeController(Network(), backend=backend)
    session = _io_session(backend, boundary, afferent, efferent, controller=controller)
    session.step()
    stream = session.snapshot()
    checkpoint = capture_replay_backend_checkpoint(backend)  # type: ignore[arg-type]

    restored_backend = CPUReferenceBackend()
    restore_replay_backend_checkpoint(restored_backend, checkpoint)
    restored_controller = RuntimeController(Network(), backend=restored_backend)
    observed: list[int] = []
    restored_controller.add_hook(lambda tick, _result: observed.append(tick))
    restored = _io_session(
        restored_backend,
        boundary,
        afferent,
        efferent,
        controller=restored_controller,
        continuation=stream,
    )
    assert restored.step().spikes == (100,)
    assert restored.output_counts == (1,)
    assert observed == [2]
    assert restored_controller.telemetry.tick == 2
    assert restored_controller.telemetry.completed_ticks == 1


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA test",
            ),
        ),
    ],
)
def test_backend_neural_io_can_advance_through_controller(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    class Network:
        current_tick = 0
        synapse_count = 1
        queued_event_count = 0
        neuron_count = 3

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend, boundary, afferent, efferent = _io_fixture(backend_type)
    controller = RuntimeController(Network(), backend=backend)
    observed: list[tuple[str, int, tuple[int, ...]]] = []
    controller.add_pre_hook(lambda tick: observed.append(("pre", tick, ())))
    controller.add_hook(
        lambda tick, result: observed.append(("post", tick, result.spike_ids))
    )
    session = _io_session(backend, boundary, afferent, efferent, controller=controller)

    steps = [session.step() for _ in range(4)]

    assert [step.spikes for step in steps] == [(41,), (100,), (), ()]
    assert observed == [
        ("pre", 0, ()),
        ("post", 1, (41,)),
        ("pre", 1, ()),
        ("post", 2, (100,)),
        ("pre", 2, ()),
        ("post", 3, ()),
        ("pre", 3, ()),
        ("post", 4, ()),
    ]
    assert session.decode().decoded_value == [250.0]
    assert controller.telemetry.tick == 4
    assert controller.telemetry.requested_ticks == 4
    assert controller.telemetry.completed_ticks == 4
    assert controller.snapshot_backend() == backend.snapshot()


def test_backend_neural_io_rejects_controller_with_different_backend() -> None:
    class Network:
        current_tick = 0
        synapse_count = 0
        queued_event_count = 0
        neuron_count = 3

        def step(self) -> Never:
            raise AssertionError("backend must own advancement")

    backend, boundary, afferent, efferent = _io_fixture(CPUReferenceBackend)
    other, _, _, _ = _io_fixture(CPUReferenceBackend)
    controller = RuntimeController(Network(), backend=other)
    before = backend.snapshot()
    with pytest.raises(ValueError, match="same backend"):
        _io_session(backend, boundary, afferent, efferent, controller=controller)
    assert backend.snapshot() == before
