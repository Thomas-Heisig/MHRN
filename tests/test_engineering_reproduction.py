from pathlib import Path

import pytest

from src.research.engineering_reproduction import (
    TAG,
    check_native_receipt,
    check_published_release,
)


def test_published_release_requires_peeled_exact_remote_tag():
    commit = "a" * 40
    url = f"https://github.com/Thomas-Heisig/MHRN/releases/tag/{TAG}"
    release = {
        "tag_name": TAG,
        "draft": False,
        "published_at": "2026-12-30T12:00:00Z",
        "html_url": url,
    }
    refs = f"{'b'*40} refs/tags/{TAG}\n{commit} refs/tags/{TAG}^{{}}"
    check_published_release(release, commit, refs)
    with pytest.raises(ValueError, match="checkout differ"):
        check_published_release(release, "c" * 40, refs)
    with pytest.raises(ValueError, match="published"):
        check_published_release({**release, "draft": True}, commit, refs)
    with pytest.raises(ValueError, match="not found"):
        check_published_release(release, commit, "")


def test_fake_native_receipt_fails_closed(tmp_path: Path):
    with pytest.raises(ValueError, match="exact checks"):
        check_native_receipt({"global_release_authorized": True}, tmp_path, "a" * 64)


def test_digest_bound_native_artifact_verification_rejects_tampering(tmp_path: Path):
    import hashlib
    import json

    from src.research.engineering_reproduction import verify_native_artifacts

    data = tmp_path / "DATA"
    analysis = tmp_path / "analysis"
    raw = data / "raw"
    raw.mkdir(parents=True)
    analysis.mkdir()
    raw_path = raw / "one.json.gz"
    raw_path.write_bytes(b"synthetic raw bytes")
    (data / "runs_index.json").write_text(
        json.dumps(
            {
                "run_count": 1,
                "runs": [
                    {
                        "seed": 101,
                        "path": "DATA/raw/one.json.gz",
                        "size_bytes": raw_path.stat().st_size,
                        "sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
                    }
                ],
            }
        )
    )
    for relative in [
        "DATA/runs_compact.json",
        "analysis/ai_packet.json",
        "analysis/ai_packet_digest.json",
        "workflow.json",
        "report.md",
        "analysis/statistics.json",
    ]:
        (tmp_path / relative).write_bytes(b"fixture")
    names = [
        "DATA/raw/one.json.gz",
        "DATA/runs_compact.json",
        "DATA/runs_index.json",
        "analysis/ai_packet.json",
        "analysis/ai_packet_digest.json",
    ]
    digest = hashlib.sha256()
    for name in sorted(names):
        digest.update(name.encode())
        digest.update(b"\0")
        digest.update((tmp_path / name).read_bytes())
        digest.update(b"\0")
    native = {
        "artifacts": {},
        "provenance_digests": {"data": digest.hexdigest()},
        "execution_contract": {
            "protocol": "fixture",
            "ticks_requested": 12,
            "tick_validation": {"status": "SATISFIED"},
        },
    }
    plan = {"protocol": "fixture", "ticks": 12, "tick_aware": True, "seeds": [101]}
    assert len(verify_native_artifacts(tmp_path, native, plan)) == 8
    raw_path.write_bytes(b"tampered raw bytes")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        verify_native_artifacts(tmp_path, native, plan)


def test_run_one_requires_explicit_confirmation_before_any_files(tmp_path: Path):
    from src.research.engineering_reproduction import run_one

    with pytest.raises(ValueError, match="Explicit confirmation"):
        run_one(tmp_path, tmp_path, tmp_path, tmp_path, "fixture", "manifest.json")
    assert not list(tmp_path.iterdir())


