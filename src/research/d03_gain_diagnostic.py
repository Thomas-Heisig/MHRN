"""Prospective D03 gain diagnostic of GEN001-V2, not a rerun or EVID.

New calibration seeds; gain changes only frozen inference weights, not learning.
Fixed primary gain and positive/negative measurement-chain controls. No result
is used to tune this protocol. The old GEN001-V2 result remains unchanged.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import random
import shutil
import socket
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, cast

import psutil

from src.research import d01_native_runner as gate
from src.research.d01_native_plan import digest, exact_sign_flip
from src.research.gen001_v2_plan import frozen_config
from src.research.generalization_episode_v2 import (
    ARMS,
    Arm,
    Episode,
    EpisodeIntegrityError,
    EpisodeObservation,
    EpisodePlan,
    Partition,
    Pulse,
    TickObservation,
    Weights,
    _observe_episode_core,  # pyright: ignore[reportPrivateUsage]  # Guarded, one-use D03 runner only.
    classify_response,
)

SCHEMA = "MHRN_D03_GAIN_DIAGNOSTIC_V1"
SEEDS = tuple(range(95201, 95213))
GAINS = (1, 16, 64, 128, 256, 512)
PRIMARY_GAIN = 256
ROOT = Path(__file__).resolve().parents[2]
SOURCE_PATHS = (
    "src/research/d03_gain_diagnostic.py",
    "tests/test_d03_gain_diagnostic.py",
    "src/research/generalization_episode_v2.py",
    "src/research/gen001_v2_plan.py",
    "src/research/canonical_state.py",
)
TEST_NAMES = (
    "test_calibration_new_seeds_matched_disjoint_schedules",
    "test_fixed_gain_mapping_and_measurement_controls",
    "test_d03_decision_keeps_control_and_numeric_boundaries",
    "test_training_teacher_recount_distinct_from_inference",
)
TRAIN_COUNT = 12 * 3 * 24
EVAL_COUNT = 12 * 3 * len(GAINS) * 8
CONTROL_COUNT = 12 * 4
TOTAL = TRAIN_COUNT + EVAL_COUNT + CONTROL_COUNT


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def file_hash(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require_local_host() -> None:
    require(
        os.name == "nt" and socket.gethostname().casefold() == "thomas-pc",
        "D03 runs on Thomas-PC only",
    )


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_once(path: Path, payload: object) -> None:
    with path.open("xb") as f:
        f.write(
            json.dumps(
                payload,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ).encode("utf-8")
            + b"\n"
        )
        f.flush()
        os.fsync(f.fileno())


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_bytes())
    require(isinstance(value, dict), "expected JSON object")
    return cast(dict[str, Any], value)


def rng(seed: int, stream: str, namespace: str = SCHEMA) -> random.Random:
    return random.Random(
        int.from_bytes(
            hashlib.sha256(f"{namespace}:{seed}:{stream}".encode()).digest(), "big"
        )
    )


def roles(
    seed: int, seed_scope: tuple[int, ...] = SEEDS, namespace: str = SCHEMA
) -> tuple[list[int], tuple[int, int]]:
    require(seed in seed_scope, "unregistered calibration seed")
    ordered = list(range(20))
    rng(seed, "physical-roles", namespace).shuffle(ordered)
    return ordered, ((0, 1) if seed % 2 else (1, 0))


def calibration_plan(
    seed: int, seed_scope: tuple[int, ...] = SEEDS, namespace: str = SCHEMA
) -> EpisodePlan:
    """New physical-role and waveform schedule, matched across two families."""
    physical, outputs = roles(seed, seed_scope, namespace)
    families = (tuple(range(12)), tuple(range(8, 20)))
    episodes: list[Episode] = []
    splits: tuple[tuple[Partition, int, int], ...] = (
        ("train", 12, 8),
        ("validation", 3, 7),
        ("holdout", 4, 6),
    )
    for partition, count, size in splits:
        wave = rng(seed, f"{partition}:wave", namespace)
        masks = (
            rng(seed, f"{partition}:mask0", namespace),
            rng(seed, f"{partition}:mask1", namespace),
        )
        used: list[set[tuple[int, ...]]] = [set(), set()]
        local: list[Episode] = []
        for index in range(count):
            waveform = tuple(
                (wave.randrange(4), float(wave.choice((90, 100, 110))))
                for _ in range(size)
            )
            for family, pool in enumerate(families):
                draw = masks[family]
                for _ in range(1000):
                    logical = tuple(sorted(draw.sample(pool, size)))
                    if logical not in used[family]:
                        used[family].add(logical)
                        break
                else:
                    raise ValueError("could not generate unique physical mask")
                channels = [physical[i] for i in logical]
                draw.shuffle(channels)
                pulses = tuple(
                    sorted(
                        Pulse(tick, channel, current)
                        for channel, (tick, current) in zip(
                            channels, waveform, strict=True
                        )
                    )
                )
                local.append(
                    Episode(
                        f"{partition}-{family}-{index}",
                        partition,
                        outputs[family],
                        pulses,
                    )
                )
        rng(seed, f"{partition}:order", namespace).shuffle(local)
        episodes.extend(local)
    result = EpisodePlan(seed, 20, 16, 7, 100.0, 1.0, tuple(episodes))
    result.validate()
    return result


def measurement_control(
    seed: int, seed_scope: tuple[int, ...] = SEEDS, namespace: str = SCHEMA
) -> tuple[EpisodePlan, Weights]:
    """Known prewired pattern is a measurement control, not a learned function."""
    order, outputs = roles(seed, seed_scope, namespace)
    groups = (order[:4], order[4:8])
    neutral = order[8:]
    episodes: list[Episode] = []
    for family in range(2):
        expected = outputs[family]
        for partition, tick, current, channels in (
            ("train", 1, 90.0, groups[family]),
            ("validation", 0, 100.0, groups[family]),
            (
                "holdout",
                0,
                100.0,
                rng(seed, f"neutral:{family}", namespace).sample(neutral, 4),
            ),
        ):
            episodes.append(
                Episode(
                    f"control-{partition}-{family}",
                    cast(Partition, partition),
                    expected,
                    tuple(sorted(Pulse(tick, c, current) for c in channels)),
                )
            )
    # The two randomly chosen masks may coincide. Use deterministic distinct
    # four-cell neutral groups if needed, retaining same count and waveform.
    a, b = [e for e in episodes if e.partition == "holdout"]
    if a.pulses == b.pulses:
        replacement = tuple(
            sorted(
                Pulse(0, c, 100.0)
                for c in neutral
                if c not in {p.channel for p in a.pulses}
            )
        )[:4]
        episodes[episodes.index(b)] = Episode(
            b.episode_id, "holdout", b.expected_output, replacement
        )
    result = EpisodePlan(seed, 20, 16, 7, 100.0, 1.0, tuple(episodes))
    result.validate()
    weights = [0.0] * 40
    for family, channels in enumerate(groups):
        for channel in channels:
            weights[2 * channel + outputs[family]] = 120.0
    return result, tuple(weights)


def scaled_inference(weights: Weights, gain: int) -> tuple[dict[str, Any], Weights]:
    require(
        gain in GAINS and len(weights) == 40 and all(0 <= w <= 1 for w in weights),
        "invalid frozen inference vector or gain",
    )
    cfg = frozen_config()
    # Same inference cap across the gain ladder; no learning attached.
    cfg["network"]["weight_max"] = 512.0
    return cfg, tuple(w * gain for w in weights)


def protocol() -> dict[str, Any]:
    payload = {
        "schema": SCHEMA,
        "status": "PROSPECTIVE_DIAGNOSTIC_DATA_CANDIDATE",
        "seeds": list(SEEDS),
        "gain_ladder": list(GAINS),
        "primary_gain": PRIMARY_GAIN,
        "old_result": "GEN001-V2 0/480 per arm unchanged; EVID17 separately retired",
        "hypothesis": "subthreshold synaptic transmission limits output activation in fixed GEN-like architecture; primary test is any native output, not accuracy or generalization",
        "support": "all known controls correct and all neutral controls silent; gain 1 learned arms all silent; at fixed gain 256 at least 9/12 seeds have >=4/8 any outputs; one-sided seed sign-flip p<=0.05; off/sham no training weight change, identical traces at identical gain",
        "refutation": "if all controls pass and all six gains produce zero learned-arm outputs across all seeds, tested gain range fails to rescue activation; otherwise mixed result is inconclusive, no retuning",
        "learning_off": "no training-induced weight or outcome change at same gain, not a claim that high-gain direct stimulation cannot fire",
        "selectivity": "report correct/wrong/multiple/no outputs for every arm/gain, no selection of best gain and no efficacy promotion",
        "statistics": {
            "unit": "seed",
            "primary_comparisons": 1,
            "multiple_correction": "none (one fixed primary comparison); remaining gain ladder descriptive",
            "alpha": 0.05,
            "exclude": "none; invalid stops entire campaign",
            "stop": "2 GiB RAM sustained for 10 s and three readings, 5 GiB disk reserve, 3 h wall, source/data integrity error, failed measurement controls",
        },
        "config": frozen_config(),
        "training_episodes": TRAIN_COUNT,
        "evaluation_episodes": EVAL_COUNT,
        "control_episodes": CONTROL_COUNT,
        "total_native_ticks": TOTAL * 16,
        "seed_schedules": [
            {
                "seed": s,
                "calibration": asdict(calibration_plan(s)),
                "control": asdict(measurement_control(s)[0]),
                "control_weights": list(measurement_control(s)[1]),
            }
            for s in SEEDS
        ],
        "no_evid_promotion": True,
    }
    # All embedded dataclass tuples use their canonical JSON wire representation.
    return cast(dict[str, Any], json.loads(json.dumps(payload, allow_nan=False)))


def source_identity() -> dict[str, Any]:
    ident = gate.source_identity()
    ident["d03_files_sha256"] = {p: file_hash(ROOT / p) for p in SOURCE_PATHS}
    return ident


def verification(junit: Path, commit: str) -> dict[str, Any]:
    receipt = gate.verification_receipt(junit, commit)
    tests = ET.parse(junit).getroot().iter("testcase")
    passed = {
        x.attrib["name"]
        for x in tests
        if not any(x.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= passed, "D03 specific tests not passed")
    return {
        "schema": SCHEMA,
        "source": source_identity(),
        "base_verification": receipt,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit,
    }


def freeze(junit: Path, commit: str, out: Path) -> str:
    require_local_host()
    receipt = verification(junit, commit)
    model = protocol()
    write_once(
        out,
        {
            "schema": SCHEMA,
            "created_utc": now_utc(),
            "protocol": model,
            "protocol_sha256": digest(model),
            "verification": receipt,
            "authorization_basis": "Owner instructed autonomous overnight work and explicit D03/I03 criteria; fresh one-use local diagnostic after documented technical validation defect; AI-prepared protocol, no human prereg review, no prior GEN or D03 authorization reused",
            "previous_invalid_run": "EXP-LOCAL-D03-GAIN-20270101; 4 controls only; no primary outcomes; original frozen plan unchanged, separate new run identity",
        },
    )
    return file_hash(out)


def outcome(obs: EpisodeObservation) -> str:
    # Independent from saved outcome: reconstruct from actual native tick spike IDs.
    ids = {x: i for i, x in enumerate(obs.output_node_ids)}
    spikes = [ids[n] for tick in obs.trace for n in tick.observed_spikes if n in ids]
    teachers = [tick for tick in obs.trace if tick.delivered_teacher is not None]
    if teachers:
        require(
            len(teachers) == 1 and obs.partition == "train", "unexpected teacher event"
        )
        teacher = teachers[0]
        require(
            teacher.delivered_teacher is not None
            and teacher.delivered_teacher[0] == obs.expected_output
            and obs.output_node_ids[obs.expected_output] in teacher.observed_spikes,
            "teacher did not evoke intended native output",
        )
        result = "training_teacher"
    else:
        result = classify_response(obs.expected_output, spikes)
    require(result == obs.outcome, "actual raw spike recount differs")
    return result


def analyze(rows: list[dict[str, Any]], controls_ok: bool) -> dict[str, Any]:
    expected = {(seed, arm, gain) for seed in SEEDS for arm in ARMS for gain in GAINS}
    require(
        {(x["seed"], x["arm"], x["gain"]) for x in rows} == expected
        and len(rows) == len(expected),
        "missing or duplicate D03 diagnostic cells",
    )
    require(
        all(
            sum(
                x[k]
                for k in ("correct", "wrong_output", "multiple_outputs", "no_output")
            )
            == 8
            for x in rows
        ),
        "invalid D03 cell counts",
    )
    ix = {(x["seed"], x["arm"], x["gain"]): x for x in rows}
    before = [8 - ix[s, "learning_on", 1]["no_output"] for s in SEEDS]
    after = [8 - ix[s, "learning_on", PRIMARY_GAIN]["no_output"] for s in SEEDS]
    diffs = tuple(b - a for a, b in zip(before, after, strict=True))
    p = exact_sign_flip(diffs)
    support = (
        controls_ok
        and all(x == 0 for x in before)
        and sum(x >= 4 for x in after) >= 9
        and p <= 0.05
    )
    refute = controls_ok and all(
        ix[s, "learning_on", g]["no_output"] == 8 for s in SEEDS for g in GAINS
    )
    result = (
        "SUPPORTS_BOUNDED_TRANSMISSION_LIMIT_HYPOTHESIS"
        if support
        else (
            "TESTED_RANGE_DID_NOT_RESCUE_ACTIVATION"
            if refute
            else "INCONCLUSIVE_OR_CONTROL_FAILURE"
        )
    )
    return {
        "classification": "LOCAL_DIAGNOSTIC_DATA_CANDIDATE_REQUIRES_REVIEW",
        "controls_ok": controls_ok,
        "result": result,
        "primary_gain": PRIMARY_GAIN,
        "nominal_any_output_by_seed": before,
        "primary_any_output_by_seed": after,
        "paired_exact_one_sided_p": p,
        "cells": rows,
        "evidence_promoted": False,
        "learning_claim": False,
    }


def run(frozen: Path, sha: str, output: Path) -> dict[str, Any]:
    require_local_host()
    require(file_hash(frozen) == sha, "frozen diagnostic hash mismatch")
    receipt = read_json(frozen)
    require(
        receipt["schema"] == SCHEMA
        and receipt["protocol"] == protocol()
        and receipt["protocol_sha256"] == digest(protocol()),
        "frozen diagnostic protocol mismatch",
    )
    v = receipt["verification"]
    require(
        v == verification(Path(v["junit"]), v["commit"]),
        "diagnostic verification/source mismatch",
    )
    output = output.resolve()
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        output.name.startswith("EXP-LOCAL-D03-")
        and not output.is_relative_to(ROOT)
        and not output.exists()
        and not consumed.exists(),
        "one-use unique local D03 run required",
    )
    output.mkdir()
    write_once(
        consumed, {"sha256": sha, "run_id": output.name, "created_utc": now_utc()}
    )
    (output / "frozen.json").write_bytes(frozen.read_bytes())
    (output / "progress").mkdir()
    started = time.monotonic()
    completed = 0
    low_since: float | None = None
    low_samples = 0
    rows: list[dict[str, Any]] = []
    raw_files: list[dict[str, Any]] = []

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
        require(disk >= 5 * 1024**3 and now - started <= 10800, "disk or wall limit")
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
        write_once(
            output / "progress" / f"{serial:06}.json",
            {
                "schema": SCHEMA,
                "status": status,
                "seed": seed,
                "complete_episodes": completed,
                "total_episodes": TOTAL,
                "time_utc": now_utc(),
                "resource": resource(),
            },
        )

    write_once(
        output / "started.json",
        {
            "source": v["source"],
            "frozen_sha256": sha,
            "host": socket.gethostname(),
            "time_utc": now_utc(),
        },
    )
    try:
        mark("STARTED", None, 0)
        for seed in SEEDS:
            raw = output / f"seed-{seed}.jsonl.gz"
            with gzip.open(raw, "xt", encoding="utf-8") as f:

                def observe(
                    cfg: dict[str, Any],
                    ep_plan: EpisodePlan,
                    ep: Episode,
                    weights: Weights,
                    role: str,
                    owner: Arm | None,
                    gain: int,
                ) -> EpisodeObservation:
                    nonlocal completed
                    try:
                        obs = _observe_episode_core(
                            cfg,
                            ep_plan,
                            ep,
                            weights,
                            arm=owner if role == "train" else None,
                        )
                    except EpisodeIntegrityError as exc:
                        f.write(
                            json.dumps(
                                {"role": "invalid", "partial": exc.partial},
                                allow_nan=False,
                            )
                            + "\n"
                        )
                        f.flush()
                        raise
                    # Preserve the actual full observation even if validation fails.
                    f.write(
                        json.dumps(
                            {
                                "role": role,
                                "arm": owner,
                                "gain": gain,
                                "observation": asdict(obs),
                            },
                            allow_nan=False,
                            sort_keys=True,
                            separators=(",", ":"),
                        )
                        + "\n"
                    )
                    f.flush()
                    outcome(obs)
                    completed += 1
                    if completed % 20 == 0:
                        resource()
                    return obs

                control, weights = measurement_control(seed)
                cfg = frozen_config()
                cfg["network"]["weight_max"] = 512.0
                for ep in control.partition("validation") + control.partition(
                    "holdout"
                ):
                    obs = observe(cfg, control, ep, weights, "control", None, 1)
                    require(
                        obs.outcome
                        == ("correct" if ep.partition == "validation" else "no_output"),
                        "measurement control failed",
                    )
                ep_plan = calibration_plan(seed)
                initial: Weights = (0.05,) * 40
                trained: dict[Arm, Weights] = {}
                controls: dict[tuple[int, str], tuple[TickObservation, ...]] = {}
                for arm in ARMS:
                    vector: Weights = initial
                    for ep in ep_plan.partition("train"):
                        obs = observe(
                            frozen_config(), ep_plan, ep, vector, "train", arm, 1
                        )
                        vector = obs.weights_after
                    require(
                        (
                            vector != initial
                            if arm == "learning_on"
                            else vector == initial
                        ),
                        "learning weight/control condition failed",
                    )
                    trained[arm] = vector
                    for gain in GAINS:
                        cfg, scaled = scaled_inference(trained[arm], gain)
                        counts = {
                            k: 0
                            for k in (
                                "correct",
                                "wrong_output",
                                "multiple_outputs",
                                "no_output",
                            )
                        }
                        for ep in ep_plan.partition("holdout"):
                            obs = observe(cfg, ep_plan, ep, scaled, "probe", arm, gain)
                            require(
                                obs.weights_before == obs.weights_after == scaled
                                and not obs.reward_submitted,
                                "probe mutated weights or received reward",
                            )
                            counts[outcome(obs)] += 1
                            if arm != "learning_on":
                                actual = obs.trace
                                key = (gain, ep.episode_id)
                                if key in controls:
                                    require(
                                        controls[key] == actual,
                                        "off/sham probe mismatch",
                                    )
                                else:
                                    controls[key] = actual
                        rows.append({"seed": seed, "arm": arm, "gain": gain, **counts})
            raw_files.append(
                {
                    "path": raw.name,
                    "sha256": file_hash(raw),
                    "bytes": raw.stat().st_size,
                }
            )
            require(
                source_identity() == v["source"], "source changed during diagnostic"
            )
            mark("SEED_COMPLETE", seed, seed - SEEDS[0] + 1)
        require(completed == TOTAL, "incomplete diagnostic episode count")
        result = analyze(rows, True)
        result.update(
            {
                "source_commit": v["commit"],
                "frozen_sha256": sha,
                "raw_files": raw_files,
                "episodes": completed,
            }
        )
        write_once(output / "analysis.json", result)
        mark("COMPLETE", None, len(SEEDS) + 1)
        return result
    except (Exception, KeyboardInterrupt) as exc:
        write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
                "reason": str(exc),
                "completed_episodes": completed,
                "time_utc": now_utc(),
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
