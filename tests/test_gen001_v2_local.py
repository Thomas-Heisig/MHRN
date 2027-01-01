# pyright: reportPrivateUsage=false
"""Orchestration engineering fixtures only: no numerical simulator is invoked."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pytest

from src.research import gen001_v2_authority as authority
from src.research import gen001_v2_execution as execution
from src.research import gen001_v2_local as local
from src.research import gen001_v2_plan as plan

EXPERIMENT = "EXP-GEN001-V2-ENGINEERING"
SYNTHETIC = {"role": "fixture-only", "not_scientific_data": True}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def auth_fixture(root: Path, identifier: str) -> Path:
    return root / "artifacts/gen001-v2/authorization" / (identifier + ".json")


def test_read_only_inspection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(local, "_ROOT", tmp_path)

    def expected(_root: Path, _identifier: str) -> dict[str, Any]:
        return {"source_commit": "fixture"}

    monkeypatch.setattr(authority, "expected_freeze", expected)
    assert local.inspect(tmp_path, EXPERIMENT) == {"source_commit": "fixture"}
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match="unsafe experiment ID"):
        local.inspect(tmp_path, "../escape")


def test_missing_authority_never_writes_or_starts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(local, "_ROOT", tmp_path)

    def no_auth(_root: Path, _identifier: str) -> dict[str, Any]:
        raise ValueError("fixture refused authorization")

    def unexpected(*_args: Any, **_kwargs: Any) -> Any:
        pytest.fail("worker dispatch must not occur")

    monkeypatch.setattr(authority, "validate_authorization", no_auth)
    monkeypatch.setattr(local, "supervise_cpu_child", unexpected)
    with pytest.raises(ValueError, match="refused"):
        local.run_campaign(tmp_path, EXPERIMENT)
    assert not list(tmp_path.iterdir())


def test_idle_and_unique_id_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(local, "_ROOT", tmp_path)
    manifest = tmp_path / "research/experiments/EXP-EXISTING/manifest.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        '{"experiment_status":"running","experiment_id":"EXP-EXISTING"}'
    )
    with pytest.raises(ValueError, match="still running|is running"):
        local.inspect(tmp_path, EXPERIMENT)
    manifest.write_text(
        '{"experiment_status":"completed","experiment_id":"EXP-GEN001-V2-ENGINEERING"}'
    )
    with pytest.raises(ValueError, match="already recorded"):
        local.inspect(tmp_path, EXPERIMENT)


def test_raw_stream_bounds_and_integrity(tmp_path: Path) -> None:
    path = tmp_path / "raw.jsonl"
    one = len(local._json_bytes(SYNTHETIC)) + 1
    writer = local.RawEvents(path, 2 * one)
    writer.append(SYNTHETIC)
    writer.append(SYNTHETIC)
    assert writer.count == 2 and writer.size == 2 * one
    with pytest.raises(ValueError, match="raw-byte limit"):
        writer.append(SYNTHETIC)
    assert local._raw_events(path, writer.size, sha(path)) == [SYNTHETIC, SYNTHETIC]
    with pytest.raises(ValueError, match="size/hash mismatch"):
        local._raw_events(path, writer.size, "0" * 64)
    with pytest.raises(FileExistsError):
        local.RawEvents(path, 2 * one).append(SYNTHETIC)
    invalid = tmp_path / "bad.jsonl"
    invalid.write_bytes(b'{"x":0,"x":1}\n')
    with pytest.raises(ValueError, match="duplicate JSON key"):
        local._raw_events(invalid, invalid.stat().st_size, sha(invalid))


def _install_fixture(root: Path, monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Mock owner receipt and engine; still exercise real worker/readback code."""
    monkeypatch.setattr(local, "_ROOT", root)
    calls: list[int] = []
    auth_path = auth_fixture(root, EXPERIMENT)
    auth_path.parent.mkdir(parents=True)
    auth_data = {
        "source_commit": "fixture",
        "source_sha256": "fixture",
        "plan": {"package_sha256": "fixture"},
        "environment": {"fixture": True},
        "limits": {"fixture": True},
    }
    local._write(auth_path, auth_data)

    def validate(_root: Path, _identifier: str) -> dict[str, Any]:
        return auth_data

    def consume(_root: Path, _identifier: str, expected: dict[str, Any]) -> Path:
        assert expected == auth_data
        consumed = auth_path.with_suffix(".consumed.json")
        local._write(consumed, {"fixture": True})
        return consumed

    def verified(_root: Path, _identifier: str, supplied: dict[str, Any]) -> None:
        assert supplied == auth_data
        assert auth_path.with_suffix(".consumed.json").is_file()

    def mock_reduce(seed: int, events: list[dict[str, Any]]) -> dict[str, Any]:
        assert len(events) == local.SEED_EPISODES and all(
            e == SYNTHETIC for e in events
        )
        return {"fixture_only": True, "seed": seed}

    def aggregate(
        reports: dict[int, dict[str, Any]], invalid: dict[int, str]
    ) -> dict[str, Any]:
        return {
            "valid_count": len(reports),
            "invalid_count": len(invalid),
            "benchmark": None,
            "scientific_evidence": False,
        }

    def evaluate(
        _root: Path, _identifier: str, supplied: dict[str, Any], seed: int, emit: Any
    ) -> dict[str, Any]:
        verified(_root, _identifier, supplied)
        for _ in range(local.SEED_EPISODES):
            emit(SYNTHETIC)
        return {"fixture_only": True, "seed": seed}

    monkeypatch.setattr(authority, "authorization_path", auth_fixture)
    monkeypatch.setattr(authority, "validate_authorization", validate)
    monkeypatch.setattr(authority, "expected_freeze", validate)
    monkeypatch.setattr(authority, "consume_authorization", consume)
    monkeypatch.setattr(authority, "verify_consumed_authorization", verified)
    monkeypatch.setattr(execution, "evaluate_authorized_seed", evaluate)
    monkeypatch.setattr(execution, "reduce_seed_events", mock_reduce)
    monkeypatch.setattr(execution, "aggregate_seed_reports", aggregate)

    def supervisor_parent(
        _root: Path, _identifier: str, _seed: int, _owner_pid: int
    ) -> None:
        return None

    monkeypatch.setattr(local, "_parent_is_supervisor", supervisor_parent)
    return calls


