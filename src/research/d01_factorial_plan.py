"""Prospective D01-V2 fixed factorial contract; no result selection or EVID."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Literal, cast

from src.research import d01_native_plan as base

SCHEMA = "MHRN_D01_NATIVE_FACTORIAL_V2"
SEEDS = tuple(range(41101, 41113))
Scope = Literal["all", "output_only"]
VARIANTS: tuple[tuple[Scope, float], ...] = (
    ("all", 0.0),
    ("all", -1.0),
    ("output_only", 0.0),
    ("output_only", -1.0),
)
PRIMARY = "output_only/tie_penalty"
N_ARMS = len(SEEDS) * len(VARIANTS) * len(base.TASKS) * len(base.CONDITIONS)
TRAIN_COUNT = N_ARMS * base.TRAIN_EPISODES
HOLDOUT_COUNT = N_ARMS * base.HOLDOUT_EPISODES


def name(scope: Scope, tie: float) -> str:
    if (scope, tie) not in VARIANTS:
        raise ValueError("unsupported fixed factorial condition")
    return scope + ("/tie_zero" if tie == 0 else "/tie_penalty")


def scalar(label: int, action: int | None, tie: float) -> float:
    if tie not in (0.0, -1.0):
        raise ValueError("unsupported abstention reward")
    return tie if action is None else base.reward(label, action)


def protocol() -> dict[str, Any]:
    payload = {
        "schema": SCHEMA,
        "status": "PROSPECTIVE_LOCAL_FACTORIAL_DATA_CANDIDATE",
        "prior_d01": "180 arms valid negative 50% coverage, no autonomous task proven. Original frozen run untouched.",
        "seeds": list(SEEDS),
        "tasks": list(base.TASKS),
        "conditions": list(base.CONDITIONS),
        "variants": [
            {"id": name(s, t), "native_scope": s, "tie_scalar": t} for s, t in VARIANTS
        ],
        "architecture": "same D01 38 native CPU cells/224 edges, prestructured symmetric coincidence feature basis; all edges versus explicit 96 output-only native plastic edges with 128 frozen forward-transmitting sensor edges; no hidden label/target prior to native action",
        "feedback": "post-commit scalar; tie zero or negative -1 independent of label. Learn uses actual true outcome, off disabled, zero scalar, yoked independently shuffled within matching variant seed task reward multiset, random-label independently balanced per pair. Same stimuli, initialization, episode count and RNG per seed across factor variants.",
        "primary_candidate": PRIMARY,
        "primary_requirements": "original strict D01 thresholds unchanged: all 3 tasks all 12 seeds learning >=44/48, off <=23/48, random label <=28/48; XOR exact paired seed sign-flip p Holm <=.05 against four matched controls; all required jointly only for primary candidate. Other variants descriptive, no confirmation or winner selection.",
        "factorial_secondary": "XOR learner counts, seedwise mask main contrast (M0+M1-A0-A1); tie main contrast (A1+M1-A0-M0), two one-sided exact paired sign-flip comparisons corrected together Holm. Interaction M1-M0-A1+A0 descriptive. Not substituted for primary success.",
        "trials": {
            "train_per_arm": base.TRAIN_EPISODES,
            "probe_per_arm": base.HOLDOUT_EPISODES,
            "abstention": "wrong in primary; coverage reported separately",
            "novelty": "jitter/dropout variants of known Boolean rows, not unseen rows",
            "resource": {
                "wall_seconds": 21600,
                "ram_reserve": base.MIN_FREE_RAM_BYTES,
                "disk_reserve": base.MIN_FREE_DISK_BYTES,
            },
            "arms": N_ARMS,
            "train": TRAIN_COUNT,
            "holdout": HOLDOUT_COUNT,
            "ticks": (TRAIN_COUNT + HOLDOUT_COUNT) * 12,
        },
        "seed_schedules": [
            {
                "seed": s,
                "training": [asdict(x) for x in base.training_cases(s)],
                "holdout": [asdict(x) for x in base.holdout_cases(s)],
                "random_labels": [
                    {"pair": list(pair), "labels": list(labels)}
                    for pair, labels in sorted(base.random_labels(s).items())
                ],
            }
            for s in SEEDS
        ],
        "stop": "invalid data, scope or source mismatch, resource limit; preserve all partial and no seed replacement; one-use freeze",
        "evidence_promoted": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(payload, allow_nan=False)))


@dataclass(frozen=True)
class Score:
    variant: str
    task: base.Task
    seed: int
    condition: base.Condition
    correct: int
    covered: int
    trials: int = 48

    def __post_init__(self) -> None:
        if (
            self.variant not in {name(s, t) for s, t in VARIANTS}
            or self.task not in base.TASKS
            or self.seed not in SEEDS
            or self.condition not in base.CONDITIONS
            or not 0 <= self.correct <= self.covered <= self.trials == 48
        ):
            raise ValueError("invalid factorial score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    expected = {
        (name(s, t), task, seed, condition)
        for s, t in VARIANTS
        for task in base.TASKS
        for seed in SEEDS
        for condition in base.CONDITIONS
    }
    index = {(x.variant, x.task, x.seed, x.condition): x for x in scores}
    if len(scores) != N_ARMS or set(index) != expected:
        raise ValueError("factorial requires every planned arm")
    groups = {}
    flags = {}
    rawp: dict[str, float] = {}
    for scope, tie in VARIANTS:
        v = name(scope, tie)
        learner = [index[v, task, s, "learn"] for task in base.TASKS for s in SEEDS]
        off = [index[v, task, s, "learning-off"] for task in base.TASKS for s in SEEDS]
        random = [
            index[v, task, s, "random-label"] for task in base.TASKS for s in SEEDS
        ]
        flags[v] = (
            all(x.correct >= 44 for x in learner)
            and all(x.correct <= 23 for x in off)
            and all(x.correct <= 28 for x in random)
        )
        groups[v] = {
            task: {
                cond: {
                    "correct": sum(index[v, task, s, cond].correct for s in SEEDS),
                    "covered": sum(index[v, task, s, cond].covered for s in SEEDS),
                    "trials": 576,
                }
                for cond in base.CONDITIONS
            }
            for task in base.TASKS
        }
    for c in base.CONDITIONS[1:]:
        rawp[c] = base.exact_sign_flip(
            tuple(
                index[PRIMARY, "XOR", s, "learn"].correct
                - index[PRIMARY, "XOR", s, c].correct
                for s in SEEDS
            )
        )
    adj = base.holm(rawp)
    contrasts: dict[str, list[int]] = {"mask": [], "tie": [], "interaction": []}
    for s in SEEDS:
        a0, a1, m0, m1 = [
            index[name(scope, t), "XOR", s, "learn"].correct for scope, t in VARIANTS
        ]
        contrasts["mask"].append(m0 + m1 - a0 - a1)
        contrasts["tie"].append(a1 + m1 - a0 - m0)
        contrasts["interaction"].append(m1 - m0 - a1 + a0)
    secondary = base.holm(
        {k: base.exact_sign_flip(tuple(contrasts[k])) for k in ("mask", "tie")}
    )
    return {
        "classification": "LOCAL_FACTORIAL_DATA_CANDIDATE_REQUIRES_REVIEW",
        "all_primary_requirements_met": flags[PRIMARY]
        and all(x <= 0.05 for x in adj.values()),
        "primary_candidate": PRIMARY,
        "numeric_flags_by_variant": flags,
        "primary_holm_p": adj,
        "descriptive_by_variant": groups,
        "secondary_holm_p": secondary,
        "paired_contrasts": contrasts,
        "arm_scores": [asdict(x) for x in scores],
        "scope": "fixed prestructured native CPU feature basis; no autonomous topology, no CUDA learning, no EVID promotion",
        "evidence_promoted": False,
    }
