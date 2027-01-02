"""Fixed D01 local campaign runner, separated from any formal EVID registry.

The run is frozen to the exact clean source and genuine local regression
receipt. It starts only on Thomas-PC with an exact one-use frozen hash.
All rows are native observations, retained even on failure. No task/label
enters the native commitment. This is not a human-review attestation.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TextIO, cast

import psutil

from src.playground.native_hidden_coincidence import (
    TICKS,
    HiddenCommitment,
    HiddenPolicyState,
    NativeStimulus,
    build_circuit,
    commit,
    decode,
    feedback,
    initialize,
)
from src.research import d01_native_plan as plan

ROOT = Path(__file__).resolve().parents[2]
FROZEN_SCHEMA = "MHRN_D01_NATIVE_FROZEN_V1"
VERIFICATION_SCHEMA = "MHRN_D01_LOCAL_GATE_RECEIPT_V1"
RUN_SCHEMA = "MHRN_D01_LOCAL_RUN_V1"
MINIMUM_TESTS = 2909
SOURCE_PATHS = (
    "src/research/d01_native_plan.py",
    "src/research/d01_native_runner.py",
    "src/playground/native_hidden_coincidence.py",
    "src/playground/native_hidden_preview.py",
    "src/core/network.py",
    "src/core/neuron.py",
    "src/core/spatial_index.py",
    "src/core/synapse.py",
    "src/learning/learning_engine.py",
    "tests/test_d01_native_plan.py",
    "tests/test_d01_native_runner.py",
    "tests/test_hidden_coincidence_engineering.py",
    "tests/test_native_hidden_preview.py",
)
REQUIRED_TEST_NAMES = (
    "test_frozen_plan_sizes_seeded_splits_and_no_label_leakage",
    "test_synthetic_analysis_exact_strict_numeric_and_holm",
    "test_native_graph_trace_reports_actual_core_state_and_coordinates",
    "test_native_hidden_core_http_contract_isolated_and_hash_bound",
    "test_signed_scalar_is_post_commit_and_no_task_keys",
    "test_record_recount_uses_native_spikes_and_sparse_weights_without_training",
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024**2), b""):
            result.update(chunk)
    return result.hexdigest()


def _read(path: Path) -> dict[str, Any]:
    value: object = json.loads(path.read_text(encoding="utf-8-sig"))
    _require(isinstance(value, dict), "expected JSON object")
    return cast(dict[str, Any], value)


def _write_once(path: Path, payload: object) -> None:
    # Exclusive durable file creation; never overwrite a raw result or marker.
    with path.open("xb") as f:
        f.write(plan.canonical_bytes(payload) + b"\n")
        f.flush()
        os.fsync(f.fileno())


def _git(*args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(ROOT), *args], text=True, timeout=60
    ).strip()


def _host() -> None:
    _require(
        os.name == "nt" and socket.gethostname().casefold() == "thomas-pc",
        "D01 formal local run requires Thomas-PC Windows; no fallback",
    )


def source_identity() -> dict[str, Any]:
    _require(not _git("status", "--porcelain"), "D01 source must be clean")
    return {
        "commit": _git("rev-parse", "HEAD"),
        "tree": _git("rev-parse", "HEAD^{tree}"),
        "files_sha256": {p: _hash(ROOT / p) for p in SOURCE_PATHS},
    }


LOCAL_CONTRACT_CHECKS = (
    ("canonical_imports", "scripts/check_canonical_imports.py"),
    ("cuda_kernel_freeze", "scripts/check_cuda_kernel_freeze.py"),
    ("cuda_semantic_boundary", "scripts/check_cuda_semantic_boundary.py"),
    ("cuda_parity_contract", "scripts/check_cuda_parity_contract.py"),
    ("scientific_maturity_integrity", "scripts/check_scientific_maturity_integrity.py"),
    ("connectome_integrity", "scripts/check_connectome_integrity.py"),
    ("document_governance", "scripts/audit_document_governance.py", "--strict-review"),
    ("doc_consistency", "scripts/check_doc_consistency.py", "--check-tests"),
    ("publication_generation", "scripts/build_publication_edition.py", "--check"),
)


def local_contract_checks() -> list[dict[str, Any]]:
    """Actually run each source's local contract checks, not a file-presence test."""
    results: list[dict[str, Any]] = []
    for name, *command in LOCAL_CONTRACT_CHECKS:
        run = subprocess.run(
            [sys.executable, *command],
            cwd=ROOT,
            env={**os.environ, "PYTHONUTF8": "1"},
            capture_output=True,
            encoding="utf-8",
            timeout=120,
            check=False,
        )
        _require(
            run.returncode == 0,
            f"local contract {name} failed: {run.stdout[-500:]} {run.stderr[-500:]}",
        )
        results.append(
            {
                "name": name,
                "returncode": run.returncode,
                "stdout": run.stdout,
                "stderr": run.stderr,
            }
        )
    return results


