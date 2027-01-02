"""Scientific boundary tests for Experience Engine v0."""

import random
from dataclasses import dataclass, field
from typing import Any, Callable, cast

from src.embodiment import (
    ActionCommand,
    ActuatorResult,
    ConnectionDescriptor,
    ConnectionKind,
    ConnectionStatus,
    ControlledEmbodimentAgent,
    DeterministicTargetEnvironment,
    RelationshipClass,
    SystemSensorAdapter,
    TaskOutcomeVerifier,
    host_system_readings,
)
from src.embodiment.models import EnvironmentObservation
from src.embodiment.neural_io_contracts import CodecStreamState
from src.experience import ExperienceEngine, build_experience_subsystem
from src.learning import LearningEngine
from src.memory import (
    MemoryStore,
    MemoryWorldModel,
    NeuralEpisodicMemory,
    TransitionWorldModel,
)
from src.profiles import BehaviorProfile
from src.storage.runtime_bundle import read_runtime_bundle


@dataclass
class Actuator:
    actuator_id: str = "target-actuator"
    active: bool = True

    def apply(self, command: ActionCommand) -> ActuatorResult:
        return ActuatorResult(True, command.action)


@dataclass
class Network:
    injected: list[dict[int, float]] = field(
        default_factory=lambda: list[dict[int, float]]()
    )
    rng: random.Random = field(default_factory=lambda: random.Random(7))
    current_tick: int = 0
    total_spikes: int = 0
    total_events_processed: int = 0
    pending_currents: dict[int, float] = field(default_factory=dict)
    input_cells: set[int] = field(default_factory=set)
    output_cells: set[int] = field(default_factory=set)
    event_slots: tuple[tuple[object, ...], ...] = ()
    neurons: dict[int, object] = field(default_factory=dict)
    synapses: dict[int, list[object]] = field(default_factory=dict)

    def inject_current_batch(self, currents: dict[int, float]) -> None:
        self.injected.append(currents)
        self.pending_currents.update(currents)

    @property
    def synapse_count(self) -> int:
        return sum(len(items) for items in self.synapses.values())

    def step(self) -> dict[str, tuple[int, ...]]:
        self.current_tick += 1
        return {"output_spike_ids": (1,)}


@dataclass
class LearningSpy:
    rewards: list[tuple[float, int]] = field(
        default_factory=lambda: list[tuple[float, int]]()
    )

    def set_reward(self, value: float, tick: int) -> None:
        self.rewards.append((value, tick))


@dataclass
class RuntimeSpy:
    pre_hooks: list[Callable[[int], Any]] = field(
        default_factory=lambda: list[Callable[[int], Any]]()
    )
    post_hooks: list[Callable[[int, Any], Any]] = field(
        default_factory=lambda: list[Callable[[int, Any], Any]]()
    )

    def add_pre_hook(self, hook: Callable[..., Any]) -> None:
        self.pre_hooks.append(hook)

    def add_hook(self, hook: Callable[..., Any]) -> None:
        self.post_hooks.append(hook)


def _agent(*, authorized: bool = True) -> ControlledEmbodimentAgent:
    descriptor = ConnectionDescriptor(
        connection_id="target-actuator",
        name="Target actuator",
        kind=ConnectionKind.ACTUATOR,
        relationship=RelationshipClass.CONTROLLABLE,
        status=ConnectionStatus.CONNECTED,
        capabilities=("right",),
        available=True,
        authorized=authorized,
        active=True,
    )
    agent = ControlledEmbodimentAgent(
        DeterministicTargetEnvironment(), Actuator(), descriptor
    )
    agent.reset(seed=42)
    return agent


def test_system_sensor_provider_is_reproducible() -> None:
    def readings(tick: int) -> dict[str, float]:
        return {"cpu_percent": float(tick), "memory_percent": 10.0}

    first = SystemSensorAdapter(readings)
    second = SystemSensorAdapter(readings)

    assert first.sample(4) == second.sample(4)


