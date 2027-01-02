"""One-use local native V4c1 calibration with no labels or reward."""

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
    NativeStimulus,
    build_circuit,
    commit,
)
from src.playground.native_hidden_topology import wiring_digest
from src.research import d01_native_plan as base
from src.research import d01_partial_topology_confirmation_plan as p
from src.research import d03_gain_diagnostic as d03
from src.research.d01_native_runner import (
    _commitment,  # pyright: ignore[reportPrivateUsage]
    _recount_commitment,  # pyright: ignore[reportPrivateUsage]
    _state_digest,  # pyright: ignore[reportPrivateUsage]
    _wire_stimulus,  # pyright: ignore[reportPrivateUsage]
)
from src.research.d01_topology_transfer_plan import Split
from src.research.d01_topology_transfer_runner import require

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL_SHA = "fff88c67d1c037944bf87c2196d2a95603da1866302c2308feccb536b024f593"
TEST_NAMES = (
    "test_v4c1_seed_split_and_frozen_activity_contract",
    "test_v4c1_match_and_no_match_fail_closed",
    "test_v4c1_native_raw_recount_never_learns",
)
SOURCE_PATHS = (
    "src/research/d01_partial_topology_confirmation_plan.py",
    "src/research/d01_partial_topology_calibration_plan.py",
    "src/research/d01_partial_topology_confirmation_runner.py",
    "tests/test_d01_partial_topology_confirmation_plan.py",
    "tests/test_d01_partial_topology_confirmation_runner.py",
    "src/playground/native_hidden_topology.py",
    "src/playground/native_hidden_coincidence.py",
    "src/research/d01_native_runner.py",
)


def seed_receipt(path: Path) -> dict[str, Any]:
    require(path.is_file() and not path.is_symlink(), "seed receipt missing")
    path = path.resolve(strict=True)
    require(not path.is_relative_to(ROOT), "seed receipt must be external")
    val = d03.read_json(path)
    require(
        val.get("classification") == "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA"
        and val.get("seeds") == list(range(41701, 41709)) + list(p.SEEDS)
        and val.get("invalid") == []
        and val.get("collisions") == []
        and type(val.get("unique_parsed_metadata")) is int
        and val["unique_parsed_metadata"] >= 589,
        "calibration/confirmation seed collision audit missing",
    )
    return {
        "path": str(path),
        "sha256": d03.file_hash(path),
        "unique_parsed_metadata": val["unique_parsed_metadata"],
    }