def verification_receipt(junit: Path, source_commit: str) -> dict[str, Any]:
    """Verify actual JUnit contents, then bind them to the recorded local source."""
    source = source_identity()
    _require(
        source["commit"] == source_commit,
        "regression source is not current clean commit",
    )
    tree = ET.parse(junit).getroot()
    suite = tree if tree.tag == "testsuite" else tree.find("testsuite")
    _require(suite is not None, "JUnit has no suite")
    assert suite is not None
    counts = {
        k: int(suite.attrib[k]) for k in ("tests", "errors", "failures", "skipped")
    }
    cases = suite.findall("testcase")
    recounted = {
        "tests": len(cases),
        "errors": sum(c.find("error") is not None for c in cases),
        "failures": sum(c.find("failure") is not None for c in cases),
        "skipped": sum(c.find("skipped") is not None for c in cases),
    }
    _require(
        counts == recounted, "JUnit declared counts do not match test case records"
    )
    passed = counts["tests"] - counts["errors"] - counts["failures"] - counts["skipped"]
    _require(
        passed >= MINIMUM_TESTS and counts["failures"] == counts["errors"] == 0,
        "full local regression has missing or failing tests",
    )
    actual_names = {
        case.attrib.get("name", "")
        for case in cases
        if not any(
            case.find(tag) is not None for tag in ("failure", "error", "skipped")
        )
    }
    for name in REQUIRED_TEST_NAMES:
        _require(name in actual_names, f"required D01 test not passed: {name}")
    checks = local_contract_checks()
    _require(source_identity() == source, "source changed during local contract checks")
    return {
        "schema": VERIFICATION_SCHEMA,
        "actual_local_contract_checks": checks,
        "source": source,
        "test_source_recorded_by_operator": source_commit,
        "junit": str(junit.resolve(strict=True)),
        "junit_sha256": _hash(junit),
        "counts": {**counts, "passed": passed},
        "local_only": True,
        "remote_ci_or_release_claim": False,
    }


def freeze(receipt: Path, out: Path) -> str:
    """Materialize exact protocol/QA source, before any scientific run."""
    _host()
    actual = _read(receipt)
    _require(actual.get("schema") == VERIFICATION_SCHEMA, "invalid local gate receipt")
    verified = verification_receipt(
        Path(actual["junit"]), actual["test_source_recorded_by_operator"]
    )
    _require(
        actual == verified, "local gate receipt does not match JUnit and current source"
    )
    payload = {
        "schema": FROZEN_SCHEMA,
        "created_utc": _now(),
        "source": actual["source"],
        "protocol": plan.protocol(),
        "protocol_sha256": plan.digest(plan.protocol()),
        "verification": actual,
        "verification_receipt_sha256": _hash(receipt),
        "authorization_basis": "Owner requested overnight autonomous integration and experiments, and explicit D01 thresholds/control documentation. Local source-bound protocol prepared under that standing request. No separate human review or scientific acceptance represented.",
        "authorization_scope": "one new local D01 DATA-candidate campaign, no remote publication, EVID, rerun or parameter changes",
        "owner_message_refs": [
            "Sentinel_73f5e127c00c819186ac2d162b8054f3",
            "Sentinel_12be0771bbf48191822570c337fd6f3a",
            "Sentinel_9965fdf823fc81918adab0c29ac151c7",
        ],
    }
    _write_once(out, payload)
    return _hash(out)


