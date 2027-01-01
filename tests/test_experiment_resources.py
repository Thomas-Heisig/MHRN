"""Engineering fixtures for optional resource observation; no scientific runs."""

from __future__ import annotations

import json
import time
from http.client import HTTPConnection
from pathlib import Path
from threading import Event, Thread
from types import SimpleNamespace
from typing import Any, cast

import pytest

from src.dashboard import experiment_resources as resources
from src.dashboard.experiment_resources import (
    ExperimentResourceMonitor,
    workload_observation,
)
from src.dashboard.experiment_workflow import ExperimentWorkflowService
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore


def test_workload_counts_require_all_rows_and_preserve_zero() -> None:
    assert workload_observation([], 1)["observed_ticks"] is None
    assert (
        workload_observation(
            [{"ticks_requested": 1000, "neurons": 40, "synapses": 20}], 2
        )["observed_ticks"]
        is None
    )
    rows = [
        {"ticks_executed": 3, "neuron_tick_updates": 0},
        {"ticks_executed": 5, "neuron_tick_updates": 10, "synapse_operations": 100},
    ]
    result = workload_observation(rows, 2)
    assert result["observed_ticks"] == 8
    assert result["observed_ticks_per_wall_second"] == 4
    assert result["neuron_tick_updates"] == 10
    assert result["synapse_operations"] is None
    assert workload_observation([{"ticks_executed": 0}], 1)["observed_ticks"] == 0
    assert workload_observation([{"ticks_executed": True}], 1)["observed_ticks"] is None
    assert (
        workload_observation([{"ticks_executed": 1}], 0)[
            "observed_ticks_per_wall_second"
        ]
        is None
    )


def _wait(predicate: Any) -> None:
    deadline = time.monotonic() + 2
    while not predicate() and time.monotonic() < deadline:
        time.sleep(0.005)
    assert predicate()


def test_sampled_peaks_gpu_and_single_observer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resources, "_SAMPLE_SECONDS", 0.02)
    monkeypatch.setattr(resources, "_GPU_SECONDS", 0.02)
    calls: list[bool] = []

    def host(ready: bool) -> dict[str, Any]:
        calls.append(ready)
        n = len(calls)
        return {
            "host_cpu_percent": 0.0 if ready else None,
            "host_ram_used_bytes": 30,
            "host_ram_total_bytes": 100,
            "host_ram_available_bytes": 70,
            "dashboard_tree_rss_bytes": n * 10,
            "process_cpu_seconds": n * 0.01,
        }

    monitor = ExperimentResourceMonitor(
        host,
        lambda: [
            {
                "physical_index": "0",
                "name": "fixture",
                "utilization_percent": 0,
                "vram_used_bytes": 0,
                "vram_total_bytes": 100,
            }
        ],
    )
    assert monitor.status()["status"] == "idle"
    assert calls == []  # status GET never initiates sampling
    with monitor.observe("EXP-FIXTURE") as session:
        assert session is not None
        _wait(
            lambda: session.snapshot()["sample_count"] >= 3
            and session.snapshot()["gpu"]["status"] == "available"
        )
        with monitor.observe("EXP-OTHER") as other:
            assert other is None
        status = monitor.status()["active"]
        assert status["experiment_id"] == "EXP-FIXTURE"
        assert status["latest"]["host_cpu_percent"] == 0
        assert status["latest"]["dashboard_process_cpu_percent"] > 0
        assert status["peak"]["dashboard_tree_rss_bytes"] >= 30
        assert status["gpu"]["sampled_vram_peak_bytes"] == {"0": 0}
        assert status["scientific_evidence"] is False
    ended = monitor.status()
    assert ended["active"] is None
    assert ended["last"]["status"] == "completed_sampling"
    assert ended["last"]["finished_at"] and ended["last"]["started_at"]
    count = len(calls)
    time.sleep(0.06)
    assert len(calls) == count  # no background polling outside an opted-in experiment


def test_finish_during_gpu_probe_rejects_late_updates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(resources, "_SAMPLE_SECONDS", 0.02)
    entered, release, completed = Event(), Event(), Event()

    def host(_warm: bool) -> dict[str, Any]:
        return {"host_cpu_percent": 0.0}

    def gpu() -> list[dict[str, Any]]:
        entered.set()
        try:
            assert release.wait(5)
            return [{"physical_index": "0", "vram_used_bytes": 99}]
        finally:
            completed.set()

    monitor = ExperimentResourceMonitor(host, gpu)
    try:
        with monitor.observe("EXP-FIXTURE") as session:
            assert session is not None
            assert entered.wait(5)
        frozen = session.snapshot()
        assert frozen["status"] == "completed_sampling"
        assert frozen["gpu"]["devices"] is None
    finally:
        release.set()
    assert completed.wait(5)
    # A stop during the provider call must not change the final snapshot.
    session._worker.join(5)  # pyright: ignore[reportPrivateUsage]
    assert session.snapshot() == frozen


