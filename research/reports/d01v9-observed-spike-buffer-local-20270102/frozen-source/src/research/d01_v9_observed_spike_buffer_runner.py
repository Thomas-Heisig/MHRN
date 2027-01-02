"""One-use, local native V9 runner. No claims before complete data-only review."""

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

from src.playground.native_hidden_coincidence import (
    DRIVE,
    HIDDEN_EDGES,
    MAX_WEIGHT,
    POPULATION,
    TICKS,
    HiddenCommitment,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    feedback,
    initialize,
)
from src.playground.native_hidden_topology import wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_v9_observed_spike_buffer_plan as p
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import require

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "75ce65216060e39bc009c0a9fec4714f3ff2fd5de73acc19f7e5debd89b810fc"
SOURCE_PATHS = (
    "src/learning/learning_engine.py",
    "src/research/d01_v9_observed_spike_buffer_plan.py",
    "src/research/d01_v9_observed_spike_buffer_runner.py",
    "tests/test_d01_v9_observed_spike_buffer.py",
    "src/playground/native_hidden_coincidence.py",
    "src/playground/native_hidden_topology.py",
    "src/research/d01_partial_topology_calibration_plan.py",
    "src/research/d01_native_runner.py",
)
TEST_NAMES = (
    "test_v9_plan_schedule_and_gain",
    "test_v9_native_observed_spikes_and_feedback",
    "test_v9_no_learning_or_persistent_gain",
    "test_v9_analysis_fail_closed",
)


