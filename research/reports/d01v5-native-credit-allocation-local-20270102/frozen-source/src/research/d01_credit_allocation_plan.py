"""Prospective V5 native signed eligibility allocation; no experiment results."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from random import Random
from typing import Any

from src.playground.native_hidden_coincidence import POPULATION, NativeStimulus
from src.playground.native_hidden_topology import Wiring, original_wiring
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as v3
from src.research.d01_partial_topology_calibration_plan import (
    _partial_graph,  # pyright: ignore[reportPrivateUsage]
)

SCHEMA = "MHRN_D01_V5_NATIVE_ACTIVITY_CREDIT_V1"
SEEDS = tuple(range(42201, 42213))
VARIANTS = ("original", "partial-1")
ARMS = (
    "native",
    "activity",
    "shuffled",
    "learning-off",
    "zero",
    "random-label",
    "yoked",
)
SPLITS: tuple[v3.Split, ...] = ("A", "B")
N_ARMS = len(SEEDS) * len(VARIANTS) * len(ARMS)
BUDGET = 160
TRAIN = BUDGET * 4
HOLDOUT = 96
GUARD_ARMS = len(SEEDS) * len(VARIANTS)
GUARD_PROBES = GUARD_ARMS * HOLDOUT
TIE = -1.0


def validate(seed: int, variant: str) -> None:
    if type(seed) is not int or seed not in SEEDS or variant not in VARIANTS:
        raise ValueError("unregistered V5 seed/variant")


def wiring(seed: int, variant: str) -> Wiring:
    validate(seed, variant)
    return original_wiring() if variant == "original" else _partial_graph(seed, 1)


def rng(seed: int, stream: str, i: int = 0, schema: str = SCHEMA) -> Random:
    return Random(
        int.from_bytes(sha256(f"{schema}:{seed}:{stream}:{i}".encode()).digest(), "big")
    )


def training(seed: int) -> tuple[base.TrainingCase, ...]:
    validate(seed, "original")
    result: list[base.TrainingCase] = []
    for epoch in range(BUDGET):
        pairs = list(base.PAIRS)
        rng(seed, "training-order", epoch, base.SCHEMA).shuffle(pairs)
        result.extend(
            base.TrainingCase(
                epoch, NativeStimulus(a, b, (0,) * POPULATION, (0,) * POPULATION)
            )
            for a, b in pairs
        )
    return tuple(result)


def heldout(seed: int, split: v3.Split) -> tuple[NativeStimulus, ...]:
    validate(seed, "original")
    if split == "A":
        return base.holdout_cases(seed)
    if split != "B":
        raise ValueError("unregistered split")
    r = Random(
        int.from_bytes(
            sha256(f"{v3.SCHEMA}:{seed}:strong-holdout".encode()).digest(), "big"
        )
    )

    def offsets() -> tuple[int | None, ...]:
        dropped = r.randrange(POPULATION)
        return tuple(
            None if i == dropped else r.randrange(3) for i in range(POPULATION)
        )

    result = [
        NativeStimulus(a, b, offsets(), offsets())
        for a, b in base.PAIRS
        for _ in range(base.REPEATS)
    ]
    r.shuffle(result)
    return tuple(result)


def random_labels(seed: int) -> dict[tuple[int, int], tuple[int, ...]]:
    validate(seed, "original")
    result: dict[tuple[int, int], tuple[int, ...]] = {}
    for i, pair in enumerate(base.PAIRS):
        labels = [0] * 80 + [1] * 80
        rng(seed, "random-label", i).shuffle(labels)
        result[pair] = tuple(labels)
    return result


def yoked(seed: int, rewards: tuple[float, ...]) -> tuple[float, ...]:
    if len(rewards) != TRAIN or any(x not in (-1.0, 0.0, 1.0) for x in rewards):
        raise ValueError("invalid activity reward stream")
    indices = list(range(TRAIN))
    rng(seed, "yoked-activity-reward").shuffle(indices)
    return tuple(rewards[i] for i in indices)


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "prior_v4c2_negative_recount_sha256": "3cfe7a4e15249a292287346990eccd4d5691ac42223817cf53aa1076675e916b",
        "posthoc_diagnostic_sha256": "3da4b16cc45130c7986d374132c326ea560ce38d124254cbbd47b92412647fa9",
        "seeds": list(SEEDS),
        "variants": list(VARIANTS),
        "conditions": list(ARMS),
        "splits": list(SPLITS),
        "task": "XOR",
        "budget": {
            "guard_arms": GUARD_ARMS,
            "guard_probes": GUARD_PROBES,
            "arms": N_ARMS,
            "training_episodes": N_ARMS * TRAIN,
            "holdout_episodes": N_ARMS * HOLDOUT,
            "ticks": 12 * (GUARD_PROBES + N_ARMS * (TRAIN + HOLDOUT)),
            "wall_seconds": 2700,
            "ram_reserve": 4 * 1024**3,
            "disk_reserve": 8 * 1024**3,
        },
        "eligibility": "Original output-only native three-factor learning. After commitment, activity factors from observed hidden counts/max, shuffled same factors among active groups; both attenuated to minimum within-state L1 eligibility mass. No label, output rail, reward or task in allocation. Never amplify; record all factors, native trace, requested and realized L1, clipping and weight chain. Same-state budgets matched, across divergent histories can differ.",
        "raw_trace_contract": "Preserve full native per-neuron voltage, adaptation and external-current arrays for every training/holdout tick in compressed immutable arm records, plus spikes and exact weights/eligibility; guard hidden spikes only. Verify digest over actual arrays. No simulated reconstruction of missing data.",
        "stage_0": "Before any learning: fresh-seed hidden-only original/partial guard on identical A/B input schedules. 8 strata pooled across seeds, max absolute mean spike-count difference <=1, silent fraction difference <=.05, global median difference <=1. Stop before training if fails. No tuning.",
        "controls": "Native unchanged reward; active shuffled attribution; no learning; zero scalar; balanced random labels per row; reward multiset yoked within seed/variant from activity condition. All training cases equal. Inference teacher-free/no exploration/no learning; 48 trials per split. No true labels used before native commitment.",
        "decision": "Partial activity >=44/48 in every seed on both splits; original native positive >=44/48 all seeds/splits. Partial off/zero <=23/48, random/yoked <=28/48 in every seed/split. Four one-sided exact paired seed sign-flip p values against native and shuffled, both splits, Holm <=.05; positive superiority requires all. If controls/candidate fail, retain entire negative result. Do not equate aggregate accuracy with robustness. Separate activity/mass and silent-row endpoints descriptive; no assertion of autonomous or learned topology.",
        "stop": "Source/guard/invalid episode, resource or wall limit; preserve all partial data and do not retry without documented new source freeze. No EVID or human review promotion.",
    }


@dataclass(frozen=True)
class Score:
    variant: str
    seed: int
    arm: str
    split: str
    correct: int
    covered: int
    silent: int
    row11_correct: int
    trials: int = 48

    def __post_init__(self) -> None:
        validate(self.seed, self.variant)
        if (
            self.arm not in ARMS
            or self.split not in SPLITS
            or any(
                type(x) is not int
                for x in (
                    self.correct,
                    self.covered,
                    self.silent,
                    self.row11_correct,
                    self.trials,
                )
            )
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= 48 - self.covered
            or not 0 <= self.row11_correct <= min(12, self.correct)
        ):
            raise ValueError("invalid score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    expected = {
        (v, s, a, h) for v in VARIANTS for s in SEEDS for a in ARMS for h in SPLITS
    }
    idx = {(x.variant, x.seed, x.arm, x.split): x for x in scores}
    if len(scores) != N_ARMS * 2 or set(idx) != expected:
        raise ValueError("incomplete V5 matrix")

    def get(v: str, s: int, a: str, h: str) -> int:
        return idx[v, s, a, h].correct

    threshold = all(
        get("partial-1", s, "activity", h) >= 44
        and get("original", s, "native", h) >= 44
        and get("partial-1", s, "learning-off", h) <= 23
        and get("partial-1", s, "zero", h) <= 23
        and get("partial-1", s, "random-label", h) <= 28
        and get("partial-1", s, "yoked", h) <= 28
        for s in SEEDS
        for h in SPLITS
    )
    differences = {
        f"{a}:{h}": tuple(
            get("partial-1", s, "activity", h) - get("partial-1", s, a, h)
            for s in SEEDS
        )
        for a in ("native", "shuffled")
        for h in SPLITS
    }
    p = base.holm({k: base.exact_sign_flip(d) for k, d in differences.items()})
    return {
        "complete_arms": N_ARMS,
        "scores": [asdict(x) for x in scores],
        "thresholds_met": threshold,
        "paired_differences": differences,
        "holm_p": p,
        "all_primary_requirements_met": threshold
        and all(v <= 0.05 for v in p.values()),
        "evidence_promoted": False,
    }
