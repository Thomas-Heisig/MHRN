"""Prospective D01 native spiking experiment contract.

No result is imported or used to select these parameters. The protocol is a
new bounded, local science candidate; no automatic EVID or CLAIM promotion.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import statistics
from dataclasses import dataclass
from random import Random
from typing import Any, Literal

from src.playground.native_hidden_coincidence import (
    EDGE_COUNT,
    HIDDEN_EDGES,
    POPULATION,
    TICKS,
    NativeStimulus,
)
from src.playground.native_hidden_coincidence import SCHEMA as ARCHITECTURE_SCHEMA

SCHEMA = "MHRN_D01_NATIVE_COINCIDENCE_V1"
Task = Literal["AND", "OR", "XOR"]
Condition = Literal["learn", "learning-off", "zero", "yoked", "random-label"]
TASKS: tuple[Task, ...] = ("AND", "OR", "XOR")
CONDITIONS: tuple[Condition, ...] = (
    "learn",
    "learning-off",
    "zero",
    "yoked",
    "random-label",
)
SEEDS = tuple(range(41001, 41013))
EPOCHS = 80
REPEATS = 12
HOLDOUT_SEED_OFFSET = 100000
PAIRS = ((0, 0), (0, 1), (1, 0), (1, 1))
TRAIN_EPISODES = EPOCHS * len(PAIRS)
HOLDOUT_EPISODES = len(PAIRS) * REPEATS
LEARN_MIN_CORRECT = 44
OFF_MAX_CORRECT = 23
RANDOM_MAX_CORRECT = 28
ALPHA = 0.05
MAX_WALL_SECONDS = 3 * 60 * 60
MIN_FREE_RAM_BYTES = 2 * 1024**3
MIN_FREE_DISK_BYTES = 5 * 1024**3
PROGRESS_INTERVAL = 40
RESOURCE_INTERVAL = 20


def canonical_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "architecture": ARCHITECTURE_SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_SCIENTIFIC_DATA_CANDIDATE",
        "scientific_evidence_promotion": False,
        "independent_replication": False,
        "tasks": list(TASKS),
        "conditions": list(CONDITIONS),
        "seeds": list(SEEDS),
        "architecture_scope": {
            "neurons": 38,
            "synapses": EDGE_COUNT,
            "hidden_edges": HIDDEN_EDGES,
            "symmetric_four_coincidence_groups": True,
            "all_edges_plastic": True,
            "initial_topology_prestructured": True,
            "target_not_in_forward_computation": True,
            "native_learning_engine": "scalar reward after immutable native spike-count action",
            "backend": "native Core CPU only",
            "cuda_learning_claim": False,
        },
        "training": {
            "epochs_per_seed_arm": EPOCHS,
            "balanced_cases_per_epoch": 4,
            "episodes_per_seed_arm": TRAIN_EPISODES,
            "ticks_per_episode": TICKS,
            "input_timings": [0] * POPULATION,
            "explore": True,
            "reward": "positive when committed action equals label, negative otherwise, zero on tie/abstention",
            "zero_feedback": 0.0,
            "off_learning": False,
            "yoked": "per-seed/task learned reward multiset independently shuffled",
            "random_label": "within each logical pair 40 zeros and 40 ones independently permuted; no fixed class mapping",
        },
        "holdout": {
            "seed_offset": HOLDOUT_SEED_OFFSET,
            "repeats_per_pair": REPEATS,
            "episodes_per_seed_arm": HOLDOUT_EPISODES,
            "stimulus_transfer_not_unseen_boolean_rows": True,
            "per_rail": "independent 50% chance omit one of four cells; remaining timings uniform 0..2",
            "explore": False,
            "learning": False,
            "weight_changes_allowed": False,
        },
        "budget": {
            "arms": len(TASKS) * len(SEEDS) * len(CONDITIONS),
            "training_episodes": len(TASKS)
            * len(SEEDS)
            * len(CONDITIONS)
            * TRAIN_EPISODES,
            "holdout_episodes": len(TASKS)
            * len(SEEDS)
            * len(CONDITIONS)
            * HOLDOUT_EPISODES,
            "training_ticks": len(TASKS)
            * len(SEEDS)
            * len(CONDITIONS)
            * TRAIN_EPISODES
            * TICKS,
            "wall_seconds_limit": MAX_WALL_SECONDS,
            "free_ram_min_bytes": MIN_FREE_RAM_BYTES,
            "free_disk_min_bytes": MIN_FREE_DISK_BYTES,
            "resource_check_every_episodes": RESOURCE_INTERVAL,
            "progress_every_episodes": PROGRESS_INTERVAL,
        },
        "analysis": {
            "independent_unit": "seed, not individual correlated trials",
            "primary": "XOR score and matched controls, with AND/OR positive controls",
            "learn_min_correct_of_48": LEARN_MIN_CORRECT,
            "learning_off_max_correct_of_48": OFF_MAX_CORRECT,
            "random_label_max_correct_of_48": RANDOM_MAX_CORRECT,
            "scope_of_numeric_acceptance": "learn, off and random-label thresholds checked for every seed of every task; strict off/random thresholds retained even if non-XOR class imbalance makes them conservative",
            "abstention": "counts as incorrect; report coverage separately",
            "paired_tests": "XOR learning vs learning-off, zero, yoked and random-label; exact one-sided sign-flip test on 12 seed-level differences in integer correct counts",
            "multiple_comparison": "Holm four primary comparisons",
            "uncertainty": "descriptive paired seed-level 95% t-interval, fixed t(11)=2.20098516; exact sign-flip p-values remain primary",
            "alpha": ALPHA,
            "all_success_requirements": "all numeric thresholds and all four adjusted primary p <= alpha",
            "retain_all_negative_and_invalid": True,
            "no_exclusions_or_seed_replacement": True,
            "engineering_recount": "recompute actions and sparse state chain for all rows, deterministic replay first and last training and holdout row of each arm; same native implementation, not independent science replication",
            "no_posthoc_parameter_tuning": True,
            "stop": "invalid trace/update/log, source change, resource or wall limit; retain partial, no retry/replacement",
        },
    }


def _rng(seed: int, stream: str, index: int = 0) -> Random:
    h = hashlib.sha256(f"{SCHEMA}:{seed}:{stream}:{index}".encode()).digest()
    return Random(int.from_bytes(h, "big"))


def truth(task: Task, a: int, b: int) -> int:
    if a not in (0, 1) or b not in (0, 1):
        raise ValueError("invalid sensory pair")
    if task == "AND":
        return a & b
    if task == "OR":
        return a | b
    if task == "XOR":
        return a ^ b
    raise ValueError("invalid task")


@dataclass(frozen=True)
class TrainingCase:
    epoch: int
    stimulus: NativeStimulus


def training_cases(seed: int) -> tuple[TrainingCase, ...]:
    rows: list[TrainingCase] = []
    for epoch in range(EPOCHS):
        pairs = list(PAIRS)
        _rng(seed, "training-order", epoch).shuffle(pairs)
        rows.extend(
            TrainingCase(
                epoch, NativeStimulus(a, b, (0,) * POPULATION, (0,) * POPULATION)
            )
            for a, b in pairs
        )
    return tuple(rows)


def random_labels(seed: int) -> dict[tuple[int, int], tuple[int, ...]]:
    result: dict[tuple[int, int], tuple[int, ...]] = {}
    for pair_index, pair in enumerate(PAIRS):
        labels = [0] * (EPOCHS // 2) + [1] * (EPOCHS // 2)
        _rng(seed, "random-label-independent-pair", pair_index).shuffle(labels)
        result[pair] = tuple(labels)
    return result


def yoked_rewards(seed: int, reference: tuple[float, ...]) -> tuple[float, ...]:
    if len(reference) != TRAIN_EPISODES or any(
        x not in (-1.0, 0.0, 1.0) for x in reference
    ):
        raise ValueError("invalid learned-arm reward multiset")
    result = list(reference)
    _rng(seed, "yoked-shuffle").shuffle(result)
    return tuple(result)


def holdout_cases(seed: int) -> tuple[NativeStimulus, ...]:
    r = _rng(seed + HOLDOUT_SEED_OFFSET, "holdout")
    result: list[NativeStimulus] = []

    def offsets() -> tuple[int | None, ...]:
        dropped = r.randrange(POPULATION) if r.random() < 0.5 else -1
        return tuple(
            None if i == dropped else r.randrange(3) for i in range(POPULATION)
        )

    for a, b in PAIRS:
        for _ in range(REPEATS):
            result.append(NativeStimulus(a, b, offsets(), offsets()))
    r.shuffle(result)
    return tuple(result)


def reward(label: int, action: int | None) -> float:
    return 0.0 if action is None else (1.0 if action == label else -1.0)


@dataclass(frozen=True)
class ArmScore:
    task: Task
    seed: int
    condition: Condition
    correct: int
    covered: int
    trials: int
    valid: bool

    def __post_init__(self) -> None:
        if (
            self.task not in TASKS
            or self.condition not in CONDITIONS
            or self.seed not in SEEDS
        ):
            raise ValueError("score identity outside frozen protocol")
        if type(self.valid) is not bool or any(
            type(x) is not int for x in (self.correct, self.covered, self.trials)
        ):
            raise ValueError("invalid arm score")
        if not (0 <= self.correct <= self.covered <= self.trials == HOLDOUT_EPISODES):
            raise ValueError("inconsistent score")


def exact_sign_flip(differences: tuple[int, ...]) -> float:
    """One-sided paired randomization distribution, all sign assignments."""
    if len(differences) != len(SEEDS):
        raise ValueError("all predeclared seeds required")
    observed = sum(differences)
    count: int = sum(
        sum(sign * d for sign, d in zip(signs, differences, strict=True)) >= observed
        for signs in itertools.product((-1, 1), repeat=len(differences))
    )
    return count / (1 << len(differences))


def descriptive_interval(differences: tuple[int, ...]) -> list[float]:
    if len(differences) != len(SEEDS):
        raise ValueError("all predeclared seeds required for uncertainty")
    values = [d / HOLDOUT_EPISODES for d in differences]
    mean = statistics.mean(values)
    half = 2.20098516 * statistics.stdev(values) / math.sqrt(len(values))
    return [mean - half, mean + half]


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    adjusted: dict[str, float] = {}
    running = 0.0
    count = len(pvalues)
    for i, (name, p) in enumerate(sorted(pvalues.items(), key=lambda x: (x[1], x[0]))):
        running = max(running, min(1.0, (count - i) * p))
        adjusted[name] = running
    return adjusted


def analyze(scores: list[ArmScore]) -> dict[str, Any]:
    """Fail closed if any frozen arm is missing, invalid or duplicated."""
    expected = {
        (task, seed, condition)
        for task in TASKS
        for seed in SEEDS
        for condition in CONDITIONS
    }
    index = {(s.task, s.seed, s.condition): s for s in scores}
    if (
        len(index) != len(scores)
        or set(index) != expected
        or not all(s.valid for s in scores)
    ):
        raise ValueError("cannot analyze incomplete or invalid frozen arm matrix")
    # Keep strict user-requested bounds on every seed/task, including
    # conservative controls for imbalanced AND/OR. Report them, not hide them.
    failed: list[dict[str, Any]] = []
    for s in scores:
        limit = (
            s.condition == "learn"
            and s.correct < LEARN_MIN_CORRECT
            or s.condition == "learning-off"
            and s.correct > OFF_MAX_CORRECT
            or s.condition == "random-label"
            and s.correct > RANDOM_MAX_CORRECT
        )
        if limit:
            failed.append(
                {
                    "task": s.task,
                    "seed": s.seed,
                    "condition": s.condition,
                    "correct": s.correct,
                }
            )
    differences = {
        condition: tuple(
            index[("XOR", seed, "learn")].correct
            - index[("XOR", seed, condition)].correct
            for seed in SEEDS
        )
        for condition in CONDITIONS[1:]
    }
    raw: dict[str, float] = {
        name: exact_sign_flip(diff) for name, diff in differences.items()
    }
    adjusted = holm(raw)
    comparisons = [
        {
            "condition": name,
            "seed_differences": list(diff),
            "mean_accuracy_difference": sum(diff) / (len(diff) * HOLDOUT_EPISODES),
            "descriptive_95_t_interval": descriptive_interval(diff),
            "p_exact": raw[name],
            "p_holm": adjusted[name],
        }
        for name, diff in differences.items()
    ]
    grouped: list[dict[str, Any]] = []
    for task in TASKS:
        for condition in CONDITIONS:
            selected = [index[(task, seed, condition)] for seed in SEEDS]
            grouped.append(
                {
                    "task": task,
                    "condition": condition,
                    "per_seed": [
                        {
                            "seed": s.seed,
                            "correct": s.correct,
                            "covered": s.covered,
                            "trials": s.trials,
                            "accuracy": s.correct / s.trials,
                            "coverage": s.covered / s.trials,
                        }
                        for s in selected
                    ],
                    "mean_accuracy": sum(s.correct / s.trials for s in selected)
                    / len(selected),
                    "mean_coverage": sum(s.covered / s.trials for s in selected)
                    / len(selected),
                }
            )
    numeric = not failed
    inference = all(p <= ALPHA for p in adjusted.values())
    return {
        "schema": SCHEMA,
        "classification": "LOCAL_DATA_CANDIDATE_REQUIRES_REVIEW",
        "evidence_promoted": False,
        "arms": len(scores),
        "numeric_requirements_met": numeric,
        "primary_inference_requirements_met": inference,
        "all_predeclared_requirements_met": numeric and inference,
        "failed_numeric_conditions": failed,
        "primary_paired_comparisons": comparisons,
        "by_task_condition": grouped,
        "interpretation_limit": "prestructured nonlinear features, scalar reward, transfer to jitter/dropout; no learned topology or general intelligence",
    }