def test_host_system_provider_exposes_explicit_live_metrics() -> None:
    readings = host_system_readings(4)

    assert readings["tick"] == 4
    assert isinstance(readings["cpu_percent"], float)
    assert isinstance(readings["memory_percent"], float)
    assert readings["network_up"] is None or isinstance(readings["network_up"], bool)
    assert isinstance(readings["process_count"], int)


def test_experience_engine_routes_environment_reward_to_learning() -> None:
    learning = LearningSpy()
    engine = ExperienceEngine(
        sensor=SystemSensorAdapter(
            lambda tick: {"signal": tick}, source_identity="test-signal-trace-v1"
        ),
        network=Network(),
        encoder=lambda frame: {0: float(cast(dict[str, int], frame.payload)["signal"])},
        decoder=lambda result, frame: ActionCommand(
            "target-actuator", frame.tick, "right"
        ),
        embodiment=_agent(),
        learning=learning,  # type: ignore[arg-type]
    )
    engine.reset(seed=42)

    records = [engine.step(tick) for tick in range(1, 4)]

    assert [record.reward for record in records] == [0.0, 0.0, 1.0]
    assert learning.rewards == [(0.0, 1), (0.0, 2), (1.0, 3)]
    assert records[-1].observation is not None
    assert records[-1].observation.terminated


def test_unauthorized_action_cannot_create_experience_reward() -> None:
    learning = LearningSpy()
    engine = ExperienceEngine(
        sensor=SystemSensorAdapter(lambda tick: {"signal": tick}),
        network=Network(),
        encoder=lambda frame: {0: 1.0},
        decoder=lambda result, frame: ActionCommand(
            "target-actuator", frame.tick, "right"
        ),
        embodiment=_agent(authorized=False),
        learning=learning,  # type: ignore[arg-type]
    )

    record = engine.step(1)

    assert record.observation is None
    assert record.reward == 0.0
    assert learning.rewards == []
    assert record.outcome is not None
    assert not record.outcome.known


def test_task_outcome_verifier_uses_observed_terminal_state() -> None:
    verifier = TaskOutcomeVerifier(expected_state={"position": 3}, success_reward=2.0)

    outcome = verifier.verify(
        EnvironmentObservation(3, {"position": 3}, reward=99.0, terminated=True)
    )

    assert outcome.known
    assert outcome.success
    assert outcome.reward == 2.0
    assert outcome.to_json() == {
        "known": True,
        "success": True,
        "reward": 2.0,
        "reason": "terminated state matched",
    }


def test_task_outcome_verifier_fails_closed_for_nonmatching_observation() -> None:
    verifier = TaskOutcomeVerifier(expected_state={"position": 3}, failure_reward=-1.0)

    outcome = verifier.verify(
        EnvironmentObservation(2, {"position": 2}, reward=99.0, terminated=True)
    )

    assert outcome.known
    assert not outcome.success
    assert outcome.reward == -1.0


def test_runtime_hooks_use_one_existing_network_tick() -> None:
    runtime = RuntimeSpy()
    network = Network()
    engine = ExperienceEngine(
        sensor=SystemSensorAdapter(lambda tick: {"signal": tick}),
        network=network,
        encoder=lambda frame: {0: 1.0},
        decoder=lambda result, frame: ActionCommand(
            "target-actuator", frame.tick, "right"
        ),
        embodiment=_agent(),
    )
    engine.attach_runtime(runtime)

    assert len(runtime.pre_hooks) == 1
    assert len(runtime.post_hooks) == 1
    prepare = runtime.pre_hooks[0]
    complete = runtime.post_hooks[0]
    assert callable(prepare)
    assert callable(complete)
    prepare(0)  # type: ignore[operator]
    result = network.step()
    record = complete(1, result)  # type: ignore[operator]

    assert len(network.injected) == 1
    assert record.tick == 0
    assert record.observation is not None
    state = cast(dict[str, Any], record.observation.state)
    assert state["position"] == 1


