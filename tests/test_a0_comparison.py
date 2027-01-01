# pyright: reportPrivateUsage=false
"""Only static review checks and tiny synthetic engineering traces, no A0 science."""

from __future__ import annotations

import copy
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, cast

import psutil
import pytest

from src.research import a0_comparison as a0
from src.research import a0_comparison_authority as authority
from src.research import a0_comparison_local as local

ROOT = Path(__file__).resolve().parents[1]


def test_exact_plan_and_552_cpu_arms() -> None:
    arms = a0.reviewed_arms(ROOT)
    assert len(arms) == 552 and len({arm.arm_id for arm in arms}) == 552
    assert {arm.seed for arm in arms} == set(a0.SEEDS)
    assert len([arm for arm in arms if arm.path == "playground_cpu"]) == 336
    assert len([arm for arm in arms if arm.path == "native_cpu"]) == 216
    assert all(len(arm.currents) == 512 and arm.path.endswith("_cpu") for arm in arms)
    assert a0.file_digest(ROOT / a0.PACKAGE_PATH) == a0.PACKAGE_SHA256
    assert len(a0.profile_metadata()) == 23


def test_tiny_native_and_playground_receipts() -> None:
    meta = a0.profile_metadata()
    inputs = (0, 1, 2, 0)
    traces = {}
    for path, profiles in (
        ("native_cpu", a0.NATIVE),
        ("playground_cpu", a0.PLAYGROUND),
    ):
        for name in profiles:
            # Tiny synthetic engineering inputs, never the scientific package.
            rows = a0.engineering_fixture(cast(a0.PathName, path), name, inputs)
            arm = a0.Arm(0, 0, cast(a0.PathName, path), name, "fixture", inputs)
            result = a0.reduce_arm(arm, rows, meta[f"{path}/{name}"])
            assert result["scientific_evidence"] is False
            assert result["status"] == "valid_observations"
            assert result["response"] in ("silent", "spiking")
            traces[path, name] = result["observed_trace_sha256"]
    assert (
        traces["native_cpu", "REGULAR_SPIKING"]
        == traces["native_cpu", "SENSORY"]
        == traces["native_cpu", "MOTOR"]
    )
    assert (
        traces["playground_cpu", "izhikevich_rs"]
        == traces["playground_cpu", "izhikevich_sensory"]
        == traces["playground_cpu", "izhikevich_motor"]
    )
    with pytest.raises(ValueError, match="fixture limits"):
        a0.engineering_fixture("native_cpu", "LIF", [0] * 9)


def test_reducer_rejects_mutated_or_partial_trace() -> None:
    inputs = (0, 1, 2)
    arm = a0.Arm(0, 0, "native_cpu", "LIF", "fixture", inputs)
    rows = a0.engineering_fixture(arm.path, arm.profile, inputs)
    meta = a0.profile_metadata()["native_cpu/LIF"]
    assert a0.reduce_arm(arm, rows, meta)["spike_count"] == 0
    assert a0.reduce_arm(arm, rows, meta)["first_spike_tick"] is None
    with pytest.raises(ValueError, match="incomplete"):
        a0.reduce_arm(arm, rows[:-1], meta)
    for field, value in (("consumed_input", 99), ("spiked", "false"), ("tick", 8)):
        broken = copy.deepcopy(rows)
        broken[1][field] = value
        with pytest.raises(ValueError):
            a0.reduce_arm(arm, broken, meta)
    broken = copy.deepcopy(rows)
    broken[2]["pre"]["v"] += 1
    with pytest.raises(ValueError, match="continuity"):
        a0.reduce_arm(arm, broken, meta)
    broken = copy.deepcopy(rows)
    broken[0]["parameters"]["dt_ms"] = 2
    with pytest.raises(ValueError, match="parameter"):
        a0.reduce_arm(arm, broken, meta)


