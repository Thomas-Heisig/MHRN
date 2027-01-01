"""Non-operational candidate mechanisms for prospective embodied experiments.

These implementations are engineering candidates, not experiment evidence or
permission to execute the unreviewed protocols. They do not change the active
registry or the design lock.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, cast

import numpy as np

from src.config.loader import ConfigDict
from src.core import NeuralNetwork
from src.embodiment.joint_world import JointParameters, JointWorld
from src.learning.learning_engine import LearningEngine
from src.research.canonical_state import canonical_state_digest
from src.storage.b5d import B5DSnapshotWriter, NetworkSnapshotLike
from src.storage.checkpoint import (
    CheckpointNetworkLike,
    capture_runtime_checkpoint,
    write_runtime_checkpoint,
)
from src.storage.core_restore import restore_full


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


@dataclass
class Gateway:
    """Bounded scalar input gains; no untrusted pickle or hidden global gain."""

    gains: tuple[float, float] = (1.0, 1.0)

    def __post_init__(self) -> None:
        if len(self.gains) != 2 or any(
            not math.isfinite(x) or not 0.25 <= x <= 2 for x in self.gains
        ):
            raise ValueError("Invalid gateway gains")

    def snapshot(self) -> dict[str, Any]:
        return {"schema": 1, "gains": list(self.gains)}

    @classmethod
    def restore(cls, state: dict[str, Any]) -> Gateway:
        if set(state) != {"schema", "gains"} or state["schema"] != 1:
            raise ValueError("Gateway schema mismatch")
        raw = state["gains"]
        if not isinstance(raw, list):
            raise ValueError("Invalid gateway snapshot")
        gains = cast(list[Any], raw)  # type: ignore[redundant-cast]
        if len(gains) != 2 or any(type(x) not in (float, int) for x in gains):
            raise ValueError("Invalid gateway snapshot")
        return cls((float(gains[0]), float(gains[1])))

    def update(
        self, reward: float, observations: tuple[float, float], motor: float
    ) -> None:
        g0, g1 = (
            max(0.25, min(2.0, gain + 0.025 * reward * observation * motor))
            for gain, observation in zip(self.gains, observations, strict=True)
        )
        self.gains = (g0, g1)


@dataclass(frozen=True)
class TransferState:
    """Learned-weight transfer only, explicitly not a full runtime checkpoint."""

    weights: tuple[float, ...]
    gains: tuple[float, float]


class Controller:
    """Four receptor cells and two motor cells. Only native spikes drive torque."""

    def __init__(self, seed: int, state: TransferState | None = None) -> None:
        self.config: dict[str, Any] = {
            "dimensions": [6, 1, 1, 1, 1],
            "initial_neurons": 0,
            "simulation": {"dt_ms": 1.0, "max_delay": 20},
            "network": {"weight_min": 0.0, "weight_max": 200.0},
            "stdp": {
                "enabled": False,
                "a_plus": 0.1,
                "a_minus": 0.12,
                "tau_plus": 20.0,
                "tau_minus": 20.0,
                "min_weight": 0.0,
                "max_weight": 200.0,
            },
            "eligibility": {"enabled": True, "tau_ticks": 200.0},
            "reward": {
                "enabled": True,
                "learning_rate": 0.2,
                "delay_ticks": 0,
                "clamp_weights": True,
                "reset_trace_after_reward": False,
                "trace_epsilon": 1e-12,
            },
        }
        self.net = NeuralNetwork(self.config, random.Random(seed))
        self.ids = [self.net.add_neuron((i, 0, 0, 0, 0)) for i in range(6)]
        self.net.input_cells.update(self.ids[:4])
        self.net.output_cells.update(self.ids[4:])
        # Break motor symmetry without encoding the target answer or a pre-trained map.
        initial_weights = random.Random(seed ^ 0x142C)
        weights = (
            state.weights
            if state
            else tuple(initial_weights.uniform(30.0, 50.0) for _ in range(8))
        )
        if len(weights) != 8 or any(
            not math.isfinite(w) or not 0 <= w <= 200 for w in weights
        ):
            raise ValueError("Invalid controller weights")
        for i in range(4):
            for j in range(2):
                self.net.connect(
                    self.ids[i],
                    self.ids[j + 4],
                    weights[2 * i + j],
                    1,
                    config=self.net.synapse_config,
                )
        self.gateway = Gateway(state.gains if state else (1.0, 1.0))
        self.engine = LearningEngine(self.net, self.config)
        self.engine.attach()
        self.motor = 0.0

    def step(self, observations: tuple[float, float]) -> tuple[float, tuple[int, ...]]:
        signed = tuple(
            o * g for o, g in zip(observations, self.gateway.gains, strict=True)
        )
        currents = [
            2.0 + max(0.0, min(80.0, s * 70.0)) for o in signed for s in (o, -o)
        ]
        self.net.inject_current_batch(dict(zip(self.ids[:4], currents, strict=True)))
        result = self.net.step()
        self.motor = (
            0.95 * self.motor
            + float(self.ids[4] in result.spike_ids)
            - float(self.ids[5] in result.spike_ids)
        )
        return 0.008 * self.motor, result.spike_ids

    def transfer(self) -> TransferState:
        gateway = Gateway.restore(json.loads(json.dumps(self.gateway.snapshot())))
        return TransferState(
            tuple(s.weight for n in self.ids[:4] for s in self.net.get_synapses(n)),
            gateway.gains,
        )

    def clone_checkpoint(self) -> Controller:
        """Roundtrip production snapshot plus exact learning and gateway state."""
        traces, rewards = self.engine.checkpoint_state()
        with TemporaryDirectory(prefix="mhrn-candidate-") as directory:
            root = Path(directory)
            snapshot, checkpoint = root / "network.b5d", root / "runtime.json"
            B5DSnapshotWriter(restart_capable=True).write(
                snapshot, cast(NetworkSnapshotLike, self.net)
            )
            write_runtime_checkpoint(
                checkpoint,
                capture_runtime_checkpoint(
                    cast(CheckpointNetworkLike, self.net),
                    learning_states=traces,
                    pending_rewards=rewards,
                ),
            )
            restored = restore_full(
                snapshot,
                root / "empty.journal",
                checkpoint,
                cast(ConfigDict, self.config),
                snapshot,
                create_learning_engine=True,
            )
        other = Controller(0)
        other.engine.detach()
        if not isinstance(restored.learning_engine, LearningEngine):
            raise ValueError("Restored learning engine missing")
        other.net, other.engine = restored.network, restored.learning_engine
        other.gateway = Gateway.restore(json.loads(json.dumps(self.gateway.snapshot())))
        other.motor = self.motor
        if self.state_digest() != other.state_digest():
            raise ValueError("Morphology checkpoint failed exact state identity")
        return other

    def state_digest(self) -> str:
        traces, rewards = self.engine.checkpoint_state()
        return digest(
            {
                "neural": canonical_state_digest(
                    self.net, learning_state={"traces": traces, "rewards": rewards}
                ),
                "gateway": self.gateway.snapshot(),
                "motor": self.motor,
            }
        )


@dataclass(frozen=True)
class BodyPlan:
    train_ticks: int
    holdout_ticks: int
    target_train: float = 0.2
    target_holdout: float = -0.2
    success_tolerance: float = 0.05
    # Noise standard deviation in rad; fixed separate modality streams.
    angle_noise: float = 0.03
    velocity_noise: float = 0.5

    def __post_init__(self) -> None:
        if any(
            type(n) is not int or not 2 <= n <= 10000
            for n in (self.train_ticks, self.holdout_ticks)
        ):
            raise ValueError("Invalid fixed training/holdout budget")
        if not all(
            math.isfinite(x)
            for x in (
                self.target_train,
                self.target_holdout,
                self.success_tolerance,
                self.angle_noise,
                self.velocity_noise,
            )
        ):
            raise ValueError("Nonfinite body plan")
        if (
            self.target_train == self.target_holdout
            or max(abs(self.target_train), abs(self.target_holdout)) > 0.5
            or not 0 < self.success_tolerance < 0.5
        ):
            raise ValueError(
                "Training/holdout targets must differ and stay inside joint boundary"
            )
        if not 0 <= self.angle_noise <= 0.5 or not 0 <= self.velocity_noise <= 20:
            raise ValueError("Invalid noise")


def _episode(
    controller: Controller,
    body: JointWorld,
    target: float,
    ticks: int,
    seed: int,
    *,
    learn_snn: bool = False,
    learn_gateway: bool = False,
    reward_tape: list[float] | None = None,
    modulation: list[float] | None = None,
    body_modulation: bool = False,
    noise: tuple[float, float] = (0.0, 0.0),
    compensation: str = "none",
    observation_tape: list[tuple[float, float]] | None = None,
) -> dict[str, Any]:
    """Fixed-budget causal trajectory. Donor tapes must be complete before use."""
    for tape in (reward_tape, modulation, observation_tape):
        if tape is not None and len(tape) != ticks:
            raise ValueError("Incomplete fixed donor tape")
    rng = random.Random(seed)
    trace: list[dict[str, Any]] = []
    filtered = (0.0, 0.0)
    for t in range(ticks):
        # Distinct position-error and angular-velocity modalities; synthetic SI body.
        obs = (
            target - body.q_rad + rng.gauss(0.0, noise[0]),
            -0.02 * (body.omega_rad_s + rng.gauss(0.0, noise[1])),
        )
        f0, f1 = (0.9 * f + 0.1 * o for f, o in zip(filtered, obs, strict=True))
        filtered = (f0, f1)
        effective = obs
        if compensation == "adaptive":
            e0, e1 = (
                f if abs(o - f) > 0.08 else o
                for f, o in zip(filtered, obs, strict=True)
            )
            effective = (e0, e1)
        elif compensation == "fixed":
            effective = filtered
        elif compensation == "suppression":
            effective = (0.0, obs[1])
        elif compensation == "shuffled":
            if observation_tape is None:
                raise ValueError(
                    "Shuffled compensation requires independently recorded tape"
                )
            effective = observation_tape[t]
        elif compensation != "none":
            raise ValueError("Unknown compensation")
        old_error = abs(target - body.q_rad)
        q, omega = body.q_rad, body.omega_rad_s
        # The integrity margin is explicit, never a subjective pain measure.
        integrity = max(0.0, min(1.0, (abs(q) - 0.40) / 0.35))
        mod = (
            1.0 - 0.8 * integrity
            if body_modulation
            else (modulation[t] if modulation is not None else 1.0)
        )
        command, spikes = controller.step(effective)
        contact_before = body.contact_count
        applied = body.advance(command * mod, 0.001)
        reward = max(-1.0, min(1.0, 40 * (old_error - abs(target - body.q_rad))))
        used_reward = reward_tape[t] if reward_tape is not None else reward
        if learn_snn:
            controller.engine.set_reward(
                used_reward * mod, controller.net.current_tick - 1
            )
        if learn_gateway:
            controller.gateway.update(used_reward * mod, effective, controller.motor)
        trace.append(
            {
                "tick": t + 1,
                "q_before": q,
                "omega_before": omega,
                "q_after": body.q_rad,
                "omega_after": body.omega_rad_s,
                "observed": obs,
                "effective": effective,
                "command_nm": command,
                "applied_nm": applied,
                "reward": reward,
                "used_reward": used_reward,
                "modulation": mod,
                "spike_ids": list(spikes),
                "integrity_violation": body.contact_count > contact_before
                or abs(body.q_rad) > 0.6,
            }
        )
    return {
        "trace": trace,
        "body": body.state(),
        "state_sha256": controller.state_digest(),
        "transfer": asdict(controller.transfer()),
        "native_reward_updates": controller.engine.stats.reward_weight_updates,
    }


def _permuted(values: list[Any], seed: int) -> list[Any]:
    result = list(values)
    random.Random(seed).shuffle(result)
    return result


def _success(trajectory: dict[str, Any], target: float, tolerance: float) -> float:
    return sum(
        abs(row["q_after"] - target) <= tolerance for row in trajectory["trace"]
    ) / len(trajectory["trace"])


def mapping_candidate(seed: int, plan: BodyPlan, condition: str) -> dict[str, Any]:
    if condition not in {
        "plasticity_on",
        "frozen_snn",
        "frozen_gateway",
        "random_gateway",
        "shuffled_reward",
    }:
        raise ValueError("Unknown mapping condition")
    controller = Controller(seed)
    donor = None
    if condition == "random_gateway":
        rng = random.Random(seed ^ 321)
        controller.gateway = Gateway((rng.uniform(0.25, 2.0), rng.uniform(0.25, 2.0)))
    if condition == "shuffled_reward":
        donor = _episode(
            Controller(seed),
            JointWorld(JointParameters()),
            plan.target_train,
            plan.train_ticks,
            seed,
            learn_snn=True,
            learn_gateway=True,
        )
    tape = (
        None
        if donor is None
        else _permuted([row["reward"] for row in donor["trace"]], seed ^ 872)
    )
    train = _episode(
        controller,
        JointWorld(JointParameters()),
        plan.target_train,
        plan.train_ticks,
        seed,
        learn_snn=condition != "frozen_snn",
        learn_gateway=condition not in {"frozen_gateway", "random_gateway"},
        reward_tape=tape,
    )
    # Fresh dynamics intentionally: frozen learned weights and gateway persist, no train/holdout state leakage.
    holdout_controller = Controller(seed ^ 10001, controller.transfer())
    holdout = _episode(
        holdout_controller,
        JointWorld(JointParameters(), q_rad=0.04),
        plan.target_holdout,
        plan.holdout_ticks,
        seed ^ 10001,
    )
    return {
        "holdout_success_fraction": _success(
            holdout, plan.target_holdout, plan.success_tolerance
        ),
        "train": train,
        "holdout": holdout,
        "donor": donor,
    }


def _prediction_rows(
    trace: list[dict[str, Any]], condition: str, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    commands = [row["command_nm"] for row in trace]
    if condition == "no_copy":
        commands = [0.0] * len(commands)
    elif condition == "shuffled_copy":
        commands = _permuted(commands, seed)
    elif condition == "delayed_copy":
        commands = [0.0, *commands[:-1]]
    elif condition != "efference_copy":
        raise ValueError("Unknown efference condition")
    # Actual current sample only; predicts NEXT angle. Offline shuffle is a null control, not deployable inference.
    return np.array(
        [
            [1.0, r["q_before"], r["omega_before"], command]
            for r, command in zip(trace, commands, strict=True)
        ]
    ), np.array([r["q_after"] for r in trace])


def efference_candidate(seed: int, plan: BodyPlan, condition: str) -> dict[str, Any]:
    train = _episode(
        Controller(seed),
        JointWorld(JointParameters(), q_rad=0.03),
        plan.target_train,
        plan.train_ticks,
        seed,
    )
    holdout = _episode(
        Controller(seed),
        JointWorld(JointParameters(), q_rad=-0.03),
        plan.target_holdout,
        plan.holdout_ticks,
        seed ^ 123,
    )
    x, y = _prediction_rows(train["trace"], condition, seed)
    hx, hy = _prediction_rows(holdout["trace"], condition, seed ^ 123)
    coefficients = np.linalg.lstsq(x, y, rcond=None)[0]
    prediction = hx @ coefficients
    mse = cast(np.float64, np.mean((prediction - hy) ** 2))
    return {
        "holdout_prediction_rmse_rad": math.sqrt(float(mse)),
        "coefficients": coefficients.tolist(),
        "holdout_predictions": prediction.tolist(),
        "train": train,
        "holdout": holdout,
        "training_rank": int(np.linalg.matrix_rank(x)),
        "offline_shuffled_null": condition == "shuffled_copy",
    }


def morphology_candidate(seed: int, plan: BodyPlan, condition: str) -> dict[str, Any]:
    if condition not in {"adaptive", "frozen", "reinitialized", "random_gateway"}:
        raise ValueError("Unknown transfer condition")
    source = Controller(seed)
    train = _episode(
        source,
        JointWorld(JointParameters()),
        plan.target_train,
        plan.train_ticks,
        seed,
        learn_snn=True,
        learn_gateway=True,
    )
    checkpoint_sha256 = source.state_digest()
    target = (
        Controller(seed ^ 42)
        if condition == "reinitialized"
        else source.clone_checkpoint()
    )
    if condition == "random_gateway":
        rng = random.Random(seed ^ 728)
        target.gateway = Gateway((rng.uniform(0.25, 2.0), rng.uniform(0.25, 2.0)))
    holdout = _episode(
        target,
        JointWorld(JointParameters(inertia_kg_m2=0.00009), q_rad=0.04),
        plan.target_holdout,
        plan.holdout_ticks,
        seed ^ 42,
        learn_snn=condition == "adaptive",
        learn_gateway=condition == "adaptive",
    )
    streak = 0
    recovery = None
    for row in holdout["trace"]:
        streak = (
            streak + 1
            if abs(row["q_after"] - plan.target_holdout) <= plan.success_tolerance
            else 0
        )
        if streak == 5 and recovery is None:
            recovery = row["tick"]
    return {
        "recovery_ticks": recovery,
        "right_censored": recovery is None,
        "censor_ticks": plan.holdout_ticks,
        "train": train,
        "holdout": holdout,
        "transfer_mode": "full_neural_and_gateway_checkpoint_except_reinitialized",
        "source_checkpoint_sha256": checkpoint_sha256,
        "source_reward_updates": train["native_reward_updates"],
    }


def regulation_candidate(seed: int, plan: BodyPlan, condition: str) -> dict[str, Any]:
    if condition not in {
        "body_modulation",
        "frozen_modulation",
        "shuffled_modulation",
        "task_reward_baseline",
    }:
        raise ValueError("Unknown regulation condition")
    donor = None
    tape = None
    if condition in {"shuffled_modulation", "frozen_modulation"}:
        donor = _episode(
            Controller(seed),
            JointWorld(JointParameters(), q_rad=0.55),
            plan.target_train,
            plan.train_ticks,
            seed,
            learn_snn=True,
            body_modulation=True,
        )
        values = [row["modulation"] for row in donor["trace"]]
        tape = (
            _permuted(values, seed ^ 53)
            if condition == "shuffled_modulation"
            else [sum(values) / len(values)] * len(values)
        )
    result = _episode(
        Controller(seed),
        JointWorld(JointParameters(), q_rad=0.55),
        plan.target_train,
        plan.train_ticks,
        seed,
        learn_snn=True,
        body_modulation=condition == "body_modulation",
        modulation=tape,
    )
    return {
        "integrity_violation_fraction": sum(
            r["integrity_violation"] for r in result["trace"]
        )
        / plan.train_ticks,
        "trajectory": result,
        "donor": donor,
        "work_unit": "modelled mechanical J, not hardware energy",
    }


def sensor_candidate(seed: int, plan: BodyPlan, condition: str) -> dict[str, Any]:
    modes = {
        "adaptive": "adaptive",
        "fixed": "fixed",
        "shuffled_compensation": "shuffled",
        "no_compensation": "none",
        "noisy_area_suppression": "suppression",
    }
    if condition not in modes:
        raise ValueError("Unknown sensor compensation condition")
    noise = (plan.angle_noise, plan.velocity_noise)
    donor = None
    tape = None
    if condition == "shuffled_compensation":
        donor = _episode(
            Controller(seed),
            JointWorld(JointParameters()),
            plan.target_holdout,
            plan.holdout_ticks,
            seed,
            noise=noise,
            compensation="adaptive",
        )
        tape = _permuted([tuple(r["effective"]) for r in donor["trace"]], seed ^ 940)
    result = _episode(
        Controller(seed),
        JointWorld(JointParameters()),
        plan.target_holdout,
        plan.holdout_ticks,
        seed,
        noise=noise,
        compensation=modes[condition],
        observation_tape=tape,
    )
    return {
        "holdout_success_fraction": _success(
            result, plan.target_holdout, plan.success_tolerance
        ),
        "holdout": result,
        "donor": donor,
        "matched_input_slots_per_tick": 2,
    }