def test_fail_closed_after_one_valid_seed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = _install_fixture(tmp_path, monkeypatch)

    def supervisor(cmd: list[str], **kwargs: Any) -> dict[str, object]:
        seed = int(cmd[-1])
        calls.append(seed)
        assert cmd[-3:-1] == ["_worker", EXPERIMENT]
        assert kwargs["max_rss_bytes"] == 8 * plan.GIB
        assert (
            kwargs["min_free_ram_bytes"]
            == kwargs["min_free_disk_bytes"]
            == 4 * plan.GIB
        )
        assert 0 < kwargs["timeout_seconds"] <= 900
        if seed == plan.SEEDS[1]:
            # Simulate killed worker after a partial raw observation. Retain bytes.
            folder = local._seed_dir(local._run_path(tmp_path, EXPERIMENT), seed)
            (folder / local.RAW).write_bytes(b'{"fixture":"partial"}\n')
            return {"status": "failed", "reason": "wall_timeout", "returncode": 1}
        local._worker(tmp_path, EXPERIMENT, seed)
        return {"status": "completed", "returncode": 0}

    monkeypatch.setattr(local, "supervise_cpu_child", supervisor)
    result = local.run_campaign(tmp_path, EXPERIMENT)
    assert calls == list(plan.SEEDS[:2])
    assert result["status"] == "incomplete_invalid_execution"
    assert result["completed_seeds"] == [plan.SEEDS[0]]
    assert list(result["invalid_seeds"]) == [str(plan.SEEDS[1])]
    assert result["not_run_seeds"] == list(plan.SEEDS[2:])
    assert result["scientific_evidence"] is False
    assert result["verified_episode_count"] == local.SEED_EPISODES
    assert str(plan.SEEDS[1]) in result["invalid_partial_raw_files"]
    run = local._run_path(tmp_path, EXPERIMENT)
    assert (run / "aggregate.json").is_file()
    assert not (run.parent / ".campaign-active.json").exists()
    with pytest.raises(ValueError, match="already reserved"):
        local.run_campaign(tmp_path, EXPERIMENT)
    with pytest.raises((ValueError, FileExistsError)):
        local._worker(tmp_path, EXPERIMENT, plan.SEEDS[0])


