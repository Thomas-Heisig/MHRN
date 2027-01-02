"""Prospective D01-V4a training-budget contract, no outcomes.

Keep V3 native original topology and output-only plasticity. The short and
long learning schedules have an exact common prefix; never select a budget
using the resulting scores.
"""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from random import Random
from typing import Any, Literal, cast

from src.playground.native_hidden_coincidence import POPULATION, NativeStimulus
from src.playground.native_hidden_topology import original_wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as v3

SCHEMA = "MHRN_D01_NATIVE_READOUT_RECRUITMENT_V4A"
SEEDS = tuple(range(41401, 41413))
Budget = Literal[80, 160]
BUDGETS: tuple[Budget, ...] = (80, 160)
SPLITS = v3.SPLITS
TIE = -1.0
N_ARMS = len(SEEDS) * len(base.TASKS) * len(base.CONDITIONS) * len(BUDGETS)
TRAIN_COUNT = len(SEEDS) * len(base.TASKS) * len(base.CONDITIONS) * 4 * sum(BUDGETS)
HOLDOUT_COUNT = N_ARMS * len(SPLITS) * base.HOLDOUT_EPISODES
RAM_RESERVE = v3.RAM_RESERVE
DISK_RESERVE = v3.DISK_RESERVE
WALL_SECONDS = v3.WALL_SECONDS


def validate(seed: object, budget: object) -> None:
    if (
        type(seed) is not int
        or seed not in SEEDS
        or type(budget) is not int
        or budget not in BUDGETS
    ):
        raise ValueError("outside V4a seed or budget")


def _rng(seed: int, stream: str, index: int = 0, schema: str = base.SCHEMA) -> Random:
    h = hashlib.sha256(f"{schema}:{seed}:{stream}:{index}".encode()).digest()
    return Random(int.from_bytes(h, "big"))


def training_cases(seed: int, budget: Budget) -> tuple[base.TrainingCase, ...]:
    validate(seed, budget)
    rows: list[base.TrainingCase] = []
    for epoch in range(budget):
        pairs = list(base.PAIRS)
        _rng(seed, "training-order", epoch).shuffle(pairs)
        rows.extend(
            base.TrainingCase(
                epoch,
                NativeStimulus(a, b, (0,) * POPULATION, (0,) * POPULATION),
            )
            for a, b in pairs
        )
    return tuple(rows)


def random_labels(seed: int, budget: Budget) -> dict[tuple[int, int], tuple[int, ...]]:
    validate(seed, budget)
    if budget == 80:
        return base.random_labels(seed)
    result: dict[tuple[int, int], tuple[int, ...]] = {}
    for pair_index, pair in enumerate(base.PAIRS):
        labels = [0] * (budget // 2) + [1] * (budget // 2)
        _rng(seed, "random-label-independent-pair-160", pair_index, SCHEMA).shuffle(
            labels
        )
        result[pair] = tuple(labels)
    return result


def yoke_permutation(seed: int, budget: Budget) -> tuple[int, ...]:
    validate(seed, budget)
    indices = list(range(budget * 4))
    rng = (
        _rng(seed, "yoked-shuffle")
        if budget == 80
        else _rng(seed, "yoked-shuffle-160", schema=SCHEMA)
    )
    rng.shuffle(indices)
    return tuple(indices)


def yoked_rewards(
    seed: int, budget: Budget, reference: tuple[float, ...]
) -> tuple[float, ...]:
    if len(reference) != budget * 4 or any(
        x not in (-1.0, 0.0, 1.0) for x in reference
    ):
        raise ValueError("invalid matched reward multiset")
    return tuple(reference[i] for i in yoke_permutation(seed, budget))


def holdout_cases(seed: int, split: v3.Split) -> tuple[NativeStimulus, ...]:
    validate(seed, 80)
    if split == "A":
        return base.holdout_cases(seed)
    if split != "B":
        raise ValueError("invalid split")
    rng = Random(
        int.from_bytes(
            hashlib.sha256(f"{v3.SCHEMA}:{seed}:strong-holdout".encode()).digest(),
            "big",
        )
    )
    rows: list[NativeStimulus] = []

    def offsets() -> tuple[int | None, ...]:
        dropped = rng.randrange(4)
        return tuple(None if i == dropped else rng.randrange(3) for i in range(4))

    for a, b in base.PAIRS:
        for _ in range(base.REPEATS):
            rows.append(NativeStimulus(a, b, offsets(), offsets()))
    rng.shuffle(rows)
    return tuple(rows)


def protocol() -> dict[str, Any]:
    import json

    graph = original_wiring()
    value = {
        "schema": SCHEMA,
        "status": "PROSPECTIVE_LOCAL_DATA_CANDIDATE",
        "seeds": list(SEEDS),
        "budgets": list(BUDGETS),
        "tasks": list(base.TASKS),
        "conditions": list(base.CONDITIONS),
        "topology": "original",
        "scope": "output_only",
        "hidden_wiring": graph,
        "wiring_sha256": wiring_digest(graph),
        "tie_scalar": TIE,
        "training": "Exact V3 stimulation/order/exploration/circuit/native reward settings; short and long schedules paired for first 80 epochs, separately balanced random labels and dose-matched yoke per budget. Learn/off/zero require exact raw-row SHA256 prefix equality, random/yoke only stimulus prefix. No adaptive stopping or selection.",
        "holdout": "A/B exact V3 algorithms with new seeds and identical for both budgets; no learning, reward or exploration; known truth rows, novel timings and cell omissions.",
        "primary": "160 epochs, split A: for every 12 seeds and 3 tasks learn >=44/48, learning-off <=23/48, random-label <=28/48; four paired XOR learn-control one-sided exact seed sign-flips Holm .05; all jointly.",
        "secondary": "AND learn only: A output-zero count short minus long, and B correct count long minus short; two one-sided paired exact sign-flips Holm .05. All other results descriptive. Silence requires both native output counts zero, not just abstention.",
        "budget": {
            "arms": N_ARMS,
            "train": TRAIN_COUNT,
            "holdout": HOLDOUT_COUNT,
            "ticks": 12 * (TRAIN_COUNT + HOLDOUT_COUNT),
            "wall_seconds": WALL_SECONDS,
            "ram_reserve": RAM_RESERVE,
            "disk_reserve": DISK_RESERVE,
        },
        "seed_schedules": [
            {
                "seed": seed,
                "training_160": [asdict(x) for x in training_cases(seed, 160)],
                "training_80_prefix_count": 320,
                "holdouts": {
                    split: [asdict(x) for x in holdout_cases(seed, split)]
                    for split in SPLITS
                },
                "by_budget": [
                    {
                        "budget": budget,
                        "labels": [
                            {"pair": list(pair), "labels": list(labels)}
                            for pair, labels in sorted(
                                random_labels(seed, budget).items()
                            )
                        ],
                        "yoke_permutation": yoke_permutation(seed, budget),
                    }
                    for budget in BUDGETS
                ],
            }
            for seed in SEEDS
        ],
        "preflight": {
            "seeds": [61401, 61402],
            "ticks": 12,
            "injection_tick": 0,
            "positive_current": 400.0,
            "conditions": ["no-input", "rail-0", "rail-1"],
            "requirement": "No output in no-input, strictly positive spike count only in injected output rail; weights unchanged. Separate unscored engineering checks, never tune on held-out scores.",
        },
        "stop": "Invalid/missing row, frozen source change, resource cap or wall time, preserve partial; no replacement/retry in same run.",
        "evidence_promoted": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(value, allow_nan=False)))