def validate_frozen(frozen: Path, expected_sha: str) -> dict[str, Any]:
    _host()
    _require(_hash(frozen) == expected_sha, "frozen file SHA mismatch")
    value = _read(frozen)
    _require(value.get("schema") == FROZEN_SCHEMA, "unknown frozen schema")
    _require(
        value.get("protocol") == plan.protocol()
        and value.get("protocol_sha256") == plan.digest(plan.protocol()),
        "protocol identity changed",
    )
    _require(value.get("source") == source_identity(), "frozen source identity changed")
    v = cast(dict[str, Any], value["verification"])
    actual = verification_receipt(
        Path(v["junit"]), v["test_source_recorded_by_operator"]
    )
    _require(v == actual, "frozen gate receipt changed")
    return value


def _state_digest(state: HiddenPolicyState) -> str:
    return hashlib.sha256(state.snapshot().encode("utf-8")).hexdigest()


def _wire_stimulus(stimulus: NativeStimulus) -> dict[str, Any]:
    return {
        "a": stimulus.a,
        "b": stimulus.b,
        "offsets_a": list(stimulus.offsets_a),
        "offsets_b": list(stimulus.offsets_b),
    }


def _line(out: TextIO, payload: object) -> None:
    out.write(plan.canonical_bytes(payload).decode("utf-8") + "\n")


def _commitment(trace: HiddenCommitment) -> dict[str, Any]:
    # The actual full membrane arrays are captured in the native Core module.
    # Record their exact projection hash plus actual spikes and external
    # stimulus/reward; deterministic replay can reconstruct every full array.
    # Sparse deltas reconstruct every exact weight vector without duplicates.
    return {
        "action": trace.action,
        "output_counts": list(trace.output_counts),
        "hidden_counts": list(trace.hidden_counts),
        "spikes": [[str(n) for n in tick] for tick in trace.spikes],
        "sensory_injections": [
            [str(n) for n in tick] for tick in trace.sensory_injections
        ],
        "exploration_currents": list(trace.exploration_currents),
        "state_trace_sha256": plan.digest(
            {
                "neuron_ids": [str(n) for n in trace.neuron_ids],
                "voltage": trace.voltage_trace,
                "adaptation": trace.adaptation_trace,
                "external_current": trace.current_trace,
            }
        ),
    }


def training_row(
    state: HiddenPolicyState,
    case: plan.TrainingCase,
    task: plan.Task,
    condition: plan.Condition,
    labels: dict[tuple[int, int], tuple[int, ...]],
    yoke: tuple[float, ...],
) -> tuple[HiddenPolicyState, dict[str, Any]]:
    # No task, target, label, condition or scalar enters the native commitment.
    ep = commit(
        state, case.stimulus, explore=True, learning=condition != "learning-off"
    )
    trace = ep.commitment
    a, b = case.stimulus.a, case.stimulus.b
    target = plan.truth(task, a, b)
    environmental = plan.reward(target, trace.action)
    applied_label = None
    if condition == "random-label":
        applied_label = labels[(a, b)][case.epoch]
        scalar = plan.reward(applied_label, trace.action)
    elif condition == "yoked":
        scalar = yoke[state.episode]
    elif condition in ("zero", "learning-off"):
        scalar = 0.0
    else:
        scalar = environmental
    after, updates = feedback(ep, scalar)
    delta = [
        [i, old, new]
        for i, (old, new) in enumerate(zip(state.weights, after.weights, strict=True))
        if old != new
    ]
    _require(
        len(delta) == updates,
        "native reward update count differs from actual weight delta",
    )
    if condition in ("zero", "learning-off"):
        _require(not delta, "negative control altered weights")
    row = {
        "phase": "train",
        "episode": state.episode,
        "epoch": case.epoch,
        "stimulus": _wire_stimulus(case.stimulus),
        "commitment": _commitment(trace),
        "external_true_target_after_commit": target,
        "external_true_reward_after_commit": environmental,
        "external_random_label_after_commit": applied_label,
        "applied_scalar": scalar,
        "state_before_sha256": _state_digest(state),
        "state_after_sha256": _state_digest(after),
        "weight_deltas": delta,
        "native_reward_updates": updates,
    }
    return after, row


