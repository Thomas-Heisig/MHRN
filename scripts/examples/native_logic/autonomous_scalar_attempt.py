"""Prospective noncanonical native spiking policy, not a result or a research registration."""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from typing import Literal

from scripts.examples.native_logic.native_logic_gate import (
    DRIVE,
    POPULATION,
    TICKS,
    Circuit,
    Gate,
    Stimulus,
    bare_circuit,
    decode,
    expected,
    source_identity,
    stimuli,
)
from src.learning.learning_engine import LearningEngine

Condition = Literal["scalar", "learning-off", "zero", "sham", "yoked"]
CONDITIONS: tuple[Condition, ...] = ("scalar", "learning-off", "zero", "sham", "yoked")
GATES: tuple[Gate, ...] = ("AND", "OR")
SCHEMA = "native-autonomous-scalar-v1"
EDGE_COUNT = 96
EXPLORATION_TICK = 4
EXPLORATION_MAX = 400.0
LR = 3.65
MAX_WEIGHT = 200.0


def _rng(seed: int, stream: str, step: int = 0) -> Random:
    # Stable separated streams; the gate, condition, action and target are absent.
    digest = sha256(f"{SCHEMA}:{seed}:{stream}:{step}".encode()).digest()
    return Random(int.from_bytes(digest, "big"))


@dataclass(frozen=True)
class PolicyState:
    seed: int
    episode: int
    weights: tuple[float, ...]

    def __post_init__(self) -> None:
        if (
            type(self.seed) is not int
            or type(self.episode) is not int
            or self.episode < 0
        ):
            raise ValueError("invalid episode identity")
        if len(self.weights) != EDGE_COUNT or any(
            not math.isfinite(w) or not 0 <= w <= MAX_WEIGHT for w in self.weights
        ):
            raise ValueError("invalid native weight vector")

    def snapshot(self) -> str:
        # Only episode boundary state: the native network is deliberately reset.
        # Counter-derived RNG streams make the next episode fully reconstructable.
        return json.dumps(
            {"schema": SCHEMA, **asdict(self)},
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )

    @classmethod
    def restore(cls, snapshot: str) -> PolicyState:
        row = json.loads(snapshot)
        if (
            not isinstance(row, dict)
            or set(row) != {"schema", "seed", "episode", "weights"}
            or row["schema"] != SCHEMA
        ):
            raise ValueError("unexpected policy checkpoint")
        return cls(row["seed"], row["episode"], tuple(row["weights"]))


def initialize(seed: int) -> PolicyState:
    rng = _rng(seed, "initial")
    # Identically distributed, independent initial weights for all 96 edges.
    return PolicyState(
        seed, 0, tuple(rng.uniform(35.0, 65.0) for _ in range(EDGE_COUNT))
    )


def build_policy(state: PolicyState) -> Circuit:
    circuit = bare_circuit()
    weights = iter(state.weights)
    # Every sensory neuron reaches every output neuron. ALL weights plastic;
    # no fixed teacher/competition edges or gate-dependent threshold.
    for variable in circuit.inputs:
        for rail in variable:
            for pre in rail:
                for output in circuit.outputs:
                    for post in output:
                        circuit.network.connect(pre, post, next(weights), 1)
    return circuit


def _weights(circuit: Circuit) -> tuple[float, ...]:
    return tuple(s.weight for syns in circuit.network.synapses.values() for s in syns)


@dataclass(frozen=True)
class Commitment:
    counts: tuple[int, int]
    action: int | None
    exploration: tuple[float, ...]
    spikes: tuple[tuple[int, ...], ...]
    sensory_injections: tuple[tuple[int, ...], ...]


@dataclass
class Episode:
    state: PolicyState
    circuit: Circuit
    engine: LearningEngine | None
    commitment: Commitment
    finished: bool = False


