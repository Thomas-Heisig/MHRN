"""One-use local draft P0 state-only campaign. No registry or evidence writes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, cast

import psutil

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from scripts.check_pan_p0_candidate import PLAN_SHA256, check  # noqa: E402
from src.homeostasis.pan_contract import PANFormulaParameters  # noqa: E402
from src.playground.pan.state_checkpoint import CPUStateContinuation  # noqa: E402
from src.playground.pan.state_trace_validation import (  # noqa: E402
    assert_identical_trace,
    encoded,
    verify_arm,
)
from src.research.engineering_supervisor import supervise_cpu_child  # noqa: E402

GIB = 1024**3
MIB = 1024**2
LIMITS = {
    "host_available_bytes": 4 * GIB,
    "disk_free_bytes": 8 * GIB,
    "worker_rss_bytes": 8 * GIB,
    "arm_seconds": 60,
    "campaign_seconds": 7200,
    "arm_raw_bytes": 32 * MIB,
    "campaign_raw_bytes": 2 * GIB,
}
ARMS = ("uninterrupted", "fresh_exact_repeat", "split_restore_at_cursor_128")
POINTS = (0, 8, 64, 128, 256)
SCHEMA = "MHRN_PAN_P0_LOCAL_PROSPECTIVE_AUTHORIZATION_V1"
FLAGS = (
    "reviewed_exact_plan",
    "explicit_local_launch_approved",
    "host_idle_verified",
    "fresh_scoped_gates_verified",
    "no_seed_collisions_verified",
)
ID = re.compile(r"PAN-P0-[A-Za-z0-9][A-Za-z0-9_-]{0,39}")
ENV = {
    "CUDA_VISIBLE_DEVICES": "",
    "OMP_NUM_THREADS": "4",
    "OPENBLAS_NUM_THREADS": "4",
    "MKL_NUM_THREADS": "4",
    "NUMEXPR_NUM_THREADS": "4",
    "PYTHONDONTWRITEBYTECODE": "1",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def pairs(values: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in values:
        require(key not in result, "Duplicate JSON field")
        result[key] = value
    return result


def decode(raw: bytes) -> dict[str, Any]:
    data: object = json.loads(raw, object_pairs_hook=pairs)
    require(isinstance(data, dict), "Expected JSON object")
    result = cast(dict[str, Any], data)
    json_bytes(result)
    return result


def safe(root: Path, path: Path) -> Path:
    require(
        path.is_relative_to(root) and path.resolve().is_relative_to(root),
        "Unsafe P0 path",
    )
    for item in (path, *path.parents):
        if item.is_relative_to(root):
            require(
                not item.is_symlink()
                and not getattr(item, "is_junction", lambda: False)(),
                "Linked P0 path",
            )
    return path


def read(path: Path, limit: int = 2 * MIB) -> dict[str, Any]:
    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= limit,
        "Missing/oversized P0 input",
    )
    return decode(path.read_bytes())


def write_new(path: Path, value: object) -> None:
    with path.open("xb") as file:
        file.write(json_bytes(value) + b"\n")
        file.flush()
        os.fsync(file.fileno())


def git(root: Path, *args: str) -> bytes:
    import subprocess

    return subprocess.check_output(
        ["git", "-C", str(root), "--no-replace-objects", *args], timeout=30
    )


def host_check() -> dict[str, Any]:
    require(
        platform.system() == "Windows"
        and platform.node().upper() == "THOMAS-PC"
        and platform.python_implementation() == "CPython"
        and sys.byteorder == "little"
        and sys.float_info.mant_dig == 53,
        "P0 is restricted to the approved local Windows THOMAS-PC numerical environment",
    )
    return {
        "node": platform.node(),
        "system": platform.system(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "byteorder": sys.byteorder,
        "worker_env": ENV,
    }


def paths(root: Path, campaign: str) -> tuple[Path, Path, Path, Path]:
    require(
        root.resolve() == ROOT and ID.fullmatch(campaign) is not None,
        "Invalid local campaign/source",
    )
    base = safe(root, root / "artifacts/pan-p0")
    plan = safe(root, base / "plan/MHRN-A0-PAN-Pilot-Review-Paket.json")
    approval = safe(root, base / "authorization" / (campaign + ".json"))
    return (
        plan,
        approval,
        safe(root, approval.with_suffix(".consumed.json")),
        safe(root, base / "runs" / campaign),
    )


def resources(root: Path) -> None:
    require(
        psutil.virtual_memory().available >= LIMITS["host_available_bytes"]
        and psutil.disk_usage(str(root)).free >= LIMITS["disk_free_bytes"],
        "Insufficient RAM/disk reserve",
    )


def idle() -> None:
    # Never stop any other process. Scope explicitly avoids concurrent GEN001,
    # MHRN scientific workers and live runtime sessions.
    for proc in psutil.process_iter(["pid", "cmdline", "name"]):
        try:
            if proc.pid == os.getpid():
                continue
            name = str(proc.info.get("name") or "").lower()
            if not name.startswith(("python", "pythonw", "py.exe")):
                continue
            cmd = " ".join(proc.info.get("cmdline") or []).lower()
            if any(
                name in cmd
                for name in (
                    "gen001_v2_local",
                    "run_experiment_isolated.py",
                    "eval003_precision_worker",
                    "run_pan_p0_local.py run",
                    "-m src.main",
                )
            ):
                raise ValueError(
                    "Another MHRN scientific/runtime process is present; stop separately"
                )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue


def collision_check(root: Path) -> None:
    # Deliberately conservative; any seed literal in an extant manifest blocks
    # until human review. The proposed external plan itself is not searched.
    pattern = re.compile(rb"(?<![0-9])9703(?:0[1-9]|1[0-2])(?![0-9])")
    for directory in (
        root / "research/experiments",
        root / "research/archive",
        root / "research/workflows",
        root / "artifacts/pan-p0/runs",
    ):
        if not directory.exists():
            continue
        for file in directory.rglob("*.json"):
            if directory.name == "experiments" and file.name != "manifest.json":
                continue
            require(
                not file.is_symlink() and file.resolve().is_relative_to(root),
                "Unsafe manifest path",
            )
            if file.stat().st_size > 64 * MIB:
                raise ValueError(
                    "Oversized potentially relevant manifest; manual review required"
                )
            if pattern.search(file.read_bytes()):
                raise ValueError(
                    "P0 planned seed collision; no substitute seeds or retry"
                )


def gate_binding(root: Path) -> dict[str, Any]:
    from src.ci_provenance import valid_ci_receipt
    from src.dashboard.gate_a_receipt import (
        CI_ARTIFACT_PATH,
        NODE_RECEIPT_PATH,
        REQUIRED_TEST_NODES_BY_FILE,
        load_node_receipt,
    )
    from src.dashboard.gate_status import GateStatusBuilder
    from src.dashboard.verification import evaluate_test_baseline

    ev = evaluate_test_baseline(root)
    require(
        ev.available
        and not ev.stale
        and ev.passed > 0
        and ev.failed == 0
        and ev.collection_errors == 0
        and bool(ev.current_tree_digest),
        "Current source-bound baseline unavailable",
    )
    nodes = load_node_receipt(root)
    required = tuple(n for group in REQUIRED_TEST_NODES_BY_FILE.values() for n in group)
    gate_nodes, _ = nodes.evaluate(required)
    require(
        nodes.state == "ready" and gate_nodes == "passed",
        "Gate A node verification unavailable",
    )
    for prefix in (
        "tests/test_pan_cpu_state_checkpoint.py::",
        "tests/test_pan_p0_local.py::",
    ):
        matched = {n: o for n, o in nodes.nodes.items() if n.startswith(prefix)}
        require(
            bool(matched) and all(o == "passed" for o in matched.values()),
            "Fresh P0 fixture nodes absent or failed",
        )
    phase_path = safe(root, root / CI_ARTIFACT_PATH)
    baseline_path = safe(root, root / NODE_RECEIPT_PATH)
    phase = read(phase_path)
    baseline = read(baseline_path, 16 * MIB)
    freeze = phase["source_freeze"]
    ci = phase["continuous_integration"]
    refresh = phase["verification_refresh"]
    pb = phase["baseline"]
    sg = phase["scientific_gate"]
    node_sha = baseline["node_receipt_sha256"]
    require(
        phase.get("status") == "verified"
        and freeze["tested_tree_digest"]
        == ev.current_tree_digest
        == ev.tested_tree_digest
        == baseline["tested_tree_digest"]
        and freeze["commit"]
        == ev.tested_commit
        == baseline["tested_commit"]
        == refresh["source_commit"]
        and refresh["proof_status"] == "generated"
        and valid_ci_receipt(ci, ev.tested_commit)
        and pb["gate_a_node_receipt_sha256"] == node_sha
        and pb["artifact"] == NODE_RECEIPT_PATH
        and all(
            pb[k] == getattr(ev, k)
            for k in ("passed", "failed", "skipped", "collection_errors")
        ),
        "Fresh source/CI/node receipts disagree",
    )
    require(
        sg["overall"] == "passed"
        and all(
            type(sg[k]["total"]) is int
            and sg[k]["total"] > 0
            and sg[k]["passed"] == sg[k]["total"]
            for k in ("gate_a", "gate_b", "gate_c")
        ),
        "Scoped gates not all verified",
    )
    live = GateStatusBuilder(repo_root=root).build()
    require(
        isinstance(live.get("scientific_gate"), dict)
        and isinstance(live.get("ci_status"), dict),
        "Malformed current gate sections",
    )
    live_scientific = cast(dict[str, Any], live["scientific_gate"])
    live_ci = cast(dict[str, Any], live["ci_status"])
    require(
        live_scientific["overall"] == "passed" and live_ci["status"] == "passed",
        "Current gate computation failed",
    )
    return {
        "scope": "scoped engineering verification only; not scientific proof",
        "tested_commit": ev.tested_commit,
        "tree_sha256": ev.current_tree_digest,
        "phase_sha256": digest(phase_path.read_bytes()),
        "baseline_sha256": digest(baseline_path.read_bytes()),
        "ci_run": ci["run_id"],
        "refresh_run": refresh["run_id"],
        "scoped_counts": {k: sg[k] for k in ("gate_a", "gate_b", "gate_c")},
        "global_release_authorized": bool(
            live_ci.get("global_release_authorized", False)
        ),
    }


def source_binding(root: Path) -> dict[str, Any]:
    require(
        Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve()
        == root,
        "Wrong checkout root",
    )
    require(
        not git(root, "status", "--porcelain", "--untracked-files=normal").strip(),
        "Source is not clean",
    )
    require(
        not git(root, "ls-files", "--", "artifacts/pan-p0/"),
        "Local approval/results must be outside Git",
    )
    head = git(root, "rev-parse", "HEAD").decode().strip()
    require(re.fullmatch(r"[0-9a-f]{40}", head) is not None, "Invalid source commit")
    tracked = (
        "scripts/run_pan_p0_local.py",
        "scripts/check_pan_p0_candidate.py",
        "scripts/verify_pan_p0_result.py",
        "src/playground/pan/state_checkpoint.py",
        "src/playground/pan/state_trace_validation.py",
        "src/playground/pan/runtime.py",
        "src/homeostasis/pan_contract.py",
        "src/research/engineering_supervisor.py",
        "tests/test_pan_cpu_state_checkpoint.py",
        "tests/test_pan_p0_local.py",
    )
    hashes = {}
    for name in tracked:
        path = safe(root, root / name)
        require(
            path.is_file()
            and git(root, "ls-files", "--", name).decode().strip() == name,
            "Missing tracked P0 source",
        )
        hashes[name] = digest(path.read_bytes())
    return {"commit": head, "files": hashes}


def expected(root: Path, campaign: str) -> dict[str, Any]:
    plan, _approval, used, run = paths(root, campaign)
    require(
        not used.exists() and not run.exists(), "Campaign already reserved; no retries"
    )
    env = host_check()
    resources(root)
    idle()
    collision_check(root)
    source = source_binding(root)
    static = check(plan, root)
    gates = gate_binding(root)
    require(source_binding(root) == source, "Source changed during preflight")
    return {
        "schema": SCHEMA,
        "campaign": campaign,
        "scope": "prospective state-only P0; no registration/evidence, no membrane or CUDA execution",
        "plan_sha256": PLAN_SHA256,
        "planned_trajectories": static["planned_trajectories"],
        "source": source,
        "gates": gates,
        "environment": env,
        "limits": LIMITS,
    }


def approval_window(auth: dict[str, Any], at: datetime) -> None:
    issued = datetime.fromisoformat(auth["issued_at"])
    expires = datetime.fromisoformat(auth["expires_at"])
    require(
        issued.tzinfo is not None
        and expires.tzinfo is not None
        and issued <= at < expires
        and 0 < (expires - issued).total_seconds() <= 1800,
        "Owner approval expired or too broad",
    )


def match_approval(auth: dict[str, Any], freeze: dict[str, Any]) -> None:
    require(
        set(auth) == set(freeze) | {"issued_at", "expires_at", "host_scope", *FLAGS}
        and all(auth[k] == v for k, v in freeze.items())
        and auth["host_scope"] == "THOMAS-PC"
        and all(auth[k] is True for k in FLAGS),
        "Approval does not match exact owner-reviewed source and resource scope",
    )


def arm_list(p0: dict[str, Any]) -> list[tuple[int, int, str]]:
    return [
        (d, seed, arm) for d in p0["dimensions"] for seed in p0["seeds"] for arm in ARMS
    ]


def config_for(p0: dict[str, Any], dimension: int, seed: int) -> dict[str, Any]:
    return {
        "n_neurons": p0["n_neurons"],
        "dimensions": dimension,
        "seed": seed,
        "dt_ms": float(p0["dt_ms"]),
        "closed_loop": p0["closed_loop"],
        "coordinates": p0["coordinates"],
        "degree": p0["degree"],
        "feedback_gain": p0["feedback_gain"],
        "health_decay": p0["health_decay"],
        "apoptosis_threshold": p0["apoptosis_threshold"],
        "feedback_delay": p0["feedback_delay_ticks"],
        "feedback_source": p0["feedback_source"],
        "feedback_target": p0["feedback_target"],
        "feedback_nonlinearity": p0["feedback_nonlinearity"],
        "feedback_threshold": p0["feedback_threshold"],
        "feedback_saturation": p0["feedback_saturation"],
        "formula_parameters": asdict(PANFormulaParameters()),
    }


class RawWriter:
    def __init__(self, path: Path, limit: int):
        self.path = path
        self.limit = limit
        self.size = 0
        self.rows = 0
        self.file = path.open("xb")

    def append(self, value: object) -> None:
        data = json_bytes(value) + b"\n"
        require(
            len(data) + self.size <= self.limit,
            "Raw data cap reached; prefix preserved",
        )
        self.file.write(data)
        self.file.flush()
        os.fsync(self.file.fileno())
        self.rows += 1
        self.size += len(data)

    def close(self) -> None:
        self.file.close()


def _record_arm(
    config: dict[str, Any],
    schedule: list[dict[str, Any]],
    binding: str,
    threshold: float,
    arm: str,
    points: tuple[int, ...],
    split: int,
    writer: RawWriter,
) -> None:
    """Only invoked by guarded worker; synthetic test uses unrelated tiny inputs."""
    model = CPUStateContinuation(config, schedule, binding, pan_threshold=threshold)
    writer.append({"kind": "initial", "state": model.pack()})
    for cursor in range(len(schedule) + 1):
        if cursor in points:
            packed = model.pack()
            detached = CPUStateContinuation(
                config, schedule, binding, pan_threshold=threshold
            )
            detached.restore(decode(json_bytes(packed)))
            restored = detached.pack()
            writer.append(
                {
                    "kind": "pack_restore_no_step",
                    "cursor": cursor,
                    "before": packed,
                    "after": restored,
                }
            )
            if encoded(packed) != encoded(restored):
                writer.append(
                    {
                        "kind": "complete",
                        "ticks": model.cursor,
                        "scientific_evidence": False,
                        "outcome": "VALID_A_DIFFERENCE",
                    }
                )
                return
            if arm == ARMS[2] and cursor == split:
                model = detached
                writer.append(
                    {"kind": "split_restore", "cursor": cursor, "state": model.pack()}
                )
        if cursor < len(schedule):
            writer.append({"kind": "step", "receipt": model.advance_one()})
    writer.append(
        {"kind": "complete", "ticks": model.cursor, "scientific_evidence": False}
    )


def _path_identity(value: str, cwd: Path) -> str:
    return os.path.normcase(os.path.abspath(str(cwd / value)))


def _worker_parent(
    root: Path, campaign: str, index: int, owner_pid: int, marker: dict[str, Any]
) -> None:
    """Require direct owner or exactly one Windows venv launcher in ancestry.

    The launcher exception matches the exact fixed worker argv, venv executable,
    cwd, direct grandparent and exclusive owner marker; no ancestor search.
    """
    require(
        type(owner_pid) is int
        and owner_pid > 0
        and marker.get("campaign") == campaign
        and marker.get("owner_pid") == owner_pid,
        "Worker owner marker mismatch",
    )
    owner = psutil.Process(owner_pid)
    require(
        owner.create_time() == marker.get("owner_create_time")
        and Path(owner.cwd()).resolve() == root,
        "Supervisor PID/cwd identity mismatch",
    )
    script = root / "scripts/run_pan_p0_local.py"
    owner_cmd = owner.cmdline()
    require(
        len(owner_cmd) >= 4
        and _path_identity(owner_cmd[-3], root) == _path_identity(str(script), root)
        and owner_cmd[-2:] == ["run", campaign],
        "Supervisor command mismatch",
    )
    launcher = _path_identity(sys.executable, root)
    base = _path_identity(getattr(sys, "_base_executable", sys.executable), root)
    child = psutil.Process(os.getpid())
    # Windows Store CPython exposes an actual package executable via psutil,
    # while sys._base_executable can be an unrelated WindowsApps alias.
    # The running child itself supplies the actual executable identity; require
    # the marker-bound supervisor to run that identical executable.
    actual = _path_identity(child.exe(), root)
    require(
        _path_identity(owner.exe(), root) == actual,
        "Supervisor actual executable mismatch",
    )
    require(Path(child.cwd()).resolve() == root, "Worker cwd mismatch")
    child_cmd = child.cmdline()
    require(
        len(child_cmd) == 7
        and _path_identity(child_cmd[0], root) in {launcher, base, actual}
        and child_cmd[1:3] == ["-I", "-B"]
        and _path_identity(child_cmd[3], root) == _path_identity(str(script), root)
        and child_cmd[4:] == ["worker", campaign, str(index)],
        "Worker fixed argv mismatch",
    )
    immediate = psutil.Process(os.getppid())
    require(child.ppid() == immediate.pid, "Worker parent changed")
    if immediate.pid == owner_pid:
        return
    require(
        platform.system() == "Windows"
        and launcher != actual
        and immediate.ppid() == owner_pid
        and _path_identity(immediate.exe(), root) == launcher
        and Path(immediate.cwd()).resolve() == root
        and immediate.cmdline() == child_cmd,
        "Worker parent is not exact one-hop Windows venv redirector",
    )


def worker(root: Path, campaign: str, index: int) -> None:
    plan, approval, used, run = paths(root, campaign)
    host_check()
    resources(root)
    auth = read(approval)
    consumed = read(used)
    freeze = read(run / "manifest.json")["freeze"]
    match_approval(auth, freeze)
    require(
        consumed["approval_sha256"] == digest(approval.read_bytes())
        and consumed["campaign"] == campaign,
        "Missing exact consumed authority",
    )
    consumed_at = datetime.fromisoformat(consumed["consumed_at"])
    approval_window(auth, consumed_at)
    require(
        consumed_at <= datetime.now(timezone.utc),
        "Consumption timestamp is in the future",
    )
    require(
        read(run / "manifest.json")["approval_consumed_sha256"]
        == digest(used.read_bytes()),
        "Consumed owner receipt is not bound to campaign manifest",
    )
    require(
        source_binding(root) == auth["source"]
        and check(plan, root)["plan_sha256"] == auth["plan_sha256"],
        "Source or plan changed",
    )
    for key, value in ENV.items():
        require(os.environ.get(key) == value, "Unsafe worker environment")
    request_path = safe(root, run / f"arm-{index:03d}" / "request.json")
    request = read(request_path)
    package = read(plan)
    p0 = package["PAN_SEM_001_state_only"]
    entries = arm_list(p0)
    require(0 <= index < len(entries), "Arm index outside frozen design")
    dim, seed, arm = entries[index]
    require(
        request
        == {
            "index": index,
            "dimension": dim,
            "seed": seed,
            "arm": arm,
            "campaign": campaign,
            "parent_pid": request.get("parent_pid"),
        },
        "Worker request mismatch",
    )
    owner_pid = request.get("parent_pid")
    require(type(owner_pid) is int, "Worker request owner PID missing")
    marker = read(run.parent / ".campaign-active.json")
    _worker_parent(root, campaign, index, cast(int, owner_pid), marker)
    write_new(
        request_path.parent / "started.json", {"pid": os.getpid(), "started": now()}
    )
    row = next(x for x in p0["schedules"] if x["seed"] == seed)
    writer = RawWriter(
        request_path.parent / "observations.jsonl", LIMITS["arm_raw_bytes"]
    )
    try:
        _record_arm(
            config_for(p0, dim, seed),
            row["inputs"],
            row["schedule_sha256"],
            p0["pan_threshold"],
            arm,
            POINTS,
            128,
            writer,
        )
    finally:
        writer.close()


def run_campaign(root: Path, campaign: str) -> dict[str, Any]:
    plan, approval, used, run = paths(root, campaign)
    freeze = expected(root, campaign)
    auth = read(approval)
    match_approval(auth, freeze)
    approval_window(auth, datetime.now(timezone.utc))
    # One campaign lock across identifiers, no automatic recovery of stale lock.
    lock = safe(root, run.parent / ".campaign-active.json")
    run.parent.mkdir(parents=True, exist_ok=True)
    write_new(
        lock,
        {
            "campaign": campaign,
            "owner_pid": os.getpid(),
            "owner_create_time": psutil.Process(os.getpid()).create_time(),
            "started": now(),
        },
    )
    lock_hash = digest(lock.read_bytes())
    try:
        require(
            expected(root, campaign) == freeze and read(approval) == auth,
            "Preflight/approval changed",
        )
        approval_window(auth, datetime.now(timezone.utc))
        approval_bytes = approval.read_bytes()
        require(
            decode(approval_bytes) == auth,
            "Approval changed before exclusive reservation",
        )
        write_new(
            used,
            {
                "campaign": campaign,
                "approval_sha256": digest(approval_bytes),
                "consumed_at": now(),
            },
        )
        run.mkdir(exist_ok=False)
        write_new(
            run / "manifest.json",
            {
                "classification": "PROSPECTIVE_PAN_P0_DRAFT",
                "scientific_evidence": False,
                "registered": False,
                "freeze": freeze,
                "status": "STARTED",
                "approval_consumed_sha256": digest(used.read_bytes()),
            },
        )
        p0 = read(plan)["PAN_SEM_001_state_only"]
        campaign_started = time.monotonic()
        results: list[dict[str, Any]] = []
        total_raw = 0
        failure: dict[str, Any] | None = None
        traces: dict[tuple[int, int], list[dict[str, Any]]] = {}
        try:
            for index, (dim, seed, arm) in enumerate(arm_list(p0)):
                require(
                    time.monotonic() - campaign_started < LIMITS["campaign_seconds"],
                    "Campaign deadline reached",
                )
                require(
                    total_raw + LIMITS["arm_raw_bytes"] <= LIMITS["campaign_raw_bytes"],
                    "Campaign raw cap reached",
                )
                require(source_binding(root) == freeze["source"], "Source changed")
                resources(root)
                idle()
                arm_dir = safe(root, run / f"arm-{index:03d}")
                arm_dir.mkdir(exist_ok=False)
                write_new(
                    arm_dir / "request.json",
                    {
                        "index": index,
                        "dimension": dim,
                        "seed": seed,
                        "arm": arm,
                        "campaign": campaign,
                        "parent_pid": os.getpid(),
                    },
                )
                timeout = min(
                    LIMITS["arm_seconds"],
                    LIMITS["campaign_seconds"] - (time.monotonic() - campaign_started),
                )
                require(timeout > 0, "Campaign deadline reached")
                supervision = supervise_cpu_child(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        str(ROOT / "scripts/run_pan_p0_local.py"),
                        "worker",
                        campaign,
                        str(index),
                    ],
                    cwd=root,
                    log_path=arm_dir / "worker.log",
                    environment={
                        k: v
                        for k, v in os.environ.items()
                        if not k.startswith(("MHRN_", "BRAIN5D_"))
                        and k not in {"PYTHONPATH", "PYTHONSTARTUP"}
                    },
                    timeout_seconds=timeout,
                    max_rss_bytes=LIMITS["worker_rss_bytes"],
                    min_free_ram_bytes=LIMITS["host_available_bytes"],
                    min_free_disk_bytes=LIMITS["disk_free_bytes"],
                )
                write_new(arm_dir / "supervision.json", supervision)
                require(
                    supervision.get("status") == "completed"
                    and supervision.get("returncode") == 0,
                    "Worker supervision did not complete",
                )
                raw_path = arm_dir / "observations.jsonl"
                row = next(x for x in p0["schedules"] if x["seed"] == seed)
                trace, a_outcome = verify_arm(
                    raw_path,
                    config_for(p0, dim, seed),
                    row["inputs"],
                    row["schedule_sha256"],
                    arm,
                    POINTS,
                    128,
                    p0["pan_threshold"],
                )
                total_raw += raw_path.stat().st_size
                key = (dim, seed)
                b_outcome = "not_assessed"
                if a_outcome == "equal":
                    if arm == ARMS[0]:
                        traces[key] = trace
                        b_outcome = "reference"
                    else:
                        try:
                            assert_identical_trace(traces[key], trace)
                            b_outcome = "equal"
                        except ValueError:
                            b_outcome = "different"
                    if arm == ARMS[2]:
                        del traces[key]
                result = {
                    "index": index,
                    "dimension": dim,
                    "seed": seed,
                    "arm": arm,
                    "raw_sha256": digest(raw_path.read_bytes()),
                    "raw_bytes": raw_path.stat().st_size,
                    "A": a_outcome,
                    "B": b_outcome,
                    "scientific_evidence": False,
                }
                write_new(arm_dir / "verification.json", result)
                results.append(result)
                if a_outcome == "different":
                    failure = {
                        "kind": "VALID_MEASURED_A_DIFFERENCE",
                        "message": "A differed; B not assessed for incomplete arm",
                        "completed_valid_arms": len(results),
                    }
                    break
        except Exception as exc:
            failure = {
                "kind": type(exc).__name__,
                "message": str(exc)[:1000],
                "completed_valid_arms": len(results),
            }
        final: dict[str, Any] = {
            "classification": "PROSPECTIVE_PAN_P0_DRAFT_NO_EVIDENCE",
            "status": (
                "COMPLETE_UNREVIEWED"
                if failure is None
                else (
                    "VALID_A_DIFFERENCE_PREFIX_PRESERVED"
                    if failure.get("kind") == "VALID_MEASURED_A_DIFFERENCE"
                    else "STOPPED_PREFIX_PRESERVED"
                )
            ),
            "valid_arms": len(results),
            "planned_arms": 108,
            "failure": failure,
            "verified_raw_bytes": total_raw,
            "results": results,
            "scientific_evidence": False,
            "registered": False,
            "no_retry": True,
            "contract_status": "DRAFT_NOT_FROZEN",
        }
        write_new(run / "final.json", final)
        return final
    finally:
        require(
            digest(lock.read_bytes()) == lock_hash,
            "Campaign lock changed; manual inspection",
        )
        lock.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "run", "worker"))
    parser.add_argument("campaign")
    parser.add_argument("index", type=int, nargs="?")
    args = parser.parse_args()
    if args.action == "worker":
        require(args.index is not None, "Worker index missing")
        worker(ROOT, args.campaign, cast(int, args.index))
        return 0
    require(args.index is None, "Unexpected index")
    result = (
        expected(ROOT, args.campaign)
        if args.action == "inspect"
        else run_campaign(ROOT, args.campaign)
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return (
        0
        if args.action == "inspect" or result["status"] == "COMPLETE_UNREVIEWED"
        else 1
    )


if __name__ == "__main__":
    sys.exit(main())