def test_provider_error_does_not_invent_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resources, "_SAMPLE_SECONDS", 0.02)

    def unavailable(*_args: object) -> Any:
        raise OSError("fixture provider unavailable")

    monitor = ExperimentResourceMonitor(unavailable, unavailable)
    with monitor.observe("EXP-FIXTURE") as session:
        assert session is not None
        _wait(lambda: session.snapshot()["gpu"]["status"] == "unavailable")
        data = session.snapshot()
        assert data["latest"]["host_cpu_percent"] is None
        assert data["peak"] == {}
        assert data["gpu"]["devices"] is None
        assert data["gpu"]["sampled_vram_peak_bytes"] == {}


def _run_fixture(
    root: Path, monitor: ExperimentResourceMonitor, enabled: bool, fail: bool = False
) -> dict[str, Any]:
    registry = root / "registry"
    registry.mkdir(parents=True)
    (registry / "questions.yaml").write_text(
        "- id: RQ-SNN-001\n  domain: snn\n  question: Does it run?\n  relevance: fixture\n"
    )
    (registry / "hypotheses.yaml").write_text(
        "- id: H-SNN-001-A\n  research_question: RQ-SNN-001\n  hypothesis: It advances ticks.\n"
    )
    (registry / "claims.yaml").write_text("[]\n")
    state = {"tick": 0, "neurons": 100, "synapses": 250}

    def advance(ticks: int) -> None:
        if fail:
            raise RuntimeError("fixture failure")
        state["tick"] += ticks

    svc = ExperimentWorkflowService(root, resource_monitor=monitor)
    args = (
        cast(
            dict[str, object],
            {
                "experiment_id": "EXP-FIXTURE",
                "question_id": "RQ-SNN-001",
                "hypothesis_id": "H-SNN-001-A",
                "title": "Engineering fixture",
                "conditions": "fixed",
                "ticks": 3,
                "resource_monitoring": enabled,
            },
        ),
        advance,
        dict(state),
        lambda: dict(state),
    )
    if fail:
        with pytest.raises(RuntimeError, match="fixture failure"):
            svc.run(*args)
    else:
        svc.run(*args)
    return json.loads((root / "experiments/EXP-FIXTURE/manifest.json").read_text())


def test_optional_manifest_observation_does_not_change_data(tmp_path: Path) -> None:
    monitor = ExperimentResourceMonitor(lambda _: {}, lambda: None)
    off, on = tmp_path / "off", tmp_path / "on"
    disabled = _run_fixture(off, monitor, False)
    assert "resource_observation" not in disabled
    enabled = _run_fixture(on, monitor, True)
    observation = enabled["resource_observation"]
    assert observation["scientific_evidence"] is False
    assert observation["workload"]["observed_ticks"] == 3
    assert observation["workload"]["neuron_tick_updates"] is None
    assert enabled["results"] == disabled["results"]
    assert enabled["validity"] == disabled["validity"]
    assert (off / "experiments/EXP-FIXTURE/DATA/runs.json").read_bytes() == (
        on / "experiments/EXP-FIXTURE/DATA/runs.json"
    ).read_bytes()
    failed = _run_fixture(tmp_path / "failed", monitor, True, True)
    assert failed["validity"]["valid"] is False
    assert failed["resource_observation"]["scientific_evidence"] is False
    assert monitor.status()["active"] is None


def test_http_idle_resource_status_is_read_only() -> None:
    server = DashboardServer(("127.0.0.1", 0), DashboardStateStore(), None)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        host, port = server.server_address[:2]
        conn = HTTPConnection(str(host), int(port), timeout=5)
        try:
            conn.request("GET", "/api/experiment/resources")
            response = conn.getresponse()
            assert response.status == 200
            assert json.loads(response.read()) == {
                "status": "idle",
                "active": None,
                "last": None,
                "scientific_evidence": False,
            }
        finally:
            conn.close()
    finally:
        server.shutdown()
        server.server_close()


def test_gpu_optional_provider_parses_zero_and_unsupported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def absent(_: str) -> None:
        return None

    def found(_: str) -> str:
        return "fixture-nvidia-smi"

    def fake_run(*_a: object, **_k: object) -> SimpleNamespace:
        return SimpleNamespace(
            returncode=0,
            stdout="0, Fixture, 0, 0, 1024\n1, Unsupported, N/A, N/A, N/A\n2, Invalid, 120, 150, 100\n",
        )

    monkeypatch.setattr(resources.shutil, "which", absent)
    assert resources._gpu_samples() is None  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setattr(resources.shutil, "which", found)
    monkeypatch.setattr(resources.subprocess, "run", fake_run)
    result = resources._gpu_samples()  # pyright: ignore[reportPrivateUsage]
    assert result is not None
    assert result[0]["utilization_percent"] == 0 and result[0]["vram_used_bytes"] == 0
    assert result[0]["vram_total_bytes"] == 1024**3
    assert (
        result[1]["utilization_percent"] is None
        and result[1]["vram_used_bytes"] is None
    )
    assert (
        result[2]["utilization_percent"] is None
        and result[2]["vram_used_bytes"] is None
    )