def test_exclusive_campaign_marker_does_not_override(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_fixture(tmp_path, monkeypatch)
    active = tmp_path / "artifacts/gen001-v2/runs/.campaign-active.json"
    active.parent.mkdir(parents=True)
    active.write_text('{"existing":"operator review needed"}')
    old = active.read_bytes()
    with pytest.raises(FileExistsError):
        local.run_campaign(tmp_path, EXPERIMENT)
    assert active.read_bytes() == old
    assert not auth_fixture(tmp_path, EXPERIMENT).with_suffix(".consumed.json").exists()


def test_complete_fixed_sequence_synthetic_not_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = _install_fixture(tmp_path, monkeypatch)

    def supervisor(cmd: list[str], **_kwargs: Any) -> dict[str, object]:
        seed = int(cmd[-1])
        calls.append(seed)
        local._worker(tmp_path, EXPERIMENT, seed)
        return {"status": "completed", "returncode": 0}

    monkeypatch.setattr(local, "supervise_cpu_child", supervisor)
    result = local.run_campaign(tmp_path, EXPERIMENT)
    assert calls == list(plan.SEEDS)
    assert result["status"] == "completed_observations"
    assert result["verified_episode_count"] == plan.MAX_EPISODES
    assert len(result["verified_seed_file_hashes"]) == len(plan.SEEDS)
    assert result["review_status"] == "pending_human_review"
    assert result["scientific_evidence"] is False
    assert result["independent_authorship_replication"] is False
    assert result["invalid_seeds"] == {}
    assert result["not_run_seeds"] == []


def test_actual_supervisor_process_chain(tmp_path: Path) -> None:
    """Real process ancestry through the production resource supervisor only.

    This disposable CLI has the exact expected argv shape and invokes only the
    ancestry validator, never _worker, owner authority or a numerical engine.
    On Windows the installed venv creates the real redirector if applicable.
    """
    import json
    import os
    import subprocess
    import sys

    source = local._ROOT
    # The disposable harness uses the pytest environment's installed modules.
    # The real production command is still isolated and unchanged.
    fixture_import_paths = [
        entry for entry in sys.path if entry and Path(entry).is_dir()
    ]
    for scenario in ("valid", "wrong_owner", "wrong_worker_seed"):
        folder = tmp_path / scenario
        script = folder / "src/research/gen001_v2_local.py"
        script.parent.mkdir(parents=True)
        script.write_text(
            f"""import json, os, sys
from pathlib import Path
sys.path.extend({fixture_import_paths!r})
sys.path.insert(0, {str(source)!r})
from src.research import gen001_v2_local as local
from src.research.engineering_supervisor import supervise_cpu_child
import psutil
root = Path(__file__).resolve().parents[2]
identifier = {EXPERIMENT!r}
scenario = {scenario!r}
seed = 95101
if sys.argv[1] == "run":
    owner = os.getpid() + (1 if scenario == "wrong_owner" else 0)
    (root / "marker.txt").write_text(str(owner))
    result = supervise_cpu_child(
        [sys.executable, "-I", "-B", str(Path(__file__)), "_worker", identifier, str(seed)],
        cwd=root, log_path=root / "worker.log", environment=dict(os.environ),
        timeout_seconds=30, max_rss_bytes=1024**3,
        min_free_ram_bytes=1, min_free_disk_bytes=1)
    print(json.dumps(result))
else:
    worker = psutil.Process()
    ancestry = []
    parent = worker.parent()
    while parent is not None and len(ancestry) < 2:
        ancestry.append({{"pid": parent.pid, "exe": parent.exe(), "cmd": parent.cmdline()}})
        parent = parent.parent()
    print(json.dumps({{"worker_pid": worker.pid, "worker_exe": worker.exe(), "ancestry": ancestry}}), flush=True)
    try:
        local._parent_is_supervisor(root, identifier, seed + (1 if scenario == "wrong_worker_seed" else 0), int((root / "marker.txt").read_text()))
    except ValueError as exc:
        print(json.dumps({{"exception": type(exc).__name__, "reason": str(exc)}}), flush=True)
        raise SystemExit(23)
    print("ENGINEERING_ANCESTRY_OK", flush=True)
""",
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(script), "run", EXPERIMENT],
            cwd=folder,
            env=dict(os.environ),
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        log = (folder / "worker.log").read_text(encoding="utf-8")
        assert report["scientific_evidence"] is False
        assert report["cpu_only"] is True
        assert report["peak_sampled_rss"] > 0
        if scenario == "valid":
            assert report["status"] == "completed", log
            assert report["returncode"] == 0
            assert "ENGINEERING_ANCESTRY_OK" in log
            ancestor = json.loads(log.splitlines()[0])
            owner_pid = int((folder / "marker.txt").read_text())
            assert owner_pid in [entry["pid"] for entry in ancestor["ancestry"]]
        else:
            assert report["status"] == "failed", log
            assert report["returncode"] == 23
            assert "ENGINEERING_ANCESTRY_OK" not in log
            refusal = json.loads(log.splitlines()[-1])
            assert refusal == {
                "exception": "ValueError",
                "reason": (
                    "worker lacks fixed local campaign supervisor parent or marker owner"
                    if scenario == "wrong_owner"
                    else "worker argv/cwd does not match fixed local command"
                ),
            }


def test_exact_venv_redirector_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Reject wrong executable, args, working directory, owner and extra hops."""
    import sys

    launcher = tmp_path / "venv/python.exe"
    base = tmp_path / "base/python3.13.exe"
    script = tmp_path / "src/research/gen001_v2_local.py"
    preamble = [str(launcher), "-I", "-B", str(script)]
    supervisor_cmd = [*preamble, "run", EXPERIMENT]
    worker_cmd = [*preamble, "_worker", EXPERIMENT, "95101"]

    class Process:
        def __init__(
            self,
            pid: int,
            argv: list[str],
            executable: Path,
            parent: Process | None = None,
        ):
            self.pid = pid
            self.argv = argv
            self.executable = executable
            self.ancestor = parent
            self.working_dir = tmp_path

        def cmdline(self) -> list[str]:
            return self.argv

        def exe(self) -> str:
            return str(self.executable)

        def cwd(self) -> str:
            return str(self.working_dir)

        def parent(self) -> Process | None:
            return self.ancestor

    supervisor = Process(10, supervisor_cmd, base)
    redirect = Process(11, worker_cmd, launcher, supervisor)
    worker = Process(12, worker_cmd, base, redirect)
    monkeypatch.setattr(sys, "executable", str(launcher))
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(local.psutil, "Process", lambda: worker)
    local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    with pytest.raises(ValueError, match="marker owner"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 11)
    redirect.executable = base
    with pytest.raises(ValueError, match="redirector"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    redirect.executable = launcher
    redirect.argv = [*worker_cmd[:-1], "95102"]
    with pytest.raises(ValueError, match="redirector"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    redirect.argv = worker_cmd
    redirect.working_dir = tmp_path / "wrong"
    with pytest.raises(ValueError, match="redirector"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    redirect.working_dir = tmp_path
    redirect.ancestor = Process(13, worker_cmd, launcher, supervisor)
    with pytest.raises(ValueError, match="marker owner"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    redirect.ancestor = supervisor
    monkeypatch.setattr(sys, "platform", "linux")
    with pytest.raises(ValueError, match="redirector"):
        local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
    worker.ancestor = supervisor
    local._parent_is_supervisor(tmp_path, EXPERIMENT, 95101, 10)