def test_composition_builds_deterministic_experience_subsystem() -> None:
    config = {
        "seed": 42,
        "experience": {
            "enabled": True,
            "sensor": {
                "type": "system",
                "provider": "deterministic_trace",
                "trace": [{"cpu_percent": 25.0}],
            },
            "encoder": {"type": "system_v1"},
            "decoder": {"type": "controlled_v1"},
            "environment": {"type": "deterministic_target"},
            "behavior": {
                "enabled": True,
                "profile_id": "WESEN-0001",
                "update_rate": 0.05,
                "initial": {"exploration": 0.4, "persistence": 0.6},
            },
        },
    }

    engine = build_experience_subsystem(config, Network(), cast("Any", LearningSpy()))

    assert engine is not None
    assert engine.sensor.sample(0).payload == {"cpu_percent": 25.0}
    assert engine.sensor.source_identity is not None
    assert engine.sensor.source_identity.startswith("deterministic-trace-v1:")
    assert engine.embodiment.environment.environment_id == "deterministic-target-v1"
    assert (
        engine.continuation_contract_id
        == "mhrn.experience.system-v1.controlled-v1.deterministic-target-v1"
    )
    assert engine.behavior_profile is not None
    assert engine.behavior_profile.profile_id == "WESEN-0001"
    assert engine.behavior_profile.initial["exploration"] == 0.4


def test_composition_rejects_unknown_sensor_provider() -> None:
    config = {"experience": {"enabled": True, "sensor": {"provider": "fallback"}}}

    try:
        build_experience_subsystem(config, Network(), cast("Any", LearningSpy()))
    except ValueError as error:
        assert str(error) == "unknown experience sensor provider"
    else:
        raise AssertionError("unknown provider must fail closed")


def test_experience_engine_binds_cognition_to_runtime_checkpoint(tmp_path) -> None:
    run_id = "experience-checkpoint"
    memory = MemoryWorldModel(
        MemoryStore(run_id=run_id),
        TransitionWorldModel(max_contexts=4),
        run_id,
    )
    memory.reset_episode("episode-2")
    profile = BehaviorProfile("profile-1")
    profile.update(success=False, tick=1)
    neural_memory = NeuralEpisodicMemory(run_id=run_id)
    neural_memory.reset_episode("episode-2")
    engine = ExperienceEngine(
        sensor=SystemSensorAdapter(
            lambda tick: {"signal": tick}, source_identity="test-signal-trace-v1"
        ),
        network=Network(current_tick=7),
        encoder=lambda frame: {},
        decoder=lambda result, frame: None,
        embodiment=_agent(),
        memory=memory,
        neural_memory=neural_memory,
        behavior_profile=profile,
        continuation_contract_id="test-experience-v1",
        codec_stream_state=CodecStreamState.create(
            stream_id="experience-input",
            codec_contract_sha256="c" * 64,
            last_sequence=7,
            last_tick=7,
            state_payload={"last_event_tick": 6},
        ),
    )
    engine._cycle.last_attempted_tick = 7

    manifest = engine.write_checkpoint_bundle(tmp_path)
    bundle = read_runtime_bundle(manifest)
    restored_engine = ExperienceEngine(
        sensor=SystemSensorAdapter(
            lambda tick: {"signal": tick}, source_identity="test-signal-trace-v1"
        ),
        network=Network(current_tick=7),
        encoder=lambda frame: {},
        decoder=lambda result, frame: None,
        embodiment=_agent(),
        memory=MemoryWorldModel(
            MemoryStore(run_id=run_id),
            TransitionWorldModel(max_contexts=4),
            run_id,
        ),
        neural_memory=NeuralEpisodicMemory(run_id=run_id),
        behavior_profile=BehaviorProfile("profile-1"),
        continuation_contract_id="test-experience-v1",
    )

    restored_engine.restore_checkpoint_bundle(bundle)

    assert restored_engine.memory is not None
    assert restored_engine.memory.state_dict() == memory.state_dict()
    assert restored_engine.behavior_profile is not None
    assert restored_engine.behavior_profile.state_dict() == profile.state_dict()
    assert restored_engine.neural_memory is not None
    assert restored_engine.neural_memory.state_dict() == neural_memory.state_dict()
    assert restored_engine.codec_stream_state == engine.codec_stream_state
    assert restored_engine._cycle.last_attempted_tick == 7
    valid_stream_state = restored_engine.codec_stream_state
    restored_engine.codec_stream_state = CodecStreamState.create(
        stream_id="experience-input",
        codec_contract_sha256="d" * 64,
        last_sequence=7,
        last_tick=7,
        state_payload={"last_event_tick": 6},
    )
    try:
        restored_engine.restore_checkpoint_bundle(bundle)
    except RuntimeError as error:
        assert "codec stream identity mismatch" in str(error)
    else:
        raise AssertionError("restore must reject a different codec contract")
    restored_engine.codec_stream_state = valid_stream_state
    try:
        restored_engine.prepare(7)
    except RuntimeError as error:
        assert "must increase" in str(error)
    else:
        raise AssertionError("restored cycle must reject a repeated tick")


