"""Engineering authorization tests: no scientific runner is executed."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import pytest
import yaml

from scripts.authorize_isolated_experiment import (
    AUTHORIZED,
    Protocol,
    authorize_new,
    clean_child_env,
    existing_data,
    require_gate,
    resolve_protocol,
)
from src.ci_provenance import REPOSITORY
from src.dashboard.gate_status import GateStatusBuilder
from src.dashboard.verification import compute_source_tree_digest
from tests.ci_receipt_fixture import synthetic_ci_receipt

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = AUTHORIZED["EXP-SNN005-HOLDOUT-R2-20260919"]
REGRESSIONS = " ".join(PROTOCOL.regression_tests)


def resolve(root: Path) -> Protocol:
    return resolve_protocol(
        root, PROTOCOL.runner, PROTOCOL.verifier, PROTOCOL.experiment_id, REGRESSIONS
    )


def test_existing_exact_registered_preregistration_and_immutable_data() -> None:
    assert resolve(ROOT) == PROTOCOL
    assert existing_data(ROOT, PROTOCOL)


@pytest.mark.parametrize(
    ("runner", "verifier", "experiment_id", "tests"),
    [
        ("../../untrusted.py", PROTOCOL.verifier, PROTOCOL.experiment_id, REGRESSIONS),
        (PROTOCOL.runner, "scripts/other.py", PROTOCOL.experiment_id, REGRESSIONS),
        (PROTOCOL.runner, PROTOCOL.verifier, "../other", REGRESSIONS),
        (
            PROTOCOL.runner,
            PROTOCOL.verifier,
            PROTOCOL.experiment_id,
            REGRESSIONS + " --ignore=tests",
        ),
        (
            PROTOCOL.runner,
            PROTOCOL.verifier,
            PROTOCOL.experiment_id,
            REGRESSIONS + "; unexpected-command",
        ),
        (
            PROTOCOL.runner,
            PROTOCOL.verifier,
            PROTOCOL.experiment_id,
            "tests/test_gate_status.py",
        ),
    ],
)
def test_reject_unregistered_runner_id_or_regression_injection(
    runner: str, verifier: str, experiment_id: str, tests: str
) -> None:
    with pytest.raises(ValueError):
        resolve_protocol(ROOT, runner, verifier, experiment_id, tests)


def create_protocol_files(root: Path) -> None:
    for relative in (PROTOCOL.runner, PROTOCOL.verifier, *PROTOCOL.regression_tests):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# synthetic fixture; never executed\n", encoding="utf-8")
    prereg = root / PROTOCOL.preregistration
    prereg.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / PROTOCOL.preregistration, prereg)


def test_reject_modified_preregistration_and_symlink_paths(tmp_path: Path) -> None:
    create_protocol_files(tmp_path)
    assert resolve(tmp_path) == PROTOCOL
    prereg = tmp_path / PROTOCOL.preregistration
    prereg.write_text(prereg.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        resolve(tmp_path)
    shutil.copyfile(ROOT / PROTOCOL.preregistration, prereg)
    runner = tmp_path / PROTOCOL.runner
    runner.unlink()
    try:
        runner.symlink_to(tmp_path / PROTOCOL.verifier)
    except (OSError, NotImplementedError):
        pytest.skip("filesystem does not support symlinks")
    with pytest.raises(ValueError):
        resolve(tmp_path)


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def create_source_fixture(root: Path) -> tuple[str, str, dict[str, Any]]:
    create_protocol_files(root)
    source = root / "src/module.py"
    source.parent.mkdir(parents=True)
    source.write_text("# synthetic source\n", encoding="utf-8")
    git(root, "init", "-q")
    git(root, "config", "user.name", "Synthetic test")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "add", ".")
    git(root, "commit", "-qm", "synthetic source")
    source_sha = git(root, "rev-parse", "HEAD")
    digest = compute_source_tree_digest(root)
    assert digest is not None
    receipt = synthetic_ci_receipt(source_sha)
    artifact = root / "research/generated/verification/phase_b_gate_status.json"
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "source_freeze": {"commit": source_sha, "tested_tree_digest": digest},
                "continuous_integration": receipt,
                "release_readiness": "ready",  # synthetic unit fixture, not evidence
            }
        ),
        encoding="utf-8",
    )
    git(root, "add", str(artifact.relative_to(root)))
    git(root, "commit", "-qm", "synthetic proof-only commit")
    return source_sha, git(root, "rev-parse", "HEAD"), receipt


def synthetic_ready_gate() -> dict[str, Any]:
    return {
        "scientific_gate": {"overall": "passed"},
        "ci_status": {"status": "passed", "global_release_authorized": True},
        "release_readiness": {"ready": True},
    }


def test_current_linux_technical_receipt_does_not_authorize_new_run(
    tmp_path: Path,
) -> None:
    _, _, _ = create_source_fixture(tmp_path)
    # Use the actual GateStatusBuilder: no real scientific or global approval exists.
    with pytest.raises(ValueError, match="requires actual passed"):
        require_gate(tmp_path)


def test_new_path_rejects_stale_source_failed_gate_and_other_repository(
    tmp_path: Path,
) -> None:
    source_sha, head, receipt = create_source_fixture(tmp_path)
    with patch.object(GateStatusBuilder, "build", return_value=synthetic_ready_gate()):
        assert require_gate(tmp_path) == (source_sha, receipt)
    for repository, ref in [
        ("other/MHRN", "refs/heads/develop"),
        (REPOSITORY, "refs/heads/main"),
    ]:
        with pytest.raises(ValueError, match="trusted current develop"):
            authorize_new(tmp_path, PROTOCOL, lambda _: {}, repository, ref)
    with patch.object(
        GateStatusBuilder,
        "build",
        return_value={**synthetic_ready_gate(), "ci_status": {"status": "failed"}},
    ):
        with pytest.raises(ValueError, match="requires actual passed"):
            require_gate(tmp_path)
    # Clean but changed scientifically relevant source must invalidate old receipt.
    (tmp_path / "src/module.py").write_text("# changed source\n", encoding="utf-8")
    git(tmp_path, "add", "src/module.py")
    git(tmp_path, "commit", "-qm", "changed source")
    assert git(tmp_path, "rev-parse", "HEAD") != head
    with pytest.raises(ValueError, match="Stale"):
        require_gate(tmp_path)


def test_new_path_requires_actual_matching_run_and_current_develop(
    tmp_path: Path,
) -> None:
    _, head, receipt = create_source_fixture(tmp_path)
    # Only the authorization interface is tested. No runner/verifier is called.
    with (
        patch.object(GateStatusBuilder, "build", return_value=synthetic_ready_gate()),
        patch("scripts.authorize_isolated_experiment.develop_head", return_value=head),
        patch(
            "scripts.authorize_isolated_experiment.verify_completed_ci",
            return_value=receipt,
        ) as check,
    ):
        authorize_new(
            tmp_path, PROTOCOL, lambda _: {}, REPOSITORY, "refs/heads/develop"
        )
        check.assert_called_once()
    with patch(
        "scripts.authorize_isolated_experiment.develop_head", return_value="b" * 40
    ):
        with pytest.raises(ValueError, match="Develop moved"):
            authorize_new(
                tmp_path, PROTOCOL, lambda _: {}, REPOSITORY, "refs/heads/develop"
            )
    with (
        patch.object(GateStatusBuilder, "build", return_value=synthetic_ready_gate()),
        patch("scripts.authorize_isolated_experiment.develop_head", return_value=head),
        patch(
            "scripts.authorize_isolated_experiment.verify_completed_ci",
            side_effect=ValueError("CI failed"),
        ),
    ):
        with pytest.raises(ValueError, match="CI failed"):
            authorize_new(
                tmp_path, PROTOCOL, lambda _: {}, REPOSITORY, "refs/heads/develop"
            )
    with (
        patch.object(GateStatusBuilder, "build", return_value=synthetic_ready_gate()),
        patch("scripts.authorize_isolated_experiment.develop_head", return_value=head),
        patch(
            "scripts.authorize_isolated_experiment.verify_completed_ci",
            return_value={**receipt, "run_id": 456},
        ),
    ):
        with pytest.raises(ValueError, match="Actual CI receipt"):
            authorize_new(
                tmp_path, PROTOCOL, lambda _: {}, REPOSITORY, "refs/heads/develop"
            )


def test_already_persisted_data_cannot_be_authorized_for_new_execution(
    tmp_path: Path,
) -> None:
    create_source_fixture(tmp_path)
    data = tmp_path / "research" / "experiments" / PROTOCOL.experiment_id
    data.mkdir(parents=True)
    (data / "manifest.json").write_text("{}\n", encoding="utf-8")
    git(tmp_path, "add", str(data.relative_to(tmp_path)))
    git(tmp_path, "commit", "-qm", "synthetic persisted data")
    assert existing_data(tmp_path, PROTOCOL)
    with pytest.raises(ValueError, match="verified, not re-executed"):
        authorize_new(
            tmp_path, PROTOCOL, lambda _: {}, REPOSITORY, "refs/heads/develop"
        )


def test_child_environment_does_not_receive_workflow_credentials() -> None:
    with patch.dict(
        "os.environ",
        {
            "GH_TOKEN": "synthetic",
            "GITHUB_TOKEN": "synthetic",
            "GITHUB_OUTPUT": "synthetic",
            "ACTIONS_RUNTIME_TOKEN": "synthetic",
            "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "synthetic",
            "MHRN_ORDINARY_TEST": "value",
        },
    ):
        env = clean_child_env()
    assert (
        "GH_TOKEN" not in env
        and "GITHUB_TOKEN" not in env
        and "GITHUB_OUTPUT" not in env
        and "ACTIONS_RUNTIME_TOKEN" not in env
        and "ACTIONS_ID_TOKEN_REQUEST_TOKEN" not in env
    )
    assert env["MHRN_ORDINARY_TEST"] == "value"


def test_reusable_workflow_uses_allowlisted_env_and_no_historical_ci_rewrite() -> None:
    base = ROOT / ".github/workflows"
    workflow = cast(
        dict[str, Any],
        yaml.load(
            (base / "isolated-scientific-experiment.yml").read_text(encoding="utf-8"),
            Loader=yaml.BaseLoader,
        ),
    )
    job = workflow["jobs"]["isolated-experiment"]
    assert job["env"]["MHRN_RUNNER"] == "${{ inputs.runner }}"
    assert all("${{ inputs." not in step.get("run", "") for step in job["steps"])
    steps = cast(list[dict[str, Any]], job["steps"])
    existing = next(
        step
        for step in steps
        if step.get("name") == "Verify already persisted DATA without rerunning"
    )
    execute = next(
        step
        for step in steps
        if step.get("name")
        == "Authorize exact current global gate, execute and revalidate before publishing"
    )
    assert existing["if"] == "steps.protocol.outputs.persisted == 'true'"
    assert execute["if"] == "steps.protocol.outputs.persisted != 'true'"
    assert execute["run"] == "python -m scripts.authorize_isolated_experiment execute"
    for name in ("emb002a-delay-sweep-v4.yml", "emb002a-proprioception-v3.yml"):
        text = (base / name).read_text(encoding="utf-8")
        assert '"release_readiness": "ready"' not in text
        assert "ci_status={" not in text
        assert "Require actual current release gate before new execution" in text
        assert 'status["release_readiness"]["ready"] is not True' in text
