"""One-use, local native V5 runner. No claims before complete data-only review."""

from __future__ import annotations

import argparse
import gzip
import json
import shutil
import socket
import statistics
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path
from typing import Any

import psutil

from src.playground.native_credit_allocation import allocated_feedback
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
from src.research import d01_credit_allocation_plan as p
from src.research import d01_native_plan as base
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import require

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "525cfff6efe85bd285843e0fc536dfd29498c47ddda779515574a55cf1ec380f"
SOURCE_PATHS = (
    "src/learning/learning_engine.py",
    "src/playground/native_credit_allocation.py",
    "src/research/d01_credit_allocation_plan.py",
    "src/research/d01_credit_allocation_runner.py",
    "tests/test_native_credit_allocation.py",
    "tests/test_d01_credit_allocation_plan.py",
    "tests/test_d01_credit_allocation_runner.py",
    "src/playground/native_hidden_coincidence.py",
    "src/research/d01_partial_topology_calibration_plan.py",
    "src/research/d01_native_runner.py",
)
TEST_NAMES = (
    "test_activity_shuffled_same_within_state_budget_no_amplification",
    "test_native_allocated_reward_all_ones_preserves_existing_signed_update",
    "test_target_blind_allocated_feedback_exact_native_weight_recount",
    "test_credit_plan_fixed_matrix_and_guard",
    "test_credit_plan_rejects_missing_or_weak_seed",
    "test_credit_runner_native_and_allocated_single_rows",
)


def identity() -> dict[str, Any]:
    value = d03.source_identity()
    value["v5_credit_source_sha256"] = {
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
    require(set(TEST_NAMES) <= passed, "V5 specific tests missing")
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
        and x.get("unique_parsed_metadata", 0) >= 677,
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


def guard_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    require(len(rows) == p.GUARD_PROBES, "incomplete guard")
    expected = {
        (v, s, h, i)
        for v in p.VARIANTS
        for s in p.SEEDS
        for h in p.SPLITS
        for i in range(48)
    }
    require(
        {(x["variant"], x["seed"], x["split"], x["i"]) for x in rows} == expected,
        "missing or duplicate guard row",
    )
    strata: list[dict[str, Any]] = []
    for h in p.SPLITS:
        for pair in base.PAIRS:
            vals = {
                v: [
                    x["hidden_spike_count"]
                    for x in rows
                    if x["variant"] == v
                    and x["split"] == h
                    and tuple(x["pair"]) == pair
                ]
                for v in p.VARIANTS
            }
            require(all(len(x) == 144 for x in vals.values()), "guard stratum count")
            a, b = vals["original"], vals["partial-1"]
            strata.append(
                {
                    "split": h,
                    "pair": list(pair),
                    "mean_diff": abs(statistics.mean(a) - statistics.mean(b)),
                    "silence_diff": abs(a.count(0) / len(a) - b.count(0) / len(b)),
                }
            )
    med = {
        v: statistics.median(x["hidden_spike_count"] for x in rows if x["variant"] == v)
        for v in p.VARIANTS
    }
    diff = abs(med["original"] - med["partial-1"])
    return {
        "rows": len(rows),
        "strata": strata,
        "median": med,
        "median_diff": diff,
        "passed": diff <= 1
        and all(x["mean_diff"] <= 1 and x["silence_diff"] <= 0.05 for x in strata),
        "no_learning_performed": True,
    }


def guard(out: Path, proc: psutil.Process, start: float) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    with gzip.open(out / "guard.jsonl.gz", "xt", encoding="utf-8") as file:
        for v in p.VARIANTS:
            for seed in p.SEEDS:
                state = initialize(seed)
                w = p.wiring(seed, v)
                for h in p.SPLITS:
                    for i, stim in enumerate(p.heldout(seed, h)):
                        if i % 16 == 0:
                            resource(proc, out, start)
                        ep = commit(
                            state,
                            stim,
                            explore=False,
                            learning=False,
                            plasticity_scope="output_only",
                            hidden_wiring=w,
                        )
                        require(
                            ep.circuit.weights() == state.weights,
                            "guard changed weights",
                        )
                        groups = tuple(set(g) for g in ep.circuit.hidden)
                        counts = [
                            sum(len(g.intersection(t)) for t in ep.commitment.spikes)
                            for g in groups
                        ]
                        require(
                            tuple(counts) == ep.commitment.hidden_counts,
                            "guard hidden count mismatch",
                        )
                        row = {
                            "variant": v,
                            "seed": seed,
                            "split": h,
                            "i": i,
                            "pair": [stim.a, stim.b],
                            "stimulus": _wire_stimulus(stim),
                            "hidden_groups": [
                                [str(n) for n in group] for group in ep.circuit.hidden
                            ],
                            "spikes": [
                                [str(n) for n in tick if any(n in g for g in groups)]
                                for tick in ep.commitment.spikes
                            ],
                            "hidden_spike_count": sum(counts),
                            "hidden_counts": counts,
                            "weights_sha256": _state_digest(state),
                            "wiring_sha256": wiring_digest(w),
                        }
                        file.write(
                            json.dumps(row, separators=(",", ":"), allow_nan=False)
                            + "\n"
                        )
                        rows.append(row)
    result = guard_summary(rows)
    d03.write_once(out / "guard-analysis.json", result)
    return result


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
    yoke: tuple[float, ...],
) -> tuple[HiddenPolicyState, dict[str, Any]]:
    require(arm in p.ARMS, "unregistered arm")
    ep = commit(
        state,
        case.stimulus,
        explore=True,
        learning=arm != "learning-off",
        plasticity_scope="output_only",
        hidden_wiring=p.wiring(state.seed, variant),
    )
    actual = ep.commitment
    # True and random labels are retrieved only after native commitment.
    pair = (case.stimulus.a, case.stimulus.b)
    target = base.truth("XOR", *pair)
    label = labels[pair][case.epoch] if arm == "random-label" else target
    scalar = (
        0.0
        if arm in ("learning-off", "zero")
        else (
            yoke[state.episode]
            if arm == "yoked"
            else (
                p.TIE
                if actual.action is None
                else 1.0 if actual.action == label else -1.0
            )
        )
    )
    edges = ep.circuit.edges[HIDDEN_EDGES:]
    receipt: dict[str, Any] | None = None
    if arm in ("native", "learning-off"):
        e = (
            tuple(ep.engine.get_eligibility(*edge, TICKS - 1) for edge in edges)
            if ep.engine is not None
            else (0.0,) * len(edges)
        )
        factors = (1.0,) * len(edges) if ep.engine is not None else (0.0,) * len(edges)
        after, updates = feedback(ep, scalar)
    else:
        after, credit = allocated_feedback(
            ep, scalar, "shuffled" if arm == "shuffled" else "activity"
        )
        receipt = asdict(credit)
        e = credit.native_eligibility
        groups = {nid: i for i, g in enumerate(ep.circuit.hidden) for nid in g}
        factors = tuple(credit.applied_factor[groups[edge[0]]] for edge in edges)
        updates = credit.updates
    expected = state.weights[:HIDDEN_EDGES] + tuple(
        (
            min(MAX_WEIGHT, max(0.0, w + 3.65 * scalar * trace * factor))
            if abs(trace) > 1e-12
            else w
        )
        for w, trace, factor in zip(
            state.weights[HIDDEN_EDGES:], e, factors, strict=True
        )
    )
    require(after.weights == expected, "native weight recount mismatch")
    delta = [
        [i, a, b]
        for i, (a, b) in enumerate(zip(state.weights, after.weights, strict=True))
        if a != b
    ]
    require(
        len(delta) == updates and (scalar != 0 or not delta),
        "native reward delta mismatch",
    )
    return after, {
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
        "factors": list(factors),
        "allocation": receipt,
        "before": _state_digest(state),
        "after": _state_digest(after),
        "weight_deltas": delta,
        "native_reward_updates": updates,
    }


