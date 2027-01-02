"""Prospective D01-V10: continuous native future-event normalization, after V9 partial result."""

from __future__ import annotations

import itertools
import statistics
from dataclasses import asdict, dataclass
from hashlib import sha256
from random import Random
from typing import Any

from src.playground.native_hidden_coincidence import POPULATION, NativeStimulus
from src.playground.native_hidden_topology import Wiring, original_wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research.d01_partial_topology_calibration_plan import (
    _partial_graph,  # pyright: ignore[reportPrivateUsage]
)

SCHEMA = "MHRN_D01_V10_NATIVE_EVENT_GAIN"
SEEDS = tuple(range(43301, 43313))
MATRIX = (
    ("partial-1", "matched"),
    ("partial-1", "native"),
    ("partial-1", "fixed-high"),
    ("partial-1", "shuffled-dose"),
    ("partial-1", "learning-off"),
    ("partial-1", "random-label"),
    ("partial-1", "reward-yoked"),
    ("original", "native"),
)
SPLITS = ("A", "B", "C")
TRAIN = 640
HOLDOUT = 144
N_ARMS = len(MATRIX) * len(SEEDS)


def rng(seed: int, stream: str, i: int = 0) -> Random:
    return Random(
        int.from_bytes(sha256(f"{SCHEMA}:{seed}:{stream}:{i}".encode()).digest(), "big")
    )


def wiring(seed: int, variant: str) -> Wiring:
    if seed not in SEEDS or variant not in ("original", "partial-1"):
        raise ValueError("unregistered seed/topology")
    return original_wiring() if variant == "original" else _partial_graph(seed, 1)


def offsets(r: Random, drops: int) -> tuple[int | None, ...]:
    missing = set(r.sample(range(POPULATION), drops))
    return tuple(None if i in missing else r.randrange(3) for i in range(POPULATION))


def training(seed: int, severe: bool = True) -> tuple[base.TrainingCase, ...]:
    if seed not in SEEDS:
        raise ValueError("unregistered seed")
    cases: list[base.TrainingCase] = []
    for epoch in range(160):
        pairs = list(base.PAIRS)
        rng(seed, "training-order", epoch).shuffle(pairs)
        for i, (a, b) in enumerate(pairs):
            r = rng(seed, "training-degrade", epoch * 4 + i)
            drops = 2 if severe and epoch >= 80 and epoch % 2 == 1 else 1
            sa, sb = (
                ((0,) * POPULATION, (0,) * POPULATION)
                if epoch < 80
                else (offsets(r, drops), offsets(r, drops))
            )
            cases.append(base.TrainingCase(epoch, NativeStimulus(a, b, sa, sb)))
    return tuple(cases)


def heldout(seed: int, split: str) -> tuple[NativeStimulus, ...]:
    if seed not in SEEDS or split not in SPLITS:
        raise ValueError("unregistered holdout")
    r = rng(seed, "holdout-" + split)
    drop = {"A": 0, "B": 1, "C": 2}[split]
    result = [
        NativeStimulus(a, b, offsets(r, drop), offsets(r, drop))
        for a, b in base.PAIRS
        for _ in range(12)
    ]
    r.shuffle(result)
    return tuple(result)


def random_labels(seed: int) -> dict[tuple[int, int], tuple[int, ...]]:
    result: dict[tuple[int, int], tuple[int, ...]] = {}
    for i, pair in enumerate(base.PAIRS):
        labels = [0] * 80 + [1] * 80
        rng(seed, "random-label", i).shuffle(labels)
        result[pair] = tuple(labels)
    return result


def reward_order(seed: int) -> list[int]:
    indices = list(range(TRAIN))
    rng(seed, "reward-yoke").shuffle(indices)
    return indices


