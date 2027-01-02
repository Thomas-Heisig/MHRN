"""Fail-closed authorization and safety boundary for embodiment I/O."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import cast

from .actuator import ActuatorAdapter
from .audit import ActionAuditTrail
from .connections import ConnectionDescriptor
from .environment import EnvironmentAdapter
from .loop_contract import DispatchBudget, valid_tick
from .models import (
    ActionCommand,
    ActionReceipt,
    ActuatorResult,
    EmbodimentMetrics,
    EnvironmentKind,
    EnvironmentObservation,
    JSONValue,
    SensorFrame,
)
from .sensor import SensorAdapter


@dataclass(slots=True)
class ControlledSensorAdapter:
    """Fail-closed authorization boundary for sensor sampling."""

    sensor: SensorAdapter
    descriptor: ConnectionDescriptor

    def sample(self, tick: int) -> SensorFrame | None:
        if (
            not valid_tick(tick)
            or self.sensor.sensor_id != self.descriptor.connection_id
            or not self.descriptor.available
            or not self.descriptor.authorized
            or not self.descriptor.active
            or not self.sensor.active
        ):
            return None
        if self.sensor.modality not in self.descriptor.modalities:
            return None
        frame = self.sensor.sample(tick)
        if (
            frame.tick != tick
            or not valid_tick(frame.tick)
            or frame.sensor_id != self.sensor.sensor_id
            or frame.modality != self.sensor.modality
        ):
            return None
        return frame


@dataclass(slots=True)
class ControlledEmbodimentAgent:
    """Execute only authorized, capable and rate-limited external actions.

    Dispatch is serialized by the owning runtime. An attempted dispatch consumes
    budget even on rejection or failure. Unknown effects latch the emergency stop;
    neither software retry nor reset is permission to clear that stop.
    """

    environment: EnvironmentAdapter
    actuator: ActuatorAdapter
    descriptor: ConnectionDescriptor
    audit: ActionAuditTrail = field(default_factory=ActionAuditTrail)
    max_actions_per_tick: int = 1
    require_human_override: bool = False
    _emergency_stopped: bool = False
    episode: int = 0
    episode_reward: float = 0.0
    last_observation: EnvironmentObservation | None = None
    last_action: ActionCommand | None = None
    _approved_override_ticks: set[int] = field(default_factory=set[int])
    last_receipt: ActionReceipt | None = None
    _command_sequence: int = 0
    max_pending_overrides: int = 128
    _dispatch_budget: DispatchBudget = field(default_factory=DispatchBudget, init=False)

    def __post_init__(self) -> None:
        self._dispatch_budget.denial(0, self.max_actions_per_tick)
        if (
            type(self.max_pending_overrides) is not int
            or self.max_pending_overrides <= 0
        ):
            raise ValueError("max_pending_overrides must be a positive integer")

    def reset(self, seed: int | None = None) -> EnvironmentObservation:
        observation = self.environment.reset(seed)
        self.episode += 1
        self.episode_reward = 0.0
        self.last_action = None
        self.last_receipt = None
        self.last_observation = observation
        self._dispatch_budget.reset()
        self._approved_override_ticks.clear()
        return observation

    def emergency_stop(self) -> None:
        self._emergency_stopped = True

    def clear_emergency_stop(self, *, human_approved: bool) -> None:
        if not human_approved:
            raise PermissionError("human approval is required to clear emergency stop")
        self._emergency_stopped = False

    def approve_override(self, tick: int, *, human_approved: bool) -> None:
        if not human_approved:
            raise PermissionError("human approval is required for override")
        if not valid_tick(tick):
            raise ValueError("override tick must be a non-negative integer")
        if self._dispatch_budget.tick is not None and tick < self._dispatch_budget.tick:
            raise ValueError("cannot approve an expired override tick")
        if (
            tick not in self._approved_override_ticks
            and len(self._approved_override_ticks) >= self.max_pending_overrides
        ):
            raise ValueError("pending override capacity exceeded")
        self._approved_override_ticks.add(tick)

    def checkpoint_state(self) -> dict[str, object]:
        """Capture a deterministic simulated world and its safety continuation."""

        environment = self.environment
        if environment.kind is not EnvironmentKind.SIMULATED:
            raise RuntimeError("runtime bundles support simulated environments only")
        snapshot = getattr(environment, "snapshot_state", None)
        restore = getattr(environment, "restore_state", None)
        rng_fingerprint = getattr(environment, "rng_fingerprint", None)
        if (
            not callable(snapshot)
            or not callable(restore)
            or not callable(rng_fingerprint)
        ):
            raise RuntimeError("simulated environment lacks a frozen-state contract")
        if self._approved_override_ticks:
            raise RuntimeError("checkpointing pending human overrides is not supported")
        world_state = snapshot()
        if not isinstance(world_state, Mapping):
            raise RuntimeError("environment snapshot must be a mapping")
        fingerprint = rng_fingerprint()
        if not isinstance(fingerprint, str) or not fingerprint:
            raise RuntimeError("environment RNG fingerprint must be stable")
        if not self.audit.verify():
            raise RuntimeError("action audit trail integrity check failed")
        observation = self.last_observation
        action = self.last_action
        receipt = self.last_receipt
        agent_state: dict[str, object] = {
            "emergency_stopped": self._emergency_stopped,
            "episode": self.episode,
            "episode_reward": self.episode_reward,
            "command_sequence": self._command_sequence,
            "approved_override_ticks": [],
            "dispatch_budget": {
                "tick": self._dispatch_budget.tick,
                "attempts": self._dispatch_budget.attempts,
            },
            "last_action": (
                None
                if action is None
                else {
                    "actuator_id": action.actuator_id,
                    "tick": action.tick,
                    "action": action.action,
                    "payload": action.payload,
                }
            ),
            "last_observation": (
                None
                if observation is None
                else {
                    "tick": observation.tick,
                    "state": observation.state,
                    "reward": observation.reward,
                    "terminated": observation.terminated,
                    "truncated": observation.truncated,
                }
            ),
            "last_receipt": None if receipt is None else receipt.to_json(),
        }
        state: dict[str, object] = {
            "schema_version": 1,
            "environment": {
                "environment_id": environment.environment_id,
                "kind": environment.kind.value,
                "rng_fingerprint": fingerprint,
                "state": dict(cast(Mapping[str, object], world_state)),
            },
            "actuator": {
                "actuator_id": self.actuator.actuator_id,
                "active": self.actuator.active,
            },
            "authorization": self.descriptor.to_json(),
            "policy": {
                "max_actions_per_tick": self.max_actions_per_tick,
                "require_human_override": self.require_human_override,
                "max_pending_overrides": self.max_pending_overrides,
            },
            "agent": agent_state,
            "audit": self.audit.state_dict(),
        }
        try:
            encoded = json.dumps(
                state,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            )
            decoded: object = json.loads(encoded)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                "embodiment checkpoint state is not finite JSON"
            ) from error
        return cast(dict[str, object], decoded)

    def validate_checkpoint_state(self, state: Mapping[str, object]) -> None:
        """Check compatibility and integrity without changing live state."""

        if (
            set(state)
            != {
                "schema_version",
                "environment",
                "actuator",
                "authorization",
                "policy",
                "agent",
                "audit",
            }
            or type(state.get("schema_version")) is not int
            or state["schema_version"] != 1
        ):
            raise RuntimeError("unsupported embodiment checkpoint state")
        environment = state.get("environment")
        actuator = state.get("actuator")
        policy = state.get("policy")
        agent = state.get("agent")
        audit = state.get("audit")
        if not all(
            isinstance(value, Mapping)
            for value in (environment, actuator, policy, agent, audit)
        ):
            raise RuntimeError("invalid embodiment checkpoint state")
        environment_state = cast(Mapping[str, object], environment)
        actuator_state = cast(Mapping[str, object], actuator)
        policy_state = cast(Mapping[str, object], policy)
        agent_state = cast(Mapping[str, object], agent)
        if (
            set(environment_state)
            != {"environment_id", "kind", "rng_fingerprint", "state"}
            or set(actuator_state) != {"actuator_id", "active"}
            or set(agent_state)
            != {
                "emergency_stopped",
                "episode",
                "episode_reward",
                "command_sequence",
                "approved_override_ticks",
                "dispatch_budget",
                "last_action",
                "last_observation",
                "last_receipt",
            }
        ):
            raise RuntimeError("invalid embodiment checkpoint fields")
        if (
            environment_state.get("environment_id") != self.environment.environment_id
            or environment_state.get("kind") != self.environment.kind.value
            or environment_state.get("kind") != EnvironmentKind.SIMULATED.value
        ):
            raise RuntimeError("embodiment environment identity mismatch")
        if (
            actuator_state.get("actuator_id") != self.actuator.actuator_id
            or actuator_state.get("active") is not self.actuator.active
        ):
            raise RuntimeError("embodiment actuator identity mismatch")
        if state.get("authorization") != self.descriptor.to_json():
            raise RuntimeError("embodiment authorization configuration mismatch")
        expected_policy = {
            "max_actions_per_tick": self.max_actions_per_tick,
            "require_human_override": self.require_human_override,
            "max_pending_overrides": self.max_pending_overrides,
        }
        if dict(policy_state) != expected_policy:
            raise RuntimeError("embodiment safety policy mismatch")
        world_state = environment_state.get("state")
        fingerprint = environment_state.get("rng_fingerprint")
        episode = agent_state.get("episode")
        episode_reward = agent_state.get("episode_reward")
        command_sequence = agent_state.get("command_sequence")
        if (
            not isinstance(world_state, Mapping)
            or not isinstance(fingerprint, str)
            or not fingerprint
            or type(agent_state.get("emergency_stopped")) is not bool
            or type(episode) is not int
            or episode < 0
            or isinstance(episode_reward, bool)
            or not isinstance(episode_reward, (int, float))
            or not math.isfinite(episode_reward)
            or type(command_sequence) is not int
            or command_sequence < 0
            or agent_state.get("approved_override_ticks") != []
        ):
            raise RuntimeError("invalid embodiment agent state")
        budget = agent_state.get("dispatch_budget")
        if not isinstance(budget, Mapping):
            raise RuntimeError("invalid embodiment dispatch budget")
        budget_map = cast(Mapping[str, object], budget)
        if set(budget_map) != {"tick", "attempts"}:
            raise RuntimeError("invalid embodiment dispatch budget")
        budget_tick = budget_map.get("tick")
        attempts = budget_map.get("attempts")
        if (
            (budget_tick is not None and not valid_tick(cast(int, budget_tick)))
            or type(attempts) is not int
            or attempts < 0
            or attempts > self.max_actions_per_tick
            or (budget_tick is None and attempts != 0)
        ):
            raise RuntimeError("invalid embodiment dispatch budget")
        self._validate_last_action(agent_state.get("last_action"))
        self._validate_last_observation(agent_state.get("last_observation"))
        self._validate_last_receipt(agent_state.get("last_receipt"))
        try:
            encoded = json.dumps(
                state,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            )
            if not isinstance(state.get("audit"), Mapping):
                raise ValueError("audit state must be an object")
            audit_raw = cast(Mapping[str, object], state["audit"])
            self.audit.validate_restore_state(dict(audit_raw))
            restore_state = getattr(self.environment, "restore_state", None)
            snapshot_state = getattr(self.environment, "snapshot_state", None)
            if not callable(restore_state) or not callable(snapshot_state):
                raise ValueError("environment state contract is unavailable")
            if not isinstance(json.loads(encoded), dict):
                raise ValueError("embodiment state must be an object")
        except (TypeError, ValueError) as error:
            raise RuntimeError("invalid embodiment checkpoint payload") from error

    def restore_checkpoint_state(self, state: Mapping[str, object]) -> None:
        """Restore only after the deterministic environment and policy validate."""

        self.validate_checkpoint_state(state)
        environment_state = cast(Mapping[str, object], state["environment"])
        world_state = cast(Mapping[str, JSONValue], environment_state["state"])
        restore = getattr(self.environment, "restore_state")
        snapshot = getattr(self.environment, "snapshot_state")
        restore(world_state)
        if dict(snapshot()) != dict(cast(Mapping[str, object], world_state)):
            self.emergency_stop()
            raise RuntimeError("environment restore did not reproduce checkpoint state")
        fingerprint = getattr(self.environment, "rng_fingerprint")()
        if fingerprint != environment_state["rng_fingerprint"]:
            self.emergency_stop()
            raise RuntimeError("environment RNG restore fingerprint mismatch")

        agent_state = cast(Mapping[str, object], state["agent"])
        budget = cast(Mapping[str, object], agent_state["dispatch_budget"])
        self._emergency_stopped = self._emergency_stopped or cast(
            bool, agent_state["emergency_stopped"]
        )
        self.episode = cast(int, agent_state["episode"])
        self.episode_reward = float(cast(float | int, agent_state["episode_reward"]))
        self._command_sequence = cast(int, agent_state["command_sequence"])
        self._approved_override_ticks.clear()
        self._dispatch_budget.tick = cast(int | None, budget["tick"])
        self._dispatch_budget.attempts = cast(int, budget["attempts"])
        self.last_action = self._decode_action(agent_state["last_action"])
        self.last_observation = self._decode_observation(
            agent_state["last_observation"]
        )
        self.last_receipt = self._decode_receipt(agent_state["last_receipt"])
        self.audit.restore_state(dict(cast(Mapping[str, object], state["audit"])))

    @staticmethod
    def _validate_last_action(value: object) -> None:
        if value is None:
            return
        if not isinstance(value, Mapping):
            raise RuntimeError("invalid last embodiment action")
        raw = cast(Mapping[str, object], value)
        if (
            set(raw) != {"actuator_id", "tick", "action", "payload"}
            or not isinstance(raw.get("actuator_id"), str)
            or not valid_tick(cast(int, raw.get("tick")))
            or not isinstance(raw.get("action"), str)
        ):
            raise RuntimeError("invalid last embodiment action")

    @staticmethod
    def _validate_last_observation(value: object) -> None:
        if value is None:
            return
        if not isinstance(value, Mapping):
            raise RuntimeError("invalid last environment observation")
        raw = cast(Mapping[str, object], value)
        if (
            set(raw) != {"tick", "state", "reward", "terminated", "truncated"}
            or not valid_tick(cast(int, raw.get("tick")))
            or not isinstance(raw.get("state"), Mapping)
            or isinstance(raw.get("reward"), bool)
            or not isinstance(raw.get("reward"), (int, float))
            or not math.isfinite(cast(float, raw.get("reward")))
            or type(raw.get("terminated")) is not bool
            or type(raw.get("truncated")) is not bool
        ):
            raise RuntimeError("invalid last environment observation")

    @staticmethod
    def _validate_last_receipt(value: object) -> None:
        if value is None:
            return
        if not isinstance(value, Mapping):
            raise RuntimeError("invalid last action receipt")
        raw = cast(Mapping[str, object], value)
        if set(raw) != {
            "command_id",
            "accepted",
            "started",
            "completed",
            "failed",
            "latency",
            "error",
            "safety_clamp",
            "effect_observed",
        }:
            raise RuntimeError("invalid last action receipt")
        required_bools = ("accepted", "started", "completed", "failed")
        if (
            not isinstance(raw.get("command_id"), str)
            or any(type(raw.get(name)) is not bool for name in required_bools)
            or (
                raw.get("latency") is not None
                and not valid_tick(cast(int, raw.get("latency")))
            )
            or any(
                raw.get(name) is not None and not isinstance(raw.get(name), str)
                for name in ("error", "safety_clamp")
            )
            or (
                raw.get("effect_observed") is not None
                and type(raw.get("effect_observed")) is not bool
            )
        ):
            raise RuntimeError("invalid last action receipt")

    @staticmethod
    def _decode_action(value: object) -> ActionCommand | None:
        if value is None:
            return None
        raw = cast(Mapping[str, object], value)
        return ActionCommand(
            cast(str, raw["actuator_id"]),
            cast(int, raw["tick"]),
            cast(str, raw["action"]),
            cast(JSONValue, raw.get("payload")),
        )

    @staticmethod
    def _decode_observation(value: object) -> EnvironmentObservation | None:
        if value is None:
            return None
        raw = cast(Mapping[str, object], value)
        return EnvironmentObservation(
            cast(int, raw["tick"]),
            cast(dict[str, JSONValue], raw["state"]),
            float(cast(float | int, raw["reward"])),
            cast(bool, raw["terminated"]),
            cast(bool, raw["truncated"]),
        )

    @staticmethod
    def _decode_receipt(value: object) -> ActionReceipt | None:
        if value is None:
            return None
        raw = cast(Mapping[str, object], value)
        return ActionReceipt(
            cast(str, raw["command_id"]),
            cast(bool, raw["accepted"]),
            cast(bool, raw["started"]),
            cast(bool, raw["completed"]),
            cast(bool, raw["failed"]),
            cast(int | None, raw["latency"]),
            cast(str | None, raw["error"]),
            cast(str | None, raw["safety_clamp"]),
            cast(bool | None, raw["effect_observed"]),
        )

    def step(self, command: ActionCommand) -> EnvironmentObservation | None:
        self._command_sequence += 1
        command_id = f"{self.descriptor.connection_id}:{self._command_sequence}"
        result, reason = self._authorize(command)
        if result is not None:
            self.last_receipt = ActionReceipt(
                command_id,
                False,
                False,
                False,
                True,
                error=reason,
                effect_observed=False,
            )
            self.audit.append(
                self.descriptor.connection_id,
                command,
                result,
                accepted=False,
                reason=reason,
            )
            return None
        self._dispatch_budget.reserve(command.tick, self.max_actions_per_tick)
        self._approved_override_ticks = {
            tick for tick in self._approved_override_ticks if tick >= command.tick
        }
        accepted = False
        phase = "actuator_error"
        try:
            actuator_result = self.actuator.apply(command)
            accepted = actuator_result.accepted
            self.last_receipt = ActionReceipt(
                command_id,
                accepted,
                True,
                False,
                not accepted,
                error=None if accepted else actuator_result.message,
                effect_observed=None if accepted else False,
            )
            phase = "audit_error"
            self.audit.append(
                self.descriptor.connection_id,
                command,
                actuator_result,
                accepted=accepted,
                reason="accepted" if accepted else actuator_result.message,
            )
            if not accepted:
                return None
            phase = "feedback_error"
            observation = self.environment.step(command)
            self.last_receipt = ActionReceipt(
                command_id,
                True,
                True,
                True,
                False,
                latency=max(0, observation.tick - command.tick),
                effect_observed=True,
            )
            self.last_action = command
            self.last_observation = observation
            self.episode_reward += observation.reward
            return observation
        except Exception as error:
            self.emergency_stop()
            reason = f"{phase}:{type(error).__name__}"
            self.last_receipt = ActionReceipt(
                command_id,
                accepted,
                True,
                False,
                True,
                error=reason,
                effect_observed=None,
            )
            if phase != "audit_error":
                self.audit.append(
                    self.descriptor.connection_id,
                    command,
                    ActuatorResult(False, reason),
                    accepted=False,
                    reason=reason,
                )
            raise

    def metrics(self) -> EmbodimentMetrics:
        """Expose only feedback returned by the controlled environment."""
        observation = self.last_observation
        return EmbodimentMetrics(
            environment_kind=self.environment.kind.value,
            active_actuators=int(
                self.actuator.active
                and self.descriptor.available
                and self.descriptor.authorized
                and self.descriptor.active
                and not self._emergency_stopped
            ),
            episode=self.episode,
            episode_reward=self.episode_reward,
            last_reward=0.0 if observation is None else observation.reward,
            last_action="" if self.last_action is None else self.last_action.action,
            last_observation_state=None if observation is None else observation.state,
            last_observation_tick=None if observation is None else observation.tick,
            last_observation_terminated=(
                None if observation is None else observation.terminated
            ),
            last_observation_truncated=(
                None if observation is None else observation.truncated
            ),
        )

    def _authorize(self, command: ActionCommand) -> tuple[ActuatorResult | None, str]:
        if self._emergency_stopped:
            return ActuatorResult(False, "emergency stop active"), "emergency_stop"
        if (
            command.actuator_id != self.descriptor.connection_id
            or command.actuator_id != self.actuator.actuator_id
        ):
            return ActuatorResult(False, "actuator target mismatch"), "target_mismatch"
        if not self.descriptor.available or not self.descriptor.authorized:
            return ActuatorResult(False, "actuator is not authorized"), "unauthorized"
        if not self.descriptor.active or not self.actuator.active:
            return ActuatorResult(False, "actuator is inactive"), "inactive"
        if command.action not in self.descriptor.capabilities:
            return (
                ActuatorResult(False, "capability is not granted"),
                "capability_denied",
            )
        reason = self._dispatch_budget.denial(command.tick, self.max_actions_per_tick)
        if reason is not None:
            return ActuatorResult(False, reason), reason
        if (
            self.require_human_override
            and command.tick not in self._approved_override_ticks
        ):
            return ActuatorResult(False, "human override required"), "override_required"
        return None, ""