def test_nan_is_preserved_as_invalid(monkeypatch: pytest.MonkeyPatch) -> None:
    class Fake:
        value = -65.0

        def snapshot(self) -> dict[str, Any]:
            return {"v": self.value}

        def step(self, _tick: int, _current: int) -> bool:
            self.value = float("nan")
            return False

    fake = Fake()

    def factory(_path: a0.PathName, _profile: str) -> a0._Engine:
        return a0._Engine({"fixture": 0}, fake.snapshot, fake.step, lambda i: i)

    monkeypatch.setattr(a0, "_engine", factory)
    rows: list[dict[str, Any]] = []
    with pytest.raises(ValueError, match="nonfinite"):
        a0._observe(a0.Arm(0, 0, "playground_cpu", "lif", "fixture", (0,)), rows.append)
    assert rows[-1]["kind"] == "invalid"
    assert rows[-1]["post"] == {"v": {"NONFINITE": "nan"}}
    assert a0.decode(a0.json_bytes(rows[-1])) == rows[-1]


def test_disjoint_authorization_and_no_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ident = "EXP-A0-ENGINEERING"
    path = authority.authorization_path(tmp_path, ident)
    assert "a0-cpu-v1" in path.parts
    with pytest.raises(ValueError, match="missing"):
        authority.validate(tmp_path, ident)
    assert not list(tmp_path.iterdir())
    expected = {
        "schema": authority.SCHEMA,
        "source_commit": "fixture",
        "protocol": a0.PROTOCOL,
    }

    def expected_freeze(_root: Path, _id: str) -> dict[str, Any]:
        return expected

    def resources(_root: Path) -> None:
        pass

    monkeypatch.setattr(authority, "expected_freeze", expected_freeze)
    monkeypatch.setattr(authority, "check_resources", resources)
    now = datetime.now(timezone.utc)
    receipt = {
        **expected,
        "host_scope": "THOMAS-PC",
        "issued_at": (now - timedelta(seconds=1)).isoformat(),
        "expires_at": (now + timedelta(seconds=30)).isoformat(),
        **{flag: True for flag in authority.FLAGS},
    }
    path.parent.mkdir(parents=True)
    authority.write_exclusive(
        path, {**receipt, "schema": "MHRN_GEN001_V2_LOCAL_AUTHORIZATION_V1"}
    )
    with pytest.raises(ValueError, match="mismatch"):
        authority.validate(tmp_path, ident)
    path.unlink()
    authority.write_exclusive(path, receipt)
    assert authority.validate(tmp_path, ident) == receipt
    assert authority.consume(tmp_path, ident, receipt).is_file()
    with pytest.raises(ValueError, match="consumed"):
        authority.validate(tmp_path, ident)