def holdout_row(
    state: HiddenPolicyState, stimulus: NativeStimulus, task: plan.Task, index: int
) -> dict[str, Any]:
    ep = commit(state, stimulus, explore=False, learning=False)
    _require(ep.circuit.weights() == state.weights, "holdout altered weights")
    target = plan.truth(task, stimulus.a, stimulus.b)
    return {
        "phase": "holdout",
        "index": index,
        "stimulus": _wire_stimulus(stimulus),
        "commitment": _commitment(ep.commitment),
        "external_true_target_after_commit": target,
        "state_before_sha256": _state_digest(state),
        "state_after_sha256": _state_digest(state),
        "weight_deltas": [],
        "native_reward_updates": 0,
        "learning": False,
        "correct": ep.commitment.action == target,
        "covered": ep.commitment.action is not None,
    }


def _recount_commitment(
    row: dict[str, Any],
    hidden: tuple[set[str], ...],
    outputs: tuple[set[str], ...],
    ids: set[str],
) -> int | None:
    c = cast(dict[str, Any], row["commitment"])
    raw: object = c["spikes"]
    _require(isinstance(raw, list), "invalid raw spike trace")
    ticks = cast(list[object], raw)
    _require(len(ticks) == TICKS, "invalid raw spike trace")
    events: list[set[str]] = []
    for tick in ticks:
        _require(isinstance(tick, list), "invalid raw spike tick")
        values = cast(list[object], tick)
        _require(
            all(type(value) is str for value in values),
            "spike IDs must be exact strings",
        )
        observed = set(cast(list[str], values))
        _require(
            len(values) == len(observed) and observed <= ids,
            "unknown or duplicate spike ID",
        )
        events.append(observed)
    counts = tuple(
        sum(len(group.intersection(tick)) for tick in events) for group in outputs
    )
    hidden_counts = [
        sum(len(group.intersection(tick)) for tick in events) for group in hidden
    ]
    _require(
        list(counts) == c["output_counts"] and hidden_counts == c["hidden_counts"],
        "recorded counts do not match raw native spikes",
    )
    action = decode((counts[0], counts[1]))
    _require(
        isinstance(c["state_trace_sha256"], str) and len(c["state_trace_sha256"]) == 64,
        "missing actual state trace hash",
    )
    _require(action == c["action"], "recorded action does not match raw spike counts")
    return action


