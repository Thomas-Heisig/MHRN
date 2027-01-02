"""One-use engineering-only parity and CPU timing comparison for optional cache."""

from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import socket
import statistics
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import psutil
import yaml

from src.core.dirty_snapshot_cache import set_dirty_ordering
from src.core.network import NeuralNetwork
from src.core.synapse import SynapseConfig
from src.research import d03_gain_diagnostic as d03
from src.research import tier50_cache_comparison_plan as p
from src.research import tier50_cpu_latency_plan as base
from src.research import tier50_cpu_latency_runner as prior
from src.research.canonical_state import canonical_state_digest
from src.research.d01_native_plan import digest
from src.research.d01_topology_transfer_runner import require
from src.research.empirical_evaluation import build_empirical_network

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "28246b743018b94c692fcad9e7cd130487b61a0a33ae897632c84a5c522ce490"
SOURCE_PATHS = (
    "src/core/network.py",
    "src/core/dirty_snapshot_cache.py",
    "src/research/tier50_cache_comparison_plan.py",
    "src/research/tier50_cache_comparison_runner.py",
    "tests/test_dirty_snapshot_cache.py",
    "tests/test_tier50_cache_comparison.py",
    "src/research/canonical_state.py",
    "configs/learning_experiment.yaml",
)
TEST_NAMES = (
    "test_exact_sorted_snapshot_same_size_and_clear",
    "test_dirty_cache_native_state_and_step_parity",
    "test_cache_plan_counterbalance",
    "test_timed_signature_excludes_only_timing",
    "test_cache_runner_tiny_fixture",
)


def identity() -> dict[str, Any]:
    a = d03.source_identity()
    a["cache_comparison_sha256"] = {x: d03.file_hash(ROOT / x) for x in SOURCE_PATHS}
    return a