def availability(stimulus: NativeStimulus) -> float:
    # Scorer accepts only the native observed/reconstructed stimulus; never a label.
    n_a = sum(x is not None for x in stimulus.offsets_a)
    n_b = sum(x is not None for x in stimulus.offsets_b)
    if n_a != n_b or n_a not in (2, 3, 4):
        raise ValueError("outside symmetric observed spike-count protocol")
    return 4.0 / n_a


def shuffled_gains(seed: int, phase: str) -> tuple[float, ...]:
    if phase == "train":
        values = [availability(c.stimulus) for c in training(seed)]
    elif phase == "holdout":
        values = [availability(st) for h in SPLITS for st in heldout(seed, h)]
    else:
        raise ValueError("phase")
    rng(seed, "shuffled-gain-" + phase).shuffle(values)
    return tuple(values)


def gain(arm: str, stimulus: NativeStimulus, dose: float) -> float:
    if arm not in {a for _, a in MATRIX}:
        raise ValueError("arm")
    if arm == "native":
        return 1.0
    if arm == "fixed-high":
        return 2.0
    if arm == "shuffled-dose":
        if dose not in (1.0, 4.0 / 3.0, 2.0):
            raise ValueError("unregistered shuffled dose")
        return dose
    return availability(stimulus)


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "research_questions": ["RQ-LOGIC-001", "RQ-LOGIC-002", "RQ-HOM-001"],
        "prior_v9_recount_sha256": "ddd1462b9174f5c49445935c2f518fef73174df8cfd4ff33adf91cea7f18476c",
        "prior_v9_retrospective_sha256": "72bdbcdb0b8257d96fdb0485a2ab559866308832033935a77014e110237c1392",
        "seeds": list(SEEDS),
        "matrix": [list(x) for x in MATRIX],
        "execution_order": "matrix outer, seed inner",
        "splits": list(SPLITS),
        "budget": {
            "arms": N_ARMS,
            "train": N_ARMS * TRAIN,
            "holdout": N_ARMS * HOLDOUT,
            "ticks": 15 * N_ARMS * (TRAIN + HOLDOUT),
            "wall_seconds": 2700,
            "ram_reserve": 4 * 1024**3,
            "disk_reserve": 8 * 1024**3,
        },
        "schedule": "80 clean epochs then 80 alternating one/two-cell dropout and jitter, heldout A/B/C 0/1/2 dropout, balanced truth rows. Exactly V7 schedule definition with fresh seeds. No target before commitment.",
        "intervention": "One continuous native network episode, 15 ticks. All input-to-hidden edges have delay 4, output edges delay 1. No sensory delivery before tick4. After native ticks0-2, an explicit experimental gate reconstructs actual sensor spike rails/counts solely from IDs; at tick3 it validates all pending future afferent events against observed source spikes and topology, then multiplies only their weights by gain 4/n, leaving event IDs, order, multiplicities, delivery times, synapse weights and native queue accounting unchanged. No acquisition copy, network replay, reset mid-episode, original mask, hidden/output or task labels accessible to gain. Reject ambiguous, duplicated, asymmetric or out-of-range sensor events. Every arm has same delay and control gate; exploration tick9, reward after tick14. Explicit algorithm, not autonomously learned normalization.",
        "reward": "Native output-only reward rate 3.65, +1 correct unique action, -1 wrong or tie, zero learning-off; reward-yoked independently permuted same-seed matched reward multiset. No exploration or reward on holdout.",
        "controls": {
            "matched": "observed-spike-count transient gain",
            "native": "gain1 fixed",
            "fixed-high": "gain2 fixed",
            "shuffled-dose": "same gain multiset per train/holdout independently shuffled across all severity rows, independent of current recorded spikes and truth row",
            "learning-off": "observed gain zero learning",
            "random-label": "observed gain balanced permuted labels",
            "reward-yoked": "observed gain time-shuffled matched reward",
            "original-native": "original topology gain1 fixed",
        },
        "primary": {
            "per_seed_ABC": "matched >=44/48 A,B and >=36/48 C; original/native >=44/48 A,B; learning-off <=23 and random-label/reward-yoked <=28 each split",
            "comparisons": "paired seed worst-split correct count, matched vs native, fixed-high and shuffled-dose: mean gain >=4/48 and Holm one-sided sign-flip p<=.05 in ALL contrasts",
            "activation": "every gate transaction matches actual prior native spikes, 4-tick future delivery identity and base weights exactly; all matched seeds use gain1,4/3,2; persistent afferents unchanged",
        },
        "seed_schedule_hashes": [
            {
                "seed": s,
                "wiring": {
                    v: wiring_digest(wiring(s, v)) for v in ("original", "partial-1")
                },
                "training": base.digest([asdict(x) for x in training(s)]),
                "holdout": {
                    h: base.digest([asdict(x) for x in heldout(s, h)]) for h in SPLITS
                },
                "labels": base.digest([list(x) for x in random_labels(s).values()]),
                "reward_order": base.digest(reward_order(s)),
                "shuffled_gains": {
                    phase: base.digest(shuffled_gains(s, phase))
                    for phase in ("train", "holdout")
                },
            }
            for s in SEEDS
        ],
        "stop": "Failed source QA, invalid raw trace, resource cap, no selective exclusions or seed replacements. No automatic EVID, release or change to V9.",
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
    trials: int = 48

    def __post_init__(self) -> None:
        if (
            (self.variant, self.arm) not in MATRIX
            or self.seed not in SEEDS
            or self.split not in SPLITS
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= self.trials - self.covered
        ):
            raise ValueError("invalid score")