def arm_run(
    seed: int,
    variant: str,
    arm: str,
    reference: tuple[float, ...],
    out: Path,
    proc: psutil.Process,
    start: float,
) -> tuple[list[p.Score], tuple[float, ...], dict[str, Any]]:
    state = initialize(seed)
    c = build_circuit(state, hidden_wiring=p.wiring(seed, variant))
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in group} for group in c.hidden)
    outputs = tuple({str(n) for n in group} for group in c.outputs)
    labels = p.random_labels(seed)
    yoke = p.yoked(seed, reference) if arm == "yoked" else ()
    scores: list[p.Score] = []
    rewards: list[float] = []
    raw = out / "arms" / f"{variant}-{seed}-{arm}.jsonl.gz"
    dose = 0.0
    actual_dose = 0.0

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
                "output_groups": [sorted(g) for g in outputs],
                "neuron_ids": sorted(ids),
                "edges": [[str(a), str(b)] for a, b in c.edges],
                "wiring_sha256": wiring_digest(p.wiring(seed, variant)),
                "reward_rate": 3.65,
                "epsilon": 1e-12,
                "weight_max": MAX_WEIGHT,
            },
        )
        for case in p.training(seed):
            if state.episode % 32 == 0:
                resource(proc, out, start)
            state, row = train_row(state, case, variant, arm, labels, yoke)
            _recount_commitment(row, hidden, outputs, ids)
            rewards.append(row["reward"])
            log(file, row)
            if row["allocation"] is not None:
                dose += row["allocation"]["predicted_unclamped_mass"]
                actual_dose += row["allocation"]["actual_weight_l1_change"]
        require(state.episode == p.TRAIN, "missing training episodes")
        for split in p.SPLITS:
            correct = covered = silent = row11 = 0
            for i, stim in enumerate(p.heldout(seed, split)):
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
                row11 += int(stim.a == stim.b == 1 and action == target)
                log(file, row)
            scores.append(
                p.Score(variant, seed, arm, split, correct, covered, silent, row11)
            )
        log(
            file,
            {
                "phase": "footer",
                "final_state": json.loads(state.snapshot()),
                "final_sha256": _state_digest(state),
                "scores": [asdict(x) for x in scores],
                "unclamped_allocated_dose": dose,
                "realized_allocated_dose": actual_dose,
            },
        )
    return (
        scores,
        tuple(rewards),
        {
            "raw": raw.name,
            "sha256": d03.file_hash(raw),
            "bytes": raw.stat().st_size,
            "unclamped_allocated_dose": dose,
            "realized_allocated_dose": actual_dose,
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
        out.name.startswith("EXP-LOCAL-D01V5-")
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
        require(identity() == v["source"], "source changed")
        g = guard(out, proc, start)
        if not g["passed"]:
            d03.write_once(
                out / "guard-failed.json",
                {"guard": g, "training_started": False, "evidence_promoted": False},
            )
            return
        for seed in p.SEEDS:
            for variant in p.VARIANTS:
                activity: tuple[float, ...] = ()
                for arm in p.ARMS:
                    require(identity() == v["source"], "source changed")
                    rows, rewards, receipt = arm_run(
                        seed, variant, arm, activity, out, proc, start
                    )
                    if arm == "activity":
                        activity = rewards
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
        analysis = p.analyze(scores)
        d03.write_once(
            out / "analysis.json",
            {
                "source_commit": v["commit"],
                "freeze_sha256": sha,
                "guard": g,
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