def test_run_one_timeout_retains_noncanonical_failed_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    import json

    from src.research import engineering_reproduction as mod

    checkout = tmp_path / "release"
    checkout.mkdir()
    python = tmp_path / "runtime/private-python.exe"
    python.parent.mkdir()
    python.touch()
    build = tmp_path / "native-build"
    build.mkdir()
    commit = "a" * 40
    plan = {
        "protocol": "fixture",
        "question_id": "RQ-SYN",
        "hypothesis_id": "H-SYN",
        "seeds": [101],
        "ticks": 10,
        "tick_aware": True,
        "original_design_mode": "CONFIRMATORY",
    }
    lineage = {
        "original_path": "research/experiments/EXP-OLD/manifest.json",
        "original_sha256": "b" * 64,
    }
    monkeypatch.setattr(
        mod,
        "preflight",
        lambda *a: {
            "status": "preflight_verified_no_execution_yet",
            "release_commit": commit,
            "native_runtime": {},
            "loaded_runtime": {},
            "actual_scoped_release_receipts": {},
        },
    )
    monkeypatch.setattr(mod, "_clean", lambda *a: commit)
    monkeypatch.setattr(mod, "recheck_runtime", lambda *a: {})
    monkeypatch.setattr(mod, "_historical_lineage", lambda *a: lineage)
    monkeypatch.setattr(mod, "check_actual_git_ref", lambda *a: None)
    monkeypatch.setattr(mod, "verify_published_scoped_receipts", lambda *a: {})
    monkeypatch.setattr(mod, "_copy_frozen_tree", lambda *a: None)
    monkeypatch.setattr(
        mod.subprocess, "check_output", lambda *a, **k: json.dumps(plan)
    )

    def fake_supervisor(*a, **kw):
        assert "GH_TOKEN" not in kw["environment"]
        assert kw["timeout_seconds"] == 900
        return {"status": "failed", "reason": "wall_timeout"}

    monkeypatch.setattr(mod, "supervise_cpu_child", fake_supervisor)
    result = mod.run_one(
        checkout,
        tmp_path,
        python,
        build,
        "fixture",
        lineage["original_path"],
        confirm=True,
    )
    assert result["experiment_status"] == "failed"
    assert result["validity"]["valid"] is False
    assert result["engineering_observation_valid"] is False
    assert result["scientific_evidence"] is False
    assert result["native_supervisor"]["reason"] == "wall_timeout"
    fresh = (
        tmp_path
        / "observation/research/experiments"
        / result["experiment_id"]
        / "manifest.json"
    )
    assert json.loads(fresh.read_text()) == result
    assert list(checkout.iterdir()) == []
    with pytest.raises(FileExistsError):
        mod.run_one(
            checkout,
            tmp_path,
            python,
            build,
            "fixture",
            lineage["original_path"],
            confirm=True,
        )


def test_actual_scoped_proof_requires_exact_jobs_and_immutable_source():
    from typing import Any

    from src.ci_provenance import REQUIRED_JOBS
    from src.research import engineering_reproduction as mod

    root = f"/repos/{mod.REPOSITORY}"
    receipt_fixture: dict[str, dict[str, Any]] = {}
    for run_id, commit, branch, event, name, file, required, workflow_id in (
        (
            mod.MAIN_CI_RUN,
            mod.RELEASE_COMMIT,
            "main",
            "push",
            "Continuous Integration",
            "ci.yml",
            REQUIRED_JOBS,
            1,
        ),
        (
            mod.REFRESH_RUN,
            mod.SOURCE_FREEZE,
            "develop",
            "workflow_dispatch",
            "Verification Refresh",
            "verification-refresh.yml",
            {"resolve", "refresh"},
            2,
        ),
    ):
        workflow_path = f".github/workflows/{file}"
        url = f"{root}/actions/runs/{run_id}"
        receipt_fixture[url] = {
            "id": run_id,
            "head_sha": commit,
            "head_branch": branch,
            "event": event,
            "name": name,
            "path": workflow_path,
            "workflow_id": workflow_id,
            "repository": {"full_name": mod.REPOSITORY},
            "head_repository": {"full_name": mod.REPOSITORY},
            "status": "completed",
            "conclusion": "success",
            "run_attempt": 1,
        }
        receipt_fixture[f"{root}/actions/workflows/{file}"] = {
            "id": workflow_id,
            "name": name,
            "path": workflow_path,
        }
        jobs = [
            {
                "id": i + 1,
                "name": job,
                "run_id": run_id,
                "run_attempt": 1,
                "head_sha": commit,
                "status": "completed",
                "conclusion": "skipped" if job == "large-storage" else "success",
            }
            for i, job in enumerate(sorted(required))
        ]
        receipt_fixture[f"{url}/attempts/1/jobs?per_page=100&page=1"] = {
            "jobs": jobs,
            "total_count": len(jobs),
        }
    result = mod.verify_published_scoped_receipts(lambda path: receipt_fixture[path])
    assert result["main_ci"]["head_sha"] == mod.RELEASE_COMMIT
    assert result["verification_refresh"]["head_sha"] == mod.SOURCE_FREEZE
    main_jobs = receipt_fixture[
        f"{root}/actions/runs/{mod.MAIN_CI_RUN}/attempts/1/jobs?per_page=100&page=1"
    ]["jobs"]
    main_jobs[0]["conclusion"] = "failure"
    with pytest.raises(ValueError, match="job failed"):
        mod.verify_published_scoped_receipts(lambda path: receipt_fixture[path])
    proof = {
        "source_commit": mod.SOURCE_FREEZE,
        "tree_digest": mod.TREE_DIGEST,
        "ci_run": mod.DEVELOP_CI_RUN,
        "refresh_run": mod.REFRESH_RUN,
        "gate_counts": {"gate_a": 22, "gate_b": 24, "gate_c": 17},
        "global_release_authorized": False,
        "scope": mod.SCOPE,
    }
    mod.check_pinned_source_proof(proof)
    with pytest.raises(ValueError, match="immutable release"):
        mod.check_pinned_source_proof({**proof, "tree_digest": "0" * 64})