def commit(
    state: PolicyState, stimulus: Stimulus, *, explore: bool, learning: bool
) -> Episode:
    """No gate, expected action, teacher, condition, or feedback input exists here."""
    if stimulus.a not in (0, 1) or stimulus.b not in (0, 1):
        raise ValueError("binary stimulus required")
    circuit = build_policy(state)
    net = circuit.network
    engine = None
    if learning:
        engine = LearningEngine(
            net,
            {
                "stdp": {
                    "enabled": False,
                    "a_plus": 1.0,
                    "a_minus": 1.0,
                    "tau_plus": 20.0,
                    "tau_minus": 20.0,
                    "min_weight": 0.0,
                    "max_weight": MAX_WEIGHT,
                },
                "eligibility": {"enabled": True, "tau_ticks": 200.0},
                "reward": {
                    "enabled": True,
                    "learning_rate": LR,
                    "delay_ticks": 0,
                    "clamp_weights": True,
                    "reset_trace_after_reward": True,
                },
            },
        )
        engine.attach()
    schedule: dict[int, dict[int, float]] = {}
    for variable, (bit, offsets) in enumerate(
        ((stimulus.a, stimulus.offsets_a), (stimulus.b, stimulus.offsets_b))
    ):
        if len(offsets) != POPULATION or any(
            x is not None and x not in range(3) for x in offsets
        ):
            raise ValueError("invalid sensory timing")
        for cell, tick in enumerate(offsets):
            if tick is not None:
                schedule.setdefault(tick, {})[
                    circuit.inputs[variable][bit][cell]
                ] = DRIVE
    # Policy-owned, symmetric independent currents to ALL output cells,
    # regardless of stimulus or task. No output rail is selected externally.
    rng = _rng(state.seed, "exploration", state.episode)
    outputs = tuple(cell for rail in circuit.outputs for cell in rail)
    noise = tuple(rng.uniform(0.0, EXPLORATION_MAX) for _ in outputs) if explore else ()
    spike_trace: list[tuple[int, ...]] = []
    sensory_trace: list[tuple[int, ...]] = []
    counts = [0, 0]
    groups = tuple(set(rail) for rail in circuit.outputs)
    for tick in range(TICKS):
        sensory = schedule.get(tick, {})
        sensory_trace.append(tuple(sorted(sensory)))
        currents = dict(sensory)
        if explore and tick == EXPLORATION_TICK:
            currents.update(zip(outputs, noise, strict=True))
        net.inject_current_batch(currents)
        step = net.step()
        spike_trace.append(tuple(step.spike_ids))
        for bit, group in enumerate(groups):
            counts[bit] += len(group.intersection(step.output_spike_ids))
    count_pair = (counts[0], counts[1])
    return Episode(
        state,
        circuit,
        engine,
        Commitment(
            count_pair,
            decode(count_pair),
            noise,
            tuple(spike_trace),
            tuple(sensory_trace),
        ),
    )


def feedback(
    episode: Episode, scalar: float, *, clear_eligibility: bool = False
) -> tuple[PolicyState, int]:
    """Apply one scalar AFTER the immutable native commitment, then reset episode."""
    if episode.finished or episode.circuit.network.current_tick != TICKS:
        raise ValueError("episode is not available for a new reward")
    if type(scalar) not in (int, float) or scalar not in (-1.0, 0.0, 1.0):
        raise ValueError("reward must be one finite signed scalar")
    engine = episode.engine
    updates = 0
    if engine is not None:
        if clear_eligibility:
            engine.reset_state()
        engine.set_reward(scalar, TICKS - 1)
        updates = engine.stats.reward_weight_updates
        engine.detach()
    episode.finished = True
    return (
        PolicyState(
            episode.state.seed, episode.state.episode + 1, _weights(episode.circuit)
        ),
        updates,
    )


def environment_reward(gate: Gate, stimulus: Stimulus, action: int | None) -> float:
    if gate not in ("AND", "OR"):
        raise ValueError("unsupported task")
    return (
        0.0
        if action is None
        else (1.0 if action == expected(gate, stimulus.a, stimulus.b) else -1.0)
    )


def cases(seed: int, epochs: int) -> list[Stimulus]:
    if not 1 <= epochs <= 20:
        raise ValueError("unsupported bounded epoch count")
    result: list[Stimulus] = []
    for epoch in range(epochs):
        pairs = list(product((0, 1), repeat=2))
        _rng(seed, "case-order", epoch).shuffle(pairs)
        result.extend(
            Stimulus(a, b, (0,) * POPULATION, (0,) * POPULATION) for a, b in pairs
        )
    return result


def yoked_rewards(seed: int, scalars: Sequence[float]) -> tuple[float, ...]:
    # Preserve exact scalar frequency, not per-case target or current action.
    shuffled = list(scalars)
    _rng(seed, "yoked-shuffle").shuffle(shuffled)
    return tuple(shuffled)


def train(
    gate: Gate, condition: Condition, seed: int, epochs: int, yoke: Sequence[float] = ()
) -> tuple[PolicyState, list[dict[str, object]], list[float]]:
    if gate not in ("AND", "OR") or condition not in CONDITIONS:
        raise ValueError("unsupported prospective arm")
    sequence = cases(seed, epochs)
    if condition == "yoked" and (
        len(yoke) != len(sequence) or any(x not in (-1.0, 0.0, 1.0) for x in yoke)
    ):
        raise ValueError("complete matched reference scalar sequence required")
    if condition != "yoked" and yoke:
        raise ValueError("unexpected external sequence")
    state = initialize(seed)
    log: list[dict[str, object]] = []
    observed_rewards = []
    for index, stimulus in enumerate(sequence):
        before = state
        episode = commit(
            state, stimulus, explore=True, learning=condition != "learning-off"
        )
        observed = environment_reward(gate, stimulus, episode.commitment.action)
        observed_rewards.append(observed)
        scalar = (
            0.0
            if condition == "zero"
            else yoke[index] if condition == "yoked" else observed
        )
        state, updates = feedback(
            episode, scalar, clear_eligibility=condition == "sham"
        )
        log.append(
            {
                "a": stimulus.a,
                "b": stimulus.b,
                "commitment": asdict(episode.commitment),
                "environment_scalar_after_commit": observed,
                "applied_scalar": scalar,
                "before": before.weights,
                "after": state.weights,
                "reward_updates": updates,
            }
        )
    return state, log, observed_rewards


