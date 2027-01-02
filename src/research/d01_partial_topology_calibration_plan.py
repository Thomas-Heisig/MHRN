"""V4c0: label-blind hidden-activity calibration, separate from learning.

No output, target, task or reward score participates in topology selection.
Only fresh development seeds are evaluated. V4b0 did not match; the prior reserved seeds remain untouched. New confirmation seeds are reserved.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from functools import lru_cache
from random import Random
from statistics import median
from typing import Any, cast

from src.playground.native_hidden_coincidence import (
    HiddenPolicyState,
    NativeStimulus,
    initialize,
)
from src.playground.native_hidden_topology import (
    HIDDEN,
    SENSORS,
    Wiring,
    original_wiring,
    validate_wiring,
    wiring_digest,
)
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as v3

SCHEMA = "MHRN_D01_V4C0_PARTIAL_TOPOLOGY_CALIBRATION"
SEEDS = tuple(range(41701, 41709))
RESERVED_CONFIRMATION_SEEDS = tuple(range(41801, 41813))
SWAPS = (1, 2, 4, 8, 12, 16, 24, 32)
VARIANTS = ("original",) + tuple(f"partial-{count}" for count in SWAPS)
SPLITS: tuple[v3.Split, ...] = ("A", "B")
N_ARMS = len(SEEDS) * len(VARIANTS)
N_PROBES = N_ARMS * len(SPLITS) * base.HOLDOUT_EPISODES
RAM_RESERVE = 4 * 1024**3
DISK_RESERVE = 8 * 1024**3
WALL_SECONDS = 1800


def check_seed(seed: object) -> None:
    if type(seed) is not int or seed not in SEEDS:
        raise ValueError("outside development calibration seeds")


def swap_count(variant: str) -> int:
    if variant not in VARIANTS:
        raise ValueError("outside frozen variants")
    return 0 if variant == "original" else int(variant.split("-")[1])


@lru_cache(maxsize=256)
def _partial_graph(seed: int, count: int) -> Wiring:
    # Each accepted degree-preserving two-edge switch removes two ORIGINAL
    # edges and inserts two edges absent from the ORIGINAL graph. Nothing is
    # selected using measurements; nested prefixes give exact Hamming distance.
    original = tuple(frozenset(row) for row in original_wiring())
    rows = [set(row) for row in original]
    key = hashlib.sha256(f"{SCHEMA}:{seed}:nested-switches".encode()).digest()
    rng = Random(int.from_bytes(key, "big"))
    accepted = 0
    for _ in range(65536):
        if accepted == count:
            break
        i, j = rng.sample(range(HIDDEN), 2)
        a, b = rng.sample(range(SENSORS), 2)
        if (
            a in rows[i]
            and a in original[i]
            and b in rows[j]
            and b in original[j]
            and b not in rows[i]
            and b not in original[i]
            and a not in rows[j]
            and a not in original[j]
        ):
            rows[i].remove(a)
            rows[j].remove(b)
            rows[i].add(b)
            rows[j].add(a)
            accepted += 1
    if accepted != count:
        raise ValueError("could not attain frozen exact switch budget")
    out = tuple(tuple(sorted(row)) for row in rows)
    validate_wiring(out)
    if (
        sum(len(orig.difference(row)) for orig, row in zip(original, out, strict=True))
        != 2 * count
    ):
        raise ValueError("incorrect frozen edge distance")
    return out


def wiring(seed: int, variant: str) -> Wiring:
    check_seed(seed)
    count = swap_count(variant)
    return original_wiring() if count == 0 else _partial_graph(seed, count)


def state(seed: int, variant: str) -> HiddenPolicyState:
    check_seed(seed)
    swap_count(variant)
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
        "classification": "PROSPECTIVE_CALIBRATION_ONLY_NOT_EVID",
        "development_seeds": list(SEEDS),
        "confirmation_seeds_reserved_not_executed": list(RESERVED_CONFIRMATION_SEEDS),
        "variants": [
            {
                "id": x,
                "accepted_switches": swap_count(x),
                "changed_original_edges": 2 * swap_count(x),
                "hidden_weight_percent": 100,
            }
            for x in VARIANTS
        ],
        "scope": "Native fixed 38-neuron graph, output-only weights untouched, no learning/reward/exploration and no task or label. Original topology baseline and nested partially rewired degree-preserving topology with fixed identical weights. Exactly two removed original edges per accepted switch, 128 original edges total; no biological or full-random wiring claim. Only hidden actual spikes used for selection.",
        "budget": {
            "arms": N_ARMS,
            "probes": N_PROBES,
            "native_ticks": N_PROBES * 12,
            "wall_seconds": WALL_SECONDS,
            "ram_reserve": RAM_RESERVE,
            "disk_reserve": DISK_RESERVE,
        },
        "metrics": "Each of 8 split-by-input-pair strata: pooled across 8 development seeds, mean hidden spike count and silent fraction. Global median hidden count. Counts derived from actual native hidden spike IDs, not output or task labels; report every seed/variant/stratum. A and B have same established timing/dropout distributions as V3, new development seeds only.",
        "admissibility": {
            "max_absolute_stratum_mean_difference": 1.0,
            "max_absolute_stratum_silent_fraction_difference": 0.05,
            "absolute_global_median_difference": 1.0,
        },
        "selection": "Among admissible partial graphs, choose largest exact accepted switch count (greatest removed-original-edge count). If none admissible, NO_MATCH and no confirmation. No candidate tuning after seeing data. Matching is approximate activity opportunity, never motif equivalence; partial rewiring does not establish a fully random control.",
        "confirmation": "Separate future protocol only after result, on reserved untouched seeds 41801-41812. Must independently meet activity contract and compare original, fully randomized and selected partial topology with matched controls and learning; the fully randomized condition is descriptive if activity mismatch persists. No confirmation launched here.",
        "seed_schedules": [
            {
                "seed": s,
                "wirings": {variant: wiring(s, variant) for variant in VARIANTS},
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
        swap_count(self.variant)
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
    ranks: list[tuple[int, str]] = []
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
        count = swap_count(v)
        if allowed:
            ranks.append((-count, v))
        candidates.append(
            {
                "variant": v,
                "accepted_switches": count,
                "changed_original_edges": 2 * count,
                "max_mean_difference": float(mean_diff),
                "max_silent_fraction_difference": float(silent_diff),
                "median_difference": float(median_diff),
                "admissible": allowed,
            }
        )
    selected = min(ranks)[-1] if ranks else None
    return {
        "schema": SCHEMA,
        "classification": "CALIBRATION_ONLY_NOT_EVID",
        "complete_arms": N_ARMS,
        "complete_probes": N_PROBES,
        "selected": selected,
        "status": "MATCHED_ACTIVITY_OPPORTUNITY" if selected else "NO_MATCH",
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
        "confirmation_run": False,
        "evidence_promoted": False,
    }
