"""Non-scientific fixture regressions: no actual simulation, no historical files."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from src.dashboard import playground_api
from src.playground import service
from src.playground.cancellation import CancellationToken, RunCancelled
from src.playground.pan.sandbox import PANEmbodiedSandboxSession
from src.playground.persist import session_recorder
from src.playground.persist.session_replayer import replay_session


def _payload(session_id: str) -> dict[str, Any]:
    return {
        "session_id": session_id,
        "config": {"name": session_id},
        "manifest": {"class": "PLAYGROUND", "scientific_evidence": False},
        "metrics": {"total_spikes": 2},
    }


def test_read_only_page_preserves_expired_unreadable_history(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(session_recorder, "RETENTION_DAYS", 1)
    old = tmp_path / "PG-OLD.json"
    old.write_text(json.dumps(_payload("PG-OLD")), encoding="utf-8")
    broken = tmp_path / "PG-BROKEN.json"
    broken.write_text("{", encoding="utf-8")
    os.utime(old, (1_000_000, 1_000_000))
    before = {
        p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in tmp_path.iterdir()
    }
    data = session_recorder.list_session_page(tmp_path, limit=1, page=1)
    assert data["pagination"] == {"page": 1, "limit": 1, "total": 2, "pages": 2}
    assert data["sessions"][0]["readable"] is False
    second = session_recorder.list_session_page(tmp_path, limit=1, page=2)
    assert second["sessions"][0]["session_id"] == "PG-OLD"
    assert before == {
        p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in tmp_path.iterdir()
    }


def test_age_and_count_archive_exact_original_bytes_and_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(session_recorder, "MAX_SESSION_FILES", 1)
    old = session_recorder.record_session("PG-OLD", _payload("PG-OLD"), tmp_path)
    payload = old.read_bytes()
    os.utime(old, (1_000_000, 1_000_000))
    new = session_recorder.record_session("PG-RECENT", _payload("PG-RECENT"), tmp_path)
    archived = tmp_path / session_recorder.ARCHIVE_DIR / old.name
    assert archived.read_bytes() == payload
    assert new.is_file()
    assert replay_session("PG-OLD", tmp_path) == _payload("PG-OLD")
    data = session_recorder.list_session_page(tmp_path)
    assert data["retention"]["auto_delete"] is False
    assert {r["storage"] for r in data["sessions"]} == {"active", "archive"}
    with pytest.raises(FileExistsError):
        session_recorder.record_session("PG-OLD", _payload("OTHER"), tmp_path)
    assert archived.read_bytes() == payload


def test_failed_write_does_not_move_previous_history(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old = session_recorder.record_session("PG-OLD", _payload("PG-OLD"), tmp_path)
    os.utime(old, (1_000_000, 1_000_000))
    monkeypatch.setattr(session_recorder, "MAX_SESSION_BYTES", 30)
    with pytest.raises(ValueError, match="persistence limit"):
        session_recorder.record_session("PG-NEW", _payload("PG-NEW"), tmp_path)
    assert old.is_file()
    assert not (tmp_path / session_recorder.ARCHIVE_DIR).exists()


def test_completed_ensemble_record_is_replayable_with_requested_seeds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []

    def single(config: Any, token: Any, progress: Any) -> dict[str, object]:
        calls.append((config.seed, config.persist, config.ensemble_runs))
        payload = _payload(f"PG-{config.seed}")
        payload["metrics"] = {
            "total_spikes": config.seed,
            "active_fraction": 0.5,
            "mean_rate_hz": 2.0,
        }
        return payload

    monkeypatch.setattr(service, "_single", single)
    monkeypatch.setattr(
        service,
        "record_session",
        lambda sid, payload: session_recorder.record_session(sid, payload, tmp_path),
    )
    result = service.run({"ensemble_runs": 3, "persist": True, "seed": 11})
    assert calls == [(11, False, 1), (12, False, 1), (13, False, 1)]
    artifact = replay_session("PG-11", tmp_path)
    assert artifact == {
        key: value for key, value in result.items() if key != "persisted_path"
    }
    assert artifact["config"]["ensemble_runs"] == 3
    assert artifact["run_status"] == "completed"
    assert [m["seed"] for m in artifact["ensemble"]["members"]] == [11, 12, 13]
    assert [m["raw_trajectory_retained"] for m in artifact["ensemble"]["members"]] == [
        True,
        False,
        False,
    ]


def test_cancelled_ensemble_never_publishes_successful_primary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    token = CancellationToken()

    def single(config: Any, cancellation: Any, progress: Any) -> dict[str, object]:
        token.cancel()
        return _payload(f"PG-{config.seed}")

    monkeypatch.setattr(service, "_single", single)
    monkeypatch.setattr(
        service,
        "record_session",
        lambda sid, payload: session_recorder.record_session(sid, payload, tmp_path),
    )
    with pytest.raises(RunCancelled):
        service.run({"ensemble_runs": 3, "persist": True, "seed": 11}, token)
    assert list(tmp_path.iterdir()) == []


def test_sandbox_tick_chunks_match_native_step_count() -> None:
    class Fixture:
        config = {}

        def __init__(self) -> None:
            self.tick = 0
            self.calls = []

        def inject_vector(
            self, values: list[float], *, duration_ticks: int, gain: float
        ) -> None:
            pass

        def step(
            self, ticks: int = 32, *, include_topology: bool = True
        ) -> dict[str, object]:
            self.calls.append((ticks, include_topology))
            self.tick += ticks
            return {
                "tick": self.tick,
                "chunk_spikes": 2,
                "total_spikes": 2 * self.tick,
                "actions": [1],
                "rewards": [0.2],
            }

    live = Fixture()
    sandbox = PANEmbodiedSandboxSession(live)
    result = sandbox.step(3, include_topology=True)
    assert live.calls == [(1, False), (1, False), (1, True)]
    assert result["pan"]["tick"] == 3
    assert result["pan"]["chunk_ticks"] == 3
    assert result["pan"]["chunk_spikes"] == 6
    assert len(result["frames"]) == 3
    assert [frame["native_tick"] for frame in result["frames"]] == [1, 2, 3]


def test_late_cancel_does_not_contradict_completed_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def completed(payload: Any, token: Any, progress: Any) -> dict[str, object]:
        token.cancel()  # arrival after final durable completion
        return {"run_status": "completed", "session_id": "PG-FIXTURE"}

    monkeypatch.setattr(service, "run", completed)
    monkeypatch.setattr(playground_api, "_reserve_rate_slot", lambda: None)
    started = playground_api.post_playground(
        "/api/playground/jobs/start",
        {"route": "/api/playground/run", "neuron_backend": "cpu"},
    )
    assert started is not None
    job_id = str(started["job_id"])
    job = playground_api._PLAYGROUND_JOBS[job_id]
    job.thread.join(1)
    final = playground_api.get_playground(f"/api/playground/jobs/{job_id}")
    assert final is not None and final["status"] == "completed"
    assert final["result"]["session_id"] == "PG-FIXTURE"
