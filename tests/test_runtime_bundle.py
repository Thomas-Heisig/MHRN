from __future__ import annotations

import hashlib
import json
import os
import random
from collections.abc import Mapping, Sequence
from copy import deepcopy
from dataclasses import replace

import pytest

from src.acceleration.cuda import CUDABackend
from src.acceleration.cuda.plasticity.contracts import REFERENCE_PLASTICITY_RULE_VERSION
from src.acceleration.cuda.plasticity.reference import SynapseConfig
from src.acceleration.cuda.recurrent import (
    CPUReferenceBackend,
    RecurrentInputs,
    capture_replay_backend_checkpoint,
    recurrent_fixture,
    recurrent_inputs_to_mapping,
    restore_replay_backend_checkpoint,
)
from src.acceleration.cuda.recurrent.state import stable_digest
from src.embodiment.msba import SymbolFrame
from src.embodiment.neural_io_backend import BackendNeuralIOSession
from src.embodiment.neural_io_contracts import (
    BoundaryFrame,
    CodecStreamState,
    NeuralRole,
    PopulationLayout,
    canonical_payload_bytes,
)
from src.memory import (
    MemoryStore,
    MemoryWorldModel,
    NeuralEpisodicMemory,
    TransitionWorldModel,
)
from src.profiles import BehaviorProfile
from src.runtime.backend import BackendCheckpoint, BackendState
from src.storage.checkpoint import capture_runtime_checkpoint
from src.storage.runtime_bundle import (
    RuntimeBundleError,
    read_runtime_bundle,
    write_runtime_bundle,
)
from src.verification.parity.fingerprint import (
    config_fingerprint,
    execution_fingerprint,
)


class _Event:
    source_id = 1
    target_id = 2
    weight = 0.25
    delivery_tick = 8


class _Neuron:
    def __init__(self, neuron_id: int) -> None:
        self.neuron_id = neuron_id
        self.a = 0.02
        self.b = 0.2
        self.c = -65.0
        self.d = 8.0
        self.v = -63.0
        self.u = -13.0
        self.energy = 0.9
        self.spike_cost = 0.001
        self.spike_counter = 2
        self.last_spike_tick = 4
        self.threshold_adaptation = 0.1
        self.last_external_current = 1.0
        self.last_synaptic_current = 0.5
        self.firing_rate_estimate = 2.0
        self.pre_trace = 0.2
        self.post_trace = 0.3
        self._spike_count_window = 1
        self._last_update_tick = 7


class _Synapse:
    target_id = 2
    weight = 0.5
    delay = 1
    eligibility = 0.1
    last_pre_spike = 4


class _Network:
    def __init__(self) -> None:
        self.rng = random.Random(7)
        self.current_tick = 7
        self.total_spikes = 2
        self.total_events_processed = 3
        self.pending_currents: Mapping[int, float] = {1: 0.5}
        self.input_cells = {1}
        self.output_cells = {2}
        self.event_slots: Sequence[Sequence[_Event]] = [[], [_Event()]]
        self.neurons = {1: _Neuron(1), 2: _Neuron(2)}
        self.synapses = {1: [_Synapse()]}


def _cognition() -> MemoryWorldModel:
    return MemoryWorldModel(
        MemoryStore(run_id="bundle-test"),
        TransitionWorldModel(max_contexts=4),
        "bundle-test",
    )


def _codec_stream_state() -> CodecStreamState:
    return CodecStreamState.create(
        stream_id="bundle-input-1",
        codec_contract_sha256="b" * 64,
        last_sequence=3,
        last_tick=7,
        state_payload={"last_spikes": {"channel-0": 4}},
    )


def _backend_checkpoint(tick: int = 7) -> BackendCheckpoint:
    return BackendCheckpoint(
        schema_version=1,
        backend_name="cpu-reference",
        backend_version="reference-v1",
        state=BackendState(
            tick=tick,
            payload={"backend": "reference-v1", "tick": tick},
            state_digest=f"state-{tick}",
        ),
        execution_fingerprint="e" * 64,
    )


