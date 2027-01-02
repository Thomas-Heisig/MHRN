"""One-use, local native V7 runner. No claims before complete data-only review."""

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
from typing import Any

import psutil

from src.homeostasis.synaptic_scaling import apply_synaptic_scaling
from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    MAX_WEIGHT,
    TICKS,
    HiddenCommitment,
    HiddenPolicyState,
    build_circuit,
    commit,
    feedback,
    initialize,
)
from src.playground.native_hidden_topology import wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_v7_severe_exposure_plan as p
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import require

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "271d4d666f84b1f22f97cf2e7c8bca41106a521749ddf8a7bad7ca755874afe6"
SOURCE_PATHS = (
    "src/learning/learning_engine.py",
    "src/homeostasis/synaptic_scaling.py",
    "src/research/d01_v7_severe_exposure_plan.py",
    "src/research/d01_v7_severe_exposure_runner.py",
    "tests/test_d01_v7_severe_exposure.py",
    "src/playground/native_hidden_coincidence.py",
    "src/playground/native_hidden_topology.py",
    "src/research/d01_partial_topology_calibration_plan.py",
    "src/research/d01_native_runner.py",
)
TEST_NAMES = (
    "test_v7_plan_complete_fixed_matrix_and_splits",
    "test_v7_native_window_scaling_and_frozen_scope",
    "test_v7_yoked_factors_are_replayed_and_fixed_is_inert",
    "test_v7_analysis_missing_or_failed_seed",
)


def identity() -> dict[str, Any]:
    value = d03.source_identity()
    value["v7_exposure_source_sha256"] = {
        x: d03.file_hash(ROOT / x) for x in SOURCE_PATHS
    }
    return value


