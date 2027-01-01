"""Prospective independent Gain16 confirmation after the exploratory D03 ladder.

Fixed gain and fresh seeds, never retune against these measurements. Native
teacher-supervised association only; no autonomous Boolean-learning or EVID.
"""

from __future__ import annotations

import argparse
import collections
import gzip
import json
import math
import shutil
import socket
import statistics
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Literal, cast

import psutil

from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_plan import digest, holm
from src.research.gen001_v2_plan import frozen_config
from src.research.generalization_episode_v2 import (
    HOLDOUT_SCALES,
    Arm,
    Episode,
    EpisodeIntegrityError,
    EpisodeObservation,
    EpisodePlan,
    Weights,
    _observe_episode_core,  # pyright: ignore[reportPrivateUsage]  # guarded local one-use runner
)

SCHEMA = "MHRN_GEN16_INDEPENDENT_CONFIRMATION_V1"
SEEDS = tuple(range(95301, 95325))
GAIN = 16
Condition = Literal[
    "learning_on", "learning_off", "sham_replay", "random_label", "permuted_weights"
]
CONDITIONS: tuple[Condition, ...] = (
    "learning_on",
    "learning_off",
    "sham_replay",
    "random_label",
    "permuted_weights",
)
CONTROLS = CONDITIONS[1:]
OUTCOMES = ("correct", "wrong_output", "multiple_outputs", "no_output")
TRAIN_COUNT = len(SEEDS) * 4 * 24
PROBE_COUNT = len(SEEDS) * 5 * 8 * 3
CONTROL_COUNT = len(SEEDS) * 4
TOTAL = TRAIN_COUNT + PROBE_COUNT + CONTROL_COUNT
ROOT = Path(__file__).resolve().parents[2]
D03_PROTOCOL_SHA = "d38c3fabe00392e8e58915dd339040bbcac0ddcfeb48499e919dd8fc42478749"
REQUIRED_TESTS = (
    "test_gen16_independent_plan_and_balanced_controls",
    "test_gen16_exact_seed_randomization_and_thresholds",
    "test_gen16_native_tiny_training_and_probe_are_separate",
)
SOURCE_PATHS = (
    "src/research/gen16_confirmation.py",
    "tests/test_gen16_confirmation.py",
)


def require(c: bool, m: str) -> None:
    if not c:
        raise ValueError(m)


def schedule(seed: int) -> EpisodePlan:
    return d03.calibration_plan(seed, SEEDS, SCHEMA)


def control_schedule(seed: int) -> tuple[EpisodePlan, Weights]:
    return d03.measurement_control(seed, SEEDS, SCHEMA)


def label_control(plan: EpisodePlan) -> EpisodePlan:
    """Independent exact 6:6 positive/negative labels within each true family."""
    remap: dict[str, int] = {}
    for true in (0, 1):
        rows = [e for e in plan.partition("train") if e.expected_output == true]
        require(len(rows) == 12, "true family not balanced")
        labels = [0] * 6 + [1] * 6
        d03.rng(plan.seed, f"random-label:{true}", SCHEMA).shuffle(labels)
        remap.update(zip((e.episode_id for e in rows), labels, strict=True))
    result = replace(
        plan,
        episodes=tuple(
            (
                replace(e, expected_output=remap[e.episode_id])
                if e.partition == "train"
                else e
            )
            for e in plan.episodes
        ),
    )
    result.validate()
    return result


