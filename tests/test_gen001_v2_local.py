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

    def supervisor_parent(_root: Path, _identifier: str) -> None:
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
