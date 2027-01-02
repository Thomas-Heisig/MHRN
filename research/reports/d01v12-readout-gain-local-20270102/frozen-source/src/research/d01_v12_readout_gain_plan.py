"""V12 prospective native readout recruitment and reward-tie robustness plan."""

from __future__ import annotations

import itertools
from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
from random import Random
from typing import Any

from src.playground.native_hidden_coincidence import NativeStimulus
from src.playground.native_hidden_topology import wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_v11_learned_gain_plan as v11

SCHEMA = "MHRN_D01_V12_READOUT_GAIN_ROBUSTNESS"
SEEDS = tuple(range(43701, 43713))
CALIBRATIONS = ("balanced", "adaptive")
ARMS = (
    "learned-low",
    "learned-high",
    "blind",
    "shuffled",
    "off",
    "fixed-high",
    "oracle",
)
SPLITS = v11.SPLITS
COUNTS = v11.COUNTS
GAINS = v11.GAINS
PAIRS = tuple(base.PAIRS)
BASELINE = 640
INITIAL_DIAGNOSTIC = 96
EXTRA = 160
DIAGNOSTIC = 48
DIAGNOSTIC_ROUNDS = 5
PROBES = 288
HOLDOUT = 144
N_EPISODES = len(SEEDS) * (
    BASELINE
    + INITIAL_DIAGNOSTIC
    + len(CALIBRATIONS)
    * (EXTRA + DIAGNOSTIC * DIAGNOSTIC_ROUNDS + PROBES + len(ARMS) * HOLDOUT)
)
assert N_EPISODES == 49536


def rng(seed: int, stream: str, i: int = 0) -> Random:
    return Random(
        int.from_bytes(sha256(f"{SCHEMA}:{seed}:{stream}:{i}".encode()).digest(), "big")
    )


def baseline_schedule(seed: int) -> tuple[base.TrainingCase, ...]:
    cases: list[base.TrainingCase] = []
    for epoch in range(160):
        pairs = list(PAIRS)
        rng(seed, "baseline-order", epoch).shuffle(pairs)
        for i, (a, b) in enumerate(pairs):
            r = rng(seed, "baseline-degrade", epoch * 4 + i)
            count = 2 if epoch >= 80 and epoch % 2 == 1 else 3
            sa, sb = (
                ((0,) * 4, (0,) * 4)
                if epoch < 80
                else (v11.offsets(r, count), v11.offsets(r, count))
            )
            cases.append(base.TrainingCase(epoch, NativeStimulus(a, b, sa, sb)))
    return tuple(cases)


@dataclass(frozen=True)
class Schedule:
    initial: tuple[NativeStimulus, ...]
    extra_bank: tuple[tuple[NativeStimulus, ...], ...]
    diagnostics: tuple[tuple[NativeStimulus, ...], ...]
    probes: tuple[v11.Probe, ...]
    holdout: dict[str, tuple[NativeStimulus, ...]]


def context_at(slot: int) -> int:
    if not 0 <= slot < EXTRA:
        raise ValueError("slot out of range")
    return COUNTS[slot % len(COUNTS)]


def schedule(seed: int) -> Schedule:
    seen = {case.stimulus for case in baseline_schedule(seed)}

    def bank(stream: str, reps: int) -> tuple[NativeStimulus, ...]:
        r = rng(seed, stream)
        rows = [
            v11.unique_stim(r, seen, a, b, n)
            for n in COUNTS
            for a, b in PAIRS
            for _ in range(reps)
        ]
        r.shuffle(rows)
        return tuple(rows)

    initial = bank("initial-diagnostic", 8)
    extra = tuple(
        tuple(
            v11.unique_stim(rng(seed, "extra-bank", slot), seen, a, b, context_at(slot))
            for a, b in PAIRS
        )
        for slot in range(EXTRA)
    )
    diagnostics = tuple(bank(f"diagnostic-{i}", 4) for i in range(DIAGNOSTIC_ROUNDS))
    r = rng(seed, "probes")
    probes = [
        v11.Probe(v11.unique_stim(r, seen, a, b, n), action)
        for n in COUNTS
        for action in range(3)
        for a, b in PAIRS
        for _ in range(8)
    ]
    rng(seed, "probe-order").shuffle(probes)
    held: dict[str, tuple[NativeStimulus, ...]] = {}
    for name, n in zip(SPLITS, (4, 3, 2), strict=True):
        r = rng(seed, "holdout-" + name)
        rows = [v11.unique_stim(r, seen, a, b, n) for a, b in PAIRS for _ in range(12)]
        r.shuffle(rows)
        held[name] = tuple(rows)
    return Schedule(initial, extra, diagnostics, tuple(probes), held)