@dataclass(frozen=True)
class Score:
    budget: Budget
    task: base.Task
    seed: int
    condition: base.Condition
    split: v3.Split
    correct: int
    covered: int
    silent: int
    trials: int = 48

    def __post_init__(self) -> None:
        validate(self.seed, self.budget)
        if (
            self.task not in base.TASKS
            or self.condition not in base.CONDITIONS
            or self.split not in SPLITS
            or any(
                type(x) is not int
                for x in (self.correct, self.covered, self.silent, self.trials)
            )
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= self.trials - self.covered
        ):
            raise ValueError("invalid V4a score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    expected = {
        (b, t, s, c, h)
        for b in BUDGETS
        for t in base.TASKS
        for s in SEEDS
        for c in base.CONDITIONS
        for h in SPLITS
    }
    index = {(x.budget, x.task, x.seed, x.condition, x.split): x for x in scores}
    if len(scores) != N_ARMS * 2 or set(index) != expected:
        raise ValueError("every frozen arm and both holdouts must be present")
    primary_thresholds = all(
        index[160, t, s, "learn", "A"].correct >= 44
        and index[160, t, s, "learning-off", "A"].correct <= 23
        and index[160, t, s, "random-label", "A"].correct <= 28
        for t in base.TASKS
        for s in SEEDS
    )
    primary_differences = {
        c: tuple(
            index[160, "XOR", s, "learn", "A"].correct
            - index[160, "XOR", s, c, "A"].correct
            for s in SEEDS
        )
        for c in base.CONDITIONS[1:]
    }
    primary = base.holm(
        {c: base.exact_sign_flip(d) for c, d in primary_differences.items()}
    )
    secondary_differences = {
        "AND_A_silence_reduction": tuple(
            index[80, "AND", s, "learn", "A"].silent
            - index[160, "AND", s, "learn", "A"].silent
            for s in SEEDS
        ),
        "AND_B_correct_gain": tuple(
            index[160, "AND", s, "learn", "B"].correct
            - index[80, "AND", s, "learn", "B"].correct
            for s in SEEDS
        ),
    }
    secondary = base.holm(
        {c: base.exact_sign_flip(d) for c, d in secondary_differences.items()}
    )
    groups = {
        str(b): {
            h: {
                t: {
                    c: {
                        "correct": sum(index[b, t, s, c, h].correct for s in SEEDS),
                        "covered": sum(index[b, t, s, c, h].covered for s in SEEDS),
                        "silent": sum(index[b, t, s, c, h].silent for s in SEEDS),
                        "trials": 576,
                    }
                    for c in base.CONDITIONS
                }
                for t in base.TASKS
            }
            for h in SPLITS
        }
        for b in BUDGETS
    }
    return {
        "schema": SCHEMA,
        "classification": "LOCAL_DATA_CANDIDATE_NOT_EVID",
        "complete_arms": N_ARMS,
        "primary_numeric_thresholds": primary_thresholds,
        "all_primary_requirements_met": primary_thresholds
        and all(p <= 0.05 for p in primary.values()),
        "primary_holm_p": primary,
        "primary_seed_differences": primary_differences,
        "secondary_holm_p": secondary,
        "secondary_seed_differences": secondary_differences,
        "groups": groups,
        "arm_scores": [asdict(x) for x in scores],
        "evidence_promoted": False,
        "scope": "Fixed original topology, native reward readout recruitment, new-seed internal replication; no autonomous topology, CUDA, thinking or external replication.",
    }
