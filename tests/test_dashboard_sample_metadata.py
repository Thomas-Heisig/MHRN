"""Engineering verification for actual dashboard snapshot and sample metadata."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from src.dashboard import embedding_jobs

from src.dashboard.heatmap_source import SnapshotHeatmapSource
from src.dashboard.network_inspector import NetworkInspector
from src.storage.b5d import B5DSnapshotWriter
from tests.test_b5d_storage import _network


def test_snapshot_history_reads_b5d_header_not_filename(tmp_path: Path) -> None:
    valid = tmp_path / "misleading-100.b5d"
    invalid = tmp_path / "bad.b5d"
    B5DSnapshotWriter(restart_capable=True).write(
        valid, _network(), created_ns=123456789  # type: ignore[arg-type]
    )
    invalid.write_bytes(b"bad")
    before = valid.read_bytes()
    source = SnapshotHeatmapSource(valid)
    entries = {entry.name: entry.to_json() for entry in source.list_snapshots()}
    assert entries[valid.name]["tick"] == 51
    assert entries[valid.name]["created_at"] == "1970-01-01T00:00:00.123456+00:00"
    assert entries[valid.name]["size_bytes"] == len(before)
    assert entries[invalid.name]["tick"] is None
    assert entries[invalid.name]["created_at"] is None
    assert entries[invalid.name]["size_bytes"] == 3
    assert valid.read_bytes() == before


def test_projection_reports_observed_tick_span() -> None:
    class TickReads:
        neurons: dict[int, Any] = {1: SimpleNamespace(spike_counter=0)}
        input_cells: set[int] = set()
        output_cells: set[int] = set()
        ticks = iter([4, 5])

        @property
        def current_tick(self) -> int:
            return next(self.ticks)

    payload = (
        NetworkInspector(TickReads()).projection(limit=1, mode="activity").to_json()
    )
    assert payload["sample_count"] == 1
    assert payload["sample_tick_start"] == 4
    assert payload["sample_tick_end"] == 5
    assert payload["network_tick"] is None

    stable = SimpleNamespace(
        neurons={1: SimpleNamespace(spike_counter=0)},
        input_cells=set(),
        output_cells=set(),
        current_tick=0,
    )
    stable_payload = (
        NetworkInspector(stable).projection(limit=1, mode="activity").to_json()
    )
    assert stable_payload["network_tick"] == 0


def test_embedding_job_tick_precedes_analysis(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    network = SimpleNamespace(
        neurons={
            i: SimpleNamespace(v=float(i), u=0.0, energy=1.0, spike_counter=i)
            for i in range(1, 4)
        },
        input_cells=set(),
        output_cells=set(),
        current_tick=12,
    )
    original_import = embedding_jobs.importlib.import_module

    class FakeKMeans:
        def __init__(self, **_: Any) -> None:
            pass

        def fit_predict(self, _: Any) -> list[int]:
            network.current_tick = 99
            return [0, 1, 1]

    def import_module(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "sklearn.cluster":
            return SimpleNamespace(KMeans=FakeKMeans)
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(embedding_jobs.importlib, "import_module", import_module)
    job = embedding_jobs.run_embedding_job(
        tmp_path, network, method="cluster_export", n_clusters=2
    )
    assert job["input"]["network_tick"] == 12
    assert job["input"]["sample_tick_start"] == 12
    assert job["input"]["sample_tick_end"] == 12
    assert network.current_tick == 99
    assert all(row["x"] == row["d1"] and row["y"] == row["d2"] for row in job["rows"])
