"""Experience Engine for controlled, single-consumption learning loops."""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, cast

from src.embodiment.controlled import ControlledEmbodimentAgent
from src.embodiment.loop_contract import CycleContract, valid_tick
from src.embodiment.models import (
    ActionCommand,
    EmbodimentMetrics,
    EnvironmentObservation,
    JSONValue,
    SensorFrame,
)
from src.embodiment.neural_io_contracts import CodecStreamState
from src.embodiment.sensor import SensorAdapter
from src.embodiment.task_outcome import TaskOutcome, TaskOutcomeVerifier
from src.learning.learning_engine import LearningEngine
from src.memory import MemoryWorldModel
from src.memory.neural_episodic import NeuralEpisodicMemory
from src.profiles import BehaviorProfile
from src.storage.checkpoint import capture_runtime_checkpoint
from src.storage.core_restore import restore_learning_state
from src.storage.runtime_bundle import (
    RuntimeBundle,
    read_runtime_bundle,
    write_runtime_bundle,
)

Encoder = Callable[[SensorFrame], Mapping[int, float]]
Decoder = Callable[[Any, SensorFrame], ActionCommand | tuple[ActionCommand, ...] | None]


@dataclass(frozen=True, slots=True)
class ExperienceStep:
    """Immutable audit record for one perception-action-feedback cycle."""

    tick: int
    frame: SensorFrame
    action: ActionCommand | None
    observation: EnvironmentObservation | None
    reward: float
    outcome: TaskOutcome | None = None