def holdout(state: PolicyState, gate: Gate, test_seed: int) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    baseline_rng = _rng(test_seed, "holdout-random-baseline")
    for stimulus in stimuli(test_seed):
        episode = commit(state, stimulus, explore=False, learning=False)
        target = expected(gate, stimulus.a, stimulus.b)
        if _weights(episode.circuit) != state.weights:
            raise RuntimeError("holdout altered weights")
        rows.append(
            {
                "stimulus": asdict(stimulus),
                "commitment": asdict(episode.commitment),
                "correct": episode.commitment.action == target,
                "covered": episode.commitment.action is not None,
                "majority_correct": target == int(gate == "OR"),
                "random_correct": baseline_rng.randrange(2) == target,
            }
        )
    return rows


def run_prospective() -> dict[str, object]:
    """Bounded fixed prospective plan. Caller must separately approve protocol before invoking."""
    rows: list[dict[str, object]] = []
    for gate in GATES:
        for seed in range(31001, 31021):
            reference, trace, rewards = train(gate, "scalar", seed, 20)
            rows.append(
                {
                    "gate": gate,
                    "seed": seed,
                    "condition": "scalar",
                    "training": trace,
                    "checkpoint": reference.snapshot(),
                    "holdout": holdout(reference, gate, seed + 100000),
                }
            )
            for arm in CONDITIONS[1:]:
                final, trace, _ = train(
                    gate,
                    arm,
                    seed,
                    20,
                    yoked_rewards(seed, rewards) if arm == "yoked" else (),
                )
                rows.append(
                    {
                        "gate": gate,
                        "seed": seed,
                        "condition": arm,
                        "training": trace,
                        "checkpoint": final.snapshot(),
                        "holdout": holdout(final, gate, seed + 100000),
                    }
                )
    return {
        "classification": "PROSPECTIVE_NONCANONICAL_ENGINEERING_ONLY",
        "scientific_evidence": False,
        "validity": False,
        "source_identity": source_identity(),
        "policy_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "rows": rows,
    }


def external_output(path: Path, repository: Path) -> Path:
    """Refuse any canonical DATA/EVID or Git worktree, not just this clone."""
    target = path.resolve()
    if (
        target.is_relative_to(repository.resolve())
        or any(part.upper() in {"DATA", "EVID"} for part in target.parts)
        or any((parent / ".git").exists() for parent in target.parents)
        or not target.parent.is_dir()
        or target.exists()
    ):
        raise ValueError(
            "output must be a fresh file in an external noncanonical directory"
        )
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-noncanonical", action="store_true", required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--protocol-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-commit", required=True)
    args = parser.parse_args()
    protocol = args.protocol.read_bytes()
    if sha256(protocol).hexdigest() != args.protocol_sha256:
        parser.error(
            "protocol byte digest does not match explicit operator confirmation"
        )
    if json.loads(protocol) != {
        "schema": SCHEMA,
        "scope": "NONCANONICAL_ENGINEERING_ONLY",
        "seeds": list(range(31001, 31021)),
        "epochs": 20,
        "conditions": list(CONDITIONS),
        "holdout_seed_offset": 100000,
    }:
        parser.error("unrecognized prospective protocol")
    identity = source_identity()
    if (
        identity["commit"] != args.expected_commit
        or identity["working_tree_dirty"] is not False
    ):
        parser.error("exact clean reviewed source commit required")
    root = Path(__file__).resolve().parents[3]
    try:
        target = external_output(args.output, root)
    except ValueError as exc:
        parser.error(str(exc))
    # Exclusive creation prevents overwriting earlier observations.
    with target.open("x", encoding="utf-8") as file:
        try:
            result = run_prospective()
        except BaseException as exc:
            json.dump(
                {
                    "classification": "PROSPECTIVE_NONCANONICAL_ENGINEERING_ONLY",
                    "status": "FAILED",
                    "scientific_evidence": False,
                    "validity": False,
                    "exception_type": type(exc).__name__,
                    "source_identity": identity,
                    "operator_confirmed_protocol_sha256": args.protocol_sha256,
                },
                file,
                sort_keys=True,
            )
            raise
        result["status"] = "COMPLETE_UNREVIEWED"
        result["operator_confirmed_protocol_sha256"] = args.protocol_sha256
        json.dump(result, file, sort_keys=True, allow_nan=False)


if __name__ == "__main__":
    main()