def verification(junit: Path, commit_sha: str) -> dict[str, Any]:
    v = d03.verification(junit, commit_sha)
    passed = {
        e.attrib["name"]
        for e in ET.parse(junit).getroot().iter("testcase")
        if not any(e.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= passed, "V7 specific tests missing")
    return {
        "source": identity(),
        "prior_verification": v,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit_sha,
    }


def seed_receipt(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and not path.resolve().is_relative_to(ROOT),
        "external seed audit required",
    )
    x = d03.read_json(path)
    require(
        x.get("classification") == "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA"
        and x.get("seeds") == list(p.SEEDS)
        and x.get("invalid") == []
        and x.get("collisions") == []
        and x.get("unique_parsed_metadata", 0) >= 693,
        "seed collision/invalid metadata",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": d03.file_hash(path)}


def freeze(junit: Path, commit_sha: str, seed: Path, out: Path) -> str:
    d03.require_local_host()
    require(
        base.digest(p.protocol()) == PLAN_SHA
        and not out.exists()
        and not out.resolve().is_relative_to(ROOT),
        "freeze or plan mismatch",
    )
    d03.write_once(
        out,
        {
            "protocol": p.protocol(),
            "protocol_sha256": PLAN_SHA,
            "verification": verification(junit, commit_sha),
            "seed_receipt": seed_receipt(seed),
            "created_utc": d03.now_utc(),
            "authorization_basis": "Owner requested continued local SNN learning research; new source-bound study, no EVID or release.",
        },
    )
    return d03.file_hash(out)


def resource(proc: psutil.Process, out: Path, start: float) -> None:
    require(
        psutil.virtual_memory().available >= 4 * 1024**3
        and shutil.disk_usage(out).free >= 8 * 1024**3
        and proc.memory_info().rss <= 8 * 1024**3
        and time.monotonic() - start < 2700,
        "resource/time cap",
    )


def native_arrays(trace: HiddenCommitment) -> dict[str, Any]:
    value = {
        "neuron_ids": [str(n) for n in trace.neuron_ids],
        "voltage": trace.voltage_trace,
        "adaptation": trace.adaptation_trace,
        "external_current": trace.current_trace,
    }
    require(
        base.digest(value) == _commitment(trace)["state_trace_sha256"],
        "raw state trace hash mismatch",
    )
    return value


def train_row(
    state: HiddenPolicyState,
    case: base.TrainingCase,
    variant: str,
    arm: str,
    labels: dict[tuple[int, int], tuple[int, ...]],
    rewards: tuple[float, ...],
    donor_factors: tuple[tuple[float, ...], ...],
    window_counts: tuple[int, ...],
) -> tuple[HiddenPolicyState, dict[str, Any], tuple[int, ...]]:
    require((variant, arm) in p.MATRIX, "unregistered arm")
    ep = commit(
        state,
        case.stimulus,
        explore=True,
        learning=arm != "learning-off",
        plasticity_scope="output_only",
        hidden_wiring=p.wiring(state.seed, variant),
    )
    actual = ep.commitment
    hidden_ids = tuple(n for group in ep.circuit.hidden for n in group)
    sources = tuple(
        n for variable in ep.circuit.inputs for rail in variable for n in rail
    )
    require(len(hidden_ids) == len(sources) == 16 and len(window_counts) == 16, "scope")
    counts = tuple(
        old + sum(n in tick for tick in actual.spikes)
        for n, old in zip(hidden_ids, window_counts, strict=True)
    )
    pair = (case.stimulus.a, case.stimulus.b)
    target = base.truth("XOR", *pair)
    label = labels[pair][case.epoch] if arm == "random-label" else target
    scalar = (
        0.0
        if arm == "learning-off"
        else (
            rewards[state.episode]
            if arm == "reward-yoked"
            else 1.0 if actual.action == label else -1.0
        )
    )
    edges = ep.circuit.edges[HIDDEN_EDGES:]
    e = (
        tuple(ep.engine.get_eligibility(*edge, TICKS - 1) for edge in edges)
        if ep.engine is not None
        else (0.0,) * len(edges)
    )
    rewarded, updates = feedback(ep, scalar)
    expected = state.weights[:HIDDEN_EDGES] + tuple(
        (
            min(MAX_WEIGHT, max(0.0, w + 3.65 * scalar * trace))
            if abs(trace) > 1e-12
            else w
        )
        for w, trace in zip(state.weights[HIDDEN_EDGES:], e, strict=True)
    )
    require(rewarded.weights == expected, "native reward weight recount mismatch")
    reward_delta = [
        [i, a, b]
        for i, (a, b) in enumerate(zip(state.weights, rewarded.weights, strict=True))
        if a != b
    ]
    require(
        len(reward_delta) == updates and (scalar != 0 or not reward_delta),
        "reward delta",
    )
    window: dict[str, Any] | None = None
    after = rewarded
    if rewarded.episode % p.WINDOW_EPISODES == 0:
        slot = rewarded.episode // p.WINDOW_EPISODES - 1
        factors = (
            (1.0,) * 16
            if arm in ("native", "native-no-severe")
            else (
                donor_factors[slot]
                if arm == "open-yoked"
                else tuple(p.PARAMS.factor(x) for x in counts)
            )
        )
        rows = apply_synaptic_scaling(
            ep.circuit.network,
            dict(zip(hidden_ids, factors, strict=True)),
            sources,
            p.PARAMS,
        )
        require(len(rows) == HIDDEN_EDGES, "wrong scaling edge count")
        indexed = {edge: i for i, edge in enumerate(ep.circuit.edges[:HIDDEN_EDGES])}
        scale_by_index = {indexed[x.source, x.target]: x for x in rows}
        require(set(scale_by_index) == set(range(HIDDEN_EDGES)), "wrong scaling scope")
        after = HiddenPolicyState(state.seed, rewarded.episode, ep.circuit.weights())
        require(
            after.weights[HIDDEN_EDGES:] == rewarded.weights[HIDDEN_EDGES:],
            "scaling changed output",
        )
        for i, x in scale_by_index.items():
            require(
                x.before == rewarded.weights[i] and x.after == after.weights[i],
                "scaling mismatch",
            )
        window = {
            "slot": slot,
            "counts": list(counts),
            "hidden_ids": [str(n) for n in hidden_ids],
            "factors": list(factors),
            "factor_donor": p.donor(state.seed) if arm == "open-yoked" else None,
            "rows": [
                [i, str(x.source), str(x.target), x.before, x.after, x.factor]
                for i, x in sorted(scale_by_index.items())
            ],
        }
        counts = (0,) * 16
    return (
        after,
        {
            "phase": "train",
            "episode": state.episode,
            "epoch": case.epoch,
            "stimulus": _wire_stimulus(case.stimulus),
            "commitment": _commitment(actual),
            "native_arrays": native_arrays(actual),
            "target_after_commit": target,
            "label_after_commit": label,
            "reward": scalar,
            "eligibility": list(e),
            "before": _state_digest(state),
            "after_reward": _state_digest(rewarded),
            "after": _state_digest(after),
            "reward_weight_deltas": reward_delta,
            "native_reward_updates": updates,
            "scaling": window,
        },
        counts,
    )


def arm_run(
    seed: int,
    variant: str,
    arm: str,
    reference: tuple[float, ...],
    donor_factors: tuple[tuple[float, ...], ...],
    out: Path,
    proc: psutil.Process,
    start: float,
) -> tuple[
    list[p.Score], tuple[float, ...], tuple[tuple[float, ...], ...], dict[str, Any]
]:
    state = initialize(seed)
    c = build_circuit(state, hidden_wiring=p.wiring(seed, variant))
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in group} for group in c.hidden)
    outputs = tuple({str(n) for n in group} for group in c.outputs)
    labels = p.random_labels(seed)
    yoke = (
        tuple(reference[i] for i in p.reward_order(seed))
        if arm == "reward-yoked"
        else ()
    )
    scores: list[p.Score] = []
    rewards: list[float] = []
    factor_rows: list[tuple[float, ...]] = []
    counts: tuple[int, ...] = (0,) * 16
    changes = 0
    raw = out / "arms" / f"{variant}-{seed}-{arm}.jsonl.gz"

    def log(file: Any, row: dict[str, Any]) -> None:
        file.write(
            json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n"
        )

    with gzip.open(raw, "xt", encoding="utf-8") as file:
        log(
            file,
            {
                "phase": "header",
                "seed": seed,
                "variant": variant,
                "arm": arm,
                "initial_state": json.loads(state.snapshot()),
                "hidden_groups": [sorted(g) for g in hidden],
                "hidden_order": [str(n) for group in c.hidden for n in group],
                "input_order": [
                    str(n) for variable in c.inputs for rail in variable for n in rail
                ],
                "output_groups": [sorted(g) for g in outputs],
                "neuron_ids": sorted(ids),
                "edges": [[str(a), str(b)] for a, b in c.edges],
                "wiring_sha256": wiring_digest(p.wiring(seed, variant)),
                "reward_rate": 3.65,
                "epsilon": 1e-12,
                "weight_max": MAX_WEIGHT,
                "window_episodes": p.WINDOW_EPISODES,
            },
        )
        for case in p.training(seed, not arm.endswith("-no-severe")):
            if state.episode % 32 == 0:
                resource(proc, out, start)
            state, row, counts = train_row(
                state, case, variant, arm, labels, yoke, donor_factors, counts
            )
            _recount_commitment(row, hidden, outputs, ids)
            rewards.append(row["reward"])
            log(file, row)
            if row["scaling"] is not None:
                factor_rows.append(tuple(row["scaling"]["factors"]))
                changes += sum(x[3] != x[4] for x in row["scaling"]["rows"])
        require(
            state.episode == p.TRAIN and counts == (0,) * 16 and len(factor_rows) == 80,
            "incomplete training",
        )
        for split in p.SPLITS:
            correct = covered = silent = 0
            for i, stim in enumerate(p.heldout(seed, split)):
                if i % 16 == 0:
                    resource(proc, out, start)
                ep = commit(
                    state,
                    stim,
                    explore=False,
                    learning=False,
                    plasticity_scope="output_only",
                    hidden_wiring=p.wiring(seed, variant),
                )
                require(
                    ep.circuit.weights() == state.weights, "holdout changed weights"
                )
                target = base.truth("XOR", stim.a, stim.b)
                row = {
                    "phase": "holdout",
                    "split": split,
                    "i": i,
                    "stimulus": _wire_stimulus(stim),
                    "commitment": _commitment(ep.commitment),
                    "native_arrays": native_arrays(ep.commitment),
                    "target_after_commit": target,
                    "state_sha256": _state_digest(state),
                }
                action = _recount_commitment(row, hidden, outputs, ids)
                correct += int(action == target)
                covered += int(action is not None)
                silent += int(ep.commitment.output_counts == (0, 0))
                log(file, row)
            scores.append(p.Score(variant, seed, arm, split, correct, covered, silent))
        log(
            file,
            {
                "phase": "footer",
                "final_state": json.loads(state.snapshot()),
                "final_sha256": _state_digest(state),
                "scores": [asdict(x) for x in scores],
                "hidden_weight_changes": changes,
            },
        )
    return (
        scores,
        tuple(rewards),
        tuple(factor_rows),
        {
            "raw": raw.name,
            "sha256": d03.file_hash(raw),
            "bytes": raw.stat().st_size,
            "hidden_weight_changes": changes,
        },
    )