def recount_arm(
    raw: Path,
    task: plan.Task,
    seed: int,
    condition: plan.Condition,
    reference_rewards: tuple[float, ...],
) -> tuple[plan.ArmScore, tuple[float, ...]]:
    """Independently recount native spike decisions and exact sparse weight chain."""
    state = initialize(seed)
    circuit = build_circuit(state)
    ids = {str(i) for i in circuit.network.neurons}
    groups = tuple({str(i) for i in g} for g in circuit.hidden)
    outputs = tuple({str(i) for i in g} for g in circuit.outputs)
    labels = plan.random_labels(seed)
    yoke = plan.yoked_rewards(seed, reference_rewards) if condition == "yoked" else ()
    rewards: list[float] = []
    correct = covered = 0
    with gzip.open(raw, "rt", encoding="utf-8") as f:
        header = json.loads(f.readline())
        _require(
            header
            == {
                "schema": RUN_SCHEMA,
                "task": task,
                "seed": seed,
                "condition": condition,
                "initial_state": json.loads(state.snapshot()),
            },
            "invalid arm header",
        )
        for index, case in enumerate(plan.training_cases(seed)):
            row = json.loads(f.readline())
            _require(
                row["phase"] == "train"
                and row["episode"] == index
                and row["epoch"] == case.epoch
                and row["stimulus"] == _wire_stimulus(case.stimulus)
                and row["state_before_sha256"] == _state_digest(state),
                "invalid training order or state",
            )
            action = _recount_commitment(row, groups, outputs, ids)
            if index in (0, plan.TRAIN_EPISODES - 1):
                replay = commit(
                    state,
                    case.stimulus,
                    explore=True,
                    learning=condition != "learning-off",
                )
                _require(
                    _commitment(replay.commitment) == row["commitment"],
                    "fixed training replay trace mismatch",
                )
                if replay.engine is not None:
                    replay.engine.detach()
            pair = (case.stimulus.a, case.stimulus.b)
            target = plan.truth(task, *pair)
            environmental = plan.reward(target, action)
            applied_label = (
                labels[pair][case.epoch] if condition == "random-label" else None
            )
            expected = (
                plan.reward(applied_label, action)
                if applied_label is not None
                else (
                    yoke[index]
                    if condition == "yoked"
                    else 0.0 if condition in ("zero", "learning-off") else environmental
                )
            )
            _require(
                row["external_true_target_after_commit"] == target
                and row["external_true_reward_after_commit"] == environmental
                and row["external_random_label_after_commit"] == applied_label
                and row["applied_scalar"] == expected,
                "reward control or true label does not match fixed protocol",
            )
            weights = list(state.weights)
            seen: set[int] = set()
            for item in row["weight_deltas"]:
                i, old, new = item
                _require(
                    type(i) is int
                    and 0 <= i < len(weights)
                    and i not in seen
                    and weights[i] == old
                    and old != new,
                    "invalid sparse native weight history",
                )
                weights[i] = new
                seen.add(i)
            _require(
                len(seen) == row["native_reward_updates"]
                and (expected != 0.0 or not seen),
                "invalid update count or negative-control mutation",
            )
            state = HiddenPolicyState(seed, index + 1, tuple(weights))
            _require(
                _state_digest(state) == row["state_after_sha256"],
                "weight chain mismatch",
            )
            rewards.append(environmental)
        for index, stimulus in enumerate(plan.holdout_cases(seed)):
            row = json.loads(f.readline())
            _require(
                row["phase"] == "holdout"
                and row["index"] == index
                and row["stimulus"] == _wire_stimulus(stimulus)
                and row["learning"] is False
                and row["state_before_sha256"]
                == row["state_after_sha256"]
                == _state_digest(state)
                and not row["weight_deltas"]
                and row["native_reward_updates"] == 0,
                "invalid holdout ordering or altered weights",
            )
            action = _recount_commitment(row, groups, outputs, ids)
            if index in (0, plan.HOLDOUT_EPISODES - 1):
                replay = commit(state, stimulus, explore=False, learning=False)
                _require(
                    _commitment(replay.commitment) == row["commitment"],
                    "fixed holdout replay trace mismatch",
                )
            target = plan.truth(task, stimulus.a, stimulus.b)
            _require(
                row["external_true_target_after_commit"] == target
                and row["correct"] == (action == target)
                and row["covered"] == (action is not None),
                "holdout scoring mismatch",
            )
            correct += int(action == target)
            covered += int(action is not None)
        _require(not f.readline(), "unexpected extra raw observations")
    return plan.ArmScore(
        task, seed, condition, correct, covered, plan.HOLDOUT_EPISODES, True
    ), tuple(rewards)


