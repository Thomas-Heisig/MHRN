"""Prospective V11: learn an external gain-control table from scalar native outcomes."""

from __future__ import annotations

import itertools
from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
from random import Random
from typing import Any

from src.playground.native_hidden_coincidence import NativeStimulus
from src.playground.native_hidden_topology import Wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research.d01_partial_topology_calibration_plan import (
    _partial_graph,  # pyright: ignore[reportPrivateUsage]
)

SCHEMA = "MHRN_D01_V11_LEARNED_GAIN"
SEEDS = tuple(range(43501, 43513))
GAINS = (1.0, 4.0 / 3.0, 2.0)
COUNTS = (2, 3, 4)
SPLITS = ("A", "B", "C")
ARMS = ("learned", "blind", "shuffled", "off", "fixed-high", "oracle")
CONTRASTS = ("blind", "shuffled", "off")
TRAIN = 640
PROBES = 288
HOLDOUT = 144
N_EPISODES = len(SEEDS) * (TRAIN + PROBES + len(ARMS) * HOLDOUT)


def rng(seed: int, stream: str, i: int = 0) -> Random:
    return Random(
        int.from_bytes(sha256(f"{SCHEMA}:{seed}:{stream}:{i}".encode()).digest(), "big")
    )


def wiring(seed: int) -> Wiring:
    return _partial_graph(seed, 1)


def offsets(r: Random, count: int) -> tuple[int | None, ...]:
    absent = set(r.sample(range(4), 4 - count))
    return tuple(None if i in absent else r.randrange(3) for i in range(4))


def context(stim: NativeStimulus) -> int:
    left = sum(x is not None for x in stim.offsets_a)
    right = sum(x is not None for x in stim.offsets_b)
    if left != right or left not in COUNTS:
        raise ValueError("outside symmetric observed-count contract")
    return left


def oracle(stim: NativeStimulus) -> float:
    return 4.0 / context(stim)


def training(seed: int) -> tuple[base.TrainingCase, ...]:
    cases: list[base.TrainingCase] = []
    for epoch in range(160):
        pairs = list(base.PAIRS)
        rng(seed, "training-order", epoch).shuffle(pairs)
        for i, (a, b) in enumerate(pairs):
            r = rng(seed, "training-degrade", epoch * 4 + i)
            count = 2 if epoch >= 80 and epoch % 2 == 1 else 3
            sa, sb = (
                ((0,) * 4, (0,) * 4)
                if epoch < 80
                else (offsets(r, count), offsets(r, count))
            )
            cases.append(base.TrainingCase(epoch, NativeStimulus(a, b, sa, sb)))
    return tuple(cases)


@dataclass(frozen=True)
class Probe:
    stimulus: NativeStimulus
    action: int


def unique_stim(
    r: Random, seen: set[NativeStimulus], a: int, b: int, count: int
) -> NativeStimulus:
    for _ in range(10_000):
        z = NativeStimulus(a, b, offsets(r, count), offsets(r, count))
        if z not in seen:
            seen.add(z)
            return z
    raise ValueError("unique schedule exhausted")


def schedule(
    seed: int,
) -> tuple[tuple[Probe, ...], dict[str, tuple[NativeStimulus, ...]]]:
    seen = {case.stimulus for case in training(seed)}
    r = rng(seed, "probes")
    probes = [
        Probe(unique_stim(r, seen, a, b, count), action)
        for count in COUNTS
        for action in range(len(GAINS))
        for a, b in base.PAIRS
        for _ in range(8)
    ]
    rng(seed, "probe-order").shuffle(probes)
    held: dict[str, tuple[NativeStimulus, ...]] = {}
    for split, count in zip(SPLITS, (4, 3, 2), strict=True):
        r = rng(seed, "heldout-" + split)
        rows = [
            unique_stim(r, seen, a, b, count) for a, b in base.PAIRS for _ in range(12)
        ]
        r.shuffle(rows)
        held[split] = tuple(rows)
    return tuple(probes), held


def reward_order(seed: int) -> tuple[int, ...]:
    ids = list(range(PROBES))
    rng(seed, "reward-shuffle").shuffle(ids)
    return tuple(ids)


class GainTable:
    """Only integer counts, sampled actions and post-commit scalar rewards."""

    def __init__(self, blind: bool = False) -> None:
        self.blind = blind
        self.sums = [[0] * 3 for _ in range(3)]
        self.counts = [[0] * 3 for _ in range(3)]

    def _index(self, n: int, action: int) -> int:
        if (
            type(n) is not int
            or n not in COUNTS
            or type(action) is not int
            or action not in range(3)
        ):
            raise ValueError("invalid observed count/action")
        return 0 if self.blind else COUNTS.index(n)

    def update(self, n: int, action: int, reward: int) -> None:
        if type(reward) is not int or reward not in (-1, 1):
            raise ValueError("one scalar post-commit consequence required")
        k = self._index(n, action)
        self.sums[k][action] += reward
        self.counts[k][action] += 1

    def choose(self, n: int) -> int:
        k = self._index(n, 0)
        return max(
            range(3), key=lambda a: Fraction(self.sums[k][a], max(1, self.counts[k][a]))
        )

    def snapshot(self) -> dict[str, Any]:
        return {
            "blind": self.blind,
            "sums": [list(x) for x in self.sums],
            "counts": [list(x) for x in self.counts],
            "choices": [self.choose(n) for n in COUNTS],
        }