def run(frozen: Path, sha: str, out: Path) -> None:
    d03.require_local_host()
    require(
        d03.file_hash(frozen) == sha and base.digest(p.protocol()) == PLAN_SHA,
        "freeze mismatch",
    )
    packet = d03.read_json(frozen)
    require(
        packet["protocol"] == p.protocol() and packet["protocol_sha256"] == PLAN_SHA,
        "plan changed",
    )
    v = packet["verification"]
    require(v == verification(Path(v["junit"]), v["commit"]), "source or QA mismatch")
    sr = packet["seed_receipt"]
    require(sr == seed_receipt(Path(sr["path"])), "seed audit changed")
    out = out.resolve()
    used = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        out.name.startswith("EXP-LOCAL-D01V7-")
        and not out.exists()
        and not used.exists()
        and not out.is_relative_to(ROOT),
        "single use local output",
    )
    out.mkdir()
    d03.write_once(
        used, {"sha256": sha, "run_id": out.name, "created_utc": d03.now_utc()}
    )
    (out / "frozen.json").write_bytes(frozen.read_bytes())
    (out / "seed-check.json").write_bytes(Path(sr["path"]).read_bytes())
    (out / "arms").mkdir()
    (out / "progress").mkdir()
    proc = psutil.Process()
    start = time.monotonic()
    scores: list[p.Score] = []
    receipts: list[dict[str, Any]] = []
    closed_rewards: dict[int, tuple[float, ...]] = {}
    closed_factors: dict[int, tuple[tuple[float, ...], ...]] = {}
    closed_changes: dict[int, int] = {}
    d03.write_once(
        out / "started.json",
        {
            "source_commit": v["commit"],
            "freeze_sha256": sha,
            "host": socket.gethostname(),
            "pid": proc.pid,
            "time_utc": d03.now_utc(),
        },
    )
    try:
        for variant, arm in p.MATRIX:
            for seed in p.SEEDS:
                require(identity() == v["source"], "source changed")
                ref = closed_rewards[seed] if arm == "reward-yoked" else ()
                donor = closed_factors[p.donor(seed)] if arm == "open-yoked" else ()
                rows, rewards, factors, receipt = arm_run(
                    seed, variant, arm, ref, donor, out, proc, start
                )
                if arm == "closed":
                    closed_rewards[seed] = rewards
                    closed_factors[seed] = factors
                    closed_changes[seed] = receipt["hidden_weight_changes"]
                scores.extend(rows)
                receipts.append(receipt)
                d03.write_once(
                    out / "progress" / f"{len(receipts):03}.json",
                    {
                        "complete_arms": len(receipts),
                        "total_arms": p.N_ARMS,
                        "seed": seed,
                        "variant": variant,
                        "arm": arm,
                        "receipt": receipt,
                        "scores": [asdict(x) for x in rows],
                        "time_utc": d03.now_utc(),
                    },
                )
        analysis = p.analyze(scores, closed_changes)
        d03.write_once(
            out / "analysis.json",
            {
                "source_commit": v["commit"],
                "freeze_sha256": sha,
                "raw_receipts": receipts,
                **analysis,
            },
        )
    except BaseException as e:
        d03.write_once(
            out / "invalid.json",
            {
                "reason": repr(e),
                "complete_arms": len(receipts),
                "preserve_all_artifacts": True,
                "evidence_promoted": False,
            },
        )
        raise


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("--junit", type=Path, required=True)
    f.add_argument("--commit", required=True)
    f.add_argument("--seed-check", type=Path, required=True)
    f.add_argument("--out", type=Path, required=True)
    x = sub.add_parser("run")
    x.add_argument("--frozen", type=Path, required=True)
    x.add_argument("--sha256", required=True)
    x.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    if a.command == "freeze":
        print(freeze(a.junit, a.commit, a.seed_check, a.out))
    else:
        run(a.frozen, a.sha256, a.output)


if __name__ == "__main__":
    main()