def test_experience_engine_refuses_checkpoint_during_prepared_cycle(tmp_path) -> None:
    run_id = "experience-checkpoint"
    engine = ExperienceEngine(
        sensor=SystemSensorAdapter(
            lambda tick: {"signal": tick}, source_identity="test-signal-trace-v1"
        ),
        network=Network(),
        encoder=lambda frame: {},
        decoder=lambda result, frame: None,
        embodiment=_agent(),
        memory=MemoryWorldModel(
            MemoryStore(run_id=run_id),
            TransitionWorldModel(max_contexts=4),
            run_id,
        ),
    )
    engine.prepare(1)

    try:
        engine.write_checkpoint_bundle(tmp_path)
    except RuntimeError as error:
        assert "idle experience boundary" in str(error)
    else:
        raise AssertionError("checkpointing a pending cycle must fail closed")


def _continuation_engine(network: Network, run_id: str) -> ExperienceEngine:
    memory = MemoryWorldModel(
        MemoryStore(run_id=run_id),
        TransitionWorldModel(max_contexts=8),
        run_id,
    )
    memory.reset_episode("episode-1")
    neural_memory = NeuralEpisodicMemory(run_id=run_id)
    neural_memory.reset_episode("episode-1")
    learning = LearningEngine(
        cast(Any, network),
        {
            "eligibility": {"enabled": True},
            "reward": {"enabled": True, "delay_ticks": 5},
        },
    )
    return ExperienceEngine(
        sensor=SystemSensorAdapter(
            lambda tick: {"signal": tick}, source_identity="test-signal-trace-v1"
        ),
        network=network,
        encoder=lambda frame: {0: float(cast(dict[str, int], frame.payload)["signal"])},
        decoder=lambda result, frame: ActionCommand(
            "target-actuator", frame.tick, "right"
        ),
        embodiment=_agent(),
        learning=learning,
        memory=memory,
        neural_memory=neural_memory,
        behavior_profile=BehaviorProfile("continuation-profile"),
        continuation_contract_id="test-experience-v1",
    )