@dataclass(slots=True)
class ExperienceEngine:
    """Connect a controlled sensor loop to the real learning engine.

    Rewards are accepted only from environment observations. No language
    model, configuration value, or decoder output can write a reward.
    A consumed cycle cannot be retried after a downstream observer fails.
    """

    sensor: SensorAdapter
    network: Any
    encoder: Encoder
    decoder: Decoder
    embodiment: ControlledEmbodimentAgent
    learning: LearningEngine | None = None
    outcome_verifier: TaskOutcomeVerifier = field(default_factory=TaskOutcomeVerifier)
    memory: MemoryWorldModel | None = None
    neural_memory: NeuralEpisodicMemory | None = None
    behavior_profile: BehaviorProfile | None = None
    continuation_contract_id: str | None = None
    last_step: ExperienceStep | None = None
    _pending_frame: SensorFrame | None = None
    _pending_prediction: Any = None
    codec_stream_state: CodecStreamState | None = None
    _cycle: CycleContract = field(default_factory=CycleContract, init=False)

    def reset(self, seed: int | None = None) -> EnvironmentObservation:
        """Reset the environment and episode-local cycle state, not safety stops."""

        self._abort_cycle()
        observation = self.embodiment.reset(seed)
        self.last_step = None
        self._cycle.reset()
        episode_id = f"episode-{self.embodiment.episode}"
        if self.memory is not None:
            self.memory.reset_episode(episode_id)
        if self.neural_memory is not None:
            self.neural_memory.reset_episode(episode_id)
        return observation

    def _abort_cycle(self) -> None:
        self._cycle.abort()
        self._pending_frame = None
        self._pending_prediction = None

    def step(self, tick: int) -> ExperienceStep:
        """Run one complete sensor, network, action, feedback and reward step."""

        self.prepare(tick)
        try:
            result = self.network.step()
        except Exception:
            self._abort_cycle()
            raise
        return self.complete(tick, result)

    def prepare(self, tick: int) -> SensorFrame:
        """Validate and encode input before exactly one existing runtime tick."""

        self._cycle.begin(tick)
        try:
            if not self.sensor.active:
                raise RuntimeError("experience sensor is inactive")
            frame = self.sensor.sample(tick)
            if (
                not valid_tick(frame.tick)
                or frame.tick != tick
                or frame.sensor_id != self.sensor.sensor_id
                or frame.modality != self.sensor.modality
            ):
                raise ValueError("sensor frame identity or tick mismatch")
            currents = dict(self.encoder(frame))
            if any(
                type(neuron_id) is not int
                or neuron_id < 0
                or isinstance(value, bool)
                or not math.isfinite(value)
                for neuron_id, value in currents.items()
            ):
                raise ValueError(
                    "encoder currents must have valid IDs and finite values"
                )
            self.network.inject_current_batch(currents)
            self._pending_frame = frame
            return frame
        except Exception:
            self._abort_cycle()
            raise

    def complete(self, tick: int, result: Any) -> ExperienceStep:
        """Consume before side effects; late failures cannot replay an action."""

        self._cycle.consume(tick)
        frame = self._pending_frame
        self._pending_frame = None
        self._pending_prediction = None
        if frame is None or frame.tick != tick:
            raise RuntimeError("complete() requires a matching prepare() call")
        observation = None
        decoded = self.decoder(result, frame)
        if isinstance(decoded, tuple):
            action: ActionCommand | None = (
                self.behavior_profile.select_action(decoded, tick=tick)
                if self.behavior_profile is not None
                else (decoded[0] if decoded else None)
            )
        else:
            action = decoded
        if action is not None and (not valid_tick(action.tick) or action.tick != tick):
            raise ValueError("action tick must match the prepared cycle")
        prediction = (
            None if self.memory is None else self.memory.predict(frame, action, tick)
        )
        if action is not None:
            observation = self.embodiment.step(action)
        outcome = (
            TaskOutcome(False, False, 0.0, "no environment observation")
            if observation is None
            else self.outcome_verifier.verify(observation)
        )
        reward = outcome.reward
        if not math.isfinite(reward):
            raise ValueError("environment reward must be finite")
        if self.learning is not None and observation is not None:
            self.learning.set_reward(reward, tick)
        record = ExperienceStep(tick, frame, action, observation, reward, outcome)
        if self.memory is not None:
            self.memory.complete(frame, action, observation, tick, prediction)
        if self.neural_memory is not None:
            self.neural_memory.record(result, frame, observation)
        if self.behavior_profile is not None:
            self.behavior_profile.update(success=outcome.success, tick=tick)
        self.last_step = record
        return record

    def dashboard_metrics(self) -> EmbodimentMetrics:
        """Read the attached, controlled loop without sampling or stepping it.

        Counts are the attached adapter states, not host device discovery.
        Observations and rewards come from the controlled environment only.
        """
        return replace(
            self.embodiment.metrics(), active_sensors=int(bool(self.sensor.active))
        )

    def attach_runtime(self, runtime: Any) -> None:
        """Attach to a RuntimeController without taking ownership of ticks."""

        runtime.add_pre_hook(self.prepare)
        runtime.add_hook(self._complete_runtime_boundary)

    def _complete_runtime_boundary(
        self, boundary_tick: int, result: Any
    ) -> ExperienceStep:
        """Controller post-hooks receive the next tick, not the consumed tick."""
        if not valid_tick(boundary_tick) or boundary_tick == 0:
            self._abort_cycle()
            raise ValueError("invalid completed runtime boundary")
        completed_tick = boundary_tick - 1
        if getattr(result, "tick", completed_tick) != completed_tick:
            self._abort_cycle()
            raise ValueError("runtime result and completed tick disagree")
        return self.complete(completed_tick, result)

    def write_checkpoint_bundle(
        self, directory: Path, *, name: str = "runtime"
    ) -> Path:
        """Bind the network checkpoint to this engine's cognition state.

        Capture is allowed only between consumed experience cycles and only for
        a sensor with stable identity and a deterministic simulated environment.
        """
        if self.memory is None:
            raise RuntimeError(
                "runtime bundle requires coupled memory/world-model state"
            )
        if (
            self._cycle.pending_tick is not None
            or self._pending_frame is not None
            or self._pending_prediction is not None
        ):
            raise RuntimeError("runtime bundle requires an idle experience boundary")
        sensor_identity = getattr(self.sensor, "source_identity", None)
        if (
            not self.sensor.active
            or not isinstance(sensor_identity, str)
            or not sensor_identity.strip()
        ):
            raise RuntimeError(
                "runtime bundle requires an active sensor with stable source identity"
            )
        if (
            not isinstance(self.continuation_contract_id, str)
            or not self.continuation_contract_id.strip()
        ):
            raise RuntimeError(
                "runtime bundle requires a stable experience contract identity"
            )
        embodiment_state = self.embodiment.checkpoint_state()

        learning_states: list[dict[str, object]] | None = None
        pending_rewards: list[dict[str, object]] | None = None
        if self.learning is not None:
            learning_states, pending_rewards = self.learning.checkpoint_state()
        checkpoint = capture_runtime_checkpoint(
            self.network,
            learning_states=learning_states,
            pending_rewards=pending_rewards,
        )
        return write_runtime_bundle(
            directory,
            checkpoint,
            self.memory,
            behavior_profile=self.behavior_profile,
            neural_memory=self.neural_memory,
            learning_config=(
                None if self.learning is None else self.learning.params.to_dict()
            ),
            last_attempted_tick=self._cycle.last_attempted_tick,
            experience_state={
                "schema_version": 2,
                "contract_id": self.continuation_contract_id,
                "sensor": {
                    "sensor_id": self.sensor.sensor_id,
                    "modality": self.sensor.modality,
                    "source_identity": sensor_identity,
                },
                "task_outcome": {
                    "expected_state": dict(self.outcome_verifier.expected_state),
                    "success_reward": self.outcome_verifier.success_reward,
                    "failure_reward": self.outcome_verifier.failure_reward,
                },
                "embodiment": embodiment_state,
                "last_step": _step_to_state(self.last_step),
            },
            codec_stream_state=self.codec_stream_state,
            name=name,
        )

    def restore_checkpoint_bundle(self, bundle: RuntimeBundle) -> None:
        """Restore deterministic experience state after the network checkpoint."""
        if self.memory is None:
            raise RuntimeError("runtime bundle requires configured memory/world-model")
        if (
            self._cycle.pending_tick is not None
            or self._pending_frame is not None
            or self._pending_prediction is not None
        ):
            raise RuntimeError("runtime bundle requires an idle experience boundary")
        current_tick = getattr(self.network, "current_tick", None)
        if (
            type(current_tick) is not int
            or current_tick != bundle.checkpoint.current_tick
        ):
            raise RuntimeError(
                "restore the matching network checkpoint before cognition"
            )
        continuation = bundle.experience_state
        if (
            continuation is None
            or type(continuation.get("schema_version")) is not int
            or continuation["schema_version"] != 2
            or set(continuation)
            != {
                "schema_version",
                "contract_id",
                "sensor",
                "task_outcome",
                "embodiment",
                "last_step",
            }
        ):
            raise RuntimeError(
                "runtime bundle lacks deterministic experience continuation state"
            )
        sensor_state = continuation.get("sensor")
        if not isinstance(sensor_state, dict) or set(sensor_state) != {
            "sensor_id",
            "modality",
            "source_identity",
        }:
            raise RuntimeError("runtime bundle sensor identity is invalid")
        sensor_identity = getattr(self.sensor, "source_identity", None)
        if (
            not self.sensor.active
            or sensor_state.get("sensor_id") != self.sensor.sensor_id
            or sensor_state.get("modality") != self.sensor.modality
            or sensor_state.get("source_identity") != sensor_identity
            or not isinstance(sensor_identity, str)
            or not sensor_identity.strip()
        ):
            raise RuntimeError("runtime bundle sensor source identity mismatch")
        contract_id = continuation.get("contract_id")
        if (
            not isinstance(contract_id, str)
            or not contract_id.strip()
            or not isinstance(self.continuation_contract_id, str)
            or not self.continuation_contract_id.strip()
            or contract_id != self.continuation_contract_id
        ):
            raise RuntimeError("runtime bundle experience contract mismatch")
        task_outcome_state = continuation.get("task_outcome")
        if not isinstance(task_outcome_state, dict) or task_outcome_state != {
            "expected_state": dict(self.outcome_verifier.expected_state),
            "success_reward": self.outcome_verifier.success_reward,
            "failure_reward": self.outcome_verifier.failure_reward,
        }:
            raise RuntimeError("runtime bundle task outcome contract mismatch")
        embodiment_state = continuation.get("embodiment")
        if not isinstance(embodiment_state, dict):
            raise RuntimeError("runtime bundle embodiment state is invalid")
        self.embodiment.validate_checkpoint_state(embodiment_state)
        last_step = _step_from_state(continuation["last_step"])
        if last_step is not None and (
            last_step.frame.sensor_id != self.sensor.sensor_id
            or last_step.frame.modality != self.sensor.modality
        ):
            raise RuntimeError("runtime bundle last step sensor identity mismatch")
        if last_step is not None and (
            bundle.last_attempted_tick is None
            or bundle.last_attempted_tick < last_step.tick
        ):
            raise RuntimeError("runtime bundle last step tick exceeds cycle state")
        if self.memory.run_id != bundle.cognition.run_id:
            raise RuntimeError("runtime bundle cognition run identity mismatch")
        if (self.behavior_profile is None) != (bundle.behavior_profile is None):
            raise RuntimeError("runtime bundle behavior profile configuration mismatch")
        if (
            self.behavior_profile is not None
            and bundle.behavior_profile is not None
            and self.behavior_profile.profile_id != bundle.behavior_profile.profile_id
        ):
            raise RuntimeError("runtime bundle behavior profile identity mismatch")
        if (self.neural_memory is None) != (bundle.neural_memory is None):
            raise RuntimeError("runtime bundle neural memory configuration mismatch")
        if (
            self.neural_memory is not None
            and bundle.neural_memory is not None
            and self.neural_memory.run_id != bundle.neural_memory.run_id
        ):
            raise RuntimeError("runtime bundle neural memory identity mismatch")
        learning_config = (
            None if self.learning is None else self.learning.params.to_dict()
        )
        if learning_config != bundle.learning_config:
            raise RuntimeError("runtime bundle learning configuration mismatch")
        if self.codec_stream_state is not None and bundle.codec_stream_state is None:
            raise RuntimeError("runtime bundle lacks active codec stream state")
        if (
            self.codec_stream_state is not None
            and bundle.codec_stream_state is not None
            and (
                self.codec_stream_state.stream_id != bundle.codec_stream_state.stream_id
                or self.codec_stream_state.codec_contract_sha256
                != bundle.codec_stream_state.codec_contract_sha256
            )
        ):
            raise RuntimeError("runtime bundle codec stream identity mismatch")
        if self.learning is None and (
            bundle.checkpoint.learning_state or bundle.checkpoint.pending_rewards
        ):
            raise RuntimeError(
                "runtime bundle contains learning state without an engine"
            )
        if self.learning is not None:
            restore_learning_state(self.learning, bundle.checkpoint)

        self.embodiment.restore_checkpoint_state(embodiment_state)
        self._cycle.last_attempted_tick = bundle.last_attempted_tick
        self.memory = bundle.cognition
        self.behavior_profile = bundle.behavior_profile
        self.neural_memory = bundle.neural_memory
        self.codec_stream_state = bundle.codec_stream_state
        self.last_step = last_step

    def load_checkpoint_bundle(self, manifest_path: Path) -> None:
        """Read and restore a bundle after its network checkpoint is restored."""
        self.restore_checkpoint_bundle(read_runtime_bundle(manifest_path))


