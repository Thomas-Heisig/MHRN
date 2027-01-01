"""Small engineering-only fixtures; no protected plan is executed."""

from __future__ import annotations

import copy
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import run_pan_p0_local as runner
from src.homeostasis.pan_contract import PANFormulaParameters
from src.playground.pan.state_checkpoint import (
    CPUStateContinuation,
    binary64_digest,
    schedule_sha256,
)


def synthetic():
    config = {
        "n_neurons": 2,
        "dimensions": 5,
        "seed": 3,
        "dt_ms": 1.0,
        "closed_loop": True,
        "coordinates": [[0.0] * 5, [1.0, 0.0, 0.0, 0.0, 0.0]],
        "degree": [1, 1],
        "feedback_gain": 0.5,
        "health_decay": 0.001,
        "apoptosis_threshold": 0.1,
        "feedback_delay": 1,
        "feedback_source": "population",
        "feedback_target": "all",
        "feedback_nonlinearity": "linear",
        "feedback_threshold": 0.0,
        "feedback_saturation": 2.0,
        "formula_parameters": asdict(PANFormulaParameters()),
    }
    inputs = [
        {
            "tick": t,
            "v": [-50, -65],
            "spiked_neurons": [0] if t % 2 else [],
            "plasticity_active": False,
            "intervention": None,
        }
        for t in range(4)
    ]
    return config, inputs, schedule_sha256(inputs)


@pytest.mark.parametrize("arm", runner.ARMS)
def test_record_and_independent_reduce_tiny_arm(tmp_path, arm):
    cfg, frames, binding = synthetic()
    path = tmp_path / "trace.jsonl"
    writer = runner.RawWriter(path, 1024 * 1024)
    try:
        runner._record_arm(cfg, frames, binding, -50.0, arm, (0, 2, 4), 2, writer)
    finally:
        writer.close()
    trace, a = runner.verify_arm(path, cfg, frames, binding, arm, (0, 2, 4), 2, -50.0)
    assert a == "equal" and len(trace) == 4


def test_valid_a_difference_is_not_invalid_execution(tmp_path):
    cfg, frames, binding = synthetic()
    model = CPUStateContinuation(cfg, frames, binding)
    initial = model.pack()
    other = copy.deepcopy(initial)
    other["states"][0]["v"] = -64.0
    other.pop("state_digest")
    other["state_digest"] = binary64_digest(other)
    path = tmp_path / "trace.jsonl"
    writer = runner.RawWriter(path, 1024 * 1024)
    try:
        writer.append({"kind": "initial", "state": initial})
        writer.append(
            {
                "kind": "pack_restore_no_step",
                "cursor": 0,
                "before": initial,
                "after": other,
            }
        )
        writer.append(
            {
                "kind": "complete",
                "ticks": 0,
                "scientific_evidence": False,
                "outcome": "VALID_A_DIFFERENCE",
            }
        )
    finally:
        writer.close()
    trace, a = runner.verify_arm(
        path, cfg, frames, binding, runner.ARMS[0], (0, 2, 4), 2, -50.0
    )
    assert not trace and a == "different"


def test_invalid_prefix_does_not_count_as_valid(tmp_path):
    cfg, frames, binding = synthetic()
    path = tmp_path / "trace.jsonl"
    writer = runner.RawWriter(path, 1024 * 1024)
    writer.append(
        {"kind": "initial", "state": CPUStateContinuation(cfg, frames, binding).pack()}
    )
    writer.close()
    with pytest.raises(ValueError, match="Incomplete raw arm"):
        runner.verify_arm(
            path, cfg, frames, binding, runner.ARMS[0], (0, 2, 4), 2, -50.0
        )


def test_raw_limit_and_no_overwrite(tmp_path):
    path = tmp_path / "trace.jsonl"
    writer = runner.RawWriter(path, 32)
    writer.append({"valid": True})
    prefix = path.read_bytes()
    with pytest.raises(ValueError, match="cap"):
        writer.append({"too_long": "x" * 100})
    writer.close()
    assert path.read_bytes() == prefix
    with pytest.raises(FileExistsError):
        runner.RawWriter(path, 32)


def test_owner_approval_flags_and_time_window_fail_closed():
    freeze = {
        "schema": runner.SCHEMA,
        "campaign": "PAN-P0-QA",
        "source": {"commit": "fixture"},
    }
    today = datetime.now(timezone.utc)
    auth = {
        **freeze,
        "host_scope": "THOMAS-PC",
        "issued_at": (today - timedelta(seconds=10)).isoformat(),
        "expires_at": (today + timedelta(minutes=10)).isoformat(),
        **{flag: True for flag in runner.FLAGS},
    }
    runner.match_approval(auth, freeze)
    runner.approval_window(auth, today)
    for flag in runner.FLAGS:
        with pytest.raises(ValueError):
            runner.match_approval({**auth, flag: False}, freeze)
    with pytest.raises(ValueError):
        runner.match_approval({**auth, "source": {"commit": "changed"}}, freeze)
    with pytest.raises(ValueError):
        runner.approval_window(auth, today + timedelta(hours=1))


def test_nonlocal_host_is_rejected(monkeypatch):
    monkeypatch.setattr(runner.platform, "system", lambda: "Linux")
    with pytest.raises(ValueError, match="THOMAS-PC"):
        runner.host_check()


