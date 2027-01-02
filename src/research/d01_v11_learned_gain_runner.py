"""Guarded one-use local V11 DATA runner, independent recount required."""

from __future__ import annotations

import argparse
import gzip
import json
import socket
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

import psutil

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    MAX_WEIGHT,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    initialize,
)
from src.playground.native_hidden_topology import wiring_digest
from src.playground.native_queued_gain import commit_native_gain, feedback_native_gain
from src.research import d01_native_plan as base
from src.research import d01_v11_learned_gain_plan as p
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import require
from src.research.d01_v10_native_event_gain_runner import (
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    native_arrays,
    resource,
)
from src.research.d01_v10_native_event_gain_runner import identity as v10_identity

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "a2ba19801aef8b4b1182180dc2de96a4676df7469594ab9e29818088c2a0df32"
TEST_NAMES = {
    "test_v11_unique_balanced_schedules",
    "test_v11_table_feedback_and_ties",
    "test_v11_no_plasticity_sentinel",
    "test_v11_analysis_fail_closed",
}
SOURCE_PATHS = (
    "src/research/d01_v11_learned_gain_plan.py",
    "src/research/d01_v11_learned_gain_runner.py",
    "tests/test_d01_v11_learned_gain.py",
)


def identity() -> dict[str, Any]:
    value = v10_identity()
    value["v11_source_sha256"] = {x: d03.file_hash(ROOT / x) for x in SOURCE_PATHS}
    return value