@dataclass
class Monitor:
    output: Path
    start: float
    completed_arms: int = 0
    completed_training: int = 0
    completed_holdout: int = 0
    sequence: int = 0
    low_since: float | None = None
    low_samples: int = 0

    def resource(self) -> dict[str, Any]:
        now = time.monotonic()
        available = psutil.virtual_memory().available
        disk = shutil.disk_usage(self.output).free
        if available < plan.MIN_FREE_RAM_BYTES:
            self.low_since = now if self.low_since is None else self.low_since
            self.low_samples += 1
        else:
            self.low_since = None
            self.low_samples = 0
        data = {
            "elapsed_seconds": now - self.start,
            "ram_available_bytes": available,
            "disk_free_bytes": disk,
            "process_rss_bytes": psutil.Process().memory_info().rss,
            "process_cpu_seconds": time.process_time(),
            "resource_time_utc": _now(),
        }
        _require(disk >= plan.MIN_FREE_DISK_BYTES, "disk reserve below 5 GiB")
        _require(
            self.low_since is None or self.low_samples < 3 or now - self.low_since < 10,
            "sustained free RAM below 2 GiB",
        )
        _require(
            now - self.start <= plan.MAX_WALL_SECONDS, "campaign wall limit exceeded"
        )
        return data

    def record(
        self,
        status: str,
        task: str | None = None,
        seed: int | None = None,
        condition: str | None = None,
        resource: dict[str, Any] | None = None,
    ) -> None:
        self.sequence += 1
        marker = {
            "schema": RUN_SCHEMA,
            "classification": "PROGRESS_NOT_OUTCOME",
            "status": status,
            "time_utc": _now(),
            "task": task,
            "seed": seed,
            "condition": condition,
            "completed_arms": self.completed_arms,
            "completed_training_episodes": self.completed_training,
            "completed_holdout_episodes": self.completed_holdout,
            "total_arms": len(plan.TASKS) * len(plan.SEEDS) * len(plan.CONDITIONS),
            "total_training": len(plan.TASKS)
            * len(plan.SEEDS)
            * len(plan.CONDITIONS)
            * plan.TRAIN_EPISODES,
            "total_holdout": len(plan.TASKS)
            * len(plan.SEEDS)
            * len(plan.CONDITIONS)
            * plan.HOLDOUT_EPISODES,
            "resource": resource,
        }
        # Atomic publication of a new immutable status marker. No replace of
        # a file that a concurrent Windows dashboard reader may have open.
        stem = self.output / "progress" / f"{self.sequence:08d}"
        temporary = stem.with_suffix(".tmp")
        final = stem.with_suffix(".json")
        _require(not final.exists(), "status ordinal already exists")
        _write_once(temporary, marker)
        os.replace(temporary, final)


def run_arm(
    output: Path,
    task: plan.Task,
    seed: int,
    condition: plan.Condition,
    reference_rewards: tuple[float, ...],
    monitor: Monitor,
) -> tuple[plan.ArmScore, tuple[float, ...]]:
    folder = output / "arms" / f"{task}-{seed}-{condition}"
    folder.mkdir(exist_ok=False)
    raw = folder / "observations.jsonl.gz"
    partial = folder / "observations.jsonl.gz.partial"
    state = initialize(seed)
    labels = plan.random_labels(seed)
    yoke = plan.yoked_rewards(seed, reference_rewards) if condition == "yoked" else ()
    # Actual run is streamed. An invalid arm retains its partial gzip and
    # status markers; no substitution for a completed raw record.
    with gzip.open(partial, "xt", encoding="utf-8", compresslevel=3) as out:
        _line(
            out,
            {
                "schema": RUN_SCHEMA,
                "task": task,
                "seed": seed,
                "condition": condition,
                "initial_state": json.loads(state.snapshot()),
            },
        )
        for i, case in enumerate(plan.training_cases(seed), 1):
            state, row = training_row(state, case, task, condition, labels, yoke)
            _line(out, row)
            monitor.completed_training += 1
            if i % plan.RESOURCE_INTERVAL == 0:
                resources = monitor.resource()
                if i % plan.PROGRESS_INTERVAL == 0:
                    out.flush()
                    monitor.record("TRAINING", task, seed, condition, resources)
        for i, stimulus in enumerate(plan.holdout_cases(seed)):
            _line(out, holdout_row(state, stimulus, task, i))
            monitor.completed_holdout += 1
            if (i + 1) % plan.RESOURCE_INTERVAL == 0:
                monitor.resource()
    _require(not raw.exists(), "arm raw already exists")
    os.replace(partial, raw)
    score, rewards = recount_arm(raw, task, seed, condition, reference_rewards)
    _write_once(
        folder / "receipt.json",
        {
            "classification": "LOCAL_DATA_CANDIDATE_REQUIRES_REVIEW",
            "score": asdict(score),
            "observations_sha256": _hash(raw),
            "observations_bytes": raw.stat().st_size,
            "final_state_sha256": _state_digest(state),
            "recount": "actual spike IDs and reconstructable sparse weight chain, not independent neuron implementation",
        },
    )
    monitor.completed_arms += 1
    monitor.record("ARM_COMPLETE", task, seed, condition, monitor.resource())
    return score, rewards