def verification(junit: Path, commit: str) -> dict[str, Any]:
    x = d03.verification(junit, commit)
    tests = {
        n.attrib["name"]
        for n in ET.parse(junit).getroot().iter("testcase")
        if not any(n.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= tests, "cache tests missing")
    return {
        "source": identity(),
        "prior_verification": x,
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
        and x.get("unique_parsed_metadata", 0) >= 589,
        "seed collision/invalid metadata",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": d03.file_hash(path)}


def freeze(junit: Path, commit: str, seed: Path, out: Path) -> str:
    d03.require_local_host()
    require(digest(p.protocol()) == PLAN_SHA, "changed plan")
    require(
        not out.exists() and not out.resolve().is_relative_to(ROOT),
        "external once-only freeze",
    )
    d03.write_once(
        out,
        {
            "schema": p.SCHEMA,
            "protocol": p.protocol(),
            "protocol_sha256": PLAN_SHA,
            "verification": verification(junit, commit),
            "seed_receipt": seed_receipt(seed),
            "created_utc": d03.now_utc(),
            "authorization_basis": "Owner requested bounded 50Hz native performance optimization; no EVID or global release.",
        },
    )
    return d03.file_hash(out)


def build(seed: int, n: int, enabled: bool) -> tuple[NeuralNetwork, list[int]]:
    cfg = yaml.safe_load((ROOT / "configs/learning_experiment.yaml").read_bytes())
    net, ids = build_empirical_network(cfg, n, seed)
    for i, src in enumerate(ids):
        for rank, offset in enumerate(base.OFFSETS):
            require(
                net.connect(
                    src,
                    ids[(i + offset) % n],
                    base.WEIGHT,
                    rank + 1,
                    config=SynapseConfig(w_max=100.0),
                ),
                "edge rejected",
            )
    require(
        net.synapse_count == 4 * n and len(net.neurons) == n and net.debug_invariants,
        "invalid graph or debug configuration",
    )
    set_dirty_ordering(net, enabled)
    return net, random.Random(seed).sample(ids, 8)


def semantic_record(values: dict[str, Any]) -> dict[str, Any]:
    v = values.copy()
    v.pop("core_step_ms")
    return v


def resource(proc: psutil.Process, out: Path, started: float) -> int:
    require(
        psutil.virtual_memory().available >= 4 * 1024**3
        and shutil.disk_usage(out).free >= 8 * 1024**3
        and proc.memory_info().rss <= 8 * 1024**3
        and time.monotonic() - started < 1800,
        "resource or time cap",
    )
    return int(proc.memory_info().rss)


def parity(
    seed: int, n: int, out: Path, proc: psutil.Process, started: float
) -> dict[str, Any]:
    off, inputs = build(seed, n, False)
    on, other = build(seed, n, True)
    require(inputs == other, "input mismatch")
    checkpoints: dict[str, dict[str, str]] = {}
    trace: list[dict[str, Any]] = []
    for i in range(base.WARMUP + base.MEASURED + 1):
        if i % 16 == 0:
            resource(proc, out, started)
        if i in p.CHECKPOINT_TICKS:
            h = canonical_state_digest(off)
            j = canonical_state_digest(on)
            require(h == j, "full state checkpoint mismatch")
            checkpoints[str(i)] = {"off": h, "on": j}
        if i == base.WARMUP + base.MEASURED:
            break
        if i % 16 == 0:
            for net in (off, on):
                net.inject_current_batch({s: 100.0 for s in inputs})
        a, b = off.step(), on.step()
        x, y = semantic_record(a.to_dict()), semantic_record(b.to_dict())
        require(x == y, "semantic StepResult mismatch")
        trace.append(
            {
                "tick": i,
                "semantic_sha256_off": digest(x),
                "semantic_sha256_on": digest(y),
                "spike_id_sha256": digest(list(a.spike_ids)),
                "spike_count": len(a.spike_ids),
                "delivered_events": a.delivered_events,
                "queued_events": a.queued_events,
            }
        )
    return {
        "seed": seed,
        "neurons": n,
        "all_semantic_ticks_equal": len(trace),
        "checkpoint_digests": checkpoints,
        "trace": trace,
    }


def measure(
    seed: int,
    n: int,
    repeat: int,
    mode: str,
    path: Path,
    reference: dict[str, Any],
    proc: psutil.Process,
    started: float,
) -> dict[str, Any]:
    net, inputs = build(seed, n, mode == "on")
    rows: list[dict[str, Any]] = []
    warm: list[dict[str, Any]] = []
    prev_events = net.total_events_processed
    previous = time.perf_counter_ns()
    measure_start = previous
    cpu_start = proc.cpu_times()
    with path.open("x", encoding="utf-8") as file:

        def log(x: object) -> None:
            file.write(
                json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)
                + "\n"
            )
            file.flush()

        log(
            {
                "kind": "header",
                "seed": seed,
                "neurons": n,
                "synapses": 4 * n,
                "repeat": repeat,
                "mode": mode,
                "sources": inputs,
                "energy_joules": None,
                "memory_bandwidth_bytes_per_second": None,
                "config_sha256": d03.file_hash(
                    ROOT / "configs/learning_experiment.yaml"
                ),
            }
        )
        previous = time.perf_counter_ns()
        for i in range(base.WARMUP + base.MEASURED):
            if i == base.WARMUP:
                measure_start = previous
                cpu_start = proc.cpu_times()
            t0 = time.perf_counter_ns()
            if i % 16 == 0:
                net.inject_current_batch({s: 100.0 for s in inputs})
            step = net.step()
            t1 = time.perf_counter_ns()
            require(
                step.tick == i
                and net.current_tick == i + 1
                and step.delivered_events == net.total_events_processed - prev_events,
                "tick/event identity",
            )
            rss = resource(proc, path.parent, started)
            prev_events = net.total_events_processed
            boundary = time.perf_counter_ns()
            row = {
                "kind": "warmup" if i < base.WARMUP else "measured",
                "tick": i,
                "compute_ns": t1 - t0,
                "wall_ns": boundary - previous,
                "spike_count": len(step.spike_ids),
                "events_processed": step.delivered_events,
                "rss_bytes": rss,
                "spike_id_sha256": digest(list(step.spike_ids)),
                "queue_count": step.queued_events,
            }
            previous = boundary
            log(row)
            (warm if i < base.WARMUP else rows).append(row)
        duration = time.perf_counter_ns() - measure_start
        cpu_end = proc.cpu_times()
        require(
            all(
                math.isfinite(x.v) and math.isfinite(x.u) for x in net.neurons.values()
            ),
            "nonfinite terminal",
        )
        log(
            {
                "kind": "footer",
                "seed": seed,
                "neurons": n,
                "synapses": 4 * n,
                "ticks": base.WARMUP + base.MEASURED,
                "measured_wall_span_ns": duration,
                "process_cpu_seconds": cpu_end.user
                - cpu_start.user
                + cpu_end.system
                - cpu_start.system,
                "rss_after_run": resource(proc, path.parent, started),
                "warmup_peak_rss_bytes": max(x["rss_bytes"] for x in warm),
                "total_spikes": net.total_spikes,
                "total_events": net.total_events_processed,
                "finite_state": True,
                "canonical_state_sha256": canonical_state_digest(net),
            }
        )
    # outside timing: exact prior analyzer and unobserved timing parity conditions.
    a = prior.recount(path, seed, n)
    raw = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    require(
        raw[-1]["canonical_state_sha256"]
        == reference["checkpoint_digests"][str(base.WARMUP + base.MEASURED)][mode],
        "timed final state mismatch",
    )
    for x, y in zip(raw[1:-1], reference["trace"], strict=True):
        require(
            x["tick"] == y["tick"]
            and x["spike_id_sha256"] == y["spike_id_sha256"]
            and x["spike_count"] == y["spike_count"]
            and x["events_processed"] == y["delivered_events"]
            and x["queue_count"] == y["queued_events"],
            "timed spike/event parity failed",
        )
    return {**a, "mode": mode, "repeat": repeat, "raw_name": path.name}


def analyze(arms: list[dict[str, Any]]) -> dict[str, Any]:
    x = {(a["neurons"], a["seed"], a["repeat"], a["mode"]): a for a in arms}
    require(len(x) == 24 and len(arms) == 24, "incomplete benchmark")
    summary: dict[str, Any] = {}
    for n in p.SIZES:
        reductions: list[float] = []
        for seed in p.SEEDS:
            off = statistics.mean(
                x[n, seed, i, "off"]["footer"]["measured_wall_span_ns"]
                for i in p.REPEATS
            )
            on = statistics.mean(
                x[n, seed, i, "on"]["footer"]["measured_wall_span_ns"]
                for i in p.REPEATS
            )
            reductions.append(1 - on / off)
        misses = {
            mode: sum(
                x[n, s, i, mode]["summary"]["wall"]["misses"]
                for s in p.SEEDS
                for i in p.REPEATS
            )
            for mode in p.MODES
        }
        passes = {
            mode: all(
                x[n, s, i, mode]["summary"]["deadline_candidate"]
                for s in p.SEEDS
                for i in p.REPEATS
            )
            for mode in p.MODES
        }
        summary[str(n)] = {
            "seed_relative_wall_reductions": reductions,
            "median_relative_wall_reduction": statistics.median(reductions),
            "misses": misses,
            "finite_deadline_candidate_all_six": passes,
        }
    z = summary["5000"]
    return {
        "results": summary,
        "predeclared_optimization_criterion_met": z["median_relative_wall_reduction"]
        >= 0.1
        and z["misses"]["on"] <= z["misses"]["off"],
        "complete_arms": 24,
        "measured_ticks": 24 * base.MEASURED,
        "warmup_ticks": 24 * base.WARMUP,
        "evidence_promoted": False,
    }


def run(frozen: Path, sha: str, out: Path) -> None:
    d03.require_local_host()
    require(
        d03.file_hash(frozen) == sha and digest(p.protocol()) == PLAN_SHA,
        "freeze mismatch",
    )
    packet = d03.read_json(frozen)
    require(
        packet["protocol"] == p.protocol() and packet["protocol_sha256"] == PLAN_SHA,
        "changed plan",
    )
    v = packet["verification"]
    require(v == verification(Path(v["junit"]), v["commit"]), "source or QA mismatch")
    sr = packet["seed_receipt"]
    require(sr == seed_receipt(Path(sr["path"])), "seed audit changed")
    out = out.resolve()
    used = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        out.name.startswith("EXP-LOCAL-TIER50-CACHE-")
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
    (out / "parity").mkdir()
    (out / "progress").mkdir()
    proc = psutil.Process()
    started = time.monotonic()
    arms: list[dict[str, Any]] = []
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
        references: dict[tuple[int, int], dict[str, Any]] = {}
        for n in p.SIZES:
            for seed in p.SEEDS:
                require(identity() == v["source"], "source changed")
                a = parity(seed, n, out, proc, started)
                references[n, seed] = a
                d03.write_once(out / "parity" / f"n{n}-s{seed}.json", a)
        for n in p.SIZES:
            for seed in p.SEEDS:
                for i in p.REPEATS:
                    for mode in p.order(seed, i):
                        require(identity() == v["source"], "source changed")
                        a = measure(
                            seed,
                            n,
                            i,
                            mode,
                            out / "arms" / f"n{n}-s{seed}-r{i}-{mode}.jsonl",
                            references[n, seed],
                            proc,
                            started,
                        )
                        arms.append(a)
                        d03.write_once(
                            out / "progress" / f"{len(arms):02}.json",
                            {
                                "n": n,
                                "seed": seed,
                                "repeat": i,
                                "mode": mode,
                                "completed_arms": len(arms),
                                "summary": a["summary"],
                                "time_utc": d03.now_utc(),
                            },
                        )
        d03.write_once(
            out / "analysis.json",
            {
                "source_commit": v["commit"],
                "freeze_sha256": sha,
                "all_six_parity_pairs": True,
                "arms": arms,
                **analyze(arms),
            },
        )
    except BaseException as e:
        d03.write_once(
            out / "invalid.json",
            {
                "reason": repr(e),
                "complete_arms": len(arms),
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