def identity() -> dict[str, Any]:
    value = d03.source_identity()
    value["v9_observed_spikes_source_sha256"] = {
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
    require(set(TEST_NAMES) <= passed, "V9 specific tests missing")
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


def reconstruct_observed(
    inputs: tuple[tuple[tuple[int, ...], ...], ...],
    spikes: tuple[tuple[int, ...], ...],
) -> NativeStimulus:
    require(len(spikes) == 3, "acquisition window must be complete")
    rails: list[int] = []
    offsets: list[tuple[int | None, ...]] = []
    for variable in inputs:
        seen: dict[int, int] = {}
        for tick, events in enumerate(spikes):
            for neuron in events:
                if neuron in variable[0] or neuron in variable[1]:
                    require(neuron not in seen, "duplicate sensory spike")
                    seen[neuron] = tick
        chosen = [i for i, rail in enumerate(variable) if any(n in seen for n in rail)]
        require(len(chosen) == 1, "missing or ambiguous rail")
        rail = chosen[0]
        rails.append(rail)
        offsets.append(tuple(seen.get(n) for n in variable[rail]))
    value = NativeStimulus(rails[0], rails[1], offsets[0], offsets[1])
    p.availability(value)  # fail closed outside the studied symmetric domain
    return value


def acquire(
    state: HiddenPolicyState, stimulus: NativeStimulus, variant: str
) -> tuple[NativeStimulus, dict[str, Any]]:
    # This encoder is the ONLY stage allowed to see original sensory inputs.
    circuit = build_circuit(state, hidden_wiring=p.wiring(state.seed, variant))
    net = circuit.network
    schedule: dict[int, dict[int, float]] = {}
    for variable, (rail, offsets) in enumerate(
        ((stimulus.a, stimulus.offsets_a), (stimulus.b, stimulus.offsets_b))
    ):
        require(rail in (0, 1) and len(offsets) == POPULATION, "invalid encoder input")
        for cell, tick in enumerate(offsets):
            if tick is not None:
                require(type(tick) is int and 0 <= tick < 3, "out-of-window stimulus")
                schedule.setdefault(tick, {})[
                    circuit.inputs[variable][rail][cell]
                ] = DRIVE
    ids = tuple(sorted(net.neurons))
    spikes: list[tuple[int, ...]] = []
    voltage: list[tuple[float, ...]] = []
    adaptation: list[tuple[float, ...]] = []
    current: list[tuple[float, ...]] = []
    for tick in range(3):
        values = schedule.get(tick, {})
        net.inject_current_batch(values)
        step = net.step()
        spikes.append(tuple(step.spike_ids))
        voltage.append(tuple(net.neurons[n].v for n in ids))
        adaptation.append(tuple(net.neurons[n].u for n in ids))
        current.append(tuple(values.get(n, 0.0) for n in ids))
    observed = reconstruct_observed(circuit.inputs, tuple(spikes))
    require(circuit.weights() == state.weights, "acquisition changed weights")
    payload = {
        "inputs": circuit.inputs,
        "neuron_ids": ids,
        "spikes": spikes,
        "voltage": voltage,
        "adaptation": adaptation,
        "external_current": current,
        "observed": _wire_stimulus(observed),
        "ticks": 3,
    }
    return observed, payload


def verify_replay(trace: HiddenCommitment, acquisition: dict[str, Any]) -> None:
    inputs = {
        n for variable in acquisition["inputs"] for rail in variable for n in rail
    }
    observed = [tuple(sorted(set(t) & inputs)) for t in acquisition["spikes"]]
    replay = [tuple(sorted(set(t) & inputs)) for t in trace.spikes]
    require(
        replay[:3] == observed and not any(replay[3:]),
        "observed/replayed input spikes differ",
    )


def effective_state(state: HiddenPolicyState, gain: float) -> HiddenPolicyState:
    require(gain in (1.0, 4.0 / 3.0, 2.0), "unregistered gain")
    require(
        all(w == 60.0 for w in state.weights[:HIDDEN_EDGES]),
        "persistent afferents not fixed",
    )
    return HiddenPolicyState(
        state.seed,
        state.episode,
        tuple(w * gain for w in state.weights[:HIDDEN_EDGES])
        + state.weights[HIDDEN_EDGES:],
    )


def train_row(
    state: HiddenPolicyState,
    case: base.TrainingCase,
    variant: str,
    arm: str,
    labels: dict[tuple[int, int], tuple[int, ...]],
    rewards: tuple[float, ...],
    dose: float,
) -> tuple[HiddenPolicyState, dict[str, Any]]:
    require((variant, arm) in p.MATRIX, "unregistered arm")
    observed, acquisition = acquire(state, case.stimulus, variant)
    gain = p.gain(arm, observed, dose)
    effective = effective_state(state, gain)
    ep = commit(
        effective,
        observed,
        explore=True,
        learning=arm != "learning-off",
        plasticity_scope="output_only",
        hidden_wiring=p.wiring(state.seed, variant),
    )
    actual = ep.commitment
    verify_replay(actual, acquisition)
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
    expected = effective.weights[:HIDDEN_EDGES] + tuple(
        (
            min(MAX_WEIGHT, max(0.0, w + 3.65 * scalar * trace))
            if abs(trace) > 1e-12
            else w
        )
        for w, trace in zip(state.weights[HIDDEN_EDGES:], e, strict=True)
    )
    require(rewarded.weights == expected, "native reward weight recount mismatch")
    after = HiddenPolicyState(
        state.seed,
        rewarded.episode,
        state.weights[:HIDDEN_EDGES] + rewarded.weights[HIDDEN_EDGES:],
    )
    reward_delta = [
        [i, a, b]
        for i, (a, b) in enumerate(zip(state.weights, after.weights, strict=True))
        if a != b
    ]
    require(
        len(reward_delta) == updates and (scalar != 0 or not reward_delta),
        "reward delta",
    )
    return after, {
        "phase": "train",
        "episode": state.episode,
        "epoch": case.epoch,
        "stimulus": _wire_stimulus(case.stimulus),
        "gain": gain,
        "acquisition": acquisition,
        "effective_state_sha256": _state_digest(effective),
        "commitment": _commitment(actual),
        "native_arrays": native_arrays(actual),
        "target_after_commit": target,
        "label_after_commit": label,
        "reward": scalar,
        "eligibility": list(e),
        "before": _state_digest(state),
        "after_reward_effective": _state_digest(rewarded),
        "after": _state_digest(after),
        "reward_weight_deltas": reward_delta,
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
    yoke = (
        tuple(reference[i] for i in p.reward_order(seed))
        if arm == "reward-yoked"
        else ()
    )
    scores: list[p.Score] = []
    rewards: list[float] = []
    train_doses = (
        p.shuffled_gains(seed, "train") if arm == "shuffled-dose" else (1.0,) * p.TRAIN
    )
    holdout_doses = (
        p.shuffled_gains(seed, "holdout")
        if arm == "shuffled-dose"
        else (1.0,) * p.HOLDOUT
    )
    used_gains: set[float] = set()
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
                "gain_contract": "observed_native_acquisition_then_transient_128_fixed_afferents",
            },
        )
        for case in p.training(seed):
            if state.episode % 32 == 0:
                resource(proc, out, start)
            state, row = train_row(
                state, case, variant, arm, labels, yoke, train_doses[state.episode]
            )
            _recount_commitment(row, hidden, outputs, ids)
            rewards.append(row["reward"])
            used_gains.add(row["gain"])
            changes += int(row["gain"] != 1.0)
            log(file, row)
        require(
            state.episode == p.TRAIN
            and all(x == 60.0 for x in state.weights[:HIDDEN_EDGES]),
            "persistent afferents changed",
        )
        if arm == "matched":
            require(
                used_gains == {1.0, 4.0 / 3.0, 2.0} and changes == 320,
                "matched gain inactive",
            )
        for split in p.SPLITS:
            correct = covered = silent = 0
            for i, stim in enumerate(p.heldout(seed, split)):
                if i % 16 == 0:
                    resource(proc, out, start)
                observed, acquisition = acquire(state, stim, variant)
                gain = p.gain(
                    arm, observed, holdout_doses[p.SPLITS.index(split) * 48 + i]
                )
                effective = effective_state(state, gain)
                ep = commit(
                    effective,
                    observed,
                    explore=False,
                    learning=False,
                    plasticity_scope="output_only",
                    hidden_wiring=p.wiring(seed, variant),
                )
                require(
                    ep.circuit.weights() == effective.weights, "holdout changed weights"
                )
                verify_replay(ep.commitment, acquisition)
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
                    "gain": gain,
                    "acquisition": acquisition,
                    "effective_state_sha256": _state_digest(effective),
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
                "transient_gain_changes": changes,
            },
        )
    return (
        scores,
        tuple(rewards),
        {
            "raw": raw.name,
            "sha256": d03.file_hash(raw),
            "bytes": raw.stat().st_size,
            "transient_gain_changes": changes,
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
        out.name.startswith("EXP-LOCAL-D01V9-")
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
    matched_rewards: dict[int, tuple[float, ...]] = {}
    matched_changes: dict[int, int] = {}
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
                ref = matched_rewards[seed] if arm == "reward-yoked" else ()
                rows, rewards, receipt = arm_run(
                    seed, variant, arm, ref, out, proc, start
                )
                if arm == "matched":
                    matched_rewards[seed] = rewards
                    matched_changes[seed] = receipt["transient_gain_changes"]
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
        analysis = p.analyze(scores, matched_changes)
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