def allocate(
    seed: int,
    arm: str,
    batch: int,
    diagnostic: tuple[int, ...],
    exposures: tuple[int, ...],
) -> tuple[int, ...]:
    """The adaptive selector sees only the latest balanced training diagnostic, prior exposure and fixed seeded ties."""
    if (
        arm not in CALIBRATIONS
        or not 0 <= batch < 20
        or len(diagnostic) != 4
        or len(exposures) != 4
    ):
        raise ValueError("invalid allocation input")
    if (
        any(type(x) is not int or x < 0 for x in (*diagnostic, *exposures))
        or sum(exposures) != batch * 8
    ):
        raise ValueError("invalid training statistics")
    max_per_row = 24 if batch < 4 else 12
    if any(x > max_per_row for x in diagnostic):
        raise ValueError("invalid balanced diagnostic")
    if arm == "balanced":
        labels = [i for i in range(4) for _ in range(2)]
    else:
        priority = list(range(4))
        rng(seed, "allocation-priority", batch).shuffle(priority)
        focus = min(
            range(4), key=lambda i: (diagnostic[i], exposures[i], priority.index(i))
        )
        other = [i for i in priority if i != focus]
        # Two distinct reserved rows; the seeded priority is independent of performance.
        labels = [focus] * 6 + [other[(2 * batch + i) % 3] for i in range(2)]
    rng(seed, "allocation-order", batch).shuffle(labels)
    return tuple(labels)


def shuffle_order(seed: int) -> tuple[int, ...]:
    x = list(range(PROBES))
    rng(seed, "reward-shuffle").shuffle(x)
    return tuple(x)


class GainTable(v11.GainTable):
    def __init__(self, *, high_tie: bool = False, blind: bool = False) -> None:
        super().__init__(blind=blind)
        self.high_tie = high_tie

    def choose(self, n: int) -> int:
        k = self._index(n, 0)  # pyright: ignore[reportPrivateUsage]
        return max(
            range(3),
            key=lambda a: (
                Fraction(self.sums[k][a], max(1, self.counts[k][a])),
                a if self.high_tie else -a,
            ),
        )

    def snapshot(self) -> dict[str, Any]:
        return {**super().snapshot(), "high_tie": self.high_tie}


def protocol() -> dict[str, Any]:
    hashes: list[dict[str, Any]] = []
    for seed in SEEDS:
        bank = schedule(seed)
        hashes.append(
            {
                "seed": seed,
                "wiring": wiring_digest(v11.wiring(seed)),
                "baseline": base.digest([asdict(x) for x in baseline_schedule(seed)]),
                "banks": base.digest(asdict(bank)),
                "shuffle": base.digest(shuffle_order(seed)),
                "context_schedule": [context_at(i) for i in range(EXTRA)],
            }
        )
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "prior_v11_recount_sha256": "f4f32693d7ce5500e73ba572cf4ef95e38bb6346426324ed2360257bf48c95a8",
        "research_questions": ["RQ-LOGIC-001", "RQ-LOGIC-002"],
        "seeds": list(SEEDS),
        "calibrations": list(CALIBRATIONS),
        "arms": list(ARMS),
        "schedule_hashes": hashes,
        "budget": {
            "baseline": 7680,
            "initial_diagnostic": 1152,
            "extra": 3840,
            "diagnostics": 5760,
            "probes": 6912,
            "holdout": 24192,
            "episodes": N_EPISODES,
            "ticks": N_EPISODES * 15,
            "wall_seconds": 2700,
            "ram_reserve": 4 * 1024**3,
            "disk_reserve": 8 * 1024**3,
        },
        "allocation": "Latest balanced training-only diagnostic correct counts, then low cumulative exposure, then seeded rank; 6 focused and 2 distinct reserve rows per batch; balanced 2 per row. Fixed contexts slot mod 3; 5 diagnostics after batches 4,8,12,16,20. Potential extra row bank disjoint from all other inputs. Repeated diagnostics fixed before any data; no holdout access.",
        "gain": "same fixed native state within calibration, same probe rewards; empirical Fraction means with independent low versus high tie rule; external policy only observed count, action, reward; blind high tie, same-reward permutation high tie, off fixed action0, fixed-high action2, explicit oracle. No labels or hidden state in policy.",
        "criteria": "Functional adaptive learned-high and oracle all seeds A/B>=44 C>=36, paired worst-split gain >=4 vs blind/shuffled/off, Holm<=.05; recruitment adaptive oracle vs balanced oracle gain>=2 p<=.05; learned-high vs low each calibration >=1, Holm<=.05; separately reported, no EVID. No seed exclusion.",
        "stop": "Stop on source, schedule, receipt, state, resource, timeout, eligibility or count mismatch; preserve partial.",
    }