def source_identity() -> dict[str, Any]:
    value = d03.source_identity()
    value["calibration_files_sha256"] = {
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
    require(set(TEST_NAMES) <= passed, "calibration specific tests missing")
    return {
        "source": source_identity(),
        "prior_verification": v,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit_sha,
    }


def header(seed: int, variant: str) -> dict[str, Any]:
    state = p.state(seed, variant)
    graph = p.wiring(seed, variant)
    return {
        "schema": p.SCHEMA,
        "seed": seed,
        "variant": variant,
        "hidden_weight_percent": 100,
        "changed_original_edges": p.changed_edges(seed, variant),
        "hidden_wiring": [list(x) for x in graph],
        "hidden_wiring_sha256": wiring_digest(graph),
        "initial_state": json.loads(state.snapshot()),
        "learning": False,
        "explore": False,
        "task": None,
        "reward": None,
    }


def probe_row(
    seed: int, variant: str, split: Split, i: int, stim: NativeStimulus
) -> dict[str, Any]:
    s = p.state(seed, variant)
    ep = commit(
        s,
        stim,
        explore=False,
        learning=False,
        plasticity_scope="output_only",
        hidden_wiring=p.wiring(seed, variant),
    )
    require(
        ep.engine is None and ep.circuit.weights() == s.weights,
        "unlearned calibration mutated weights",
    )
    return {
        "phase": "calibration",
        "split": split,
        "index": i,
        "stimulus": _wire_stimulus(stim),
        "state_before_sha256": _state_digest(s),
        "state_after_sha256": _state_digest(s),
        "learning": False,
        "explore": False,
        "task": None,
        "reward": None,
        "commitment": _commitment(ep.commitment),
    }


def recount(raw: Path, seed: int, variant: str) -> list[p.Probe]:
    s = p.state(seed, variant)
    graph = p.wiring(seed, variant)
    circuit = build_circuit(s, hidden_wiring=graph)
    ids = {str(i) for i in circuit.network.neurons}
    groups = tuple({str(i) for i in g} for g in circuit.hidden)
    outputs = tuple({str(i) for i in g} for g in circuit.outputs)
    out: list[p.Probe] = []
    with gzip.open(raw, "rt", encoding="utf-8") as file:
        require(
            json.loads(file.readline()) == header(seed, variant),
            "wrong calibration header",
        )
        for split in p.SPLITS:
            for i, stim in enumerate(p.cases(seed, split)):
                row = cast(dict[str, Any], json.loads(file.readline()))
                require(
                    row["phase"] == "calibration"
                    and row["split"] == split
                    and row["index"] == i
                    and row["stimulus"] == _wire_stimulus(stim)
                    and row["state_before_sha256"]
                    == row["state_after_sha256"]
                    == _state_digest(s)
                    and row["task"] is None
                    and row["reward"] is None
                    and row["learning"] is False
                    and row["explore"] is False,
                    "invalid frozen calibration row",
                )
                _recount_commitment(row, groups, outputs, ids)
                spikes = cast(list[list[str]], row["commitment"]["spikes"])
                counts = tuple(
                    sum(len(g.intersection(tick)) for tick in spikes) for g in groups
                )
                require(
                    len(counts) == 4
                    and list(counts) == row["commitment"]["hidden_counts"],
                    "hidden native count mismatch",
                )
                if i in (0, base.HOLDOUT_EPISODES - 1):
                    replay = probe_row(seed, variant, split, i, stim)
                    require(replay == row, "native calibration replay mismatch")
                out.append(
                    p.Probe(
                        variant,
                        seed,
                        split,
                        i,
                        (stim.a, stim.b),
                        cast(tuple[int, int, int, int], counts),
                    )
                )
        require(not file.readline(), "unexpected raw rows")
    return out


def calibration_receipt(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and not path.resolve().is_relative_to(ROOT),
        "external calibration recount missing",
    )
    v = d03.read_json(path)
    require(
        d03.file_hash(path) == p.CALIBRATION_RECOUNT_SHA
        and v["freeze_sha256"] == p.CALIBRATION_FREEZE_SHA
        and v["status"] == "MATCHED_ACTIVITY_OPPORTUNITY"
        and v["selected"] == "partial-1"
        and v["confirmation_seed_data_opened"] is False
        and v["independent_raw_and_selection_recount"] is True
        and v["output_scores_used"] is False,
        "calibration receipt changed",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": p.CALIBRATION_RECOUNT_SHA}


def freeze(
    junit: Path, commit_sha: str, seed_check: Path, calibration: Path, out: Path
) -> str:
    d03.require_local_host()
    plan = p.protocol()
    require(base.digest(plan) == PROTOCOL_SHA, "calibration protocol changed")
    v = verification(junit, commit_sha)
    d03.write_once(
        out,
        {
            "schema": p.SCHEMA,
            "protocol": plan,
            "protocol_sha256": PROTOCOL_SHA,
            "created_utc": d03.now_utc(),
            "verification": v,
            "seed_receipt": seed_receipt(seed_check),
            "calibration_receipt": calibration_receipt(calibration),
            "authorization_basis": "Owner requested local continued experiments; independently reserved confirmation seeds; fixed partial-1 from immutable earlier label-blind calibration, no labels or training in this stage. No old authority.",
        },
    )
    return d03.file_hash(out)


def run(frozen: Path, sha: str, output: Path) -> dict[str, Any]:
    d03.require_local_host()
    require(d03.file_hash(frozen) == sha, "frozen SHA mismatch")
    packet = d03.read_json(frozen)
    require(
        packet["schema"] == p.SCHEMA
        and packet["protocol"] == p.protocol()
        and packet["protocol_sha256"] == PROTOCOL_SHA,
        "calibration protocol mismatch",
    )
    v = packet["verification"]
    seed = packet["seed_receipt"]
    require(
        v == verification(Path(v["junit"]), v["commit"]), "source/local QA mismatch"
    )
    require(seed == seed_receipt(Path(seed["path"])), "seed receipt changed")
    prior = packet["calibration_receipt"]
    require(
        prior == calibration_receipt(Path(prior["path"])), "calibration receipt changed"
    )
    output = output.resolve()
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        not output.exists()
        and not output.is_relative_to(ROOT)
        and not consumed.exists()
        and output.name.startswith("EXP-LOCAL-D01V4C1-"),
        "one-use local output",
    )
    output.mkdir()
    d03.write_once(
        consumed, {"sha256": sha, "run_id": output.name, "created_utc": d03.now_utc()}
    )
    (output / "frozen.json").write_bytes(frozen.read_bytes())
    (output / "seed-check.json").write_bytes(Path(seed["path"]).read_bytes())
    (output / "calibration-recount.json").write_bytes(Path(prior["path"]).read_bytes())
    require(
        d03.file_hash(output / "calibration-recount.json") == prior["sha256"],
        "prior calibration archive integrity",
    )
    require(
        d03.file_hash(output / "seed-check.json") == seed["sha256"],
        "seed check integrity",
    )
    (output / "arms").mkdir()
    (output / "progress").mkdir()
    d03.write_once(
        output / "started.json",
        {
            "source": v["source"],
            "host": socket.gethostname(),
            "frozen_sha256": sha,
            "time_utc": d03.now_utc(),
        },
    )
    start = time.monotonic()
    serial = 0
    rows: list[p.Probe] = []
    files: list[dict[str, Any]] = []

    def resources() -> dict[str, Any]:
        ram = psutil.virtual_memory().available
        disk = shutil.disk_usage(output).free
        elapsed = time.monotonic() - start
        require(
            ram >= p.RAM_RESERVE
            and disk >= p.DISK_RESERVE
            and elapsed <= p.WALL_SECONDS,
            "resource limit",
        )
        return {
            "available_ram": ram,
            "free_disk": disk,
            "rss": psutil.Process().memory_info().rss,
            "elapsed": elapsed,
        }

    def progress(
        status: str, variant: str | None = None, seed_id: int | None = None
    ) -> None:
        nonlocal serial
        serial += 1
        d03.write_once(
            output / "progress" / f"{serial:08}.json",
            {
                "status": status,
                "variant": variant,
                "seed": seed_id,
                "completed_arms": len(files),
                "complete_probes": len(rows),
                "total_arms": p.N_ARMS,
                "total_probes": p.N_PROBES,
                "time_utc": d03.now_utc(),
                "resource": resources(),
            },
        )

    try:
        progress("STARTED")
        for variant in p.VARIANTS:
            for seed_id in p.SEEDS:
                raw = output / "arms" / f"{variant}-{seed_id}.jsonl.gz"
                with gzip.open(raw, "xt", encoding="utf-8") as file:

                    def write(x: object) -> None:
                        file.write(
                            json.dumps(
                                x,
                                sort_keys=True,
                                separators=(",", ":"),
                                allow_nan=False,
                            )
                            + "\n"
                        )

                    write(header(seed_id, variant))
                    for split in p.SPLITS:
                        for i, stim in enumerate(p.cases(seed_id, split)):
                            write(probe_row(seed_id, variant, split, i, stim))
                            if (i + 1) % 20 == 0:
                                resources()
                rr = recount(raw, seed_id, variant)
                rows.extend(rr)
                files.append(
                    {
                        "path": raw.relative_to(output).as_posix(),
                        "bytes": raw.stat().st_size,
                        "sha256": d03.file_hash(raw),
                        "variant": variant,
                        "seed": seed_id,
                        "probe_count": len(rr),
                    }
                )
                require(source_identity() == v["source"], "source changed")
                progress("ARM_COMPLETE", variant, seed_id)
        require(
            len(files) == p.N_ARMS and len(rows) == p.N_PROBES, "incomplete calibration"
        )
        analysis = p.analyze(rows)
        analysis.update(
            {
                "source_commit": v["commit"],
                "frozen_sha256": sha,
                "raw_files": files,
                "probes": [asdict(x) for x in rows],
            }
        )
        d03.write_once(output / "analysis.json", analysis)
        progress("COMPLETE")
        return analysis
    except (Exception, KeyboardInterrupt) as exc:
        d03.write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
                "reason": str(exc),
                "completed_arms": len(files),
                "complete_probes": len(rows),
                "time_utc": d03.now_utc(),
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("freeze")
    a.add_argument("--junit", type=Path, required=True)
    a.add_argument("--commit", required=True)
    a.add_argument("--seed-check", type=Path, required=True)
    a.add_argument("--calibration", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    b = sub.add_parser("run")
    b.add_argument("--frozen", type=Path, required=True)
    b.add_argument("--sha256", required=True)
    b.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        print(
            freeze(args.junit, args.commit, args.seed_check, args.calibration, args.out)
        )
    else:
        print(
            json.dumps(
                {
                    k: v
                    for k, v in run(args.frozen, args.sha256, args.output).items()
                    if k not in ("probes", "raw_files")
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