def test_runtime_bundle_roundtrip_binds_checkpoint_and_cognition(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    cognition = _cognition()

    manifest = write_runtime_bundle(tmp_path / "bundle", checkpoint, cognition)
    restored = read_runtime_bundle(manifest)

    assert restored.checkpoint == checkpoint
    assert restored.cognition.state_dict() == cognition.state_dict()
    assert (
        restored.cognition.persistence_path
        == manifest.parent / "runtime.cognition.json"
    )


def test_runtime_bundle_roundtrips_profile_and_neural_memory(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    cognition = _cognition()
    profile = BehaviorProfile("profile-1")
    profile.update(success=False, tick=7)
    neural_memory = NeuralEpisodicMemory(run_id="bundle-test")
    neural_memory.reset_episode("episode-2")

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        cognition,
        behavior_profile=profile,
        neural_memory=neural_memory,
        learning_config={"stdp_enabled": True, "reward_delay_ticks": 5},
    )
    restored = read_runtime_bundle(manifest)

    assert restored.learning_config == {
        "stdp_enabled": True,
        "reward_delay_ticks": 5,
    }
    assert restored.behavior_profile is not None
    assert restored.behavior_profile.state_dict() == profile.state_dict()
    assert restored.neural_memory is not None
    assert restored.neural_memory.state_dict() == neural_memory.state_dict()


def test_runtime_bundle_roundtrips_codec_stream_state(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    stream_state = _codec_stream_state()

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        codec_stream_state=stream_state,
    )
    restored = read_runtime_bundle(manifest)

    assert restored.codec_stream_state == stream_state
    assert json.loads(manifest.read_text(encoding="utf-8"))["schema_version"] == 4


def test_runtime_bundle_roundtrips_backend_checkpoint(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    backend_checkpoint = _backend_checkpoint()

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        backend_checkpoint=backend_checkpoint,
    )
    restored = read_runtime_bundle(manifest)

    assert restored.backend_checkpoint == backend_checkpoint
    assert json.loads(manifest.read_text(encoding="utf-8"))["schema_version"] == 5


def test_backend_checkpoint_bundle_restores_reference_backend_suffix(tmp_path) -> None:
    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    backend = CPUReferenceBackend()
    backend.initialize(config, 12345)
    run = backend.run(2)
    backend_checkpoint = BackendCheckpoint(
        schema_version=1,
        backend_name=backend.backend_name,
        backend_version=backend.backend_version,
        state=run.final_state,
        execution_fingerprint=run.execution_fingerprint,
    )
    network = _Network()
    network.current_tick = run.final_state.tick
    runtime_checkpoint = capture_runtime_checkpoint(network)  # type: ignore[arg-type]

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        runtime_checkpoint,
        _cognition(),
        backend_checkpoint=backend_checkpoint,
    )
    restored_bundle = read_runtime_bundle(manifest)
    restored_backend = CPUReferenceBackend()
    assert restored_bundle.backend_checkpoint is not None
    restored_backend.restore(restored_bundle.backend_checkpoint.state)

    assert restored_backend.run(2) == backend.run(2)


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
def test_replay_checkpoint_bundle_restores_delayed_plasticity_suffix(
    tmp_path, backend_type: type[CPUReferenceBackend] | type[CUDABackend]
) -> None:
    inputs = RecurrentInputs(
        n_neurons=2,
        ticks=6,
        offsets=(0, 0, 1),
        sources=(0,),
        delays=(2,),
        weights=(2.0,),
        external=tuple(
            1000.0 if tick < 2 and neuron == 0 else 0.0
            for tick in range(6)
            for neuron in range(2)
        ),
        voltage=(-65.0, -65.0),
        adaptation=(0.0, 0.0),
        model="lif",
        synapses=SynapseConfig(
            stdp=False,
            stp=False,
            weight_decay=0.0,
            rule_version=REFERENCE_PLASTICITY_RULE_VERSION,
        ),
        rewards=(0.0, -1.0, 0.0, 0.0, 0.0, 0.0),
        neuron_ids=(1, 2),
        edge_ids=(42,),
    )
    backend = backend_type()
    backend.initialize(recurrent_inputs_to_mapping(inputs), 12345)
    initial = backend.run(1)
    assert initial.steps[0].spikes == (1,)
    backend_checkpoint = capture_replay_backend_checkpoint(backend)
    assert backend_checkpoint.execution_fingerprint == initial.execution_fingerprint
    expected = backend.run(5)

    network = _Network()
    network.current_tick = 1
    runtime_checkpoint = capture_runtime_checkpoint(network)  # type: ignore[arg-type]
    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        runtime_checkpoint,
        _cognition(),
        backend_checkpoint=backend_checkpoint,
    )
    restored_bundle = read_runtime_bundle(manifest)
    restored = backend_type()
    assert restored_bundle.backend_checkpoint is not None
    restore_replay_backend_checkpoint(restored, restored_bundle.backend_checkpoint)
    continued = restored.run(5)

    assert continued == expected
    voltage = continued.steps[1].metrics["voltage"]
    assert isinstance(voltage, list)
    assert voltage[1] == pytest.approx(-64.9)


