"""Prove that verification refresh cannot turn an old/failed CI run green."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any, cast

import pytest

from scripts.resolve_verification_ci import API_ROOT, resolve_ci_receipt
from src.ci_provenance import REPOSITORY, WORKFLOW_NAME, WORKFLOW_PATH, valid_ci_receipt
from src.dashboard.gate_status import GateStatusBuilder
from src.dashboard.verification import compute_source_tree_digest
from tests.ci_receipt_fixture import synthetic_ci_receipt

SHA = "a" * 40


class Api:
    """Only synthetic responses matching the real GitHub REST API shape."""

    def __init__(self) -> None:
        receipt = synthetic_ci_receipt(SHA)
        self.sha = SHA
        repository = {"full_name": REPOSITORY}
        self.workflow = {
            "id": receipt["workflow_id"],
            "name": WORKFLOW_NAME,
            "path": WORKFLOW_PATH,
        }
        self.run: dict[str, Any] = {
            "id": receipt["run_id"],
            "name": WORKFLOW_NAME,
            "path": WORKFLOW_PATH,
            "repository": repository,
            "head_repository": repository,
            **{
                key: receipt[key]
                for key in (
                    "workflow_id",
                    "event",
                    "head_branch",
                    "head_sha",
                    "status",
                    "conclusion",
                    "run_number",
                    "run_attempt",
                )
            },
        }
        self.jobs: list[dict[str, Any]] = [
            {"name": name, **raw} for name, raw in receipt["jobs"].items()
        ]
        self.history: list[dict[str, Any]] = [self.run]
        self.move_after_jobs = False
        self.rerun_after_jobs = False

    def event(self) -> dict[str, Any]:
        return {
            "repository": {"full_name": REPOSITORY},
            "workflow_run": deepcopy(self.run),
        }

    def get(self, path: str) -> dict[str, Any]:
        if path == f"{API_ROOT}/git/ref/heads/develop":
            return {
                "ref": "refs/heads/develop",
                "object": {"type": "commit", "sha": self.sha},
            }
        if path == f"{API_ROOT}/actions/workflows/ci.yml":
            return deepcopy(self.workflow)
        if path.startswith(f"{API_ROOT}/actions/workflows/ci.yml/runs?"):
            return {
                "total_count": len(self.history),
                "workflow_runs": deepcopy(self.history),
            }
        if path == f"{API_ROOT}/actions/runs/123":
            return deepcopy(self.run)
        if path == f"{API_ROOT}/actions/runs/123/attempts/2/jobs?per_page=100&page=1":
            result = {"total_count": len(self.jobs), "jobs": deepcopy(self.jobs)}
            if self.move_after_jobs:
                self.sha = "b" * 40
            if self.rerun_after_jobs:
                self.run["run_attempt"] = 3
            return result
        raise AssertionError(f"Unexpected API request: {path}")

    def resolve(self, event: dict[str, Any] | None = None) -> dict[str, Any]:
        return resolve_ci_receipt(
            self.get, "workflow_run", event or self.event(), "refs/heads/main", "b" * 40
        )


def test_exact_successful_develop_push_and_only_opt_in_skip() -> None:
    api = Api()
    result = api.resolve()
    assert result == synthetic_ci_receipt(SHA)
    assert valid_ci_receipt(result, SHA)
    api.run["path"] = f"{WORKFLOW_PATH}@develop"
    assert api.resolve() == result
    api.run["path"] = f"{WORKFLOW_PATH}@refs/heads/develop"
    assert api.resolve() == result


def test_manual_dispatch_needs_same_current_develop_and_verified_run() -> None:
    api = Api()
    event = {"repository": {"full_name": REPOSITORY}, "inputs": {"ci_run_id": "123"}}
    assert resolve_ci_receipt(
        api.get, "workflow_dispatch", event, "refs/heads/develop", SHA
    ) == synthetic_ci_receipt(SHA)
    with pytest.raises(ValueError):
        resolve_ci_receipt(api.get, "workflow_dispatch", event, "refs/heads/main", SHA)
    with pytest.raises(ValueError):
        resolve_ci_receipt(
            api.get, "workflow_dispatch", event, "refs/heads/develop", "b" * 40
        )
    event["inputs"]["ci_run_id"] = "no"
    with pytest.raises(ValueError):
        resolve_ci_receipt(
            api.get, "workflow_dispatch", event, "refs/heads/develop", SHA
        )


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("event", "pull_request"),
        ("event", "workflow_dispatch"),
        ("head_branch", "main"),
        ("head_sha", "b" * 40),
        ("status", "in_progress"),
        ("conclusion", "failure"),
        ("name", "Verification Refresh"),
        ("path", ".github/workflows/other.yml"),
        ("workflow_id", 33),
        ("head_repository", {"full_name": "other/MHRN"}),
        ("repository", {"full_name": "other/MHRN"}),
    ],
)
def test_reject_api_mismatch_even_when_trigger_claims_success(
    key: str, value: Any
) -> None:
    api = Api()
    event = api.event()
    api.run[key] = value
    with pytest.raises(ValueError):
        api.resolve(event)


def test_reject_fork_or_untrusted_trigger_before_checkout() -> None:
    api = Api()
    event = api.event()
    event["workflow_run"]["head_repository"] = {"full_name": "other/MHRN"}
    with pytest.raises(ValueError):
        api.resolve(event)
    with pytest.raises(ValueError):
        resolve_ci_receipt(
            api.get, "pull_request", api.event(), "refs/heads/develop", SHA
        )


@pytest.mark.parametrize(
    "name", ["security", "ci-status", "build", "docker", "tests (3.13)"]
)
def test_reject_missing_required_job(name: str) -> None:
    api = Api()
    api.jobs = [job for job in api.jobs if job["name"] != name]
    with pytest.raises(ValueError):
        api.resolve()


@pytest.mark.parametrize("conclusion", ["failure", "cancelled", "skipped", "neutral"])
def test_reject_security_failure_or_skip(conclusion: str) -> None:
    api = Api()
    next(job for job in api.jobs if job["name"] == "security")[
        "conclusion"
    ] = conclusion
    with pytest.raises(ValueError):
        api.resolve()


def test_reject_opt_in_job_failure_duplicate_and_previous_attempt() -> None:
    api = Api()
    next(job for job in api.jobs if job["name"] == "large-storage")[
        "conclusion"
    ] = "failure"
    with pytest.raises(ValueError):
        api.resolve()
    api = Api()
    api.jobs.append(deepcopy(api.jobs[0]))
    with pytest.raises(ValueError):
        api.resolve()
    api = Api()
    api.jobs[0]["run_attempt"] = 1
    with pytest.raises(ValueError):
        api.resolve()


def test_reject_moving_develop_changed_attempt_or_newer_same_head_run() -> None:
    api = Api()
    api.move_after_jobs = True
    with pytest.raises(ValueError):
        api.resolve()
    api = Api()
    api.rerun_after_jobs = True
    with pytest.raises(ValueError):
        api.resolve()
    api = Api()
    api.history.append({**api.run, "id": 456, "run_number": 5, "conclusion": "failure"})
    with pytest.raises(ValueError):
        api.resolve()


def test_dashboard_rejects_legacy_refresh_receipt_and_tampered_jobs(
    tmp_path: Path,
) -> None:
    source = tmp_path / "src" / "module.py"
    source.parent.mkdir()
    source.write_text("value = 1\n", encoding="utf-8")
    digest = compute_source_tree_digest(tmp_path)
    artifact = tmp_path / "research/generated/verification/phase_b_gate_status.json"
    artifact.parent.mkdir(parents=True)
    receipt = synthetic_ci_receipt(SHA)

    def check(schema: int, ci: dict[str, Any]) -> str:
        artifact.write_text(
            json.dumps(
                {
                    "schema_version": schema,
                    "source_freeze": {"commit": SHA, "tested_tree_digest": digest},
                    "continuous_integration": ci,
                }
            ),
            encoding="utf-8",
        )
        status = cast(
            dict[str, Any], GateStatusBuilder(repo_root=tmp_path).build()["ci_status"]
        )
        return cast(str, status["status"])

    assert check(2, receipt) == "passed"
    assert (
        check(
            1,
            {
                "workflow": "Verification Refresh #1",
                "run_id": 123,
                "head_sha": SHA,
                "conclusion": "success",
            },
        )
        == "unknown"
    )
    receipt["jobs"]["security"]["conclusion"] = "failure"
    assert check(2, receipt) == "unknown"


def test_verification_workflow_uses_completed_ci_receipt_and_exact_checkout() -> None:
    import ast
    import subprocess

    import yaml

    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github/workflows/verification-refresh.yml"
    )
    workflow = cast(
        dict[str, Any],
        yaml.load(workflow_path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader),
    )
    assert set(workflow["on"]) == {"workflow_run", "workflow_dispatch"}
    assert workflow["on"]["workflow_run"] == {
        "workflows": [WORKFLOW_NAME],
        "types": ["completed"],
        "branches": ["develop"],
    }
    resolve = workflow["jobs"]["resolve"]
    assert resolve["permissions"] == {"contents": "read", "actions": "read"}
    assert "workflow_run.event == 'push'" in resolve["if"]
    assert (
        "workflow_run.head_repository.full_name == github.repository" in resolve["if"]
    )
    assert resolve["steps"][0]["with"]["ref"] == "${{ github.workflow_sha }}"
    refresh = workflow["jobs"]["refresh"]
    assert refresh["needs"] == "resolve"
    assert (
        refresh["steps"][0]["with"]["ref"] == "${{ needs.resolve.outputs.source_sha }}"
    )
    assert refresh["steps"][0]["with"]["persist-credentials"] == "false"
    steps = cast(list[dict[str, Any]], refresh["steps"])
    final_ci = next(step for step in steps if step.get("id") == "final_ci")
    publisher = next(
        step for step in steps if step.get("name") == "Publish verified gate provenance"
    )
    assert final_ci["run"] == "python -m scripts.resolve_verification_ci"
    prepare = next(
        step
        for step in steps
        if step.get("name") == "Prepare verified local Linux Pillow backport"
    )
    verify_before = next(
        step
        for step in steps
        if step.get("name") == "Verify the actual installed Linux runtime before tests"
    )
    generators = next(
        step
        for step in steps
        if step.get("name") == "Regenerate source-bound verification"
    )
    verify_after = next(
        step
        for step in steps
        if step.get("name")
        == "Verify the actual installed runtime again after native proofs"
    )
    assert prepare["with"]["phase"] == "prepare"
    assert verify_before["with"]["phase"] == "verify"
    assert (
        steps.index(prepare)
        < steps.index(verify_before)
        < steps.index(generators)
        < steps.index(verify_after)
        < steps.index(final_ci)
    )
    assert (
        'install_guard.py verify --output "$MHRN_BACKPORT_DIR"' in verify_after["run"]
    )
    assert (
        publisher["env"]["VERIFIED_CI_RECEIPT"]
        == "${{ steps.final_ci.outputs.receipt }}"
    )
    assert (
        publisher["env"]["INITIAL_CI_RECEIPT"] == "${{ needs.resolve.outputs.receipt }}"
    )
    publish_script = cast(str, publisher["run"])
    assert '"continuous_integration": receipt' in publish_script
    assert '"verification_refresh": {' in publish_script
    assert "not valid_ci_receipt(receipt, source_commit)" in publish_script
    assert "receipt != initial_receipt" in publish_script
    assert '"conclusion": "success"' not in publish_script
    ast.parse(publish_script.split("python - <<'PY'\n", 1)[1].rsplit("\nPY", 1)[0])
    commit_script = cast(str, steps[-1]["run"])
    assert "git push origin HEAD:refs/heads/develop" in commit_script
    assert "--force" not in commit_script
    assert (
        commit_script.count("git ls-remote --exit-code origin refs/heads/develop") >= 2
    )
    assert (
        subprocess.run(
            ["bash", "-n"], input=commit_script.encode("utf-8"), check=False
        ).returncode
        == 0
    )


def test_scoped_linux_runtime_proves_technical_ci_but_not_global_release() -> None:
    from unittest.mock import patch

    from src.ci_provenance import valid_linux_verification_environment
    from src.dashboard.gate_status import G_PASSED

    # Synthetic fixture for the actual receipt schema, never an installed package or evidence claim.
    environment: dict[str, Any] = {
        "decision": "VERIFIED_LINUX_TECHNICAL_RUNTIME_ONLY",
        "backport": "13.0.0+mhrn.cve2026137940.1",
        "published_base": "13.0.0",
        "native_abi_version": "13.0.0",
        "advisory": "CVE-2026-137940",
        "python_abi": "cp313",
        "official_release": False,
        "global_release_authorized": False,
        "native_rebuild_byte_identical": True,
        "wheel_rebuild_byte_identical": True,
        "independent_rebuild_verified": True,
        "installed_wheel_and_record": "verified",
        "actual_native_regression": "passed",
        "pip_check": "passed",
        "upstream_commit": "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08",
        "official_source_sha256": "cdcd1ba258178f7356d74170c9a81ba4eab6a5d55748bc402a5a2a6fe6be3510",
        "upstream_patch_sha256": "53975af1d4e10057ac91a745343b91dc259d60ce4ee101f68459c107fedce035",
        "official_wheel_sha256": "5f56499c1a74d2b862beb0c33b8016f99d095858455df9d21583bbbc1c15b582",
        "wheel_sha256": "a" * 64,
        "patched_extension_sha256": "b" * 64,
        "actual_loaded_extension_sha256": "b" * 64,
    }
    assert valid_linux_verification_environment(environment)
    environment["actual_loaded_extension_sha256"] = "c" * 64
    assert not valid_linux_verification_environment(environment)
    environment["actual_loaded_extension_sha256"] = "b" * 64
    environment["global_release_authorized"] = True
    assert not valid_linux_verification_environment(environment)
    # Exercise only the release-readiness combination; no scientific proof is produced.
    with patch.object(GateStatusBuilder, "_overall_status", return_value=G_PASSED):
        result = GateStatusBuilder().build(
            ci_status={
                "status": "passed",
                "source": "github_actions_completed_ci",
                "runtime_scope": "linux_technical_runtime_only",
                "global_release_authorized": False,
            }
        )
    readiness = cast(dict[str, Any], result["release_readiness"])
    assert readiness["scientific_gate"] == G_PASSED
    assert readiness["ci_status"] == "passed"
    assert readiness["ready"] is False
    assert readiness["overall"] == "not_ready"
    assert readiness["blockers"] == [
        "Global runtime/package deployment scope is not verified"
    ]


def test_scoped_pillow_release_profile_fail_closed(tmp_path: Path) -> None:
    from shutil import copyfile

    from scripts.security.pillow_backport.check_release_profile import (
        LOCK,
        PLATFORMS,
        PROFILE,
        check,
    )

    checkout = Path(__file__).resolve().parents[1]
    check(checkout)
    files = [
        "pyproject.toml",
        "requirements.txt",
        ".github/dependabot.yml",
        "scripts/security/pillow_backport/public-distribution.json",
        "scripts/security/pillow_backport/upstream-f1d7ae175.patch.b64",
    ]
    for name in files:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(checkout / name, target)
    import tomllib

    version = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["version"]
    metadata = tmp_path / "releases/current.json"
    metadata.parent.mkdir()
    record = {
        "pep440": version,
        "release_distribution": {
            "profile": PROFILE,
            "supported_platforms": PLATFORMS,
            "global_release_authorized": False,
            "public_package_upload": False,
            "pillow_lock": LOCK,
        },
    }
    metadata.write_text(json.dumps(record), encoding="utf-8")
    check(tmp_path, True)
    record["release_distribution"]["global_release_authorized"] = True
    metadata.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError, match="metadata"):
        check(tmp_path, True)
    package = tmp_path / "pyproject.toml"
    package.write_text(
        package.read_text(encoding="utf-8").replace(LOCK, "Pillow>=13.0.0"),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="dependency"):
        check(tmp_path)


def test_frozen_install_workflows_keep_native_guard() -> None:
    import re

    import yaml
    from packaging.requirements import Requirement

    root = Path(__file__).resolve().parents[1]
    rule = Requirement("Pillow==13.0.0+mhrn.cve2026137940.1")
    assert "13.0.0" not in rule.specifier
    assert "13.0.0+mhrn.cve2026137940.1" in rule.specifier
    assert "13.1.0" not in rule.specifier
    for path in (root / ".github/workflows").glob("*.yml"):
        source = path.read_text(encoding="utf-8")
        if path.name in {
            "ci.yml",
            "verification-refresh.yml",
            "pillow-backport-calibration.yml",
        }:
            # These have separate, explicitly tested native build/control paths.
            continue
        for name, job in yaml.safe_load(source).get("jobs", {}).items():
            steps = job.get("steps", [])
            for index, step in enumerate(steps):
                if not re.search(r"pip install -e [\'\"]?\.", str(step.get("run", ""))):
                    continue
                prepare = [
                    i
                    for i, x in enumerate(steps)
                    if x.get("uses") == "./.github/actions/mhrn-pillow-backport"
                    and x.get("with", {}).get("phase") == "prepare"
                ]
                verify = [
                    i
                    for i, x in enumerate(steps)
                    if x.get("uses") == "./.github/actions/mhrn-pillow-backport"
                    and x.get("with", {}).get("phase") == "verify"
                ]
                assert any(i < index for i in prepare) and any(
                    i > index for i in verify
                ), (path.name, name)