def test_deterministic_experience_suffix_matches_restore_and_continue(
    tmp_path,
) -> None:
    run_id = "continuation-equivalence"
    uninterrupted = _continuation_engine(Network(), run_id)
    uninterrupted.step(1)
    uninterrupted.step(2)
    checkpoint_last_step = uninterrupted.last_step
    manifest = uninterrupted.write_checkpoint_bundle(tmp_path)
    bundle = read_runtime_bundle(manifest)

    expected_suffix = [uninterrupted.step(3), uninterrupted.step(4)]
    resumed_network = Network(current_tick=bundle.checkpoint.current_tick)
    resumed_network.total_spikes = bundle.checkpoint.total_spikes
    resumed_network.total_events_processed = bundle.checkpoint.total_events_processed
    resumed_network.pending_currents = dict(bundle.checkpoint.pending_currents)
    resumed_network.input_cells = set(bundle.checkpoint.input_cells)
    resumed_network.output_cells = set(bundle.checkpoint.output_cells)
    resumed_network.rng.setstate(
        (
            bundle.checkpoint.rng.version,
            tuple(bundle.checkpoint.rng.state),
            bundle.checkpoint.rng.gauss_next,
        )
    )
    resumed = _continuation_engine(resumed_network, run_id)
    resumed.restore_checkpoint_bundle(bundle)
    assert resumed.last_step == checkpoint_last_step

    actual_suffix = [resumed.step(3), resumed.step(4)]

    assert actual_suffix == expected_suffix
    assert resumed.memory is not None
    assert uninterrupted.memory is not None
    assert resumed.memory.state_dict() == uninterrupted.memory.state_dict()
    assert resumed.neural_memory is not None
    assert uninterrupted.neural_memory is not None
    assert (
        resumed.neural_memory.state_dict() == uninterrupted.neural_memory.state_dict()
    )
    assert resumed.behavior_profile is not None
    assert uninterrupted.behavior_profile is not None
    assert (
        resumed.behavior_profile.state_dict()
        == uninterrupted.behavior_profile.state_dict()
    )
    assert resumed.learning is not None
    assert uninterrupted.learning is not None
    assert (
        resumed.learning.checkpoint_state() == uninterrupted.learning.checkpoint_state()
    )
    assert (
        resumed.embodiment.environment.snapshot_state()
        == uninterrupted.embodiment.environment.snapshot_state()
    )
    assert resumed.embodiment.episode_reward == uninterrupted.embodiment.episode_reward
    assert resumed.embodiment.last_receipt == uninterrupted.embodiment.last_receipt
    assert (
        resumed._cycle.last_attempted_tick == uninterrupted._cycle.last_attempted_tick
    )
    resumed_audit_suffix = resumed.embodiment.audit.records[-2:]
    direct_audit_suffix = uninterrupted.embodiment.audit.records[-2:]
    assert [
        (record.command, record.result, record.accepted, record.reason)
        for record in resumed_audit_suffix
    ] == [
        (record.command, record.result, record.accepted, record.reason)
        for record in direct_audit_suffix
    ]


def test_experience_checkpoint_rejects_sensor_source_mismatch(tmp_path) -> None:
    source = _continuation_engine(Network(), "sensor-identity")
    source.step(1)
    bundle = read_runtime_bundle(source.write_checkpoint_bundle(tmp_path))
    target = _continuation_engine(
        Network(current_tick=bundle.checkpoint.current_tick), "sensor-identity"
    )
    cast(SystemSensorAdapter, target.sensor).source_identity = "different-trace-v1"
    original_world = target.embodiment.environment.snapshot_state()

    try:
        target.restore_checkpoint_bundle(bundle)
    except RuntimeError as error:
        assert "sensor source identity mismatch" in str(error)
    else:
        raise AssertionError("restore must reject a different sensor source")

    assert target.embodiment.environment.snapshot_state() == original_world


def test_experience_checkpoint_requires_stable_sensor_identity(tmp_path) -> None:
    engine = _continuation_engine(Network(), "missing-sensor-identity")
    cast(SystemSensorAdapter, engine.sensor).source_identity = None

    try:
        engine.write_checkpoint_bundle(tmp_path)
    except RuntimeError as error:
        assert "stable source identity" in str(error)
    else:
        raise AssertionError("checkpointing a sensor without identity must fail")


def test_experience_checkpoint_rejects_contract_mismatch_before_restore(
    tmp_path,
) -> None:
    source = _continuation_engine(Network(), "contract-identity")
    source.step(1)
    bundle = read_runtime_bundle(source.write_checkpoint_bundle(tmp_path))
    target = _continuation_engine(
        Network(current_tick=bundle.checkpoint.current_tick), "contract-identity"
    )
    target.continuation_contract_id = "different-decoder-v2"
    original_world = target.embodiment.environment.snapshot_state()

    try:
        target.restore_checkpoint_bundle(bundle)
    except RuntimeError as error:
        assert "experience contract mismatch" in str(error)
    else:
        raise AssertionError("restore must reject a different experience contract")

    assert target.embodiment.environment.snapshot_state() == original_world