def verification(junit: Path, commit: str) -> dict[str, Any]:
    basev = d03.verification(junit, commit)
    passed = {
        x.attrib["name"]
        for x in ET.parse(junit).getroot().iter("testcase")
        if not any(x.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(TEST_NAMES <= passed, "V11 tests not passed")
    return {
        "source": identity(),
        "prior_verification": basev,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit,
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
        and x.get("unique_parsed_metadata", 0) >= 719,
        "seed collision/invalid metadata",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": d03.file_hash(path)}


def freeze(junit: Path, commit: str, seed: Path, out: Path) -> str:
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
            "verification": verification(junit, commit),
            "seed_receipt": seed_receipt(seed),
            "created_utc": d03.now_utc(),
            "authorization_basis": "Owner requested continued local SNN learning research; new source-bound study, no EVID or release.",
        },
    )
    return d03.file_hash(out)


def choose_action(arm: str, n: int, tables: dict[str, p.GainTable]) -> int:
    if arm in tables:
        return tables[arm].choose(n)
    if arm == "fixed-high":
        return 2
    if arm == "oracle":
        return p.GAINS.index(4.0 / n)
    raise ValueError("unregistered policy")


def native_row(
    state: HiddenPolicyState,
    stim: NativeStimulus,
    selector: Callable[[int], int],
    *,
    train: bool,
) -> tuple[HiddenPolicyState, dict[str, Any]]:
    # The selector receives a count computed only from actual completed sensor spikes.
    seen: list[tuple[int, int]] = []

    def gain_policy(observed: NativeStimulus) -> float:
        n = p.context(observed)
        a = selector(n)
        if type(a) is not int or a not in range(3):
            raise ValueError("invalid action")
        seen.append((n, a))
        return p.GAINS[a]

    episode, gate = commit_native_gain(
        state,
        stim,
        explore=train,
        learning=train,
        gain_policy=gain_policy,
        hidden_wiring=p.wiring(state.seed),
    )
    require(
        len(seen) == 1 and episode.circuit.weights() == state.weights,
        "commitment state changed",
    )
    n, a = seen[0]
    # Compute truth only after native commitment. Selector never receives it.
    target = base.truth("XOR", stim.a, stim.b)
    actual = episode.commitment
    reward = 1 if actual.action == target else -1
    edges = episode.circuit.edges[HIDDEN_EDGES:]
    traces = (
        tuple(episode.engine.get_eligibility(*edge, 14) for edge in edges)
        if episode.engine is not None
        else (0.0,) * len(edges)
    )
    next_state, updates = feedback_native_gain(episode, float(reward) if train else 0.0)
    expected = state.weights[:HIDDEN_EDGES] + tuple(
        (
            min(MAX_WEIGHT, max(0.0, w + 3.65 * reward * t))
            if train and abs(t) > 1e-12
            else w
        )
        for w, t in zip(state.weights[HIDDEN_EDGES:], traces, strict=True)
    )
    require(
        next_state.weights == expected and (train or updates == 0),
        "native reward/frozen-weight mismatch",
    )
    deltas = [
        [i, x, y]
        for i, (x, y) in enumerate(zip(state.weights, next_state.weights, strict=True))
        if x != y
    ]
    require(len(deltas) == updates, "weight update count mismatch")
    return next_state, {
        "episode": state.episode,
        "stimulus": _wire_stimulus(stim),
        "context": n,
        "gain_action": a,
        "gate": gate,
        "gain": gate["gain"],
        "commitment": _commitment(actual),
        "native_arrays": native_arrays(actual),
        "target_after_commit": target,
        "outcome_reward": reward,
        "native_feedback": reward if train else 0,
        "eligibility": list(traces),
        "before": _state_digest(state),
        "after": _state_digest(next_state),
        "reward_weight_deltas": deltas,
        "native_reward_updates": updates,
    }


def seed_run(
    seed: int, out: Path, proc: psutil.Process, start: float
) -> tuple[list[p.Score], dict[str, Any]]:
    state = initialize(seed)
    c = build_circuit(state, hidden_wiring=p.wiring(seed), sensor_delay=4)
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in group} for group in c.hidden)
    outputs = tuple({str(n) for n in group} for group in c.outputs)
    scores: list[p.Score] = []
    probes, holdout = p.schedule(seed)
    raw = out / "arms" / f"{seed}.jsonl.gz"
    tables = {
        a: p.GainTable(blind=a == "blind")
        for a in ("learned", "blind", "shuffled", "off")
    }
    outcomes: list[tuple[int, int, int]] = []
    with gzip.open(raw, "wt", encoding="utf-8") as file:

        def log(row: dict[str, Any]) -> None:
            file.write(
                json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                + "\n"
            )

        log(
            {
                "phase": "header",
                "seed": seed,
                "initial_state": json.loads(state.snapshot()),
                "initial_sha256": _state_digest(state),
                "hidden_groups": [sorted(g) for g in hidden],
                "hidden_order": [str(n) for group in c.hidden for n in group],
                "output_order": [str(n) for group in c.outputs for n in group],
                "input_order": [str(n) for v in c.inputs for rail in v for n in rail],
                "output_groups": [sorted(g) for g in outputs],
                "neuron_ids": sorted(ids),
                "edges": [[str(a), str(b)] for a, b in c.edges],
                "wiring_sha256": wiring_digest(p.wiring(seed)),
                "reward_rate": 3.65,
                "weight_max": MAX_WEIGHT,
            }
        )
        for case in p.training(seed):
            if state.episode % 32 == 0:
                resource(proc, out, start)
            state, row = native_row(
                state, case.stimulus, lambda n: p.GAINS.index(4.0 / n), train=True
            )
            _recount_commitment(row, hidden, outputs, ids)
            log({"phase": "train", "epoch": case.epoch, **row})
        require(state.episode == p.TRAIN, "incomplete calibration")
        frozen = state
        log(
            {
                "phase": "calibrated",
                "frozen_state": json.loads(frozen.snapshot()),
                "frozen_sha256": _state_digest(frozen),
            }
        )
        for i, probe in enumerate(probes):
            if i % 32 == 0:
                resource(proc, out, start)
            after, row = native_row(
                state, probe.stimulus, lambda n: probe.action, train=False
            )
            _recount_commitment(row, hidden, outputs, ids)
            require(after.weights == frozen.weights, "probe altered calibration")
            state = after
            n, a, reward = row["context"], row["gain_action"], row["outcome_reward"]
            outcomes.append((n, a, reward))
            tables["learned"].update(n, a, reward)
            tables["blind"].update(n, a, reward)
            log(
                {
                    "phase": "probe",
                    "i": i,
                    **row,
                    "learned_after": tables["learned"].snapshot(),
                    "blind_after": tables["blind"].snapshot(),
                }
            )
        for i, j in enumerate(p.reward_order(seed)):
            n, a, _ = outcomes[i]
            tables["shuffled"].update(n, a, outcomes[j][2])
        fixed = {name: table.snapshot() for name, table in tables.items()}
        log(
            {
                "phase": "policies",
                "tables": fixed,
                "shuffle_order": list(p.reward_order(seed)),
                "frozen_weights_sha256": base.digest(list(frozen.weights)),
            }
        )
        # Identical native starting state for every holdout policy, no output exploration or feedback.
        holdout_state = state
        for arm in p.ARMS:
            state = holdout_state
            for split in p.SPLITS:
                correct = covered = silent = 0
                for i, stim in enumerate(holdout[split]):
                    if i % 16 == 0:
                        resource(proc, out, start)
                    state, row = native_row(
                        state,
                        stim,
                        lambda n: choose_action(arm, n, tables),
                        train=False,
                    )
                    action = _recount_commitment(row, hidden, outputs, ids)
                    require(
                        state.weights == frozen.weights
                        and fixed
                        == {name: table.snapshot() for name, table in tables.items()},
                        "holdout mutated frozen state",
                    )
                    correct += int(action == row["target_after_commit"])
                    covered += int(action is not None)
                    silent += int(row["commitment"]["output_counts"] == [0, 0])
                    log({"phase": "holdout", "arm": arm, "split": split, "i": i, **row})
                scores.append(p.Score(seed, arm, split, correct, covered, silent))
        log(
            {
                "phase": "footer",
                "scores": [asdict(x) for x in scores],
                "frozen_weights_sha256": base.digest(list(frozen.weights)),
                "tables": fixed,
            }
        )
    return scores, {
        "seed": seed,
        "raw": raw.name,
        "sha256": d03.file_hash(raw),
        "bytes": raw.stat().st_size,
        "episodes": p.TRAIN + p.PROBES + len(p.ARMS) * p.HOLDOUT,
    }