def test_real_gate_reader_refuses_absent_source_receipts(tmp_path):
    with pytest.raises(ValueError, match="baseline"):
        runner.gate_binding(tmp_path)


def test_seed_collision_is_blocking(tmp_path):
    archive = tmp_path / "research" / "experiments" / "previous"
    archive.mkdir(parents=True)
    (archive / "manifest.json").write_text('{"seeds":[970301]}')
    with pytest.raises(ValueError, match="collision"):
        runner.collision_check(tmp_path)


def test_exact_direct_and_one_venv_redirector_ancestry(tmp_path, monkeypatch):
    cohort = "PAN-P0-QA"
    script = tmp_path / "scripts/run_pan_p0_local.py"
    launcher = str(tmp_path / "venv/Scripts/python.exe")
    base = str(tmp_path / "base/python.exe")
    owner_cmd = [launcher, "-I", "-B", str(script), "run", cohort]
    child_cmd = [launcher, "-I", "-B", str(script), "worker", cohort, "0"]

    class Proc:
        def __init__(self, pid, parent, exe, cmd, created=123.0, cwd=tmp_path):
            self.pid, self._parent, self._exe, self._cmd, self._created, self._cwd = (
                pid,
                parent,
                exe,
                cmd,
                created,
                cwd,
            )

        def ppid(self):
            return self._parent

        def exe(self):
            return self._exe

        def cmdline(self):
            return self._cmd

        def cwd(self):
            return str(self._cwd)

        def create_time(self):
            return self._created

    actual = str(tmp_path / "WindowsApps/package/python3.13.exe")
    owner = Proc(100, 50, actual, owner_cmd)
    child = Proc(102, 100, actual, child_cmd)
    redirector = Proc(101, 100, launcher, child_cmd)
    processes = {100: owner, 101: redirector, 102: child}
    monkeypatch.setattr(runner.psutil, "Process", lambda pid: processes[pid])
    monkeypatch.setattr(runner.os, "getpid", lambda: 102)
    monkeypatch.setattr(runner.os, "getppid", lambda: child._parent)
    monkeypatch.setattr(runner.sys, "executable", launcher)
    monkeypatch.setattr(runner.sys, "_base_executable", base)
    monkeypatch.setattr(runner.platform, "system", lambda: "Windows")
    marker = {"campaign": cohort, "owner_pid": 100, "owner_create_time": 123.0}
    runner._worker_parent(tmp_path, cohort, 0, 100, marker)
    owner._exe = base
    with pytest.raises(ValueError, match="actual executable"):
        runner._worker_parent(tmp_path, cohort, 0, 100, marker)
    owner._exe = actual
    child._parent = 101
    runner._worker_parent(tmp_path, cohort, 0, 100, marker)
    for attr, bad in (
        ("_parent", 50),
        ("_exe", base),
        ("_cmd", child_cmd[:-1] + ["1"]),
        ("_cwd", tmp_path / "other"),
    ):
        old = getattr(redirector, attr)
        setattr(redirector, attr, bad)
        with pytest.raises(ValueError, match="redirector"):
            runner._worker_parent(tmp_path, cohort, 0, 100, marker)
        setattr(redirector, attr, old)
    with pytest.raises(ValueError, match="identity"):
        runner._worker_parent(
            tmp_path, cohort, 0, 100, {**marker, "owner_create_time": 999.0}
        )


def test_independent_reducer_config_matches_static_source_defaults():
    from scripts import verify_pan_p0_result as independent

    cfg, _, _ = synthetic()
    p0 = {**cfg, "feedback_delay_ticks": cfg["feedback_delay"]}
    assert independent.config(p0, 5, 3) == cfg


def test_actual_subprocess_only_worker_ancestry(tmp_path):
    """Use actual interpreter ancestry, never call a numerical worker or run."""
    script = tmp_path / "scripts/run_pan_p0_local.py"
    script.parent.mkdir()
    source_root = Path(runner.__file__).resolve().parents[1]
    script.write_text(
        f"""import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, {str(source_root)!r})
from scripts.run_pan_p0_local import _worker_parent
import psutil
root = Path(__file__).resolve().parents[1]
marker_path = root / 'synthetic-owner.json'
role, cohort = sys.argv[1:3]
if role == 'run':
    marker = {{'campaign': cohort, 'owner_pid': os.getpid(),
               'owner_create_time': psutil.Process(os.getpid()).create_time()}}
    with marker_path.open('x') as out:
        json.dump(marker, out)
    subprocess.run([sys.executable, '-I', '-B', __file__, 'worker', cohort, '0'],
                   cwd=root, check=True, timeout=30)
elif role == 'worker':
    marker = json.loads(marker_path.read_text())
    _worker_parent(root, cohort, int(sys.argv[3]), marker['owner_pid'], marker)
    print('SYNTHETIC_ANCESTRY_OK', flush=True)
else:
    raise SystemExit('No numerical operation exists here')
""",
        encoding="utf-8",
    )
    proc = subprocess.run(
        [sys.executable, "-I", "-B", str(script), "run", "PAN-P0-QA"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "SYNTHETIC_ANCESTRY_OK" in proc.stdout
