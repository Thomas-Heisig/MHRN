"""One-use native D01-V3 topology and stimulus-transfer runner; actual spikes and sparse weights.

New seeds, four fixed variants and five matched learning conditions. No label
or scalar reaches forward commitment; no EVID promotion or autonomous topology.
"""

from __future__ import annotations

import argparse
import gzip
import json
import shutil
import socket
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path
from typing import Any, cast

import psutil

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    feedback,
    initialize,
)
from src.playground.native_hidden_topology import Wiring, wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_plan as f
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]  # guarded prospective runner
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL_SHA = "3b38537e1add28016ba8365d2fe1768017fbe70516ee1c85e46aef51647a4f8d"
TEST_NAMES = (
    "test_d01v3_frozen_seed_design_and_stronger_dropout",
    "test_d01v3_analysis_requires_both_holdouts_and_primary_not_best_variant",
    "test_degree_matched_wiring_is_seed_deterministic_and_target_blind",
    "test_original_default_graph_and_explicit_original_are_identical",
    "test_random_graph_real_native_edges_and_output_only_scope",
    "test_d01v3_native_raw_recount_binds_topology_and_both_holdouts",
)
SOURCE_PATHS = (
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


def require(c: bool, m: str) -> None:
    if not c:
        raise ValueError(m)


def applied_reward(
    condition: base.Condition,
    true: int,
    action: int | None,
    tie: float,
    random_label: int | None,
    yoked: float | None,
) -> float:
    if condition in ("learning-off", "zero"):
        return 0.0
    if condition == "yoked":
        require(yoked in (-1.0, 0.0, 1.0), "invalid yoked scalar")
        return cast(float, yoked)
    if condition == "random-label":
        require(
            type(random_label) is int and random_label in (0, 1), "missing random label"
        )
        return f.scalar(cast(int, random_label), action, tie)
    require(condition == "learn", "invalid condition")
    return f.scalar(true, action, tie)


def training_row(
    state: HiddenPolicyState,
    case: base.TrainingCase,
    task: base.Task,
    condition: base.Condition,
    scope: f.Scope,
    tie: float,
    labels: dict[tuple[int, int], tuple[int, ...]],
    yoke: tuple[float, ...],
    wiring: Wiring,
) -> tuple[HiddenPolicyState, dict[str, Any]]:
    ep = commit(
        state,
        case.stimulus,
        explore=True,
        learning=condition != "learning-off",
        plasticity_scope=scope,
        hidden_wiring=wiring,
    )
    actual = ep.commitment
    pair = (case.stimulus.a, case.stimulus.b)
    target = base.truth(task, *pair)
    environmental = f.scalar(target, actual.action, tie)
    rl = labels[pair][case.epoch] if condition == "random-label" else None
    scalar = applied_reward(
        condition,
        target,
        actual.action,
        tie,
        rl,
        yoke[state.episode] if condition == "yoked" else None,
    )
    after, updates = feedback(ep, scalar)
    delta = [
        [i, a, b]
        for i, (a, b) in enumerate(zip(state.weights, after.weights, strict=True))
        if a != b
    ]
    require(
        len(delta) == updates and (scalar != 0 or not delta),
        "native reward delta mismatch",
    )
    require(
        scope != "output_only"
        or state.weights[:HIDDEN_EDGES] == after.weights[:HIDDEN_EDGES],
        "frozen hidden edge changed",
    )
    if condition in ("learning-off", "zero"):
        require(not delta, "negative control changed weights")
    return after, {
        "phase": "train",
        "episode": state.episode,
        "epoch": case.epoch,
        "stimulus": _wire_stimulus(case.stimulus),
        "commitment": _commitment(actual),
        "external_true_target_after_commit": target,
        "external_true_reward_after_commit": environmental,
        "external_random_label_after_commit": rl,
        "applied_scalar": scalar,
        "state_before_sha256": _state_digest(state),
        "state_after_sha256": _state_digest(after),
        "weight_deltas": delta,
        "native_reward_updates": updates,
    }


def holdout_row(
    state: HiddenPolicyState,
    stim: NativeStimulus,
    task: base.Task,
    scope: f.Scope,
    i: int,
    split: f.Split,
    wiring: Wiring,
) -> dict[str, Any]:
    ep = commit(
        state,
        stim,
        explore=False,
        learning=False,
        plasticity_scope=scope,
        hidden_wiring=wiring,
    )
    require(ep.circuit.weights() == state.weights, "probe unexpectedly mutated weights")
    target = base.truth(task, stim.a, stim.b)
    actual = ep.commitment
    return {
        "phase": "holdout",
        "split": split,
        "index": i,
        "stimulus": _wire_stimulus(stim),
        "commitment": _commitment(actual),
        "external_true_target_after_commit": target,
        "state_before_sha256": _state_digest(state),
        "state_after_sha256": _state_digest(state),
        "weight_deltas": [],
        "native_reward_updates": 0,
        "learning": False,
        "correct": actual.action == target,
        "covered": actual.action is not None,
    }


def header(
    task: base.Task,
    seed: int,
    cond: base.Condition,
    topology: f.Topology,
    scope: f.Scope,
    tie: float,
    state: HiddenPolicyState,
) -> dict[str, Any]:
    return {
        "schema": f.SCHEMA,
        "variant": f.name(topology, scope),
        "topology": topology,
        "hidden_wiring": [list(row) for row in f.wiring(topology, seed)],
        "hidden_wiring_sha256": wiring_digest(f.wiring(topology, seed)),
        "scope": scope,
        "tie_scalar": tie,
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
    topology: f.Topology,
    scope: f.Scope,
    tie: float,
    reference_rewards: tuple[float, ...],
) -> tuple[tuple[f.Score, ...], tuple[float, ...]]:
    state = initialize(seed)
    wiring = f.wiring(topology, seed)
    c = build_circuit(state, hidden_wiring=wiring)
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in g} for g in c.hidden)
    outputs = tuple({str(n) for n in g} for g in c.outputs)
    labels = base.random_labels(seed)
    yoke = base.yoked_rewards(seed, reference_rewards) if condition == "yoked" else ()
    rewards: list[float] = []
    scores: list[f.Score] = []
    with gzip.open(raw, "rt", encoding="utf-8") as file:
        require(
            json.loads(file.readline())
            == header(task, seed, condition, topology, scope, tie, state),
            "wrong arm header",
        )
        for i, case in enumerate(base.training_cases(seed)):
            row = json.loads(file.readline())
            require(
                row["phase"] == "train"
                and row["episode"] == i
                and row["epoch"] == case.epoch
                and row["stimulus"] == _wire_stimulus(case.stimulus)
                and row["state_before_sha256"] == _state_digest(state),
                "invalid training order/state",
            )
            action = _recount_commitment(row, hidden, outputs, ids)
            if i in (0, base.TRAIN_EPISODES - 1):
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
            reward = f.scalar(target, action, tie)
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
            correct = covered = 0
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
            scores.append(
                f.Score(
                    f.name(topology, scope),
                    task,
                    seed,
                    condition,
                    split,
                    correct,
                    covered,
                )
            )
        require(not file.readline(), "unexpected raw rows")
    return tuple(scores), tuple(rewards)


