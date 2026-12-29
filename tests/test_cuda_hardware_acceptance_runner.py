"""Contract and execution tests for the physical CUDA acceptance runner."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import run_cuda_hardware_acceptance as runner

ROOT = Path(__file__).resolve().parents[1]


def test_cuda_hardware_runner_exposes_canonical_fe3_and_builder_bridge() -> None:
    source = (ROOT / "scripts" / "run_cuda_hardware_acceptance.py").read_text(
        encoding="utf-8"
    )
    assert '"--include-fe3"' in source
    assert '"BUILDER_D3C_BRIDGE"' in source
    assert '"FROZEN_ENVIRONMENT_FE3_CPU_CUDA_D3C"' in source
    assert '"full_fe3_accepted": full_fe3_accepted' in source
    assert "scripts.run_fe_acceptance" in source
    assert "test_full_pan_builder_hardware_d3" in source
    assert "FE3_DETERMINISTIC_TARGET_V1.json" in source
    assert "HARDWARE_ACCEPTANCE_" in source


def test_frozen_environment_cli_executes_cuda_only_when_explicitly_enabled() -> None:
    source = (ROOT / "scripts" / "run_fe_acceptance.py").read_text(encoding="utf-8")
    assert '"--require-cuda"' in source
    assert "MHRN_TEST_CUDA_HARDWARE" in source
    assert "run_fe3_backend_parity" in source
    assert "CPUReferenceBackend" in source
    assert "CUDABackend" in source
    assert "REQUIRES_MHRN_TEST_CUDA_HARDWARE" in source


def test_frozen_environment_cli_module_runs_without_pythonpath() -> None:
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("MHRN_TEST_CUDA_HARDWARE", None)
    manifest = (
        ROOT
        / "research"
        / "verification"
        / "frozen_environment"
        / "FE3_DETERMINISTIC_TARGET_V1.json"
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.run_fe_acceptance",
            "--manifest",
            str(manifest),
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout)["passed"] is True


@pytest.mark.parametrize("stdout", ["no report", '{"passed": false}'])
def test_reported_acceptance_must_be_explicitly_successful(
    monkeypatch: pytest.MonkeyPatch, stdout: str
) -> None:
    monkeypatch.setattr(
        runner.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args, 0, stdout, ""),
    )
    result = runner._run_command_case(
        label="test", command=["fake"], env={}, parse_report=True
    )
    assert result["passed"] is False


@pytest.mark.parametrize("cuda_status", ["NOT_REQUESTED", "PASS"])
def test_fe3_requires_reported_cuda_pass(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, cuda_status: str
) -> None:
    commands: list[list[str]] = []
    monkeypatch.setattr(runner, "_gpu_identity", lambda: "test GPU")
    monkeypatch.setattr(runner, "_run_pytest_case", lambda **kwargs: {"passed": True})

    def run_case(**kwargs: object) -> dict[str, object]:
        command = kwargs["command"]
        assert isinstance(command, list)
        commands.append(command)
        return {
            "passed": True,
            "report": {"passed": True, "cuda_d3": cuda_status},
        }

    monkeypatch.setattr(runner, "_run_command_case", run_case)
    monkeypatch.setattr(
        sys, "argv", ["runner", "--include-fe3", "--output-dir", str(tmp_path)]
    )
    if cuda_status == "PASS":
        assert runner.main() == 0
    else:
        with pytest.raises(SystemExit) as error:
            runner.main()
        assert error.value.code == 1
    assert commands[0][1:3] == ["-m", "scripts.run_fe_acceptance"]