def run(frozen: Path, expected_sha: str, output: Path) -> dict[str, Any]:
    frozen_payload = validate_frozen(frozen, expected_sha)
    output = output.resolve()
    _require(
        output.name.startswith("EXP-LOCAL-D01-"),
        "use a unique EXP-LOCAL-D01-* directory",
    )
    _require(
        not output.is_relative_to(ROOT), "run output must be outside frozen source"
    )
    _require(
        output.parent.is_dir() and not output.exists(),
        "output parent must exist, run must be new",
    )
    consumed = frozen.with_suffix(frozen.suffix + ".consumed.json")
    _require(not consumed.exists(), "frozen run already consumed; no repeat")
    output.mkdir(exist_ok=False)
    _write_once(
        consumed,
        {
            "frozen_sha256": expected_sha,
            "run_id": output.name,
            "output": str(output),
            "time_utc": _now(),
        },
    )
    (output / "arms").mkdir()
    (output / "progress").mkdir()
    with (output / "frozen.json").open("xb") as f:
        f.write(frozen.read_bytes())
    _write_once(
        output / "started.json",
        {
            "schema": RUN_SCHEMA,
            "source": frozen_payload["source"],
            "frozen_sha256": expected_sha,
            "host": socket.gethostname(),
            "time_utc": _now(),
            "scientific_evidence_promotion": False,
        },
    )
    monitor = Monitor(output, time.monotonic())
    scores: list[plan.ArmScore] = []
    try:
        monitor.record("STARTED", resource=monitor.resource())
        for task in plan.TASKS:
            for seed in plan.SEEDS:
                reference: tuple[float, ...] = ()
                for condition in plan.CONDITIONS:
                    score, rewards = run_arm(
                        output, task, seed, condition, reference, monitor
                    )
                    scores.append(score)
                    if condition == "learn":
                        reference = rewards
                _require(
                    source_identity() == frozen_payload["source"],
                    "source changed during run",
                )
        _require(
            source_identity() == frozen_payload["source"],
            "source changed before analysis",
        )
        analysis = plan.analyze(scores)
        analysis["source_commit"] = frozen_payload["source"]["commit"]
        analysis["frozen_sha256"] = expected_sha
        analysis["arm_receipts"] = [
            {"path": f.relative_to(output).as_posix(), "sha256": _hash(f)}
            for f in sorted((output / "arms").glob("*/receipt.json"))
        ]
        _write_once(output / "analysis.json", analysis)
        monitor.record("COMPLETE", resource=monitor.resource())
        return analysis
    except (Exception, KeyboardInterrupt) as exc:
        _write_once(
            output / "invalid.json",
            {
                "classification": "INCOMPLETE_INVALID_RUN_NOT_EVIDENCE",
                "type": type(exc).__name__,
                "reason": str(exc),
                "time_utc": _now(),
                "completed_arms": monitor.completed_arms,
                "completed_training": monitor.completed_training,
                "completed_holdout": monitor.completed_holdout,
                "no_retry_or_promotion": True,
            },
        )
        monitor.record("INVALID")
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("verify")
    check.add_argument("--junit", type=Path, required=True)
    check.add_argument("--test-source", required=True)
    check.add_argument("--out", type=Path, required=True)
    make = sub.add_parser("freeze")
    make.add_argument("--receipt", type=Path, required=True)
    make.add_argument("--out", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--frozen", type=Path, required=True)
    execute.add_argument("--frozen-sha256", required=True)
    execute.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "verify":
        _write_once(args.out, verification_receipt(args.junit, args.test_source))
        print(_hash(args.out))
    elif args.command == "freeze":
        print(freeze(args.receipt, args.out))
    else:
        result = run(args.frozen, args.frozen_sha256, args.output)
        print(
            json.dumps(
                {
                    key: result[key]
                    for key in (
                        "classification",
                        "arms",
                        "numeric_requirements_met",
                        "primary_inference_requirements_met",
                        "all_predeclared_requirements_met",
                    )
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
