"""V4c1: independent label-blind hidden-activity confirmation, separate from learning.

No output, target, task or reward score participates in the activity guard.
Only the previously reserved 12 confirmation seeds. Partial-1 is the sole candidate, fixed before any confirmation observations.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from random import Random
from statistics import median
from typing import Any, cast

from src.playground.native_hidden_coincidence import (
    HiddenPolicyState,
    NativeStimulus,
    initialize,
)
from src.playground.native_hidden_topology import (
    Wiring,
    degree_matched_wiring,
    original_wiring,
    wiring_digest,
)
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as v3
from src.research.d01_partial_topology_calibration_plan import (
    _partial_graph,  # pyright: ignore[reportPrivateUsage]  # exact frozen algorithm
)

SCHEMA = "MHRN_D01_V4C1_PARTIAL_TOPOLOGY_ACTIVITY_CONFIRMATION"
SEEDS = tuple(range(41801, 41813))
VARIANTS = ("original", "partial-1", "random-100")
CALIBRATION_RECOUNT_SHA = (
    "d11c559c4b8c72bbc7bb94d8ffc584b99099bb42401b4d7ed8ca67c09a91146f"
)
CALIBRATION_FREEZE_SHA = (
    "1b7e8f0bc4ab9c030a3636e1b8df0bcd9d6e412ad8b39de7cbe9b30ce8fb43ca"
)
SPLITS: tuple[v3.Split, ...] = ("A", "B")
N_ARMS = len(SEEDS) * len(VARIANTS)
N_PROBES = N_ARMS * len(SPLITS) * base.HOLDOUT_EPISODES
RAM_RESERVE = 4 * 1024**3
DISK_RESERVE = 8 * 1024**3
WALL_SECONDS = 1800


def check_seed(seed: object) -> None:
    if type(seed) is not int or seed not in SEEDS:
        raise ValueError("outside reserved confirmation seeds")


def wiring(seed: int, variant: str) -> Wiring:
    check_seed(seed)
    if variant == "original":
        return original_wiring()
    if variant == "partial-1":
        return _partial_graph(seed, 1)
    if variant == "random-100":
        return degree_matched_wiring(seed)
    raise ValueError("outside frozen confirmation variants")


def changed_edges(seed: int, variant: str) -> int:
    return sum(
        len(set(a) - set(b))
        for a, b in zip(original_wiring(), wiring(seed, variant), strict=True)
    )


def state(seed: int, variant: str) -> HiddenPolicyState:
    wiring(seed, variant)
    return initialize(seed)


def cases(seed: int, split: v3.Split) -> tuple[NativeStimulus, ...]:
    check_seed(seed)
    if split == "A":
        return base.holdout_cases(seed)
    if split != "B":
        raise ValueError("invalid calibration split")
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
    v = {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_INDEPENDENT_ACTIVITY_CONFIRMATION_NOT_EVID",
        "confirmation_seeds": list(SEEDS),
        "calibration_recount_sha256": CALIBRATION_RECOUNT_SHA,
        "calibration_freeze_sha256": CALIBRATION_FREEZE_SHA,
        "fixed_selected_variant": "partial-1",
        "variants": [{"id": x, "hidden_weight_percent": 100} for x in VARIANTS],
        "scope": "Independent native fixed 38-neuron graph, identical weights, original vs selected single degree-preserving switch (only 2 of 128 original edges replaced) and fully degree-matched random reference. No learning, labels, reward or exploration during activity guard; no causal claim for a mismatched reference.",
        "budget": {
            "arms": N_ARMS,
            "probes": N_PROBES,
            "native_ticks": N_PROBES * 12,
            "wall_seconds": WALL_SECONDS,
            "ram_reserve": RAM_RESERVE,
            "disk_reserve": DISK_RESERVE,
        },
        "metrics": "Each of 8 split-by-input-pair strata: pooled across 12 confirmation seeds, mean hidden spike count and silent fraction. Global median hidden count. Counts derived from actual native hidden spike IDs, not output or task labels; report every seed/variant/stratum. A and B have same established timing/dropout distributions as V3, previously unused reserved confirmation seeds only.",
        "admissibility": {
            "max_absolute_stratum_mean_difference": 1.0,
            "max_absolute_stratum_silent_fraction_difference": 0.05,
            "absolute_global_median_difference": 1.0,
        },
        "decision": "Pass only if fixed partial-1 meets all unchanged three activity criteria relative to original on these 12 seeds. Never select or tune a different graph. Independently report the fully random reference activity; if mismatched, comparisons involving that reference are descriptive. No learning is performed in this activity challenge.",
        "prospective_learning_followup": {
            "task": "XOR",
            "epochs": 160,
            "topologies": list(VARIANTS),
            "scope": "output_only",
            "conditions": list(base.CONDITIONS),
            "seeds": list(SEEDS),
            "arms": 180,
            "training_episodes": 115200,
            "holdout_episodes": 17280,
            "native_ticks": 1589760,
            "holdout_splits": list(SPLITS),
            "primary": "Selected partial topology all 12 learn >=44/48 split A, off <=23/48, random <=28/48, four paired XOR learn-control exact one-sided sign-flips Holm .05. Same original topology positive control and full random descriptive, no claim of equivalence or fully random capability unless separate predeclared criteria pass. Secondary split B and paired topology differences descriptive; no retuning or seed replacement. Learning starts only if selected partial activity guard independently passes. Separate source-bound freeze, same seeds already committed here, no new seed selection or hidden activity tuning.",
        },
        "seed_schedules": [
            {
                "seed": s,
                "wirings": {variant: wiring(s, variant) for variant in VARIANTS},
                "changed_original_edges": {
                    variant: changed_edges(s, variant) for variant in VARIANTS
                },
                "wiring_digests": {
                    variant: wiring_digest(wiring(s, variant)) for variant in VARIANTS
                },
                "splits": {h: [asdict(x) for x in cases(s, h)] for h in SPLITS},
            }
            for s in SEEDS
        ],
        "stop": "Any missing/invalid probe, source change, resource cap or wall time. Preserve partial, no seed replacement or retry.",
        "evidence_promoted": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(v, allow_nan=False)))


@dataclass(frozen=True)
class Probe:
    variant: str
    seed: int
    split: v3.Split
    index: int
    pair: tuple[int, int]
    hidden_counts: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        check_seed(self.seed)
        if self.variant not in VARIANTS:
            raise ValueError("invalid confirmation variant")
        if (
            self.split not in SPLITS
            or type(self.index) is not int
            or not 0 <= self.index < 48
            or self.pair not in base.PAIRS
            or len(self.hidden_counts) != 4
            or any(type(x) is not int or not 0 <= x <= 48 for x in self.hidden_counts)
        ):
            raise ValueError("invalid calibration probe")


def analyze(rows: list[Probe]) -> dict[str, Any]:
    expected = {
        (v, s, h, i) for v in VARIANTS for s in SEEDS for h in SPLITS for i in range(48)
    }
    index = {(x.variant, x.seed, x.split, x.index): x for x in rows}
    if len(rows) != N_PROBES or set(index) != expected:
        raise ValueError("incomplete or duplicated calibration probes")
    # Verify stimulus identity once per seed/split; do not generate a schedule per row.
    schedule = {(s, h): cases(s, h) for s in SEEDS for h in SPLITS}
    if any(
        x.pair
        != (schedule[x.seed, x.split][x.index].a, schedule[x.seed, x.split][x.index].b)
        for x in rows
    ):
        raise ValueError("probe pair differs from frozen schedule")
    by_variant = {v: [x for x in rows if x.variant == v] for v in VARIANTS}
    strata: dict[str, dict[tuple[str, tuple[int, int]], tuple[Fraction, Fraction]]] = {}
    medians: dict[str, Fraction] = {}
    per_seed: dict[str, dict[str, dict[str, float]]] = {}
    for v, rr in by_variant.items():
        medians[v] = Fraction(median([sum(x.hidden_counts) for x in rr]))
        strata[v] = {}
        per_seed[v] = {}
        for s in SEEDS:
            z = [sum(x.hidden_counts) for x in rr if x.seed == s]
            per_seed[v][str(s)] = {
                "mean_hidden": sum(z) / len(z),
                "silent_fraction": z.count(0) / len(z),
            }
        for h in SPLITS:
            for pair in base.PAIRS:
                z = [
                    sum(x.hidden_counts) for x in rr if x.split == h and x.pair == pair
                ]
                if len(z) != len(SEEDS) * base.REPEATS:
                    raise ValueError("stratum size mismatch")
                strata[v][h, pair] = (
                    Fraction(sum(z), len(z)),
                    Fraction(z.count(0), len(z)),
                )
    candidates: list[dict[str, Any]] = []
    for v in VARIANTS[1:]:
        mean_diff = max(
            abs(val[0] - strata["original"][k][0]) for k, val in strata[v].items()
        )
        silent_diff = max(
            abs(val[1] - strata["original"][k][1]) for k, val in strata[v].items()
        )
        median_diff = abs(medians[v] - medians["original"])
        allowed = (
            mean_diff <= 1 and silent_diff <= Fraction(5, 100) and median_diff <= 1
        )
        candidates.append(
            {
                "variant": v,
                "max_mean_difference": float(mean_diff),
                "max_silent_fraction_difference": float(silent_diff),
                "median_difference": float(median_diff),
                "admissible": allowed,
            }
        )
    selected = (
        "partial-1"
        if next(x["admissible"] for x in candidates if x["variant"] == "partial-1")
        else None
    )
    return {
        "schema": SCHEMA,
        "classification": "INDEPENDENT_ACTIVITY_CONFIRMATION_ONLY_NOT_EVID",
        "complete_arms": N_ARMS,
        "complete_probes": N_PROBES,
        "selected": selected,
        "status": (
            "CONFIRMED_ACTIVITY_OPPORTUNITY"
            if selected
            else "FAILED_ACTIVITY_CONFIRMATION"
        ),
        "candidates": candidates,
        "global_medians": {v: float(m) for v, m in medians.items()},
        "strata": {
            v: {
                f"{h}:{pair[0]}{pair[1]}": {
                    "mean_hidden": float(x[0]),
                    "silent_fraction": float(x[1]),
                }
                for (h, pair), x in d.items()
            }
            for v, d in strata.items()
        },
        "per_seed": per_seed,
        "confirmation_activity_run": True,
        "learning_run": False,
        "evidence_promoted": False,
    }
