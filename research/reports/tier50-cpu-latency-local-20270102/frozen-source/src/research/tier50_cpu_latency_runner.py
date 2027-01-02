"""One-use local native CPU latency benchmark, never a scientific claim."""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import shutil
import socket
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import psutil
import yaml

from src.core.synapse import SynapseConfig
from src.research import d01_native_plan as base
from src.research import d03_gain_diagnostic as d03
from src.research import tier50_cpu_latency_plan as p
from src.research.d01_topology_transfer_runner import require
from src.research.empirical_evaluation import build_empirical_network

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "328ff1b6a6b2c3bdfe9729d9429bd8b5a7f3c9f99838aaab3ed42b46fc84a845"
SOURCE_PATHS = (
    "src/research/tier50_cpu_latency_plan.py",
    "src/research/tier50_cpu_latency_runner.py",
    "tests/test_tier50_cpu_latency.py",
    "src/research/empirical_evaluation.py",
    "src/core/network.py",
    "src/core/neuron.py",
    "src/core/synapse.py",
    "configs/learning_experiment.yaml",
)
TEST_NAMES = (
    "test_tier50_exact_deadline_metrics",
    "test_tier50_matrix_fail_closed",
    "test_tier50_native_tiny_fixture_no_skips",
)


def source_identity() -> dict[str, Any]:
    v = d03.source_identity()
    v["tier50_files_sha256"] = {
        name: d03.file_hash(ROOT / name) for name in SOURCE_PATHS
    }
    return v