def test_replay_checkpoint_rejects_unstarted_backend() -> None:
    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(recurrent_fixture(n_neurons=8, ticks=4)), 12345
    )
    with pytest.raises(ValueError, match="at least one completed tick"):
        capture_replay_backend_checkpoint(backend)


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
@pytest.mark.parametrize("with_reward", [False, True])
def test_runtime_bundle_restores_bounded_neural_io_session(
    tmp_path,
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    with_reward: bool,
) -> None:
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
        synapses=(
            SynapseConfig(
                stdp=False,
                stp=False,
                weight_decay=0.0,
                rule_version=REFERENCE_PLASTICITY_RULE_VERSION,
            )
            if with_reward
            else None
        ),
        rewards=(0.0,) * 4 if with_reward else (),
    )
    backend = backend_type()
    backend.initialize(recurrent_inputs_to_mapping(inputs), 12345)
    payload, content_type = canonical_payload_bytes([1.0, 0.0])
    boundary = BoundaryFrame(
        schema_version=1,
        frame_id="bundle-frame",
        stream_id="bundle-stream",
        sequence=0,
        direction="AFFERENT",
        kind="vector",
        content_type=content_type,
        schema_id=None,
        symbol_frame=SymbolFrame(payload=payload, codec="vector_population_v1"),
        correlation_id="bundle-correlation",
        priority=0,
        source_id="test-source",
        provenance="TEST",
        arrival_time_ns=None,
        admitted_tick=0,
    )
    options = {
        "boundary": boundary,
        "input_layout": PopulationLayout.create(
            layout_id="input", role=NeuralRole.AFFERENT, neuron_ids=(41, 7)
        ),
        "output_layout": PopulationLayout.create(
            layout_id="output", role=NeuralRole.EFFERENT, neuron_ids=(100,)
        ),
        "input_codec": "vector_population_v1",
        "output_decoder": "population_rate_v1",
        "window_ticks": 2,
        "duration_ticks": 4,
        "input_current": 1000.0,
    }
    session = BackendNeuralIOSession(backend, **options)  # type: ignore[arg-type]
    assert session.step(reward=0.0 if with_reward else None).spikes == (41,)
    if with_reward:
        session.step(reward=1.0)
    stream_state = session.snapshot()
    backend_checkpoint = capture_replay_backend_checkpoint(backend)
    reward_rows = [0.0, 0.0] if with_reward else [None] * 3
    expected_steps = [session.step(reward=reward) for reward in reward_rows]
    expected_decoded = session.decode()
    expected_counts = session.output_counts

    network = _Network()
    network.current_tick = 2 if with_reward else 1
    runtime_checkpoint = capture_runtime_checkpoint(network)  # type: ignore[arg-type]
    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        runtime_checkpoint,
        _cognition(),
        codec_stream_state=stream_state,
        backend_checkpoint=backend_checkpoint,
    )
    bundle = read_runtime_bundle(manifest)
    restored_backend = backend_type()
    assert bundle.backend_checkpoint is not None
    assert bundle.codec_stream_state is not None
    restore_replay_backend_checkpoint(restored_backend, bundle.backend_checkpoint)
    restored = BackendNeuralIOSession(
        restored_backend, **options, continuation=bundle.codec_stream_state  # type: ignore[arg-type]
    )
    assert [restored.step(reward=reward) for reward in reward_rows] == expected_steps
    assert restored.decode() == expected_decoded
    assert restored.output_counts == expected_counts

    manifest_payload = json.loads(manifest.read_text(encoding="utf-8"))
    backend_path = manifest.parent / manifest_payload["backend_checkpoint_file"]
    damaged_checkpoint = replace(
        backend_checkpoint,
        state=replace(backend_checkpoint.state, state_digest="different"),
    )
    backend_path.write_text(json.dumps(damaged_checkpoint.to_json()), encoding="utf-8")
    manifest_payload["backend_checkpoint_sha256"] = hashlib.sha256(
        backend_path.read_bytes()
    ).hexdigest()
    unsigned = {k: v for k, v in manifest_payload.items() if k != "integrity_digest"}
    manifest_payload["integrity_digest"] = hashlib.sha256(
        json.dumps(
            unsigned,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()
    manifest.write_text(json.dumps(manifest_payload), encoding="utf-8")
    with pytest.raises(RuntimeBundleError, match="neural-I/O backend checkpoint"):
        read_runtime_bundle(manifest)

    with pytest.raises(RuntimeBundleError, match="requires a backend checkpoint"):
        write_runtime_bundle(
            tmp_path / "missing",
            runtime_checkpoint,
            _cognition(),
            codec_stream_state=stream_state,
        )
    different_state = replace(backend_checkpoint.state, state_digest="different")
    with pytest.raises(RuntimeBundleError, match="neural-I/O backend checkpoint"):
        write_runtime_bundle(
            tmp_path / "mismatch",
            runtime_checkpoint,
            _cognition(),
            codec_stream_state=stream_state,
            backend_checkpoint=replace(backend_checkpoint, state=different_state),
        )
    assert not (tmp_path / "missing").exists()
    assert not (tmp_path / "mismatch").exists()


def test_replay_checkpoint_fingerprint_includes_updated_live_input() -> None:
    backend = CPUReferenceBackend()
    backend.initialize(
        recurrent_inputs_to_mapping(recurrent_fixture(n_neurons=8, ticks=4)), 12345
    )
    initial = backend.run(1)
    backend.set_external_tick(1, [80.0] * 8)
    checkpoint = capture_replay_backend_checkpoint(backend)
    assert checkpoint.execution_fingerprint != initial.execution_fingerprint
    expected = backend.run(3)

    restored = CPUReferenceBackend()
    restore_replay_backend_checkpoint(restored, checkpoint)
    assert restored.run(3) == expected


@pytest.mark.parametrize(
    "damage", ["identity", "fingerprint", "state", "changed-config", "noncanonical"]
)
def test_replay_checkpoint_rejects_inconsistent_provenance_without_mutation(
    damage: str,
) -> None:
    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    source = CPUReferenceBackend()
    source.initialize(config, 12345)
    source.run(1)
    checkpoint = capture_replay_backend_checkpoint(source)
    if damage == "identity":
        checkpoint = replace(checkpoint, backend_name="another-backend")
    elif damage == "fingerprint":
        checkpoint = replace(checkpoint, execution_fingerprint="0" * 64)
    elif damage == "state":
        payload = deepcopy(dict(checkpoint.state.payload))
        payload["seed"] = 1
        checkpoint = replace(
            checkpoint, state=replace(checkpoint.state, payload=payload)
        )
    else:
        payload = deepcopy(dict(checkpoint.state.payload))
        saved_config = payload["config"]
        assert isinstance(saved_config, dict)
        if damage == "noncanonical":
            saved_config["weights"][0] = 2
        else:
            saved_config["weights"][0] += 1.0
        checkpoint = replace(
            checkpoint,
            state=replace(
                checkpoint.state, payload=payload, state_digest=stable_digest(payload)
            ),
        )
        if damage == "noncanonical":
            checkpoint = replace(
                checkpoint,
                execution_fingerprint=execution_fingerprint(
                    seed=12345,
                    config_hash=config_fingerprint(saved_config),
                    backend_name=checkpoint.backend_name,
                    backend_version=checkpoint.backend_version,
                    ticks=checkpoint.state.tick,
                ),
            )

    target = CPUReferenceBackend()
    target.initialize(config, 12345)
    before = target.snapshot()
    with pytest.raises(ValueError, match="identity|fingerprint|digest|canonical"):
        restore_replay_backend_checkpoint(target, checkpoint)
    assert target.snapshot() == before


def test_runtime_bundle_v5_can_bind_backend_and_codec_stream(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        codec_stream_state=_codec_stream_state(),
        backend_checkpoint=_backend_checkpoint(),
    )

    restored = read_runtime_bundle(manifest)

    assert restored.backend_checkpoint == _backend_checkpoint()
    assert restored.codec_stream_state == _codec_stream_state()


def test_runtime_bundle_rejects_backend_tick_mismatch_before_writing(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]

    with pytest.raises(RuntimeBundleError, match="tick does not match"):
        write_runtime_bundle(
            tmp_path / "bundle",
            checkpoint,
            _cognition(),
            backend_checkpoint=_backend_checkpoint(tick=6),
        )
    assert not (tmp_path / "bundle").exists()


def test_runtime_bundle_roundtrips_integrity_bound_experience_state(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    continuation = {"schema_version": 1, "sensor": {"source_identity": "trace-v1"}}

    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        experience_state=continuation,
    )
    restored = read_runtime_bundle(manifest)

    assert restored.experience_state == continuation
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    experience_path = manifest.parent / payload["experience_file"]
    experience_path.write_text('{"schema_version":1}', encoding="utf-8")
    with pytest.raises(RuntimeBundleError, match="experience state hash mismatch"):
        read_runtime_bundle(manifest)


def test_runtime_bundle_preserves_v1_manifest_compatibility(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    manifest = write_runtime_bundle(tmp_path / "bundle", checkpoint, _cognition())
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    payload["schema_version"] = 1
    payload.pop("behavior_file")
    payload.pop("behavior_sha256")
    payload.pop("neural_memory_file")
    payload.pop("neural_memory_sha256")
    payload.pop("learning_config")
    payload.pop("last_attempted_tick")
    unsigned = json.dumps(
        {key: value for key, value in payload.items() if key != "integrity_digest"},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    payload["integrity_digest"] = hashlib.sha256(unsigned).hexdigest()
    manifest.write_text(json.dumps(payload), encoding="utf-8")

    restored = read_runtime_bundle(manifest)

    assert restored.behavior_profile is None
    assert restored.neural_memory is None


def test_runtime_bundle_rejects_modified_cognition_bytes(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    manifest = write_runtime_bundle(tmp_path / "bundle", checkpoint, _cognition())
    cognition_path = manifest.parent / "runtime.cognition.json"
    cognition_path.write_text(
        cognition_path.read_text(encoding="utf-8") + " ", encoding="utf-8"
    )

    with pytest.raises(RuntimeBundleError, match="cognition state hash mismatch"):
        read_runtime_bundle(manifest)


def test_runtime_bundle_rejects_manifest_tampering(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    manifest = write_runtime_bundle(tmp_path / "bundle", checkpoint, _cognition())
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    payload["runtime_tick"] = 99
    manifest.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(RuntimeBundleError, match="manifest integrity"):
        read_runtime_bundle(manifest)


def test_runtime_bundle_rejects_unsafe_name(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    with pytest.raises(RuntimeBundleError, match="safe path"):
        write_runtime_bundle(tmp_path, checkpoint, _cognition(), name="../runtime")


def test_runtime_bundle_rejects_modified_codec_stream_bytes(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        codec_stream_state=_codec_stream_state(),
    )
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    stream_path = manifest.parent / payload["codec_stream_file"]
    stream_path.write_text(
        stream_path.read_text(encoding="utf-8") + " ", encoding="utf-8"
    )

    with pytest.raises(RuntimeBundleError, match="codec stream state hash mismatch"):
        read_runtime_bundle(manifest)


def test_runtime_bundle_rejects_modified_backend_checkpoint_bytes(tmp_path) -> None:
    checkpoint = capture_runtime_checkpoint(_Network())  # type: ignore[arg-type]
    manifest = write_runtime_bundle(
        tmp_path / "bundle",
        checkpoint,
        _cognition(),
        backend_checkpoint=_backend_checkpoint(),
    )
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    backend_path = manifest.parent / payload["backend_checkpoint_file"]
    backend_path.write_text(
        backend_path.read_text(encoding="utf-8") + " ", encoding="utf-8"
    )

    with pytest.raises(RuntimeBundleError, match="backend checkpoint hash mismatch"):
        read_runtime_bundle(manifest)
