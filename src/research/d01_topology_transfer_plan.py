"""Prospective D01-V3 topology and stimulus-transfer contract, no results."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from random import Random
from typing import Any, Literal, cast

from src.playground.native_hidden_coincidence import NativeStimulus
from src.playground.native_hidden_topology import (
    Wiring,
    degree_matched_wiring,
    original_wiring,
    wiring_digest,
)
from src.research import d01_native_plan as base

SCHEMA = "MHRN_D01_NATIVE_TOPOLOGY_TRANSFER_V3"
SEEDS = tuple(range(41301, 41313))
Scope = Literal["all", "output_only"]
Topology = Literal["original", "degree_matched"]
Split = Literal["A", "B"]
VARIANTS: tuple[tuple[Topology, Scope], ...] = (
    ("original", "output_only"),
    ("original", "all"),
    ("degree_matched", "output_only"),
    ("degree_matched", "all"),
)
SPLITS: tuple[Split, ...] = ("A", "B")
PRIMARY = "original/output_only"
N_ARMS = len(SEEDS) * len(VARIANTS) * len(base.TASKS) * len(base.CONDITIONS)
TRAIN_COUNT = N_ARMS * base.TRAIN_EPISODES
HOLDOUT_COUNT = N_ARMS * len(SPLITS) * base.HOLDOUT_EPISODES
RAM_RESERVE = 4 * 1024**3
DISK_RESERVE = 8 * 1024**3
WALL_SECONDS = 7200


def name(topology: Topology, scope: Scope) -> str:
    if (topology, scope) not in VARIANTS:
        raise ValueError("invalid topology or plasticity scope")
    return f"{topology}/{scope}"


def wiring(topology: Topology, seed: int) -> Wiring:
    if seed not in SEEDS:
        raise ValueError("seed outside prospective plan")
    if topology == "original":
        return original_wiring()
    if topology == "degree_matched":
        return degree_matched_wiring(seed)
    raise ValueError("invalid topology")


def scalar(label: int, action: int | None, tie: float) -> float:
    if tie != -1.0:
        raise ValueError("negative tie reward fixed")
    return tie if action is None else base.reward(label, action)


def holdout_cases(seed: int, split: Split) -> tuple[NativeStimulus, ...]:
    if seed not in SEEDS:
        raise ValueError("seed outside prospective plan")
    if split == "A":
        return base.holdout_cases(seed)
    if split != "B":
        raise ValueError("invalid holdout")
    rng = Random(
        int.from_bytes(
            hashlib.sha256(f"{SCHEMA}:{seed}:strong-holdout".encode()).digest(), "big"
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
    payload = {
        "schema": SCHEMA,
        "status": "PROSPECTIVE_LOCAL_DATA_CANDIDATE",
        "seeds": list(SEEDS),
        "tasks": list(base.TASKS),
        "conditions": list(base.CONDITIONS),
        "variants": [
            {"id": name(t, s), "topology": t, "plasticity": s, "tie_scalar": -1.0}
            for t, s in VARIANTS
        ],
        "primary": PRIMARY,
        "primary_split": "A",
        "scope": "Native CPU, 38 neurons/224 edges, matched sensor outdegree and hidden indegree eight, fixed 96 output edges; target-blind 4096 proposed double-edge swaps; topology is not learned.",
        "training": "320 balanced episodes same D01-V2 algorithm with new seeds and post-commit scalar only; Yoke from matching topology/scope/seed/task learn reward, independent shuffle; random labels balanced within row.",
        "holdout": {
            "A": "exact V2 algorithm with new seeds",
            "B": "independent SHA256 domain; one omitted cell per rail every episode; offsets 0-2; all known Boolean rows; no exploration or learning",
        },
        "primary_acceptance": "Each of 36 learning arms >=44/48, off <=23/48, random <=28/48, four paired XOR exact sign-flips Holm <=.05, all jointly, only original/output-only A.",
        "secondary": "XOR A original/output-only minus degree_matched/output-only one-sided; XOR A degree_matched/all minus degree_matched/output_only two-sided; four XOR B original/output-only learn versus matched controls one-sided; Holm six tests. A/B coverage descriptive. No posthoc selection.",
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
                "seed": s,
                "topologies": [
                    {
                        "kind": t,
                        "wiring": wiring(t, s),
                        "sha256": wiring_digest(wiring(t, s)),
                    }
                    for t in ("original", "degree_matched")
                ],
                "training": [asdict(x) for x in base.training_cases(s)],
                "holdouts": {
                    split: [asdict(x) for x in holdout_cases(s, split)]
                    for split in SPLITS
                },
                "random_labels": [
                    {"pair": list(pair), "labels": list(labels)}
                    for pair, labels in sorted(base.random_labels(s).items())
                ],
            }
            for s in SEEDS
        ],
        "stop": "invalid/missing row, frozen source change, resource cap; preserve partial; never replace seeds or retry in same run",
        "evidence_promoted": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(payload, allow_nan=False)))


@dataclass(frozen=True)
class Score:
    variant: str
    task: base.Task
    seed: int
    condition: base.Condition
    split: Split
    correct: int
    covered: int
    trials: int = 48

    def __post_init__(self) -> None:
        if (
            self.variant not in {name(t, s) for t, s in VARIANTS}
            or self.task not in base.TASKS
            or self.seed not in SEEDS
            or self.condition not in base.CONDITIONS
            or self.split not in SPLITS
            or not 0 <= self.correct <= self.covered <= self.trials == 48
        ):
            raise ValueError("invalid V3 score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    expected = {
        (name(t, p), task, s, c, split)
        for t, p in VARIANTS
        for task in base.TASKS
        for s in SEEDS
        for c in base.CONDITIONS
        for split in SPLITS
    }
    index = {(x.variant, x.task, x.seed, x.condition, x.split): x for x in scores}
    if len(scores) != N_ARMS * 2 or set(index) != expected:
        raise ValueError("every frozen arm and both holdouts must be present")

    def score(v: str, task: base.Task, s: int, c: base.Condition, split: Split) -> int:
        return index[v, task, s, c, split].correct

    primary_thresholds = all(
        score(PRIMARY, task, s, "learn", "A") >= 44
        and score(PRIMARY, task, s, "learning-off", "A") <= 23
        and score(PRIMARY, task, s, "random-label", "A") <= 28
        for task in base.TASKS
        for s in SEEDS
    )

    def contrasts(v: str, cond: base.Condition, split: Split) -> tuple[int, ...]:
        return tuple(
            score(v, "XOR", s, "learn", split) - score(v, "XOR", s, cond, split)
            for s in SEEDS
        )

    primary = base.holm(
        {
            c: base.exact_sign_flip(contrasts(PRIMARY, c, "A"))
            for c in base.CONDITIONS[1:]
        }
    )
    topology = tuple(
        score(PRIMARY, "XOR", s, "learn", "A")
        - score("degree_matched/output_only", "XOR", s, "learn", "A")
        for s in SEEDS
    )
    scope = tuple(
        score("degree_matched/all", "XOR", s, "learn", "A")
        - score("degree_matched/output_only", "XOR", s, "learn", "A")
        for s in SEEDS
    )
    secondary_raw = {
        "original_vs_random": base.exact_sign_flip(topology),
        "random_all_vs_output_two_sided": min(
            1.0,
            2
            * min(
                base.exact_sign_flip(scope),
                base.exact_sign_flip(tuple(-v for v in scope)),
            ),
        ),
    }
    secondary_raw.update(
        {
            "strong_B_" + c: base.exact_sign_flip(contrasts(PRIMARY, c, "B"))
            for c in base.CONDITIONS[1:]
        }
    )
    groups = {
        v: {
            split: {
                task: {
                    c: {
                        "correct": sum(
                            index[v, task, s, c, split].correct for s in SEEDS
                        ),
                        "covered": sum(
                            index[v, task, s, c, split].covered for s in SEEDS
                        ),
                        "trials": 576,
                    }
                    for c in base.CONDITIONS
                }
                for task in base.TASKS
            }
            for split in SPLITS
        }
        for v in (name(t, p) for t, p in VARIANTS)
    }
    return {
        "schema": SCHEMA,
        "classification": "LOCAL_DATA_CANDIDATE_NOT_EVID",
        "complete_arms": N_ARMS,
        "all_primary_requirements_met": primary_thresholds
        and all(p <= 0.05 for p in primary.values()),
        "primary_numeric_thresholds": primary_thresholds,
        "primary_holm_p": primary,
        "secondary_holm_p": base.holm(secondary_raw),
        "secondary_seed_differences": {"topology": topology, "scope": scope},
        "groups": groups,
        "arm_scores": [asdict(x) for x in scores],
        "evidence_promoted": False,
        "scope": "new-seed internal replication, fixed graph; no autonomous topology, CUDA, thinking, or external replication",
    }