def analyze(scores: list[Score], changes: dict[int, int]) -> dict[str, Any]:
    ix = {(x.variant, x.seed, x.arm, x.split): x for x in scores}
    expected = {(v, s, a, h) for v, a in MATRIX for s in SEEDS for h in SPLITS}
    if len(scores) != N_ARMS * 3 or set(ix) != expected or set(changes) != set(SEEDS):
        raise ValueError("incomplete V10")

    def get(v: str, s: int, a: str, h: str) -> int:
        return ix[v, s, a, h].correct

    threshold = all(
        get("partial-1", s, "matched", h) >= (36 if h == "C" else 44)
        and get("partial-1", s, "learning-off", h) <= 23
        and get("partial-1", s, "random-label", h) <= 28
        and get("partial-1", s, "reward-yoked", h) <= 28
        for s in SEEDS
        for h in SPLITS
    ) and all(get("original", s, "native", h) >= 44 for s in SEEDS for h in ("A", "B"))
    contrasts = {
        a: [
            min(get("partial-1", s, "matched", h) for h in SPLITS)
            - min(get("partial-1", s, a, h) for h in SPLITS)
            for s in SEEDS
        ]
        for a in ("native", "fixed-high", "shuffled-dose")
    }
    pv = {
        a: sum(
            sum(x * y for x, y in zip(sign, d, strict=True)) >= sum(d)
            for sign in itertools.product((-1, 1), repeat=len(d))
        )
        / 2 ** len(d)
        for a, d in contrasts.items()
    }
    holm: dict[str, float] = {}
    last = 0.0
    for i, (a, v) in enumerate(sorted(pv.items(), key=lambda x: x[1])):
        last = max(last, min(1.0, v * (len(pv) - i)))
        holm[a] = last
    gain = {a: statistics.mean(d) for a, d in contrasts.items()}
    active = all(v == 320 for v in changes.values())
    primary = (
        threshold
        and active
        and all(x >= 4 for x in gain.values())
        and all(x <= 0.05 for x in holm.values())
    )
    return {
        "scores": [asdict(x) for x in scores],
        "thresholds_met": threshold,
        "paired_differences": contrasts,
        "holm_p": holm,
        "mean_gain": gain,
        "matched_gain_changes": changes,
        "manipulation_active_all_matched_seeds": active,
        "all_primary_requirements_met": primary,
        "evidence_promoted": False,
    }