def source_identity() -> dict[str, Any]:
    ident = d03.source_identity()
    ident["topology_transfer_files_sha256"] = {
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
    require(set(TEST_NAMES) <= passed, "factorial tests missing")
    return {
        "schema": f.SCHEMA,
        "source": source_identity(),
        "prior_verification": v,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit_sha,
    }


def freeze(junit: Path, commit_sha: str, out: Path) -> str:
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
            "authorization_basis": "Owner requests autonomous overnight experiments and D01 unchanged acceptance thresholds; new fixed topology/transfer candidate on unobserved seeds 41301-41312; one-use local DATA candidate, no human prereg review, no prior run authorization reused",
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
    output = output.resolve()
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        output.name.startswith("EXP-LOCAL-D01V3-")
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
        for topology, scope in f.VARIANTS:
            tie = -1.0
            variant = f.name(topology, scope)
            for task in base.TASKS:
                for seed in f.SEEDS:
                    wiring = f.wiring(topology, seed)
                    reference: tuple[float, ...] = ()
                    labels = base.random_labels(seed)
                    for condition in base.CONDITIONS:
                        yoke = (
                            base.yoked_rewards(seed, reference)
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

                            write(
                                header(
                                    task, seed, condition, topology, scope, tie, state
                                )
                            )
                            for i, case in enumerate(base.training_cases(seed)):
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
                        arm_scores, rewards = recount_arm(
                            raw, task, seed, condition, topology, scope, tie, reference
                        )
                        scores.extend(arm_scores)
                        files.append(
                            {
                                "path": raw.relative_to(output).as_posix(),
                                "sha256": d03.file_hash(raw),
                                "bytes": raw.stat().st_size,
                                "scores": [asdict(score) for score in arm_scores],
                                "hidden_wiring_sha256": wiring_digest(wiring),
                                "final_state_sha256": _state_digest(state),
                            }
                        )
                        if condition == "learn":
                            reference = rewards
                        mark("ARM_COMPLETE", variant, task, seed, condition)
                    require(source_identity() == v["source"], "source changed")
        require(
            train == f.TRAIN_COUNT and probe == f.HOLDOUT_COUNT, "incomplete factorial"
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
                    if k not in ("arm_scores", "raw_files")
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