def run(packet_path: Path, sha: str, out: Path) -> None:
    d03.require_local_host()
    require(
        d03.file_hash(packet_path) == sha and base.digest(p.protocol()) == PLAN_SHA,
        "freeze mismatch",
    )
    packet = d03.read_json(packet_path)
    require(
        packet["protocol"] == p.protocol() and packet["protocol_sha256"] == PLAN_SHA,
        "plan changed",
    )
    v = packet["verification"]
    require(v == verification(Path(v["junit"]), v["commit"]), "source or QA mismatch")
    sr = packet["seed_receipt"]
    require(sr == seed_receipt(Path(sr["path"])), "seed audit changed")
    out = out.resolve()
    used = packet_path.with_suffix(packet_path.suffix + ".consumed.json")
    require(
        out.name.startswith("EXP-LOCAL-D01V11-")
        and not out.exists()
        and not used.exists()
        and not out.is_relative_to(ROOT),
        "single use local output",
    )
    out.mkdir()
    d03.write_once(
        used, {"sha256": sha, "run_id": out.name, "created_utc": d03.now_utc()}
    )
    (out / "frozen.json").write_bytes(packet_path.read_bytes())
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
        for seed in p.SEEDS:
            require(identity() == v["source"], "source changed")
            rows, receipt = seed_run(seed, out, proc, start)
            scores.extend(rows)
            receipts.append(receipt)
            d03.write_once(
                out / "progress" / f"{len(receipts):03}.json",
                {
                    "complete_seeds": len(receipts),
                    "total_seeds": len(p.SEEDS),
                    "receipt": receipt,
                    "scores": [asdict(x) for x in rows],
                },
            )
        d03.write_once(
            out / "analysis.json",
            {
                "source_commit": v["commit"],
                "freeze_sha256": sha,
                "raw_receipts": receipts,
                **p.analyze(scores),
            },
        )
    except BaseException as e:
        d03.write_once(
            out / "invalid.json",
            {
                "reason": repr(e),
                "complete_seeds": len(receipts),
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