def protocol() -> dict[str, Any]:
    hashes: list[dict[str, Any]] = []
    for seed in SEEDS:
        probes, held = schedule(seed)
        hashes.append(
            {
                "seed": seed,
                "wiring": wiring_digest(wiring(seed)),
                "training": base.digest([asdict(x) for x in training(seed)]),
                "probes": base.digest([asdict(x) for x in probes]),
                "holdout": {
                    h: base.digest([asdict(x) for x in held[h]]) for h in SPLITS
                },
                "shuffle": base.digest(reward_order(seed)),
            }
        )
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "prior_v10_recount_sha256": "87de0b5a5312d4b397e4a5c95434468ee2a3ad6cf10c16bec3dc4467d1e57c54",
        "research_questions": ["RQ-LOGIC-001", "RQ-LOGIC-002", "RQ-HOM-001"],
        "seeds": list(SEEDS),
        "arms": list(ARMS),
        "splits": list(SPLITS),
        "actions": list(GAINS),
        "schedule_hashes": hashes,
        "budget": {
            "train": len(SEEDS) * TRAIN,
            "probes": len(SEEDS) * PROBES,
            "holdout": len(SEEDS) * len(ARMS) * HOLDOUT,
            "ticks": N_EPISODES * 15,
            "wall_seconds": 2700,
            "ram_reserve": 4 * 1024**3,
            "disk_reserve": 8 * 1024**3,
        },
        "native": "Stage1 640 fresh V10-style 15-tick native episodes per seed using explicit 4/n and external scalar reward; freeze all learned synaptic weights. Stage2 288 unique balanced observed count x action x truth probes with fixed action assignment, no output exploration or plasticity. Table sees only observed symmetric count, sampled action and post-commit scalar +1/-1. Greedy choice by exact empirical mean, ties lowest action; no formula, label, rail or hidden state visible to policy. All holdout policies use same frozen synaptic state with no exploration or feedback.",
        "controls": "Context-blind uses same probe outcomes, shuffled uses independently permuted same reward multiset offline, off no updates, fixed-high action2, explicit 4/n oracle positive. Each policy receives identical novel holdout inputs; all probe and holdout signatures disjoint from stage1 and each other per seed. No endogenous gain or autonomous learning claim.",
        "primary": "learned and oracle each seed A/B >=44/48 C >=36/48; learn vs blind/shuffled/off paired seed worst-split correct count mean gain >=4, one-sided exact sign-flip p Holm <=.05 all. Fixed-high descriptive. No seed exclusion, no EVID. No learning after probe.",
        "stop": "Any source/QA/receipt mismatch, malformed raw trace, resource violation, or incomplete arms invalidates completion. Preserve all artifacts.",
    }


@dataclass(frozen=True)
class Score:
    seed: int
    arm: str
    split: str
    correct: int
    covered: int
    silent: int
    trials: int = 48

    def __post_init__(self) -> None:
        if (
            self.seed not in SEEDS
            or self.arm not in ARMS
            or self.split not in SPLITS
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= 48 - self.covered
        ):
            raise ValueError("invalid V11 score")


def analyze(scores: list[Score]) -> dict[str, Any]:
    index = {(x.seed, x.arm, x.split): x for x in scores}
    expected = {(s, a, h) for s in SEEDS for a in ARMS for h in SPLITS}
    if set(index) != expected or len(scores) != len(expected):
        raise ValueError("incomplete V11")

    def get(s: int, a: str, h: str) -> int:
        return index[s, a, h].correct

    threshold = all(
        get(s, a, h) >= (36 if h == "C" else 44)
        for s in SEEDS
        for a in ("learned", "oracle")
        for h in SPLITS
    )
    diffs = {
        a: [
            min(get(s, "learned", h) for h in SPLITS)
            - min(get(s, a, h) for h in SPLITS)
            for s in SEEDS
        ]
        for a in CONTRASTS
    }
    pv = {
        a: sum(
            sum(x * y for x, y in zip(sign, d, strict=True)) >= sum(d)
            for sign in itertools.product((-1, 1), repeat=len(d))
        )
        / 2 ** len(d)
        for a, d in diffs.items()
    }
    holm: dict[str, float] = {}
    last = 0.0
    for i, (a, v) in enumerate(sorted(pv.items(), key=lambda x: x[1])):
        last = max(last, min(1.0, v * (len(pv) - i)))
        holm[a] = last
    means = {a: sum(d) / len(d) for a, d in diffs.items()}
    return {
        "scores": [asdict(x) for x in scores],
        "thresholds_met": threshold,
        "paired_differences": diffs,
        "mean_gain": means,
        "holm_p": holm,
        "all_primary_requirements_met": threshold
        and all(v >= 4 for v in means.values())
        and all(v <= 0.05 for v in holm.values()),
        "evidence_promoted": False,
    }