def verification(junit: Path, commit: str) -> dict[str, Any]:
    v = d03.verification(junit, commit)
    passed = {
        e.attrib["name"]
        for e in ET.parse(junit).getroot().iter("testcase")
        if not any(e.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= passed, "tier50 specific tests missing")
    return {
        "source": source_identity(),
        "prior_verification": v,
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
    v = d03.read_json(path)
    require(
        v.get("classification") == "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA"
        and v.get("seeds") == list(p.SEEDS)
        and v.get("invalid") == []
        and v.get("collisions") == []
        and v.get("unique_parsed_metadata", 0) >= 589,
        "seed collisions or invalid metadata",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": d03.file_hash(path)}


def freeze(junit: Path, commit: str, seed_check: Path, out: Path) -> str:
    d03.require_local_host()
    require(base.digest(p.protocol()) == PLAN_SHA, "changed benchmark plan")
    d03.write_once(
        out,
        {
            "schema": p.SCHEMA,
            "protocol": p.protocol(),
            "protocol_sha256": PLAN_SHA,
            "verification": verification(junit, commit),
            "seed_receipt": seed_receipt(seed_check),
            "authorization_basis": "Owner requested local measurement/optimization of the 50-Hz target. New bounded reference benchmark only, no EVID or new human scientific review.",
            "created_utc": d03.now_utc(),
        },
    )
    return d03.file_hash(out)


def resource(proc: psutil.Process, output: Path) -> int:
    rss = int(proc.memory_info().rss)
    require(
        psutil.virtual_memory().available >= p.RAM_RESERVE
        and shutil.disk_usage(output).free >= p.DISK_RESERVE
        and rss <= 8 * 1024**3,
        "resource cap",
    )
    return rss


def measure(
    seed: int, n: int, output: Path, warmup: int, measured: int
) -> dict[str, Any]:
    proc = psutil.Process()
    start = time.perf_counter_ns()
    rss0 = resource(proc, output.parent)
    config = yaml.safe_load((ROOT / "configs/learning_experiment.yaml").read_bytes())
    net, ids = build_empirical_network(config, n, seed)
    require(len(ids) == len(net.neurons) == n, "neuron count")
    for i, src in enumerate(ids):
        for rank, offset in enumerate(p.OFFSETS):
            require(
                net.connect(
                    src,
                    ids[(i + offset) % n],
                    p.WEIGHT,
                    rank + 1,
                    config=SynapseConfig(w_max=100.0),
                ),
                "declared edge rejected",
            )
        if i % 1000 == 0:
            resource(proc, output.parent)
    require(sum(len(x) for x in net.synapses.values()) == 4 * n, "edge count")
    build_ns = time.perf_counter_ns() - start
    rss_build = resource(proc, output.parent)
    sources = random.Random(seed).sample(ids, 8)
    rows: list[dict[str, Any]] = []
    warm: list[dict[str, Any]] = []
    prev_events = net.total_events_processed
    previous = time.perf_counter_ns()
    measure_start = previous
    cpu_start = proc.cpu_times()
    with output.open("x", encoding="utf-8") as file:

        def log(x: object) -> None:
            file.write(
                json.dumps(
                    x,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                    allow_nan=False,
                )
                + "\n"
            )
            file.flush()

        log(
            {
                "kind": "header",
                "seed": seed,
                "neurons": n,
                "synapses": 4 * n,
                "rss_before_build": rss0,
                "rss_after_build": rss_build,
                "build_ns": build_ns,
                "sources": sources,
                "energy_joules": None,
                "memory_bandwidth_bytes_per_second": None,
                "native_backend": "CPU",
                "host_cpu_count": psutil.cpu_count(),
                "config_sha256": d03.file_hash(
                    ROOT / "configs/learning_experiment.yaml"
                ),
            }
        )
        previous = time.perf_counter_ns()
        for i in range(warmup + measured):
            if i == warmup:
                measure_start = previous
                cpu_start = proc.cpu_times()
            t0 = time.perf_counter_ns()
            if i % 16 == 0:
                net.inject_current_batch({source: 100.0 for source in sources})
            step = net.step()
            t1 = time.perf_counter_ns()
            require(
                step.tick == i
                and net.current_tick == i + 1
                and step.delivered_events == net.total_events_processed - prev_events,
                "tick/event identity",
            )
            rss = resource(proc, output.parent)
            prev_events = net.total_events_processed
            boundary = time.perf_counter_ns()
            row = {
                "kind": "warmup" if i < warmup else "measured",
                "tick": i,
                "compute_ns": t1 - t0,
                "wall_ns": boundary - previous,
                "spike_count": len(step.spike_ids),
                "events_processed": step.delivered_events,
                "rss_bytes": rss,
                "spike_id_sha256": base.digest(list(step.spike_ids)),
                "queue_count": step.queued_events,
            }
            previous = boundary
            log(row)
            (warm if i < warmup else rows).append(row)
        duration = time.perf_counter_ns() - measure_start
        cpu_end = proc.cpu_times()
        require(
            all(
                math.isfinite(x.v) and math.isfinite(x.u) for x in net.neurons.values()
            ),
            "nonfinite terminal state",
        )
        require(net.current_tick == warmup + measured, "missing ticks")
        result = {
            "kind": "footer",
            "seed": seed,
            "neurons": n,
            "synapses": 4 * n,
            "ticks": warmup + measured,
            "measured_wall_span_ns": duration,
            "process_cpu_seconds": (cpu_end.user - cpu_start.user)
            + (cpu_end.system - cpu_start.system),
            "rss_after_run": resource(proc, output.parent),
            "warmup_peak_rss_bytes": max(x["rss_bytes"] for x in warm),
            "total_spikes": net.total_spikes,
            "total_events": net.total_events_processed,
            "finite_state": True,
        }
        log(result)
    return result


def recount(path: Path, seed: int, n: int) -> dict[str, Any]:
    records = [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
    ]
    require(len(records) == p.WARMUP + p.MEASURED + 2, "invalid raw arm count")
    h, *rows, f = records
    require(
        h["kind"] == "header"
        and h["seed"] == seed
        and h["neurons"] == n
        and h["synapses"] == 4 * n
        and h["config_sha256"]
        == d03.file_hash(ROOT / "configs/learning_experiment.yaml"),
        "invalid header",
    )
    require(
        f["kind"] == "footer"
        and f["seed"] == seed
        and f["neurons"] == n
        and f["synapses"] == 4 * n
        and f["ticks"] == p.WARMUP + p.MEASURED
        and f["finite_state"] is True
        and f["total_spikes"] == sum(x["spike_count"] for x in rows)
        and f["total_events"] == sum(x["events_processed"] for x in rows),
        "invalid footer",
    )
    require(
        [x["tick"] for x in rows] == list(range(p.WARMUP + p.MEASURED))
        and all(
            x["kind"] == ("warmup" if i < p.WARMUP else "measured")
            for i, x in enumerate(rows)
        ),
        "raw tick coverage",
    )
    summary = p.metrics(rows[p.WARMUP :])
    span = f["measured_wall_span_ns"]
    require(
        type(span) is int and span >= summary["wall"]["total_ns"],
        "wall span missing last serialization",
    )
    summary["actual_wall_span_ticks_per_second"] = p.MEASURED * 1e9 / span
    summary["deadline_candidate"] = (
        summary["deadline_candidate"]
        and summary["actual_wall_span_ticks_per_second"] >= 50
    )
    summary["process_cpu_utilization_ratio"] = f["process_cpu_seconds"] / (span / 1e9)
    return {
        "seed": seed,
        "neurons": n,
        "synapses": 4 * n,
        "summary": summary,
        "header": h,
        "footer": f,
        "raw_sha256": d03.file_hash(path),
        "raw_bytes": path.stat().st_size,
    }


def worker(frozen: Path, sha: str, out: Path, seed: int, n: int) -> None:
    d03.require_local_host()
    require(
        d03.file_hash(frozen) == sha and seed in p.SEEDS and n in p.COUNTS,
        "wrong frozen arm",
    )
    auth = d03.read_json(frozen)
    require(
        auth["protocol"] == p.protocol()
        and auth["protocol_sha256"] == PLAN_SHA
        and auth["verification"]["source"] == source_identity(),
        "wrong worker source",
    )
    run = out.parent.parent
    marker = d03.read_json(run / "started.json")
    require(
        marker["freeze_sha256"] == sha
        and marker["host"] == socket.gethostname()
        and out.name == f"n{n}-s{seed}.jsonl"
        and not out.exists()
        and not out.resolve().is_relative_to(ROOT),
        "wrong worker path/marker",
    )
    owner = psutil.Process(marker["supervisor_pid"])
    parents = {proc.pid for proc in psutil.Process().parents()}
    require(
        owner.pid in parents
        and abs(owner.create_time() - marker["supervisor_create_time"]) < 0.01
        and owner.is_running(),
        "worker requires live campaign supervisor",
    )
    measure(seed, n, out, p.WARMUP, p.MEASURED)


def run(frozen: Path, sha: str, output: Path) -> dict[str, Any]:
    d03.require_local_host()
    require(d03.file_hash(frozen) == sha, "frozen SHA mismatch")
    packet = d03.read_json(frozen)
    require(
        packet["protocol_sha256"] == PLAN_SHA and packet["protocol"] == p.protocol(),
        "plan mismatch",
    )
    v = packet["verification"]
    require(
        v == verification(Path(v["junit"]), v["commit"]), "source/local QA mismatch"
    )
    s = packet["seed_receipt"]
    require(s == seed_receipt(Path(s["path"])), "seed audit changed")
    output = output.resolve()
    used = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        output.name.startswith("EXP-LOCAL-TIER50-")
        and not output.exists()
        and not used.exists()
        and not output.is_relative_to(ROOT),
        "one-use local output",
    )
    output.mkdir()
    d03.write_once(
        used, {"sha256": sha, "run_id": output.name, "created_utc": d03.now_utc()}
    )
    (output / "frozen.json").write_bytes(frozen.read_bytes())
    (output / "seed-check.json").write_bytes(Path(s["path"]).read_bytes())
    (output / "arms").mkdir()
    (output / "progress").mkdir()
    proc = psutil.Process()
    d03.write_once(
        output / "started.json",
        {
            "source_commit": v["commit"],
            "freeze_sha256": sha,
            "host": socket.gethostname(),
            "supervisor_pid": proc.pid,
            "supervisor_create_time": proc.create_time(),
            "time_utc": d03.now_utc(),
        },
    )
    started = time.monotonic()
    arms: list[dict[str, Any]] = []
    try:
        for n in p.COUNTS:
            for seed in p.SEEDS:
                resource(proc, output)
                require(time.monotonic() - started < p.WALL_SECONDS, "campaign cap")
                require(source_identity() == v["source"], "source changed")
                raw = output / "arms" / f"n{n}-s{seed}.jsonl"
                cmd = [
                    sys.executable,
                    "-m",
                    "src.research.tier50_cpu_latency_runner",
                    "worker",
                    "--frozen",
                    str(frozen),
                    "--sha256",
                    sha,
                    "--output",
                    str(raw),
                    "--seed",
                    str(seed),
                    "--neurons",
                    str(n),
                ]
                with (
                    (output / "arms" / f"n{n}-s{seed}.stdout.log").open("xb") as stdout,
                    (output / "arms" / f"n{n}-s{seed}.stderr.log").open("xb") as stderr,
                ):
                    child = subprocess.Popen(
                        cmd,
                        cwd=ROOT,
                        env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT)},
                        stdout=stdout,
                        stderr=stderr,
                    )
                    timeout = False
                    try:
                        child.wait(
                            timeout=min(
                                p.ARM_SECONDS,
                                max(1, p.WALL_SECONDS - (time.monotonic() - started)),
                            )
                        )
                    except subprocess.TimeoutExpired:
                        timeout = True
                        try:
                            owned = psutil.Process(child.pid)
                            desc = owned.children(recursive=True)
                            for descendant in [*reversed(desc), owned]:
                                try:
                                    descendant.terminate()
                                except psutil.NoSuchProcess:
                                    pass
                            _, remaining = psutil.wait_procs([*desc, owned], timeout=5)
                            for descendant in remaining:
                                try:
                                    descendant.kill()
                                except psutil.NoSuchProcess:
                                    pass
                            psutil.wait_procs(remaining, timeout=5)
                        except psutil.NoSuchProcess:
                            pass
                    require(
                        not timeout and child.returncode == 0, "worker timeout/failed"
                    )
                arm = recount(raw, seed, n)
                arms.append(arm)
                d03.write_once(
                    output / "progress" / f"{len(arms):04}.json",
                    {
                        "complete_arms": len(arms),
                        "last_seed": seed,
                        "neurons": n,
                        "summary": arm["summary"],
                        "elapsed_seconds": time.monotonic() - started,
                    },
                )
        require(source_identity() == v["source"], "end source changed")
        a = p.analyze(arms)
        a.update({"source_commit": v["commit"], "freeze_sha256": sha})
        d03.write_once(output / "analysis.json", a)
        return a
    except BaseException as e:
        d03.write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_BENCHMARK_NOT_EVID",
                "complete_arms": len(arms),
                "reason": repr(e),
                "time_utc": d03.now_utc(),
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("--junit", type=Path, required=True)
    f.add_argument("--commit", required=True)
    f.add_argument("--seed-check", type=Path, required=True)
    f.add_argument("--out", type=Path, required=True)
    for mode in ("run", "worker"):
        a = sub.add_parser(mode)
        a.add_argument("--frozen", type=Path, required=True)
        a.add_argument("--sha256", required=True)
        a.add_argument("--output", type=Path, required=True)
        if mode == "worker":
            a.add_argument("--seed", type=int, required=True)
            a.add_argument("--neurons", type=int, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        print(freeze(args.junit, args.commit, args.seed_check, args.out))
    elif args.command == "worker":
        worker(args.frozen, args.sha256, args.output, args.seed, args.neurons)
    else:
        print(json.dumps(run(args.frozen, args.sha256, args.output), indent=2))


if __name__ == "__main__":
    main()
