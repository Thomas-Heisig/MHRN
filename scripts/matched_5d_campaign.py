"""Authorized, bounded matched-5D R2 execution. No canonical repository writes."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import psutil

from scripts import run_5d_matched_r2 as design

GIB = 1024**3
RSS_LIMIT = 2 * GIB
OUTPUT_LIMIT = 2 * GIB
WALL_LIMIT = 60.0
CPU_LIMIT = 3 * 3600.0
TICKS = 128
WEIGHT = 55.0
DELAY = 1


def source_bindings() -> dict[str, str]:
    """Bind the complete tracked runtime, configuration, and execution tools."""
    paths = design.git("ls-files", "-z", "src", "configs", "pyproject.toml").split("\0")
    paths += [
        "scripts/run_stage1_topology_v2.py",
        "scripts/run_stage1_topology_v3_r1.py",
        "scripts/run_5d_matched_r2.py",
        "scripts/freeze_5d_matched_r2.py",
        "scripts/matched_5d_campaign.py",
        "scripts/verify_5d_matched_r2.py",
        "tests/test_5d_matched_r2.py",
        "research/preregistrations/PREREG-5D-MATCHED-R2.md",
        "research/preregistrations/PREREG-5D-MATCHED-R2.freeze.json",
    ]
    result = {
        name: design.sha256(design.ROOT / name) for name in sorted(set(paths) - {""})
    }
    original = json.loads(
        (
            design.ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.freeze.json"
        ).read_text(encoding="utf-8")
    )
    if original.get("status") != "FROZEN_DESIGN_ONLY" or any(
        result.get(name) != digest for name, digest in original["hashes"].items()
    ):
        raise RuntimeError("R2 historical design dependency mismatch")
    return result


def environment_identity() -> dict[str, Any]:
    return {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": sorted(
            [dist.metadata.get("Name", ""), dist.version]
            for dist in importlib.metadata.distributions()
        ),
    }


def seed_freshness() -> dict[str, Any]:
    """Check prior registered seed metadata and seed-bearing artifact filenames.

    This is a declared registry/provenance check, not an assertion that every
    historical archive's content was readable.
    """
    pattern = re.compile(
        r"(?<!\d)(" + "|".join(map(str, design.EVALUATION_SEEDS)) + r")(?!\d)"
    )
    matched: list[str] = []
    scanned = 0
    names = design.git(
        "ls-files", "-z", "research/experiments", "research/preregistrations"
    ).split("\0")
    allowed = {
        design.PROTOCOL.relative_to(design.ROOT).as_posix(),
        design.FREEZE.relative_to(design.ROOT).as_posix(),
        design.AUTHORIZATION.relative_to(design.ROOT).as_posix(),
        "research/preregistrations/PREREG-5D-MATCHED-R2.freeze.json",
    }
    for name in names:
        if not name or name in allowed:
            continue
        if pattern.search(Path(name).name):
            matched.append(name)
        path = design.ROOT / name
        if path.suffix != ".json":
            continue
        if "preregistrations/" not in name and path.name not in {
            "manifest.json",
            "selection.json",
            "plan.json",
            "campaign-index.json",
            "execution-authorization.json",
            "archive-index.json",
            "runs.json",
        }:
            continue
        scanned += 1
        # A conservative positive match blocks execution, never substitutes seeds.
        if pattern.search(path.read_text(encoding="utf-8")):
            matched.append(name)
    if matched:
        raise RuntimeError(
            f"R2 reserved evaluation-seed collision: {sorted(set(matched))}"
        )
    return {
        "metadata_files_checked": scanned,
        "collisions": [],
        "scope": "registered metadata and seed-bearing filenames",
    }


def write_json(path: Path, value: Any) -> None:
    data = json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    if directory_bytes(path.parent) + len(data) > OUTPUT_LIMIT:
        raise RuntimeError("R2 output limit exceeded")
    with temporary.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def directory_bytes(path: Path) -> int:
    return sum(p.stat().st_size for p in path.iterdir() if p.is_file())


def preregistration_mapping() -> dict[str, Any]:
    return {
        "conditions": {arm: list(shape) for arm, shape in design.ARMS.items()},
        "matched_budgets": {
            "out_degree_cap": 4,
            "stimulus_input_labels": [0, 1, 2, 3],
            "output_labels": [60, 61, 62, 63],
            "delay_ticks": DELAY,
        },
    }


def run_trace(arm: str, seed: int) -> dict[str, Any]:
    """Public synthetic smoke-test entry point, never evaluation seeds."""
    if seed not in design.SYNTHETIC_SEEDS:
        raise RuntimeError("synthetic trace rejects evaluation seeds")
    return _run_trace(arm, seed)


def _run_trace(arm: str, seed: int) -> dict[str, Any]:
    """Exact runtime shared by synthetic fixtures and the authorized worker."""
    from scripts.run_stage1_topology_v2 import build_network, load_config
    from src.research.canonical_state import canonical_state_digest

    process = psutil.Process()
    started = time.monotonic()
    config = load_config()
    network, ids, coords, edges = build_network(
        config, preregistration_mapping(), arm, seed, WEIGHT
    )
    if edges != design.build_edge_list(arm, seed, design.ARMS[arm]):
        raise RuntimeError("R2 historical topology differs from synthetic contract")
    index = {nid: label for label, nid in enumerate(ids)}

    def realized_edges() -> list[list[int | float]]:
        return [
            [index[nid], index[syn.target_id], syn.weight, syn.delay]
            for nid in ids
            for syn in network.synapses[nid]
        ]

    expected = [[a, b, WEIGHT, DELAY] for a, b in edges]
    if realized_edges() != expected or len(network.neurons) != 64:
        raise RuntimeError("R2 graph/weight/delay mismatch")
    initial = canonical_state_digest(network)
    spike_rows: list[list[int]] = []
    deliveries: list[int] = []
    peak_rss = 0
    for tick in range(TICKS):
        if tick == 0:
            network.inject_current_batch({ids[i]: 100.0 for i in range(4)})
        result = network.step()
        spike_rows.append(sorted(index[nid] for nid in result.spike_ids))
        if int(result.spikes_this_tick) != len(spike_rows[-1]):
            raise RuntimeError("R2 runtime spike count does not match trace")
        deliveries.append(int(result.delivered_events))
        if any(
            not math.isfinite(value)
            for neuron in network.neurons.values()
            for value in (
                neuron.v,
                neuron.u,
                neuron.energy,
                neuron.threshold_adaptation,
                neuron.firing_rate_estimate,
            )
        ):
            raise RuntimeError("R2 nonfinite neuron state")
        info = process.memory_info()
        peak_rss = max(peak_rss, info.rss, getattr(info, "peak_wset", 0))
        if peak_rss > RSS_LIMIT or time.monotonic() - started > WALL_LIMIT:
            raise RuntimeError("R2 worker exceeded resource limit")
    if realized_edges() != expected:
        raise RuntimeError("R2 learning or structural change detected")
    # Linux/macOS ru_maxrss captures short-lived allocation peaks; Windows
    # supplies peak_wset. Parents also poll RSS at one-second intervals.
    if os.name == "posix":
        import resource

        multiplier = 1 if sys.platform == "darwin" else 1024
        peak_rss = max(
            peak_rss,
            int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * multiplier,
        )
    if peak_rss > RSS_LIMIT:
        raise RuntimeError("R2 worker peak RSS exceeded")
    cpu_times = process.cpu_times()
    return {
        "arm": arm,
        "seed": seed,
        "ticks": TICKS,
        "node_count": len(ids),
        "coordinates": [list(c) for c in coords],
        "edges": expected,
        "spikes_by_tick": spike_rows,
        "deliveries_by_tick": deliveries,
        "state_digest_before": initial,
        "state_digest_after": canonical_state_digest(network),
        "weights_fixed": True,
        "learning_updates": 0,
        "peak_rss_bytes": peak_rss,
        "worker_seconds": time.monotonic() - started,
        "worker_cpu_seconds": cpu_times.user + cpu_times.system,
    }


def validate_package(freeze: dict[str, Any]) -> None:
    if freeze.get("source_bindings") != source_bindings():
        raise RuntimeError("R2 source bindings mismatch")
    if freeze.get("environment") != environment_identity():
        raise RuntimeError("R2 frozen environment mismatch")
    design.git("merge-base", "--is-ancestor", str(freeze.get("source_commit")), "HEAD")


def checked_worker(arm: str, seed: int, output: Path) -> dict[str, Any]:
    if arm not in design.ARMS or seed not in design.EVALUATION_SEEDS:
        raise RuntimeError("worker only accepts exact frozen evaluation cells")
    freeze = design.load_freeze()
    auth = json.loads(design.AUTHORIZATION.read_text(encoding="utf-8"))
    if (
        auth.get("protocol_id") != "PREREG-5D-MATCHED-R2"
        or auth.get("freeze_sha256") != design.sha256(design.FREEZE)
        or auth.get("execution_authorized") is not True
        or not auth.get("authorized_by")
        or not auth.get("authorized_at")
        or auth.get("output_directory") != str(output.resolve())
        or not (output / "manifest.json").is_file()
    ):
        raise RuntimeError(
            "worker requires matching dated human authorization and campaign"
        )
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "RUNNING" or manifest.get(
        "freeze_sha256"
    ) != design.sha256(design.FREEZE):
        raise RuntimeError("worker campaign binding mismatch")
    if (
        manifest.get("authorization_sha256") != design.sha256(design.AUTHORIZATION)
        or manifest.get("source_bindings") != freeze.get("source_bindings")
        or manifest.get("environment") != freeze.get("environment")
    ):
        raise RuntimeError("worker source/authorization binding mismatch")
    cells = [(s, a) for s in design.EVALUATION_SEEDS for a in design.ARMS]
    position = len(manifest["runs"])
    if position >= len(cells) or cells[position] != (seed, arm):
        raise RuntimeError("worker does not match the next registered cell")
    if not (output / f"{seed}-{arm}.pending").is_file():
        raise RuntimeError("worker lacks a parent-created trace destination")
    return _run_trace(arm, seed)


def run_cell(output: Path, arm: str, seed: int, remaining_cpu: float) -> dict[str, Any]:
    if remaining_cpu <= 0 or directory_bytes(output) >= OUTPUT_LIMIT - 1024**2:
        raise RuntimeError("R2 campaign resource budget exhausted")
    temporary = output / f"{seed}-{arm}.pending"
    error_path = output / f"{seed}-{arm}.stderr"
    env = dict(os.environ)
    env.update(
        {
            "CUDA_VISIBLE_DEVICES": "",
            "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
        }
    )
    started = time.monotonic()
    with temporary.open("xb") as stdout, error_path.open("xb") as stderr:
        child = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "scripts.matched_5d_campaign",
                "--worker",
                arm,
                str(seed),
                str(output),
            ],
            cwd=design.ROOT,
            env=env,
            stdout=stdout,
            stderr=stderr,
        )
        monitor = psutil.Process(child.pid)
        peak = 0
        cpu = 0.0
        try:
            while child.poll() is None:
                seconds = time.monotonic() - started
                if (
                    seconds > WALL_LIMIT
                    or directory_bytes(output) > OUTPUT_LIMIT - 1024**2
                    or temporary.stat().st_size > 1024**2
                    or error_path.stat().st_size > 1024**2
                ):
                    raise RuntimeError("R2 subprocess wall/output limit")
                try:
                    info = monitor.memory_info()
                    peak = max(peak, info.rss, getattr(info, "peak_wset", 0))
                    times = monitor.cpu_times()
                    cpu = max(cpu, times.user + times.system)
                except psutil.NoSuchProcess:
                    break
                if peak > RSS_LIMIT or cpu > remaining_cpu:
                    raise RuntimeError("R2 subprocess RSS/CPU limit")
                time.sleep(min(1.0, max(0.001, WALL_LIMIT - seconds)))
            if child.wait(timeout=1) != 0:
                raise RuntimeError(f"R2 worker failed: {arm}/{seed}")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
    row = json.loads(temporary.read_text(encoding="utf-8"))
    row["peak_rss_bytes"] = max(peak, row["peak_rss_bytes"])
    row["wall_seconds"] = time.monotonic() - started
    row["cpu_seconds"] = max(cpu, row["worker_cpu_seconds"])
    if (
        row["peak_rss_bytes"] > RSS_LIMIT
        or row["wall_seconds"] > WALL_LIMIT
        or row["cpu_seconds"] > remaining_cpu
        or directory_bytes(output) > OUTPUT_LIMIT
    ):
        raise RuntimeError("R2 completed subprocess exceeded resource limit")
    target = output / f"{seed}-{arm}.json"
    write_json(target, row)
    temporary.unlink()
    return {
        "file": target.name,
        "sha256": design.sha256(target),
        "stderr_file": error_path.name,
        "stderr_sha256": design.sha256(error_path),
        "seed": seed,
        "arm": arm,
        "cpu_seconds": row["cpu_seconds"],
    }


def run_campaign(
    output: Path, *, freeze: dict[str, Any], authorization: dict[str, Any]
) -> dict[str, Any]:
    from scripts.verify_5d_matched_r2 import verify_rows

    if freeze != design.load_freeze() or authorization != json.loads(
        design.AUTHORIZATION.read_text(encoding="utf-8")
    ):
        raise RuntimeError("R2 package/authorization file binding mismatch")
    if (
        authorization.get("protocol_id") != "PREREG-5D-MATCHED-R2"
        or authorization.get("execution_authorized") is not True
        or authorization.get("freeze_sha256") != design.sha256(design.FREEZE)
        or not authorization.get("authorized_by")
        or not authorization.get("authorized_at")
        or design.ROOT in output.resolve().parents
        or output.resolve() == design.ROOT
        or design.git("status", "--porcelain")
    ):
        raise RuntimeError("R2 package is not authorized for a clean external campaign")
    if authorization["output_directory"] != str(output.resolve()):
        raise RuntimeError("R2 output changed after authorization")
    validate_package(freeze)
    freshness = seed_freshness()
    if psutil.virtual_memory().available < RSS_LIMIT:
        raise RuntimeError("R2 host has insufficient available memory")
    output = output.resolve()
    if shutil.disk_usage(output.parent).free < OUTPUT_LIMIT:
        raise RuntimeError("R2 host has insufficient free output space")
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    manifest_path = output / "manifest.json"
    manifest: dict[str, Any] = {
        "protocol_id": "PREREG-5D-MATCHED-R2",
        "status": "RUNNING",
        "freeze_sha256": design.sha256(design.FREEZE),
        "authorization_sha256": design.sha256(design.AUTHORIZATION),
        "source_commit": design.git("rev-parse", "HEAD"),
        "source_bindings": freeze["source_bindings"],
        "environment": freeze["environment"],
        "seed_freshness": freshness,
        "runs": [],
        "expected_runs": 180,
        "automatic_evidence_promotion": False,
        "scientific_evidence": False,
        "human_review": "PENDING",
    }
    write_json(manifest_path, manifest)
    cpu = 0.0
    parent_process = psutil.Process()
    parent_cpu_before = sum(parent_process.cpu_times()[:2])
    try:
        for seed in design.EVALUATION_SEEDS:
            for arm in design.ARMS:
                parent_cpu = sum(parent_process.cpu_times()[:2]) - parent_cpu_before
                record = run_cell(output, arm, seed, CPU_LIMIT - cpu - parent_cpu)
                cpu += record["cpu_seconds"]
                manifest["runs"].append(record)
                write_json(manifest_path, manifest)
        validate_package(freeze)
        if design.sha256(design.AUTHORIZATION) != manifest["authorization_sha256"]:
            raise RuntimeError("R2 authorization changed during evaluation")
        if design.git("status", "--porcelain"):
            raise RuntimeError("R2 tracked workspace changed during evaluation")
        result = verify_rows(output, manifest)
        if cpu + sum(parent_process.cpu_times()[:2]) - parent_cpu_before > CPU_LIMIT:
            raise RuntimeError("R2 total campaign CPU limit exceeded")
        write_json(output / "analysis.json", result)
        manifest["status"] = "COMPLETE_PENDING_HUMAN_REVIEW"
        manifest["analysis_sha256"] = design.sha256(output / "analysis.json")
    except (Exception, KeyboardInterrupt) as exc:
        # Keep all completed cells and any failed subprocess's temporary trace.
        manifest["status"] = "NOT_TESTED"
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    manifest["cpu_seconds"] = cpu
    manifest["parent_cpu_seconds"] = (
        sum(parent_process.cpu_times()[:2]) - parent_cpu_before
    )
    write_json(manifest_path, manifest)
    if manifest["status"] == "NOT_TESTED":
        raise RuntimeError("R2 invalid or incomplete; partial artifacts retained")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", nargs=3, required=True)
    args = parser.parse_args()
    if os.name == "posix":
        import resource

        # A trace contains only 246 edges and 128 small event rows. The
        # subprocess cannot fill the whole campaign via unexpected output.
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024**2, 1024**2))
    arm, seed, path = args.worker
    result = checked_worker(arm, int(seed), Path(path))
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
