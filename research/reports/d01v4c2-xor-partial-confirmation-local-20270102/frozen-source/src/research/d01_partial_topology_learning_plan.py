"""D01-V4c2: prospective XOR learning with one frozen partial perturbation.

The preceding V4c1 plan fixed this follow-up before its reserved activity
observations. No training can start without independent activity confirmation.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from random import Random
from typing import Any, Literal, cast

from src.playground.native_hidden_coincidence import POPULATION, NativeStimulus
from src.playground.native_hidden_topology import Wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_partial_topology_confirmation_plan as guard
from src.research import d01_readout_recruitment_plan as v4a
from src.research import d01_topology_transfer_plan as v3

SCHEMA = "MHRN_D01_V4C2_NATIVE_XOR_PARTIAL_CONFIRMATION"
SEEDS = guard.SEEDS
VARIANTS = guard.VARIANTS
TASKS: tuple[base.Task, ...] = ("XOR",)
Budget = Literal[160]
BUDGET: Budget = 160
SPLITS = guard.SPLITS
TIE = -1.0
N_ARMS = len(SEEDS) * len(VARIANTS) * len(base.CONDITIONS)
TRAIN_COUNT = N_ARMS * 4 * BUDGET
HOLDOUT_COUNT = N_ARMS * len(SPLITS) * base.HOLDOUT_EPISODES
RAM_RESERVE = v3.RAM_RESERVE
DISK_RESERVE = v3.DISK_RESERVE
WALL_SECONDS = v3.WALL_SECONDS
GUARD_PROTOCOL_SHA = "fff88c67d1c037944bf87c2196d2a95603da1866302c2308feccb536b024f593"
GUARD_COMMIT = "172f03ebc974de68acbf8e62148f111491687b1a"


def validate(seed: object, variant: str) -> None:
    if type(seed) is not int or seed not in SEEDS or variant not in VARIANTS:
        raise ValueError("outside precommitted confirmation matrix")


def wiring(seed: int, variant: str) -> Wiring:
    validate(seed, variant)
    return guard.wiring(seed, variant)


def rng(seed: int, stream: str, index: int = 0, schema: str = base.SCHEMA) -> Random:
    h = hashlib.sha256(f"{schema}:{seed}:{stream}:{index}".encode()).digest()
    return Random(int.from_bytes(h, "big"))


def training_cases(seed: int) -> tuple[base.TrainingCase, ...]:
    validate(seed, "original")
    rows: list[base.TrainingCase] = []
    for epoch in range(BUDGET):
        pairs = list(base.PAIRS)
        rng(seed, "training-order", epoch).shuffle(pairs)
        rows.extend(
            base.TrainingCase(
                epoch, NativeStimulus(a, b, (0,) * POPULATION, (0,) * POPULATION)
            )
            for a, b in pairs
        )
    return tuple(rows)


def random_labels(seed: int) -> dict[tuple[int, int], tuple[int, ...]]:
    validate(seed, "original")
    result: dict[tuple[int, int], tuple[int, ...]] = {}
    for i, pair in enumerate(base.PAIRS):
        labels = [0] * 80 + [1] * 80
        rng(seed, "random-label-independent-pair-160", i, v4a.SCHEMA).shuffle(labels)
        result[pair] = tuple(labels)
    return result


def yoke_permutation(seed: int) -> tuple[int, ...]:
    validate(seed, "original")
    indices = list(range(BUDGET * 4))
    rng(seed, "yoked-shuffle-160", schema=v4a.SCHEMA).shuffle(indices)
    return tuple(indices)


def yoked_rewards(seed: int, reference: tuple[float, ...]) -> tuple[float, ...]:
    if len(reference) != BUDGET * 4 or any(
        x not in (-1.0, 0.0, 1.0) for x in reference
    ):
        raise ValueError("invalid matched reward multiset")
    return tuple(reference[i] for i in yoke_permutation(seed))


def holdout_cases(seed: int, split: v3.Split) -> tuple[NativeStimulus, ...]:
    validate(seed, "original")
    return guard.cases(seed, split)


def protocol() -> dict[str, Any]:
    g = guard.protocol()
    spec = g["prospective_learning_followup"]
    if (
        base.digest(g) != GUARD_PROTOCOL_SHA
        or spec["seeds"] != list(SEEDS)
        or spec["arms"] != N_ARMS
        or spec["training_episodes"] != TRAIN_COUNT
        or spec["holdout_episodes"] != HOLDOUT_COUNT
    ):
        raise ValueError("pre-Guard learning plan differs")
    result = {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "preceding_activity_protocol_sha256": GUARD_PROTOCOL_SHA,
        "preceding_activity_source_commit": GUARD_COMMIT,
        "precommitted_followup": spec,
        "seeds": list(SEEDS),
        "variants": list(VARIANTS),
        "tasks": list(TASKS),
        "conditions": list(base.CONDITIONS),
        "budget": {
            "arms": N_ARMS,
            "train": TRAIN_COUNT,
            "holdout": HOLDOUT_COUNT,
            "ticks": 12 * (TRAIN_COUNT + HOLDOUT_COUNT),
            "wall_seconds": WALL_SECONDS,
            "ram_reserve": RAM_RESERVE,
            "disk_reserve": DISK_RESERVE,
        },
        "training": "V4a 160 epochs native output-only reward, same within-seed original/partial/random training inputs and balanced label controls; separate per-variant matched yoked reward permutations. No target injected before native commitment.",
        "analysis": "partial-1 primary only; exact paired seed sign-flip Holm four; original positive control thresholds separately required, its p-values descriptive; both splits plus fully random and all topology differences descriptive; not a noninferiority or equivalence claim.",
        "seed_schedules": [
            {
                "seed": s,
                "wirings": {variant: wiring(s, variant) for variant in VARIANTS},
                "wiring_sha256": {
                    variant: wiring_digest(wiring(s, variant)) for variant in VARIANTS
                },
                "training": [asdict(x) for x in training_cases(s)],
                "holdouts": {
                    h: [asdict(x) for x in holdout_cases(s, h)] for h in SPLITS
                },
                "labels": [
                    {"pair": list(pair), "values": list(values)}
                    for pair, values in sorted(random_labels(s).items())
                ],
                "yoke_permutation": yoke_permutation(s),
            }
            for s in SEEDS
        ],
        "stop": "Failed independent partial-1 activity guard, missing/invalid rows, changed source, resource or wall limit; preserve originals; no retry or seed replacement.",
        "evidence_promoted": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(result, allow_nan=False)))


@dataclass(frozen=True)
class Score:
    variant: str
    task: base.Task
    seed: int
    condition: base.Condition
    split: v3.Split
    correct: int
    covered: int
    silent: int
    trials: int = 48

    def __post_init__(self) -> None:
        validate(self.seed, self.variant)
        if (
            self.task != "XOR"
            or self.condition not in base.CONDITIONS
            or self.split not in SPLITS
            or any(
                type(x) is not int
                for x in (self.correct, self.covered, self.silent, self.trials)
            )
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= self.trials - self.covered
        ):
            raise ValueError("invalid V4c2 score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    expected = {
        (v, s, c, h)
        for v in VARIANTS
        for s in SEEDS
        for c in base.CONDITIONS
        for h in SPLITS
    }
    index = {(x.variant, x.seed, x.condition, x.split): x for x in scores}
    if len(scores) != N_ARMS * 2 or set(index) != expected:
        raise ValueError("incomplete confirmation score matrix")

    def thresholds(v: str) -> bool:
        return all(
            index[v, s, "learn", "A"].correct >= 44
            and index[v, s, "learning-off", "A"].correct <= 23
            and index[v, s, "random-label", "A"].correct <= 28
            for s in SEEDS
        )

    differences = {
        c: tuple(
            index["partial-1", s, "learn", "A"].correct
            - index["partial-1", s, c, "A"].correct
            for s in SEEDS
        )
        for c in base.CONDITIONS[1:]
    }
    primary = base.holm({c: base.exact_sign_flip(d) for c, d in differences.items()})
    groups = {
        v: {
            h: {
                c: {
                    "correct": sum(index[v, s, c, h].correct for s in SEEDS),
                    "covered": sum(index[v, s, c, h].covered for s in SEEDS),
                    "silent": sum(index[v, s, c, h].silent for s in SEEDS),
                    "trials": 48 * len(SEEDS),
                }
                for c in base.CONDITIONS
            }
            for h in SPLITS
        }
        for v in VARIANTS
    }
    return {
        "schema": SCHEMA,
        "classification": "LOCAL_DATA_CANDIDATE_NOT_EVID",
        "complete_arms": N_ARMS,
        "primary_numeric_thresholds": thresholds("partial-1"),
        "original_positive_control_thresholds": thresholds("original"),
        "primary_holm_p": primary,
        "primary_seed_differences": differences,
        "all_primary_requirements_met": thresholds("partial-1")
        and thresholds("original")
        and all(p <= 0.05 for p in primary.values()),
        "groups": groups,
        "arm_scores": [asdict(x) for x in scores],
        "scope": "Previously selected minimal perturbation (2/128 original hidden edges) only; native output readout with external reward. No full topology randomization, autonomous structure/learning, cognition or external replication claim.",
        "evidence_promoted": False,
    }
