"""Guarded one-use local V12 DATA runner, independent recount required."""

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
    MAX_WEIGHT,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    initialize,
)
from src.playground.native_hidden_topology import wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_v11_learned_gain_runner as v11
from src.research import d01_v12_readout_gain_plan as p
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _state_digest,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_runner import require
from src.research.d01_v10_native_event_gain_runner import (
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    resource,
)
from src.research.d01_v11_learned_gain_plan import wiring
from src.research.d01_v11_learned_gain_runner import native_row

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "a4cc92f9ea462d24a645835c2be4d8848a908ffd4df80c6449050dd5aa988a03"
TEST_NAMES = {
    "test_v12_disjoint_potential_bank",
    "test_v12_equal_budget_and_deficit_reserve",
    "test_v12_table_policy_and_native_diagnostic",
    "test_v12_analysis_fail_closed",
}
SOURCE_PATHS = (
    "src/research/d01_v12_readout_gain_plan.py",
    "src/research/d01_v12_readout_gain_runner.py",
    "tests/test_d01_v12_readout_gain.py",
)


def identity() -> dict[str, Any]:
    value = v11.identity()
    value["v12_source_sha256"] = {x: d03.file_hash(ROOT / x) for x in SOURCE_PATHS}
    return value


def verification(junit: Path, commit: str) -> dict[str, Any]:
    basev = v11.verification(junit, commit)
    passed = {
        x.attrib["name"]
        for x in ET.parse(junit).getroot().iter("testcase")
        if not any(x.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(TEST_NAMES <= passed, "V12 tests not passed")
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
        and x.get("unique_parsed_metadata", 0) >= 722,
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
    if arm == "off":
        return 0
    if arm == "fixed-high":
        return 2
    if arm == "oracle":
        return p.GAINS.index(4.0 / n)
    raise ValueError("unregistered policy")


def diagnostic(
    state: HiddenPolicyState,
    stimuli: tuple[NativeStimulus, ...],
    log: Callable[[dict[str, Any]], None],
    check: Callable[[dict[str, Any]], int | None],
    metadata: dict[str, Any],
) -> tuple[HiddenPolicyState, tuple[int, ...]]:
    weights = state.weights
    counts = [0] * 4
    exposure = [0] * 4
    for i, stim in enumerate(stimuli):
        state, row = native_row(
            state, stim, lambda n: p.GAINS.index(4.0 / n), train=False
        )
        action = check(row)
        truth_row = p.PAIRS.index((stim.a, stim.b))
        exposure[truth_row] += 1
        counts[truth_row] += int(action == row["target_after_commit"])
        require(state.weights == weights, "diagnostic plasticity")
        log({"phase": "diagnostic", **metadata, "i": i, "truth_row": truth_row, **row})
    require(
        len(set(exposure)) == 1 and sum(exposure) == len(stimuli),
        "unbalanced diagnostic",
    )
    return state, tuple(counts)


def seed_run(
    seed: int, out: Path, proc: psutil.Process, start: float
) -> tuple[list[p.Score], dict[str, Any]]:
    state = initialize(seed)
    c = build_circuit(state, hidden_wiring=wiring(seed), sensor_delay=4)
    ids = {str(n) for n in c.network.neurons}
    hidden = tuple({str(n) for n in group} for group in c.hidden)
    outputs = tuple({str(n) for n in group} for group in c.outputs)
    scores: list[p.Score] = []
    bank = p.schedule(seed)
    raw = out / "arms" / f"{seed}.jsonl.gz"
    count_rows = 0
    with gzip.open(raw, "wt", encoding="utf-8") as file:

        def log(row: dict[str, Any]) -> None:
            nonlocal count_rows
            if "native_arrays" in row:
                count_rows += 1
                if count_rows % 32 == 0:
                    resource(proc, out, start)
            file.write(
                json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
                + "\n"
            )

        def check(row: dict[str, Any]) -> int | None:
            return _recount_commitment(row, hidden, outputs, ids)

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
                "wiring_sha256": wiring_digest(wiring(seed)),
                "reward_rate": 3.65,
                "weight_max": MAX_WEIGHT,
            }
        )
        for case in p.baseline_schedule(seed):
            state, row = native_row(
                state, case.stimulus, lambda n: p.GAINS.index(4.0 / n), train=True
            )
            check(row)
            log({"phase": "baseline", "epoch": case.epoch, **row})
        require(state.episode == p.BASELINE, "baseline count")
        state, initial = diagnostic(
            state, bank.initial, log, check, {"calibration": "shared", "round": 0}
        )
        shared = state
        log(
            {
                "phase": "shared",
                "state": json.loads(shared.snapshot()),
                "state_sha256": _state_digest(shared),
                "diagnostic": list(initial),
            }
        )
        for calibration in p.CALIBRATIONS:
            state = shared
            latest = initial
            exposures = [0] * 4
            log(
                {
                    "phase": "calibration_start",
                    "calibration": calibration,
                    "state_sha256": _state_digest(state),
                }
            )
            for batch in range(20):
                labels = p.allocate(seed, calibration, batch, latest, tuple(exposures))
                log(
                    {
                        "phase": "allocation",
                        "calibration": calibration,
                        "batch": batch,
                        "latest_diagnostic": list(latest),
                        "prior_exposure": list(exposures),
                        "labels": list(labels),
                    }
                )
                for i, label in enumerate(labels):
                    slot = batch * 8 + i
                    stim = bank.extra_bank[slot][label]
                    require(
                        p.PAIRS[label] == (stim.a, stim.b),
                        "potential bank label mismatch",
                    )
                    state, row = native_row(
                        state, stim, lambda n: p.GAINS.index(4.0 / n), train=True
                    )
                    check(row)
                    require(row["context"] == p.context_at(slot), "context mismatch")
                    exposures[label] += 1
                    log(
                        {
                            "phase": "extra",
                            "calibration": calibration,
                            "batch": batch,
                            "slot": slot,
                            "label": label,
                            **row,
                        }
                    )
                if (batch + 1) % 4 == 0:
                    round_ = (batch + 1) // 4
                    state, latest = diagnostic(
                        state,
                        bank.diagnostics[round_ - 1],
                        log,
                        check,
                        {"calibration": calibration, "round": round_},
                    )
                    log(
                        {
                            "phase": "diagnostic_result",
                            "calibration": calibration,
                            "round": round_,
                            "correct_by_row": list(latest),
                        }
                    )
            require(
                sum(exposures) == p.EXTRA
                and state.episode
                == shared.episode + p.EXTRA + p.DIAGNOSTIC * p.DIAGNOSTIC_ROUNDS,
                "extra count",
            )
            frozen = state
            log(
                {
                    "phase": "calibrated",
                    "calibration": calibration,
                    "frozen_state": json.loads(frozen.snapshot()),
                    "frozen_sha256": _state_digest(frozen),
                    "exposures": exposures,
                }
            )
            tables = {
                "learned-low": p.GainTable(),
                "learned-high": p.GainTable(high_tie=True),
                "blind": p.GainTable(high_tie=True, blind=True),
                "shuffled": p.GainTable(high_tie=True),
            }
            outcomes: list[tuple[int, int, int]] = []
            for i, probe in enumerate(bank.probes):
                state, row = native_row(
                    state, probe.stimulus, lambda n: probe.action, train=False
                )
                check(row)
                require(state.weights == frozen.weights, "probe plasticity")
                n, a, reward = row["context"], row["gain_action"], row["outcome_reward"]
                outcomes.append((n, a, reward))
                for name in ("learned-low", "learned-high", "blind"):
                    tables[name].update(n, a, reward)
                log(
                    {
                        "phase": "probe",
                        "calibration": calibration,
                        "i": i,
                        **row,
                        "tables_after": {
                            name: tables[name].snapshot()
                            for name in ("learned-low", "learned-high", "blind")
                        },
                    }
                )
            order = p.shuffle_order(seed)
            for i, j in enumerate(order):
                n, a, _ = outcomes[i]
                tables["shuffled"].update(n, a, outcomes[j][2])
            fixed = {name: table.snapshot() for name, table in tables.items()}
            log(
                {
                    "phase": "policies",
                    "calibration": calibration,
                    "tables": fixed,
                    "shuffle_order": list(order),
                    "frozen_weights_sha256": base.digest(list(frozen.weights)),
                }
            )
            holdout_state = state
            calibration_scores: list[p.Score] = []
            for arm in p.ARMS:
                state = holdout_state
                for split in p.SPLITS:
                    correct = covered = silent = 0
                    for i, stim in enumerate(bank.holdout[split]):
                        state, row = native_row(
                            state,
                            stim,
                            lambda n: choose_action(arm, n, tables),
                            train=False,
                        )
                        action = check(row)
                        require(
                            state.weights == frozen.weights
                            and fixed
                            == {
                                name: table.snapshot() for name, table in tables.items()
                            },
                            "holdout mutated frozen state",
                        )
                        correct += int(action == row["target_after_commit"])
                        covered += int(action is not None)
                        silent += int(row["commitment"]["output_counts"] == [0, 0])
                        log(
                            {
                                "phase": "holdout",
                                "calibration": calibration,
                                "arm": arm,
                                "split": split,
                                "i": i,
                                **row,
                            }
                        )
                    calibration_scores.append(
                        p.Score(seed, calibration, arm, split, correct, covered, silent)
                    )
            scores.extend(calibration_scores)
            log(
                {
                    "phase": "calibration_footer",
                    "calibration": calibration,
                    "scores": [asdict(x) for x in calibration_scores],
                    "tables": fixed,
                    "frozen_weights_sha256": base.digest(list(frozen.weights)),
                }
            )
        require(count_rows == p.N_EPISODES // len(p.SEEDS), "native row total mismatch")
        log(
            {
                "phase": "footer",
                "scores": [asdict(x) for x in scores],
                "episodes": count_rows,
            }
        )
    return scores, {
        "seed": seed,
        "raw": raw.name,
        "sha256": d03.file_hash(raw),
        "bytes": raw.stat().st_size,
        "episodes": count_rows,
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
        out.name.startswith("EXP-LOCAL-D01V12-")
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
