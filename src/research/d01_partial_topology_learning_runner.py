"""One-use V4c2 native readout recruitment runner. Actual native spikes and sparse weights.

Fixed partial perturbation, matched XOR controls, reserved confirmation seeds, no EVID.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import shutil
import socket
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path
from typing import Any, Literal

import psutil

from src.playground.native_hidden_coincidence import (
    DRIVE,
    HIDDEN_EDGES,
    TICKS,
    HiddenPolicyState,
    build_circuit,
    commit,
    initialize,
)
from src.playground.native_hidden_topology import original_wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_partial_topology_learning_plan as f
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]  # guarded prospective runner
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import (
    applied_reward,
    holdout_row,
    require,
    training_row,
)

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL_SHA = "a325a2ad836d6d754ec43637dd46671ab1c1e3b2472c32a169b8b11a8b064d79"
TEST_NAMES = (
    "test_v4c2_frozen_followup_and_selection",
    "test_v4c2_no_cherry_picking_and_silence_distinct",
    "test_v4c2_native_sentinel_and_recount",
    "test_v4c2_guard_receipt_rejects_failure_or_mutation",
)
SOURCE_PATHS = (
    "src/research/d01_partial_topology_learning_plan.py",
    "src/research/d01_partial_topology_confirmation_plan.py",
    "src/research/d01_partial_topology_confirmation_runner.py",
    "src/research/d01_partial_topology_calibration_plan.py",
    "src/research/d01_readout_recruitment_plan.py",
    "src/research/d01_partial_topology_learning_runner.py",
    "tests/test_d01_partial_topology_learning_plan.py",
    "tests/test_d01_partial_topology_learning_runner.py",
    "src/research/d01_topology_transfer_plan.py",
    "src/research/d01_topology_transfer_runner.py",
    "tests/test_d01_topology_transfer_plan.py",
    "tests/test_d01_topology_transfer_runner.py",
    "tests/test_native_hidden_topology.py",
    "src/storage/core_restore.py",
    "src/learning/learning_engine.py",
    "src/playground/native_hidden_coincidence.py",
    "src/playground/native_hidden_topology.py",
)


def sentinel() -> dict[str, Any]:
    """Separate engineering-only current injection with fixed positive/negative controls."""
    observations: list[dict[str, Any]] = []
    for seed in (61401, 61402):
        for rail in (None, 0, 1):
            state = initialize(seed)
            circuit = build_circuit(state, hidden_wiring=original_wiring())
            counts = [0, 0]
            raw: list[list[str]] = []
            for t in range(TICKS):
                injected = (
                    {n: DRIVE for n in circuit.outputs[rail]}
                    if t == 0 and rail is not None
                    else {}
                )
                circuit.network.inject_current_batch(injected)
                step = circuit.network.step()
                spikes = tuple(step.spike_ids)
                raw.append([str(x) for x in spikes])
                for i, group in enumerate(circuit.outputs):
                    counts[i] += len(set(group).intersection(step.output_spike_ids))
            require(circuit.weights() == state.weights, "sentinel modified weights")
            require(
                (
                    counts == [0, 0]
                    if rail is None
                    else counts[rail] > 0 and counts[1 - rail] == 0
                ),
                "sentinel spike chain failed",
            )
            observations.append(
                {
                    "seed": seed,
                    "injected_rail": rail,
                    "output_counts": counts,
                    "spikes": raw,
                }
            )
    return {
        "classification": "ENGINEERING_SENTINEL_NOT_SCIENTIFIC_DATA",
        "observations": observations,
        "passed": True,
    }


def header(
    task: base.Task,
    seed: int,
    cond: base.Condition,
    variant: str,
    state: HiddenPolicyState,
) -> dict[str, Any]:
    f.validate(seed, variant)
    wiring = f.wiring(seed, variant)
    return {
        "schema": f.SCHEMA,
        "budget": 160,
        "topology": variant,
        "hidden_wiring": [list(row) for row in wiring],
        "hidden_wiring_sha256": wiring_digest(wiring),
        "scope": "output_only",
        "tie_scalar": f.TIE,
        "task": task,
        "seed": seed,
        "condition": cond,
        "initial_state": json.loads(state.snapshot()),
    }


def recount_arm(
    raw: Path,
    task: base.Task,
    seed: int,
    condition: base.Condition,
    variant: str,
    reference_rewards: tuple[float, ...],
) -> tuple[tuple[f.Score, ...], tuple[float, ...], dict[str, dict[str, int]], str]:
    state = initialize(seed)
    wiring = f.wiring(seed, variant)
    scope: Literal["output_only"] = "output_only"
    tie = f.TIE
    c = build_circuit(state, hidden_wiring=wiring)
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in g} for g in c.hidden)
    outputs = tuple({str(n) for n in g} for g in c.outputs)
    labels = f.random_labels(seed)
    yoke = f.yoked_rewards(seed, reference_rewards) if condition == "yoked" else ()
    rewards: list[float] = []
    scores: list[f.Score] = []
    row_silence: dict[str, dict[str, int]] = {}
    prefix = hashlib.sha256()
    with gzip.open(raw, "rt", encoding="utf-8") as file:
        require(
            json.loads(file.readline())
            == header(task, seed, condition, variant, state),
            "wrong arm header",
        )
        cases = f.training_cases(seed)
        for i, case in enumerate(cases):
            row = json.loads(file.readline())
            if i < 320:
                prefix.update(base.canonical_bytes(row) + b"\n")
            require(
                row["phase"] == "train"
                and row["episode"] == i
                and row["epoch"] == case.epoch
                and row["stimulus"] == _wire_stimulus(case.stimulus)
                and row["state_before_sha256"] == _state_digest(state),
                "invalid training order/state",
            )
            action = _recount_commitment(row, hidden, outputs, ids)
            if i in (0, len(cases) - 1):
                replay = commit(
                    state,
                    case.stimulus,
                    explore=True,
                    learning=condition != "learning-off",
                    plasticity_scope=scope,
                    hidden_wiring=wiring,
                )
                require(
                    _commitment(replay.commitment) == row["commitment"],
                    "native training replay mismatch",
                )
                if replay.engine is not None:
                    replay.engine.detach()
            pair = (case.stimulus.a, case.stimulus.b)
            target = base.truth(task, *pair)
            reward = tie if action is None else base.reward(target, action)
            rl = labels[pair][case.epoch] if condition == "random-label" else None
            scalar = applied_reward(
                condition,
                target,
                action,
                tie,
                rl,
                yoke[i] if condition == "yoked" else None,
            )
            require(
                row["external_true_target_after_commit"] == target
                and row["external_true_reward_after_commit"] == reward
                and row["external_random_label_after_commit"] == rl
                and row["applied_scalar"] == scalar,
                "external reward mismatch",
            )
            weights = list(state.weights)
            seen: set[int] = set()
            for k, old, new in row["weight_deltas"]:
                require(
                    type(k) is int
                    and 0 <= k < len(weights)
                    and k not in seen
                    and weights[k] == old
                    and new != old
                    and (scope != "output_only" or k >= HIDDEN_EDGES),
                    "invalid native sparse delta or frozen edge",
                )
                weights[k] = new
                seen.add(k)
            require(
                len(seen) == row["native_reward_updates"] and (scalar != 0 or not seen),
                "invalid update count",
            )
            state = HiddenPolicyState(seed, i + 1, tuple(weights))
            require(
                row["state_after_sha256"] == _state_digest(state),
                "weight chain mismatch",
            )
            rewards.append(reward)
        for split in f.SPLITS:
            correct = covered = silent = 0
            row_silence[split] = {f"{a}{b}": 0 for a, b in base.PAIRS}
            for i, stim in enumerate(f.holdout_cases(seed, split)):
                row = json.loads(file.readline())
                require(
                    row["phase"] == "holdout"
                    and row["split"] == split
                    and row["index"] == i
                    and row["stimulus"] == _wire_stimulus(stim)
                    and row["state_before_sha256"]
                    == row["state_after_sha256"]
                    == _state_digest(state)
                    and row["learning"] is False
                    and row["native_reward_updates"] == 0
                    and not row["weight_deltas"],
                    "invalid holdout state",
                )
                action = _recount_commitment(row, hidden, outputs, ids)
                if i in (0, base.HOLDOUT_EPISODES - 1):
                    replay = commit(
                        state,
                        stim,
                        explore=False,
                        learning=False,
                        plasticity_scope=scope,
                        hidden_wiring=wiring,
                    )
                    require(
                        _commitment(replay.commitment) == row["commitment"],
                        "native holdout replay mismatch",
                    )
                target = base.truth(task, stim.a, stim.b)
                require(
                    row["external_true_target_after_commit"] == target
                    and row["correct"] == (action == target)
                    and row["covered"] == (action is not None),
                    "scoring mismatch",
                )
                correct += int(action == target)
                covered += int(action is not None)
                zero = row["commitment"]["output_counts"] == [0, 0]
                silent += int(zero)
                row_silence[split][f"{stim.a}{stim.b}"] += int(zero)
            scores.append(
                f.Score(
                    variant,
                    task,
                    seed,
                    condition,
                    split,
                    correct,
                    covered,
                    silent,
                )
            )
        require(not file.readline(), "unexpected raw rows")
    return tuple(scores), tuple(rewards), row_silence, prefix.hexdigest()


def source_identity() -> dict[str, Any]:
    ident = d03.source_identity()
    ident["readout_recruitment_files_sha256"] = {
        p: d03.file_hash(ROOT / p) for p in SOURCE_PATHS
    }
    return ident


def verification(junit: Path, commit_sha: str) -> dict[str, Any]:
    v = d03.verification(junit, commit_sha)
    passed = {
        e.attrib["name"]
        for e in ET.parse(junit).getroot().iter("testcase")
        if not any(e.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= passed, "V4c2 specific tests missing")
    return {
        "schema": f.SCHEMA,
        "source": source_identity(),
        "prior_verification": v,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit_sha,
    }


def seed_receipt(path: Path) -> dict[str, Any]:
    require(
        path.is_file() and not path.is_symlink(), "seed receipt missing or indirect"
    )
    resolved = path.resolve(strict=True)
    require(
        not resolved.is_relative_to(ROOT),
        "seed receipt must be local external metadata",
    )
    value = d03.read_json(resolved)
    require(
        value.get("classification")
        == "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA"
        and value.get("seeds") == list(range(41701, 41709)) + list(f.SEEDS)
        and value.get("invalid") == []
        and value.get("collisions") == []
        and type(value.get("unique_parsed_metadata")) is int
        and value["unique_parsed_metadata"] >= 534,
        "seed receipt does not establish collision-free local scope",
    )
    return {
        "path": str(resolved),
        "sha256": d03.file_hash(resolved),
        "unique_parsed_metadata": value["unique_parsed_metadata"],
    }


def activity_receipt(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and not path.resolve().is_relative_to(ROOT),
        "external independent activity recount missing",
    )
    val = d03.read_json(path)
    require(
        val.get("status") == "CONFIRMED_ACTIVITY_OPPORTUNITY"
        and val.get("selected") == "partial-1"
        and val.get("source_commit") == f.GUARD_COMMIT
        and val.get("complete_arms") == 36
        and val.get("probes") == 3456
        and val.get("native_ticks") == 41472
        and val.get("confirmation_activity_run") is True
        and val.get("learning_run") is False
        and val.get("independent_raw_and_selection_recount") is True
        and val.get("output_scores_used") is False
        and val.get("evidence_promoted") is False,
        "independent activity guard not confirmed",
    )
    parent = path.parent / "EXP-LOCAL-D01V4C1-CALIBRATION-20270102"
    frozen = parent / "frozen.json"
    analysis = parent / "analysis.json"
    require(
        d03.file_hash(frozen) == val["freeze_sha256"]
        and d03.file_hash(analysis) == val["analysis_sha256"],
        "prior activity raw receipt mismatch",
    )
    p = d03.read_json(frozen)
    a = d03.read_json(analysis)
    require(
        p["protocol_sha256"] == f.GUARD_PROTOCOL_SHA
        and p["verification"]["commit"] == f.GUARD_COMMIT
        and p["protocol"]["prospective_learning_followup"]
        == f.protocol()["precommitted_followup"]
        and a["selected"] == "partial-1"
        and a["status"] == val["status"]
        and a["complete_arms"] == 36
        and a["confirmation_activity_run"] is True
        and a["learning_run"] is False
        and a["candidates"] == val["candidates"],
        "activity guard does not bind precommitted design",
    )
    require(len(a["raw_files"]) == 36, "activity raw arms missing")
    for row in a["raw_files"]:
        raw = parent / row["path"]
        require(
            raw.resolve().is_relative_to(parent.resolve())
            and raw.is_file()
            and not raw.is_symlink()
            and raw.stat().st_size == row["bytes"]
            and d03.file_hash(raw) == row["sha256"],
            "activity raw arm changed",
        )
    return {
        "path": str(path.resolve(strict=True)),
        "sha256": d03.file_hash(path),
        "guard_freeze_sha256": val["freeze_sha256"],
        "guard_analysis_sha256": val["analysis_sha256"],
    }


def freeze(
    junit: Path, commit_sha: str, out: Path, seed_check: Path, activity: Path
) -> str:
    d03.require_local_host()
    v = verification(junit, commit_sha)
    plan = f.protocol()
    require(base.digest(plan) == PROPOSAL_SHA, "prospective protocol changed")
    d03.write_once(
        out,
        {
            "schema": f.SCHEMA,
            "created_utc": d03.now_utc(),
            "protocol": plan,
            "protocol_sha256": base.digest(plan),
            "verification": v,
            "sentinel": sentinel(),
            "seed_receipt": seed_receipt(seed_check),
            "activity_receipt": activity_receipt(activity),
            "authorization_basis": "Owner requested autonomous overnight experiments; fixed partial-1 on reserved 41801-41812, prior independent activity guard and precommitted XOR plan required; one-use data candidate, no human prereg review or reused authorization",
        },
    )
    return d03.file_hash(out)


def run(frozen: Path, sha: str, output: Path) -> dict[str, Any]:
    d03.require_local_host()
    require(d03.file_hash(frozen) == sha, "frozen SHA mismatch")
    packet = d03.read_json(frozen)
    require(
        packet["schema"] == f.SCHEMA
        and packet["protocol"] == f.protocol()
        and packet["protocol_sha256"] == PROPOSAL_SHA,
        "protocol mismatch",
    )
    v = packet["verification"]
    require(
        v == verification(Path(v["junit"]), v["commit"]), "source/local QA mismatch"
    )
    require(packet["sentinel"] == sentinel(), "engineering sentinel changed")
    seed_check = packet["seed_receipt"]
    require(
        seed_receipt(Path(seed_check["path"])) == seed_check, "seed receipt changed"
    )
    prior = packet["activity_receipt"]
    require(prior == activity_receipt(Path(prior["path"])), "activity receipt changed")
    output = output.resolve()
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        output.name.startswith("EXP-LOCAL-D01V4C2-")
        and not output.is_relative_to(ROOT)
        and not output.exists()
        and not consumed.exists(),
        "one-use unique local factorial output",
    )
    output.mkdir()
    d03.write_once(
        consumed, {"sha256": sha, "run_id": output.name, "created_utc": d03.now_utc()}
    )
    (output / "frozen.json").write_bytes(frozen.read_bytes())
    (output / "seed-check.json").write_bytes(Path(seed_check["path"]).read_bytes())
    (output / "activity-recount.json").write_bytes(Path(prior["path"]).read_bytes())
    require(
        d03.file_hash(output / "activity-recount.json") == prior["sha256"],
        "activity recount changed during archive",
    )
    require(
        d03.file_hash(output / "seed-check.json") == seed_check["sha256"],
        "seed receipt changed during archival",
    )
    (output / "arms").mkdir()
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
    train = probe = serial = 0
    scores: list[f.Score] = []
    files: list[dict[str, Any]] = []

    def resource() -> dict[str, Any]:
        now = time.monotonic()
        ram = psutil.virtual_memory().available
        disk = shutil.disk_usage(output).free
        require(
            disk >= f.DISK_RESERVE and now - started <= f.WALL_SECONDS,
            "resource disk or wall limit",
        )
        require(ram >= f.RAM_RESERVE, "host RAM reserve below 4 GiB")
        return {
            "available_ram": ram,
            "free_disk": disk,
            "rss": psutil.Process().memory_info().rss,
            "elapsed": now - started,
        }

    def mark(
        status: str,
        variant: str | None = None,
        task: str | None = None,
        seed: int | None = None,
        condition: str | None = None,
    ) -> None:
        nonlocal serial
        serial += 1
        d03.write_once(
            output / "progress" / f"{serial:08}.json",
            {
                "schema": f.SCHEMA,
                "status": status,
                "variant": variant,
                "task": task,
                "seed": seed,
                "condition": condition,
                "completed_arms": len(scores) // 2,
                "complete_episodes": train + probe,
                "total_episodes": f.TRAIN_COUNT + f.HOLDOUT_COUNT,
                "total_arms": f.N_ARMS,
                "time_utc": d03.now_utc(),
                "resource": resource(),
            },
        )

    try:
        mark("STARTED")
        for variant in f.VARIANTS:
            tie = f.TIE
            scope: Literal["output_only"] = "output_only"
            for task in f.TASKS:
                for seed in f.SEEDS:
                    wiring = f.wiring(seed, variant)
                    reference: tuple[float, ...] = ()
                    labels = f.random_labels(seed)
                    for condition in base.CONDITIONS:
                        yoke = (
                            f.yoked_rewards(seed, reference)
                            if condition == "yoked"
                            else ()
                        )
                        state = initialize(seed)
                        raw = (
                            output
                            / "arms"
                            / f"{variant.replace('/','-')}-{task}-{seed}-{condition}.jsonl.gz"
                        )
                        with gzip.open(raw, "xt", encoding="utf-8") as file:

                            def write(row: object) -> None:
                                file.write(
                                    json.dumps(
                                        row,
                                        sort_keys=True,
                                        separators=(",", ":"),
                                        allow_nan=False,
                                    )
                                    + "\n"
                                )

                            write(header(task, seed, condition, variant, state))
                            for i, case in enumerate(f.training_cases(seed)):
                                state, row = training_row(
                                    state,
                                    case,
                                    task,
                                    condition,
                                    scope,
                                    tie,
                                    labels,
                                    yoke,
                                    wiring,
                                )
                                write(row)
                                train += 1
                                if (i + 1) % 40 == 0:
                                    file.flush()
                                    mark("TRAINING", variant, task, seed, condition)
                                elif (i + 1) % 20 == 0:
                                    resource()
                            for split in f.SPLITS:
                                for i, stim in enumerate(f.holdout_cases(seed, split)):
                                    write(
                                        holdout_row(
                                            state, stim, task, scope, i, split, wiring
                                        )
                                    )
                                    probe += 1
                                    if (i + 1) % 20 == 0:
                                        resource()
                        arm_scores, rewards, silence_by_row, prefix_sha = recount_arm(
                            raw, task, seed, condition, variant, reference
                        )
                        scores.extend(arm_scores)
                        files.append(
                            {
                                "path": raw.relative_to(output).as_posix(),
                                "sha256": d03.file_hash(raw),
                                "bytes": raw.stat().st_size,
                                "scores": [asdict(score) for score in arm_scores],
                                "silence_by_truth_row_and_split": silence_by_row,
                                "first_80_epoch_rows_sha256": prefix_sha,
                                "hidden_wiring_sha256": wiring_digest(wiring),
                                "final_state_sha256": _state_digest(state),
                            }
                        )
                        if condition == "learn":
                            reference = rewards
                        mark("ARM_COMPLETE", variant, task, seed, condition)
                    require(source_identity() == v["source"], "source changed")
        require(
            train == f.TRAIN_COUNT and probe == f.HOLDOUT_COUNT,
            "incomplete V4c2 factorial",
        )
        require(source_identity() == v["source"], "source changed before analysis")
        answer = f.analyze(scores)
        answer.update(
            {
                "source_commit": v["commit"],
                "frozen_sha256": sha,
                "raw_files": files,
                "train_episodes": train,
                "holdout_episodes": probe,
            }
        )
        d03.write_once(output / "analysis.json", answer)
        mark("COMPLETE")
        return answer
    except (Exception, KeyboardInterrupt) as exc:
        d03.write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
                "reason": str(exc),
                "completed_arms": len(scores) // 2,
                "train": train,
                "holdout": probe,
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
    make.add_argument("--seed-check", type=Path, required=True)
    make.add_argument("--activity", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--frozen", type=Path, required=True)
    execute.add_argument("--sha256", required=True)
    execute.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        print(freeze(args.junit, args.commit, args.out, args.seed_check, args.activity))
    else:
        print(
            json.dumps(
                {
                    k: v
                    for k, v in run(args.frozen, args.sha256, args.output).items()
                    if k not in ("arm_scores", "raw_files")
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
