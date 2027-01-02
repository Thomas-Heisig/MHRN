"""Prospective D01-V7: severe-dropout exposure with controlled episodic afferent scaling."""

from __future__ import annotations

import itertools
import statistics
from dataclasses import asdict, dataclass
from hashlib import sha256
from random import Random
from typing import Any

from src.homeostasis.synaptic_scaling import SynapticScalingParameters
from src.playground.native_hidden_coincidence import POPULATION, NativeStimulus
from src.playground.native_hidden_topology import Wiring, original_wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research.d01_partial_topology_calibration_plan import (
    _partial_graph,  # pyright: ignore[reportPrivateUsage]
)

SCHEMA = "MHRN_D01_V7_SEVERE_EXPOSURE_AFFERENT_HOMEOSTASIS"
SEEDS = tuple(range(42801, 42813))
MATRIX = (
    ("partial-1", "closed"),
    ("partial-1", "native"),
    ("partial-1", "open-yoked"),
    ("partial-1", "learning-off"),
    ("partial-1", "random-label"),
    ("partial-1", "reward-yoked"),
    ("partial-1", "closed-no-severe"),
    ("partial-1", "native-no-severe"),
    ("original", "native"),
)
SPLITS = ("A", "B", "C")
TRAIN = 640
HOLDOUT = 144
N_ARMS = len(MATRIX) * len(SEEDS)
WINDOW_EPISODES = 8
PARAMS = SynapticScalingParameters(
    target_rate_hz=1000.0 * 2 / 96, window_ticks=96, weight_max=120.0
)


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


def donor(seed: int) -> int:
    return SEEDS[(SEEDS.index(seed) + 1) % len(SEEDS)]


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_LOCAL_DATA_CANDIDATE_NOT_EVID",
        "research_questions": ["RQ-LOGIC-001", "RQ-HOM-001", "RQ-BIO-004"],
        "prior_hom003_recount_sha256": "4fc618b3272f55bec9ebea03ddd969c5132a1df46474738c90a62c067cbd01f9",
        "prior_v6_negative_recount_sha256": "95296359b60f6507209ee3ef4cbc3147bbdc05704f9098a885babd87f64ee0c6",
        "prior_v6_retrospective_diagnostic_sha256": "fb4bcfbc3854ace90eade9ec87432af9579dfc0c8ef709904419c86ef0421c0d",
        "seeds": list(SEEDS),
        "matrix": [list(x) for x in MATRIX],
        "execution_order": "matrix row outer (all closed first), seed inner",
        "splits": list(SPLITS),
        "budget": {
            "arms": N_ARMS,
            "train": N_ARMS * TRAIN,
            "holdout": N_ARMS * HOLDOUT,
            "ticks": 12 * N_ARMS * (TRAIN + HOLDOUT),
            "wall_seconds": 2700,
            "ram_reserve": 4 * 1024**3,
            "disk_reserve": 8 * 1024**3,
        },
        "window": {
            "episodes": WINDOW_EPISODES,
            "parameters": asdict(PARAMS),
            "meaning": "96 simulated ticks across 8 reset episodes, same 4 truth rows twice; target 2 spikes per hidden cell per window derived from its 1 of 4 rail-pair duty cycle, not observed outcomes. Count each actual hidden cell individually. No task labels or output activity in afferent scale factors. Native output feedback first, then afferent scaling, persist both weights at explicit episode boundary. No homeostasis or exploration in holdout.",
        },
        "schedule": "80 clean epochs (all inputs simultaneous), then 80 alternating one-cell/two-cell dropout plus jitter epochs (40 each). Matched no-severe controls instead receive 80 one-cell dropout epochs; same order, budget, seed and output rule. Holdouts A=zero drop jitter, B=one drop jitter, C=two drops jitter, fresh independent per-split schedules. No target injected before native commitment.",
        "reward": "Output-only native reward rate 3.65, +1 for correct committed action, -1 for wrong action or tie, 0 learning-off; reward-yoked uses independently permuted same-seed closed rewards. All training arms use native exploration; holdout has none.",
        "controls": {
            "native": "same task reward output-only, afferents exactly fixed",
            "closed": "actual own hidden per-cell counts, native scaling",
            "open-yoked": "same-index factors replayed from next seed closed arm; no own feedback for afferents",
            "learning-off": "closed afferent regulation, no output reward engine",
            "random-label": "closed regulation, balanced permuted task labels",
            "reward-yoked": "closed regulation, same seed closed reward multiset permuted independently",
            "closed-no-severe": "own hidden feedback, matched training without severe exposure",
            "native-no-severe": "fixed afferents, matched training without severe exposure",
            "original-native": "fixed original-topology positive control under same shift",
        },
        "primary": {
            "per_seed_ABC": "partial closed >=44/48 A,B and >=36/48 C; original/native >=44/48 A,B; partial learning-off <=23 and random-label/reward-yoked <=28 each split",
            "comparisons": "partial closed vs native, vs open-yoked and vs closed-no-severe in C only; paired seed exact one-sided sign-flip Holm <=.05, mean gain >=4 correct /48 for all three",
            "activation": "at least one hidden afferent change in every closed seed; no evidence if manipulation inactive. No general equivalence claim.",
        },
        "seed_schedule_hashes": [
            {
                "seed": s,
                "wiring": {
                    v: wiring_digest(wiring(s, v)) for v in ("original", "partial-1")
                },
                "training": {
                    "severe": base.digest([asdict(x) for x in training(s)]),
                    "no-severe": base.digest([asdict(x) for x in training(s, False)]),
                },
                "holdout": {
                    h: base.digest([asdict(x) for x in heldout(s, h)]) for h in SPLITS
                },
                "labels": base.digest([list(x) for x in random_labels(s).values()]),
                "reward_order": base.digest(reward_order(s)),
                "factor_donor": donor(s),
            }
            for s in SEEDS
        ],
        "stop": "Failed source QA, invalid raw trace, resource limit, no selective exclusion or seed replacement; preserve originals. No automatic EVID or publication.",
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
        raise ValueError("incomplete V7")

    def get(v: str, s: int, a: str, h: str) -> int:
        return ix[v, s, a, h].correct

    threshold = all(
        get("partial-1", s, "closed", h) >= (36 if h == "C" else 44)
        and get("partial-1", s, "learning-off", h) <= 23
        and get("partial-1", s, "random-label", h) <= 28
        and get("partial-1", s, "reward-yoked", h) <= 28
        for s in SEEDS
        for h in SPLITS
    ) and all(get("original", s, "native", h) >= 44 for s in SEEDS for h in ("A", "B"))
    contrasts = {
        a: [
            get("partial-1", s, "closed", "C") - get("partial-1", s, a, "C")
            for s in SEEDS
        ]
        for a in ("native", "open-yoked", "closed-no-severe")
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
    active = all(v > 0 for v in changes.values())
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
        "closed_hidden_changes": changes,
        "manipulation_active_all_closed_seeds": active,
        "all_primary_requirements_met": primary,
        "evidence_promoted": False,
    }