@dataclass(frozen=True)
class Score:
    seed: int
    calibration: str
    arm: str
    split: str
    correct: int
    covered: int
    silent: int
    trials: int = 48

    def __post_init__(self) -> None:
        if (
            self.seed not in SEEDS
            or self.calibration not in CALIBRATIONS
            or self.arm not in ARMS
            or self.split not in SPLITS
            or not 0 <= self.correct <= self.covered <= self.trials == 48
            or not 0 <= self.silent <= 48 - self.covered
        ):
            raise ValueError("invalid score")


def _contrast(diffs: dict[str, list[int]]) -> dict[str, Any]:
    p = {
        k: sum(
            sum(u * v for u, v in zip(sign, d, strict=True)) >= sum(d)
            for sign in itertools.product((-1, 1), repeat=len(d))
        )
        / 2 ** len(d)
        for k, d in diffs.items()
    }
    holm: dict[str, float] = {}
    last = 0.0
    for k, value in sorted(p.items(), key=lambda x: x[1]):
        last = max(last, min(1.0, value * (len(p) - len(holm))))
        holm[k] = last
    return {
        "differences": diffs,
        "mean_gain": {k: sum(d) / len(d) for k, d in diffs.items()},
        "holm_p": holm,
    }


def analyze(scores: list[Score]) -> dict[str, Any]:
    idx = {(x.seed, x.calibration, x.arm, x.split): x.correct for x in scores}
    expected = {
        (s, c, a, h) for s in SEEDS for c in CALIBRATIONS for a in ARMS for h in SPLITS
    }
    if set(idx) != expected or len(scores) != len(expected):
        raise ValueError("incomplete V12")

    def worst(s: int, c: str, a: str) -> int:
        return min(idx[s, c, a, h] for h in SPLITS)

    threshold = all(
        idx[s, "adaptive", a, h] >= (36 if h == "C" else 44)
        for s in SEEDS
        for a in ("learned-high", "oracle")
        for h in SPLITS
    )
    functional = _contrast(
        {
            a: [
                worst(s, "adaptive", "learned-high") - worst(s, "adaptive", a)
                for s in SEEDS
            ]
            for a in ("blind", "shuffled", "off")
        }
    )
    rec = _contrast(
        {
            "adaptive-v-balanced": [
                worst(s, "adaptive", "oracle") - worst(s, "balanced", "oracle")
                for s in SEEDS
            ]
        }
    )
    tie = _contrast(
        {
            c: [worst(s, c, "learned-high") - worst(s, c, "learned-low") for s in SEEDS]
            for c in CALIBRATIONS
        }
    )

    def meets(x: dict[str, Any], gain: int) -> bool:
        return all(v >= gain for v in x["mean_gain"].values()) and all(
            v <= 0.05 for v in x["holm_p"].values()
        )

    return {
        "scores": [asdict(x) for x in scores],
        "thresholds_met": threshold,
        "functional_contrasts": functional,
        "recruitment_contrast": rec,
        "tie_contrasts": tie,
        "all_primary_requirements_met": threshold and meets(functional, 4),
        "recruitment_requirements_met": meets(rec, 2),
        "tie_requirements_met": meets(tie, 1),
        "evidence_promoted": False,
    }