def _step_to_state(step: ExperienceStep | None) -> dict[str, object] | None:
    if step is None:
        return None
    return {
        "tick": step.tick,
        "frame": {
            "sensor_id": step.frame.sensor_id,
            "tick": step.frame.tick,
            "modality": step.frame.modality,
            "payload": step.frame.payload,
        },
        "action": (
            None
            if step.action is None
            else {
                "actuator_id": step.action.actuator_id,
                "tick": step.action.tick,
                "action": step.action.action,
                "payload": step.action.payload,
            }
        ),
        "observation": (
            None
            if step.observation is None
            else {
                "tick": step.observation.tick,
                "state": step.observation.state,
                "reward": step.observation.reward,
                "terminated": step.observation.terminated,
                "truncated": step.observation.truncated,
            }
        ),
        "reward": step.reward,
        "outcome": None if step.outcome is None else step.outcome.to_json(),
    }


def _step_from_state(value: object) -> ExperienceStep | None:
    if value is None:
        return None
    if not isinstance(value, Mapping) or set(value) != {
        "tick",
        "frame",
        "action",
        "observation",
        "reward",
        "outcome",
    }:
        raise RuntimeError("runtime bundle last experience step is invalid")
    tick = value.get("tick")
    frame_value = value.get("frame")
    reward = value.get("reward")
    if (
        type(tick) is not int
        or tick < 0
        or not isinstance(frame_value, Mapping)
        or set(frame_value) != {"sensor_id", "tick", "modality", "payload"}
        or not isinstance(frame_value.get("sensor_id"), str)
        or type(frame_value.get("tick")) is not int
        or frame_value.get("tick") != tick
        or not isinstance(frame_value.get("modality"), str)
        or isinstance(reward, bool)
        or not isinstance(reward, (int, float))
        or not math.isfinite(reward)
    ):
        raise RuntimeError("runtime bundle last experience step is invalid")
    try:
        json.dumps(value, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise RuntimeError("runtime bundle last experience step is invalid") from error

    action_value = value.get("action")
    action = None
    if action_value is not None:
        if (
            not isinstance(action_value, Mapping)
            or set(action_value) != {"actuator_id", "tick", "action", "payload"}
            or not isinstance(action_value.get("actuator_id"), str)
            or type(action_value.get("tick")) is not int
            or action_value.get("tick") != tick
            or not isinstance(action_value.get("action"), str)
        ):
            raise RuntimeError("runtime bundle last action is invalid")
        action = ActionCommand(
            cast(str, action_value["actuator_id"]),
            tick,
            cast(str, action_value["action"]),
            cast(JSONValue, action_value.get("payload")),
        )

    observation_value = value.get("observation")
    observation = None
    if observation_value is not None:
        if (
            not isinstance(observation_value, Mapping)
            or set(observation_value)
            != {"tick", "state", "reward", "terminated", "truncated"}
            or type(observation_value.get("tick")) is not int
            or not isinstance(observation_value.get("state"), dict)
            or isinstance(observation_value.get("reward"), bool)
            or not isinstance(observation_value.get("reward"), (int, float))
            or not math.isfinite(cast(float, observation_value["reward"]))
            or type(observation_value.get("terminated")) is not bool
            or type(observation_value.get("truncated")) is not bool
        ):
            raise RuntimeError("runtime bundle last observation is invalid")
        observation = EnvironmentObservation(
            cast(int, observation_value["tick"]),
            cast(dict[str, JSONValue], observation_value["state"]),
            cast(float, observation_value["reward"]),
            cast(bool, observation_value["terminated"]),
            cast(bool, observation_value["truncated"]),
        )

    outcome_value = value.get("outcome")
    outcome = None
    if outcome_value is not None:
        if (
            not isinstance(outcome_value, Mapping)
            or set(outcome_value) != {"known", "success", "reward", "reason"}
            or type(outcome_value.get("known")) is not bool
            or type(outcome_value.get("success")) is not bool
            or isinstance(outcome_value.get("reward"), bool)
            or not isinstance(outcome_value.get("reward"), (int, float))
            or not math.isfinite(cast(float, outcome_value["reward"]))
            or not isinstance(outcome_value.get("reason"), str)
        ):
            raise RuntimeError("runtime bundle last task outcome is invalid")
        outcome = TaskOutcome(
            cast(bool, outcome_value["known"]),
            cast(bool, outcome_value["success"]),
            cast(float, outcome_value["reward"]),
            cast(str, outcome_value["reason"]),
        )

    return ExperienceStep(
        tick,
        SensorFrame(
            cast(str, frame_value["sensor_id"]),
            tick,
            cast(str, frame_value["modality"]),
            cast(JSONValue, frame_value["payload"]),
        ),
        action,
        observation,
        float(reward),
        outcome,
    )


__all__ = ["ExperienceEngine", "ExperienceStep"]