def test_failed_arm_stops_campaign(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ident = "EXP-A0-ENGINEERING"
    monkeypatch.setattr(local, "_ROOT", tmp_path)
    fakearms = (
        a0.Arm(1, a0.SEEDS[0], "native_cpu", "LIF", "fixture", (0,)),
        a0.Arm(2, a0.SEEDS[1], "native_cpu", "LIF", "fixture", (1,)),
    )

    def reviewed(_root: Path) -> tuple[a0.Arm, ...]:
        return fakearms

    monkeypatch.setattr(a0, "reviewed_arms", reviewed)
    path = authority.authorization_path(tmp_path, ident)
    path.parent.mkdir(parents=True)
    receipt = {"source_commit": "fixture", "profiles_sha256": "fixture"}
    authority.write_exclusive(path, receipt)

    def validate(_root: Path, _id: str) -> dict[str, Any]:
        return receipt

    def consume(_root: Path, _id: str, _record: dict[str, Any]) -> Path:
        marker = path.with_suffix(".consumed.json")
        authority.write_exclusive(marker, {"fixture": True})
        return marker

    def resources(_root: Path) -> None:
        pass

    monkeypatch.setattr(authority, "validate", validate)
    monkeypatch.setattr(authority, "expected_freeze", validate)
    monkeypatch.setattr(authority, "consume", consume)
    monkeypatch.setattr(authority, "check_resources", resources)
    calls: list[int] = []

    def supervisor(cmd: list[str], **_kwargs: Any) -> dict[str, object]:
        seed = int(cmd[-1])
        calls.append(seed)
        folder = local._arm_path(local._run_path(tmp_path, ident), fakearms[0])
        folder.mkdir()
        (folder / local.RAW).write_bytes(
            b'{"kind":"invalid","v":{"NONFINITE":"inf"}}\n'
        )
        return {"status": "failed", "reason": "fixture failure", "returncode": 1}

    monkeypatch.setattr(local, "supervise_cpu_child", supervisor)
    result = local.run_campaign(tmp_path, ident)
    assert calls == [a0.SEEDS[0]]
    assert result["status"] == "incomplete_invalid_execution"
    assert result["completed_arms"] == []
    assert result["not_run"] == ["A0002"]
    assert result["invalid"]["arm_id"] == "A0001"
    assert result["partial_raw"]["A0001"]["bytes"] > 0
    assert result["scientific_evidence"] is False
    with pytest.raises(ValueError, match="already reserved"):
        local.run_campaign(tmp_path, ident)


def test_synthetic_seed_worker_and_raw_readback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One fake seed request with ninety-two one-tick fixtures, not a real schedule."""
    monkeypatch.setattr(local, "_ROOT", tmp_path)
    identifier = "EXP-A0-WORKER-FIXTURE"
    seed = a0.SEEDS[0]
    # Generate only one engineering fixture tick; reuse it as synthetic receipts.
    fixture = a0.engineering_fixture("native_cpu", "LIF", (0,))
    meta = a0.profile_metadata()["native_cpu/LIF"]
    fakearms = tuple(
        a0.Arm(i + 1, seed, "native_cpu", "LIF", f"fixture-{i}", (0,))
        for i in range(92)
    )

    def fakeplan(_root: Path) -> tuple[a0.Arm, ...]:
        return fakearms

    def noop(*_args: Any) -> None:
        return None

    def fake_observe(arm: a0.Arm, emit: Any) -> None:
        raw = copy.deepcopy(fixture)
        raw[0]["arm"] = arm.identity()
        for row in raw:
            emit(row)

    monkeypatch.setattr(a0, "reviewed_arms", fakeplan)
    monkeypatch.setattr(a0, "_observe", fake_observe)
    monkeypatch.setattr(authority, "verify_consumed", noop)
    monkeypatch.setattr(authority, "check_resources", noop)
    monkeypatch.setattr(local, "_parent", noop)
    run = local._run_path(tmp_path, identifier)
    run.mkdir(parents=True)
    seed_dir = run / f"seed-{seed}"
    seed_dir.mkdir()
    authority.write_exclusive(
        run.parent / ".active.json", {"experiment_id": identifier}
    )
    permit = authority.authorization_path(tmp_path, identifier)
    permit.parent.mkdir(parents=True)
    auth = {"profiles": {"native_cpu/LIF": meta}}
    authority.write_exclusive(permit, auth)
    authority.write_exclusive(
        seed_dir / "request.json",
        {
            "schema": local.REQUEST,
            "experiment_id": identifier,
            "seed": seed,
            "authorization_sha256": a0.file_digest(permit),
            "arm_ids": [arm.arm_id for arm in fakearms],
            "remaining_raw_bytes": a0.MAX_STAGE_RAW,
        },
    )
    local._worker(tmp_path, identifier, seed)
    assert authority.read_object(seed_dir / "seed-complete.json")["arms"] == [
        arm.arm_id for arm in fakearms
    ]
    report, size, proof = local._receipt(run, fakearms[0], auth)
    assert report["spike_count"] == 0 and size > 0 and len(proof["raw"]) == 64
    with pytest.raises(FileExistsError):
        local._worker(tmp_path, identifier, seed)
    # Any later alteration must be rejected, never silently replaced.
    raw = local._arm_path(run, fakearms[0]) / local.RAW
    with raw.open("ab") as stream:
        stream.write(b"\n")
    with pytest.raises(ValueError, match="hash or size"):
        local._receipt(run, fakearms[0], auth)


def test_raw_budget_and_alias_failure_remain_visible(tmp_path: Path) -> None:
    writer = local.RawWriter(tmp_path / "raw", 16)
    writer.append({"x": 0})
    with pytest.raises(ValueError, match="raw byte budget"):
        writer.append({"too_many_bytes": True})
    assert (tmp_path / "raw").read_bytes() == b'{"x":0}\n'
    arms = [
        a0.Arm(i + 1, 0, "playground_cpu", profile, "fixture", (0,))
        for i, profile in enumerate(
            ("izhikevich_rs", "izhikevich_sensory", "izhikevich_motor")
        )
    ]
    reports = {arm.arm_id: {"observed_trace_sha256": "same"} for arm in arms}
    reports[arms[2].arm_id]["observed_trace_sha256"] = "different"
    result = local.alias_report(arms, reports)
    assert result["status"] == "mismatch"
    assert result["compared_groups"] == 1
    assert result["scientific_evidence"] is False


def test_exact_supervisor_and_windows_redirector(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    identifier = "EXP-A0-ANCESTRY-FIXTURE"
    seed = 1  # engineering subprocess only; no reviewed science
    script = tmp_path / "src/research/a0_comparison_local.py"
    script.parent.mkdir(parents=True)
    script.write_text(
        "import subprocess, sys, os, json\n"
        "from pathlib import Path\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "from src.research import a0_comparison_local as local\n"
        "root=Path(__file__).resolve().parents[2]\n"
        "action, identifier = sys.argv[1:3]\n"
        "if action == 'run':\n"
        "    path = root/'artifacts/a0-cpu-v1/runs/.active.json'\n"
        "    path.parent.mkdir(parents=True,exist_ok=True)\n"
        "    path.write_text(json.dumps({'experiment_id':identifier,'pid':os.getpid()}))\n"
        "    raise SystemExit(subprocess.run([sys.executable,'-I','-B',__file__,"
        "'_worker',identifier,'1'],cwd=root,check=False).returncode)\n"
        "local._parent(root,identifier,int(sys.argv[3]))\n"
        "print('engineering ancestry verified')\n",
        encoding="utf-8",
    )
    actual = subprocess.run(
        [sys.executable, "-I", "-B", str(script), "run", identifier],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert actual.returncode == 0, actual.stderr
    assert "engineering ancestry verified" in actual.stdout

    launcher = tmp_path / "venv/Scripts/python.exe"
    base = tmp_path / "Python/python.exe"
    run = local._run_path(tmp_path, identifier)
    (run.parent / ".active.json").write_text(
        a0.json_bytes({"experiment_id": identifier, "pid": 101}).decode()
    )

    class Process:
        def __init__(
            self,
            pid: int,
            executable: Path,
            argv: list[str],
            parent: Process | None = None,
            cwd: Path = tmp_path,
        ) -> None:
            self.pid = pid
            self.executable = executable
            self.argv = argv
            self.parent_process = parent
            self.directory = cwd

        def exe(self) -> str:
            return str(self.executable)

        def cmdline(self) -> list[str]:
            return self.argv

        def cwd(self) -> str:
            return str(self.directory)

        def parent(self) -> Process | None:
            return self.parent_process

    prefix = [str(launcher), "-I", "-B", str(script)]
    supervisor = Process(101, base, prefix + ["run", identifier])
    worker_argv = prefix + ["_worker", identifier, str(seed)]
    redirector = Process(102, launcher, worker_argv, supervisor)
    worker = Process(103, base, worker_argv, redirector)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "executable", str(launcher))
    monkeypatch.setattr(
        sys, "_base_executable", str(tmp_path / "WindowsApps/python.exe")
    )
    monkeypatch.setattr(psutil, "Process", lambda: worker)
    local._parent(tmp_path, identifier, seed)
    # Direct actual supervisor is still supported; arbitrary intermediaries are not.
    worker.parent_process = supervisor
    local._parent(tmp_path, identifier, seed)
    worker.parent_process = redirector
    for attribute, bad in (
        ("executable", tmp_path / "not-python.exe"),
        ("argv", worker_argv[:-1] + ["2"]),
        ("directory", tmp_path / "other"),
    ):
        old = getattr(redirector, attribute)
        setattr(redirector, attribute, bad)
        with pytest.raises(ValueError, match="exact local supervisor"):
            local._parent(tmp_path, identifier, seed)
        setattr(redirector, attribute, old)
    supervisor.pid = 999
    with pytest.raises(ValueError, match="exact local supervisor"):
        local._parent(tmp_path, identifier, seed)
    supervisor.pid = 101
    supervisor.executable = tmp_path / "another-python.exe"
    with pytest.raises(ValueError, match="exact local supervisor"):
        local._parent(tmp_path, identifier, seed)
    supervisor.executable = base
    redirector.parent_process = Process(104, launcher, worker_argv, supervisor)
    with pytest.raises(ValueError, match="exact local supervisor"):
        local._parent(tmp_path, identifier, seed)
    redirector.parent_process = supervisor
    monkeypatch.setattr(sys, "platform", "linux")
    with pytest.raises(ValueError, match="exact local supervisor"):
        local._parent(tmp_path, identifier, seed)


def test_monitor_atomic_replace_retries_only_windows_sharing_conflicts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monitor = tmp_path / "active-arm.json"
    old = {"arm_id": "previous", "state": "completed"}
    new = {"arm_id": "next", "state": "running"}
    local._active(monitor, old)
    real_replace = local.os.replace
    attempts = 0

    def sharing_error(code: int) -> PermissionError:
        exc = PermissionError("synthetic sharing conflict")
        setattr(exc, "winerror", code)
        return exc

    def transient(source: Path, target: Path) -> None:
        nonlocal attempts
        attempts += 1
        assert authority.read_object(target) == old
        assert authority.read_object(source) == new
        if attempts < 3:
            raise sharing_error(5)
        real_replace(source, target)

    monkeypatch.setattr(local.os, "replace", transient)
    monkeypatch.setattr(local.time, "sleep", lambda _: None)
    local._active(monitor, new)
    assert attempts == 3
    assert authority.read_object(monitor) == new
    assert not monitor.with_suffix(".tmp").exists()

    attempts = 0

    def persistent(source: Path, target: Path) -> None:
        nonlocal attempts
        attempts += 1
        raise sharing_error(32)

    monkeypatch.setattr(local.os, "replace", persistent)
    with pytest.raises(PermissionError):
        local._active(monitor, old)
    assert attempts == 26
    assert authority.read_object(monitor) == new
    assert authority.read_object(monitor.with_suffix(".tmp")) == old


@pytest.mark.skipif(sys.platform != "win32", reason="Windows file-sharing fixture")
def test_monitor_atomic_replace_with_actual_windows_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import threading

    monitor = tmp_path / "active-arm.json"
    local._active(monitor, {"arm_id": "previous"})
    ready = threading.Event()
    release = threading.Event()
    closed = threading.Event()
    conflicts: list[int | None] = []
    real_replace = local.os.replace

    def reader() -> None:
        with monitor.open("rb") as handle:
            assert handle.read()
            ready.set()
            assert release.wait(2)
        closed.set()

    def observed_replace(source: Path, target: Path) -> None:
        try:
            real_replace(source, target)
        except PermissionError as exc:
            conflicts.append(getattr(exc, "winerror", None))
            release.set()
            assert closed.wait(2)
            raise

    monkeypatch.setattr(local.os, "replace", observed_replace)
    worker = threading.Thread(target=reader)
    worker.start()
    try:
        assert ready.wait(2)
        local._active(monitor, {"arm_id": "next"})
    finally:
        release.set()
        worker.join(timeout=2)
    assert not worker.is_alive()
    assert conflicts and all(code in (5, 32, 33) for code in conflicts)
    assert authority.read_object(monitor) == {"arm_id": "next"}
    assert not monitor.with_suffix(".tmp").exists()