def channel_permutations(seed: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    result: list[tuple[int, ...]] = []
    for output in (0, 1):
        rng = d03.rng(seed, f"weight-permute:{output}", SCHEMA)
        for _ in range(1000):
            v = list(range(20))
            rng.shuffle(v)
            if all(i != j for i, j in enumerate(v)):
                result.append(tuple(v))
                break
        else:
            raise ValueError("could not generate fixed-point-free permutation")
    return result[0], result[1]


def permute_weights(seed: int, weights: Weights) -> Weights:
    require(len(weights) == 40, "bad learned vector")
    indices = channel_permutations(seed)
    return tuple(weights[2 * indices[o][c] + o] for c in range(20) for o in (0, 1))


def exact_signflip(differences: tuple[int, ...]) -> float:
    """Exact distribution by integer convolution, includes all 2^N signs."""
    require(
        0 < len(differences) <= 24
        and all(type(x) is int and -24 <= x <= 24 for x in differences),
        "bounded integer seed differences required",
    )
    counts: collections.Counter[int] = collections.Counter({0: 1})
    for d in differences:
        nxt: collections.Counter[int] = collections.Counter()
        for total, n in counts.items():
            nxt[total - d] += n
            nxt[total + d] += n
        counts = nxt
    return sum(n for total, n in counts.items() if total >= sum(differences)) / (
        1 << len(differences)
    )


def protocol() -> dict[str, Any]:
    require(
        digest(d03.protocol()) == D03_PROTOCOL_SHA, "historical D03 schedule changed"
    )
    payload = {
        "schema": SCHEMA,
        "status": "PROSPECTIVE_INDEPENDENT_CONFIRMATION_DATA_CANDIDATE",
        "prior_exploratory_run": "EXP-LOCAL-D03-GAIN-FIX01-20270101, Gain16 92/96 vs 0/96 both controls, descriptive only; primary Gain256 any output supported, not selective",
        "gain": GAIN,
        "no_gain_selection": True,
        "seeds": list(SEEDS),
        "scales": list(HOLDOUT_SCALES),
        "conditions": list(CONDITIONS),
        "config": frozen_config(),
        "architecture": "same fixed 20 input/2 output GEN-like native Izhikevich CPU. Same 24 training episodes. Gain16 multiplies frozen weights only during probes. No teacher/no reward/no updates during probes. Six validation schedules are NOT executed nor used for selection.",
        "controls": {
            "known_and_neutral": "2 known prewired measurement controls correct, 2 neutral disjoint silent per seed; no claims about learning from those",
            "learning_off": "same teacher exposure, initial weights unchanged",
            "sham_replay": "same teacher/reward exposure, eligibility reset, initial weights unchanged and exact trace matches learning_off",
            "random_label": "6:6 independent binary labels within each true class on training; physical inputs and true holdout labels unchanged",
            "permuted_weights": "independent fixed-point-free channel permutations per output, preserves each output weight multiset, no new training",
        },
        "primary": {
            "min_pooled_correct": 519,
            "pooled_n": 576,
            "min_per_seed_correct": 22,
            "min_seeds_with_22": 18,
            "min_correct_each_scale_of_192": 164,
            "max_learning_off_pooled_correct": 287,
            "max_sham_pooled_correct": 287,
            "max_random_label_pooled_correct": 345,
            "max_permuted_pooled_correct": 345,
            "alpha": 0.05,
            "statistics": "24 independent seed units; four exact one-sided paired sign-flip tests on correct counts, Holm across all four; all thresholds joint. Report descriptive seed mean and t95 interval, not trial independence. All multiple/wrong/no outputs counted wrong.",
            "fallback": "If any threshold fails, retain valid negative or limited result; no posthoc tune or seed replacement.",
        },
        "budget": {
            "train": TRAIN_COUNT,
            "probe": PROBE_COUNT,
            "controls": CONTROL_COUNT,
            "episodes": TOTAL,
            "ticks": TOTAL * 16,
            "wall_seconds": 10800,
            "minimum_free_ram_bytes": 2 * 1024**3,
            "minimum_disk_bytes": 5 * 1024**3,
            "retention": "append-only raw and invalid prefixes",
        },
        "seed_schedules": [
            {
                "seed": s,
                "schedule": asdict(schedule(s)),
                "random_label_schedule": asdict(label_control(schedule(s))),
                "control_schedule": asdict(control_schedule(s)[0]),
                "control_weights": list(control_schedule(s)[1]),
                "permutations": channel_permutations(s),
            }
            for s in SEEDS
        ],
        "scientific_evidence_promotion": False,
        "independent_external_replication": False,
    }
    return cast(dict[str, Any], json.loads(json.dumps(payload, allow_nan=False)))


def analyze(cells: list[dict[str, Any]], controls_pass: bool) -> dict[str, Any]:
    expected = {
        (seed, c, scale)
        for seed in SEEDS
        for c in CONDITIONS
        for scale in HOLDOUT_SCALES
    }
    require(
        len(cells) == len(expected)
        and {(x["seed"], x["condition"], x["scale"]) for x in cells} == expected,
        "missing or duplicate probe cells",
    )
    require(
        all(
            sum(row[o] for o in OUTCOMES) == 8
            and all(type(row[o]) is int and 0 <= row[o] <= 8 for o in OUTCOMES)
            for row in cells
        ),
        "invalid outcome counts",
    )
    index = {(r["seed"], r["condition"], r["scale"]): r["correct"] for r in cells}
    by_seed = {
        c: [sum(index[s, c, scale] for scale in HOLDOUT_SCALES) for s in SEEDS]
        for c in CONDITIONS
    }
    totals = {c: sum(v) for c, v in by_seed.items()}
    by_scale = {
        str(scale): sum(index[s, "learning_on", scale] for s in SEEDS)
        for scale in HOLDOUT_SCALES
    }
    p: dict[str, float] = {
        c: exact_signflip(
            tuple(
                a - b for a, b in zip(by_seed["learning_on"], by_seed[c], strict=True)
            )
        )
        for c in CONTROLS
    }
    adjusted = holm(p)
    seed_fractions = [x / 24 for x in by_seed["learning_on"]]
    mean = statistics.mean(seed_fractions)
    half = 2.06865761 * statistics.stdev(seed_fractions) / math.sqrt(24)
    conditions = {
        "measurement_controls_and_integrity": controls_pass,
        "primary_accuracy": totals["learning_on"] >= 519,
        "seed_robustness": sum(x >= 22 for x in by_seed["learning_on"]) >= 18,
        "scale_robustness": all(x >= 164 for x in by_scale.values()),
        "off_sham_numeric": totals["learning_off"] <= 287
        and totals["sham_replay"] <= 287,
        "random_and_permutation_numeric": totals["random_label"] <= 345
        and totals["permuted_weights"] <= 345,
        "all_primary_holm": all(v <= 0.05 for v in adjusted.values()),
    }
    return {
        "classification": "LOCAL_CONFIRMATION_DATA_CANDIDATE_REQUIRES_REVIEW",
        "all_predeclared_requirements_met": all(conditions.values()),
        "requirements": conditions,
        "correct_by_seed": by_seed,
        "correct_total_by_condition": totals,
        "learning_correct_by_scale": by_scale,
        "raw_p": p,
        "holm_p": adjusted,
        "descriptive_seed_mean_accuracy": mean,
        "descriptive_t95_seed_interval": [mean - half, mean + half],
        "cells": cells,
        "scope": "fixed-gain teacher-supervised association between two known families; new seeds and novel partial patterns with jittered amplitudes, not autonomous Boolean or unseen class learning",
        "evidence_promoted": False,
    }


def source_identity() -> dict[str, Any]:
    identity = d03.source_identity()
    identity["gen16_files_sha256"] = {p: d03.file_hash(ROOT / p) for p in SOURCE_PATHS}
    return identity


def verification(junit: Path, commit: str) -> dict[str, Any]:
    receipt = d03.verification(junit, commit)
    passed = {
        e.attrib["name"]
        for e in ET.parse(junit).getroot().iter("testcase")
        if not any(e.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(
        set(REQUIRED_TESTS) <= passed, "missing confirmation-specific passing tests"
    )
    return {
        "schema": SCHEMA,
        "source": source_identity(),
        "prior_verification": receipt,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit,
    }


def freeze(junit: Path, commit: str, out: Path) -> str:
    d03.require_local_host()
    v = verification(junit, commit)
    plan = protocol()
    d03.write_once(
        out,
        {
            "schema": SCHEMA,
            "created_utc": d03.now_utc(),
            "protocol": plan,
            "protocol_sha256": digest(plan),
            "verification": v,
            "authorization_basis": "Owner requests autonomous overnight experiments and completion of outstanding scientific questions; independent bounded Gain16 confirmation prepared from explicitly exploratory D03 result; new one-use source-bound local campaign, no reuse of prior authorization, no human prereg review, no EVID promotion",
        },
    )
    return d03.file_hash(out)


def run(frozen: Path, sha: str, output: Path) -> dict[str, Any]:
    d03.require_local_host()
    require(d03.file_hash(frozen) == sha, "frozen SHA mismatch")
    f = d03.read_json(frozen)
    require(
        f["schema"] == SCHEMA
        and f["protocol"] == protocol()
        and f["protocol_sha256"] == digest(protocol()),
        "frozen confirmation mismatch",
    )
    v = f["verification"]
    require(
        v == verification(Path(v["junit"]), v["commit"]),
        "source or local gate mismatch",
    )
    output = output.resolve()
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        output.name.startswith("EXP-LOCAL-GEN16-")
        and not output.is_relative_to(ROOT)
        and not output.exists()
        and not consumed.exists(),
        "one-use unique local campaign required",
    )
    output.mkdir()
    d03.write_once(
        consumed, {"sha256": sha, "run_id": output.name, "created_utc": d03.now_utc()}
    )
    (output / "frozen.json").write_bytes(frozen.read_bytes())
    (output / "progress").mkdir()
    d03.write_once(
        output / "started.json",
        {
            "source": v["source"],
            "frozen_sha256": sha,
            "host": socket.gethostname(),
            "time_utc": d03.now_utc(),
        },
    )
    started = time.monotonic()
    completed = 0
    cells: list[dict[str, Any]] = []
    raw_files: list[dict[str, Any]] = []
    low_since: float | None = None
    low_samples = 0

    def resource() -> dict[str, Any]:
        nonlocal low_since, low_samples
        now = time.monotonic()
        ram = psutil.virtual_memory().available
        disk = shutil.disk_usage(output).free
        if ram < 2 * 1024**3:
            low_since = now if low_since is None else low_since
            low_samples += 1
        else:
            low_since = None
            low_samples = 0
        require(
            disk >= 5 * 1024**3 and now - started <= 10800,
            "disk or wall resource limit",
        )
        require(
            low_since is None or low_samples < 3 or now - low_since < 10,
            "sustained low RAM",
        )
        return {
            "available_ram": ram,
            "free_disk": disk,
            "rss": psutil.Process().memory_info().rss,
            "elapsed": now - started,
        }

    def mark(status: str, seed: int | None, serial: int) -> None:
        d03.write_once(
            output / "progress" / f"{serial:06}.json",
            {
                "schema": SCHEMA,
                "status": status,
                "seed": seed,
                "complete_episodes": completed,
                "total_episodes": TOTAL,
                "time_utc": d03.now_utc(),
                "resource": resource(),
            },
        )

    try:
        mark("STARTED", None, 0)
        for seed in SEEDS:
            raw = output / f"seed-{seed}.jsonl.gz"
            with gzip.open(raw, "xt", encoding="utf-8") as file:

                def observe(
                    cfg: dict[str, Any],
                    p: EpisodePlan,
                    e: Episode,
                    weights: Weights,
                    role: str,
                    condition: Condition | None,
                    arm: Arm | None,
                    scale: float,
                    true_target: int,
                ) -> EpisodeObservation:
                    nonlocal completed
                    try:
                        obs = _observe_episode_core(
                            cfg, p, e, weights, arm=arm, scale=scale
                        )
                    except EpisodeIntegrityError as exc:
                        file.write(
                            json.dumps(
                                {
                                    "role": "invalid",
                                    "condition": condition,
                                    "partial": exc.partial,
                                },
                                allow_nan=False,
                            )
                            + "\n"
                        )
                        file.flush()
                        raise
                    file.write(
                        json.dumps(
                            {
                                "role": role,
                                "condition": condition,
                                "native_arm": arm,
                                "true_target": true_target,
                                "scale": scale,
                                "observation": asdict(obs),
                            },
                            sort_keys=True,
                            separators=(",", ":"),
                            allow_nan=False,
                        )
                        + "\n"
                    )
                    file.flush()
                    d03.outcome(obs)
                    completed += 1
                    if completed % 20 == 0:
                        resource()
                    return obs

                control, cw = control_schedule(seed)
                cfg = frozen_config()
                cfg["network"]["weight_max"] = 512.0
                for e in control.partition("validation") + control.partition("holdout"):
                    obs = observe(
                        cfg,
                        control,
                        e,
                        cw,
                        "control",
                        None,
                        None,
                        1.0,
                        e.expected_output,
                    )
                    require(
                        obs.outcome
                        == ("correct" if e.partition == "validation" else "no_output"),
                        "measurement chain control failed",
                    )
                plan = schedule(seed)
                randomized = label_control(plan)
                initial: Weights = (0.05,) * 40
                learned: Weights | None = None
                off_traces: dict[tuple[str, float], tuple[Any, ...]] = {}
                true_labels = {e.episode_id: e.expected_output for e in plan.episodes}
                for condition in CONDITIONS:
                    if condition == "permuted_weights":
                        require(
                            learned is not None,
                            "learned vector not available for permutation",
                        )
                        assert learned is not None
                        vector = permute_weights(seed, learned)
                    else:
                        vector = initial
                        actual_arm: Arm = (
                            "learning_on" if condition == "random_label" else condition
                        )
                        train_plan = randomized if condition == "random_label" else plan
                        for e in train_plan.partition("train"):
                            obs = observe(
                                frozen_config(),
                                train_plan,
                                e,
                                vector,
                                "train",
                                condition,
                                actual_arm,
                                1.0,
                                true_labels[e.episode_id],
                            )
                            vector = obs.weights_after
                        if condition == "learning_on":
                            require(
                                vector != initial, "learning did not update weights"
                            )
                            learned = vector
                        elif condition in ("learning_off", "sham_replay"):
                            require(vector == initial, "control weights changed")
                    cfg, scaled = d03.scaled_inference(vector, GAIN)
                    for scale in HOLDOUT_SCALES:
                        counts = {k: 0 for k in OUTCOMES}
                        for e in plan.partition("holdout"):
                            obs = observe(
                                cfg,
                                plan,
                                e,
                                scaled,
                                "probe",
                                condition,
                                None,
                                scale,
                                e.expected_output,
                            )
                            require(
                                obs.weights_before == obs.weights_after == scaled
                                and not obs.reward_submitted,
                                "probe changed state or received reward",
                            )
                            counts[d03.outcome(obs)] += 1
                            if condition in ("learning_off", "sham_replay"):
                                key = (e.episode_id, scale)
                                if key in off_traces:
                                    require(
                                        off_traces[key] == obs.trace,
                                        "off and sham traces differ",
                                    )
                                else:
                                    off_traces[key] = obs.trace
                        cells.append(
                            {
                                "seed": seed,
                                "condition": condition,
                                "scale": scale,
                                **counts,
                            }
                        )
            raw_files.append(
                {
                    "path": raw.name,
                    "sha256": d03.file_hash(raw),
                    "bytes": raw.stat().st_size,
                }
            )
            require(source_identity() == v["source"], "source changed during run")
            mark("SEED_COMPLETE", seed, seed - SEEDS[0] + 1)
        require(completed == TOTAL, "missing diagnostic episodes")
        result = analyze(cells, True)
        result.update(
            {
                "source_commit": v["commit"],
                "frozen_sha256": sha,
                "raw_files": raw_files,
                "episodes": completed,
            }
        )
        d03.write_once(output / "analysis.json", result)
        mark("COMPLETE", None, len(SEEDS) + 1)
        return result
    except (Exception, KeyboardInterrupt) as exc:
        d03.write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
                "reason": str(exc),
                "completed_episodes": completed,
                "time_utc": d03.now_utc(),
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("freeze")
    make.add_argument("--junit", type=Path, required=True)
    make.add_argument("--commit", required=True)
    make.add_argument("--out", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--frozen", type=Path, required=True)
    execute.add_argument("--sha256", required=True)
    execute.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        print(freeze(args.junit, args.commit, args.out))
    else:
        print(
            json.dumps(
                {
                    k: v
                    for k, v in run(args.frozen, args.sha256, args.output).items()
                    if k != "cells"
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
