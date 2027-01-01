from __future__ import annotations

import gzip
import json
from pathlib import Path

from src.research.data_v2 import (
    AI_PACKET_MAX_BYTES,
    build_detail_packet,
    prepare_research_data_v2,
)
from src.research.experiment_summary import build_descriptive_statistics


def _large_runs() -> list[dict[str, object]]:
    comparisons = [
        {"tick": tick, "horizon": "fast", "discrepancy": float(tick % 7) / 10.0}
        for tick in range(20_000)
    ]
    return [
        {
            "experiment_id": "EXP-TEST-DATA-V2",
            "condition": "temporal:fast_medium_slow",
            "seed": 42,
            "metrics": {
                "ticks_executed": 20_000,
                "total_spikes": 3,
                "comparisons": comparisons,
            },
            "state_digest_before": "before",
            "state_digest_after": "after",
            "runtime_error": None,
        },
        {
            "experiment_id": "EXP-TEST-DATA-V2",
            "condition": "ping:recurrence_on",
            "seed": 43,
            "metrics": {
                "ticks_executed": 256,
                "total_spikes": 33,
                "spike_sequence": [
                    {"tick": tick, "neuron_id": tick % 3} for tick in range(2_000)
                ],
            },
            "state_digest_before": "before-2",
            "state_digest_after": "after-2",
            "runtime_error": None,
        },
    ]


def test_data_v2_archives_full_runs_and_bounds_ai_input(tmp_path: Path) -> None:
    experiment = tmp_path / "EXP-TEST-DATA-V2"
    runs = _large_runs()
    statistics = build_descriptive_statistics(runs)

    artifacts = prepare_research_data_v2(experiment, runs, statistics)
    assert artifacts.runs_path.name == "runs_compact.json"
    assert artifacts.runs_path.is_file()
    stored_runs = json.loads(artifacts.runs_path.read_text(encoding="utf-8"))
    assert len(stored_runs) == 2

    index = json.loads(artifacts.raw_index_path.read_text(encoding="utf-8"))
    current = json.loads(artifacts.current_run_path.read_text(encoding="utf-8"))
    packet = json.loads(artifacts.ai_packet_path.read_text(encoding="utf-8"))

    assert index["run_count"] == 2
    assert current["status"] == "idle"
    assert artifacts.ai_packet_path.stat().st_size <= AI_PACKET_MAX_BYTES
    assert (
        packet["ai_input_policy"]
        == "compact_only_raw_on_explicit_deterministic_extract"
    )
    assert isinstance(runs[0]["metrics"]["comparisons"], dict)  # type: ignore[index]
    assert runs[0]["metrics"]["comparisons"]["item_count"] == 20_000  # type: ignore[index]

    first_raw = experiment / index["runs"][0]["path"]
    with gzip.open(first_raw, "rt", encoding="utf-8") as handle:
        raw = json.load(handle)
    assert len(raw["metrics"]["comparisons"]) == 20_000


def test_detail_packet_reads_only_indexed_condition(tmp_path: Path) -> None:
    experiment = tmp_path / "EXP-TEST-DATA-V2"
    runs = _large_runs()
    statistics = build_descriptive_statistics(runs)
    prepare_research_data_v2(experiment, runs, statistics)

    detail = build_detail_packet(
        experiment,
        condition="ping:recurrence_on",
        metrics=("spike_sequence", "total_spikes"),
        preview_items=4,
    )

    assert detail["run_count"] == 1
    assert detail["condition"] == "ping:recurrence_on"
    metrics = detail["runs"][0]["metrics"]
    assert metrics["total_spikes"] == 33
    assert metrics["spike_sequence"]["item_count"] == 2_000
    assert len(metrics["spike_sequence"]["head"]) == 4


def test_association_archived_packet_preserves_complete_runs(tmp_path: Path) -> None:
    import hashlib
    from copy import deepcopy

    from src.research.experiment_summary import write_statistics_artifact

    archive = (
        Path(__file__).resolve().parents[1]
        / "research/experiments/EXP-EMP-20260910/026-native_association_holdout_v1"
    )
    receipt = json.loads((archive / "receipt.json").read_text())
    compressed = (archive / "runs.json.gz").read_bytes()
    assert hashlib.sha256(compressed).hexdigest() == receipt["compressed_data_sha256"]
    payload = gzip.decompress(compressed)
    assert hashlib.sha256(payload).hexdigest() == receipt["uncompressed_data_sha256"]
    original = json.loads(payload)["runs"]
    assert len(original) == 50
    runs = deepcopy(original)
    stats_path = write_statistics_artifact(tmp_path, runs)
    authoritative = stats_path.read_bytes()
    artifacts = prepare_research_data_v2(tmp_path, runs, json.loads(authoritative))
    packet = json.loads(artifacts.ai_packet_path.read_text())
    assert artifacts.ai_packet_path.stat().st_size <= AI_PACKET_MAX_BYTES
    assert packet["run_count"] == 50
    assert (
        packet["statistics_source"]["sha256"]
        == hashlib.sha256(authoritative).hexdigest()
    )
    assert stats_path.read_bytes() == authoritative
    index = json.loads(artifacts.raw_index_path.read_text())
    assert len(index["runs"]) == 50
    for entry, expected in zip(index["runs"], original, strict=True):
        raw_path = tmp_path / entry["path"]
        data = raw_path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == entry["sha256"]
        assert json.loads(gzip.decompress(data)) == expected


def test_ai_packet_can_omit_oversized_statistics_without_modifying_source(
    tmp_path: Path,
) -> None:
    import hashlib

    runs = [{"condition": "fixture", "seed": 1, "metrics": {"observed": 3}}]
    statistics = {
        "generated_by": "deterministic_statistics",
        "formulas": "x" * AI_PACKET_MAX_BYTES,
    }
    stats_path = tmp_path / "analysis/statistics.json"
    stats_path.parent.mkdir()
    stats_path.write_text(json.dumps(statistics))
    authoritative = stats_path.read_bytes()
    artifacts = prepare_research_data_v2(tmp_path, runs, statistics)
    packet = json.loads(artifacts.ai_packet_path.read_text())
    assert packet["projection"]["mode"] == "raw_index_only"
    assert packet["statistics"] is None
    assert packet["run_preview"] is None
    assert stats_path.read_bytes() == authoritative
    assert (
        packet["statistics_source"]["sha256"]
        == hashlib.sha256(authoritative).hexdigest()
    )
    assert artifacts.ai_packet_path.stat().st_size <= AI_PACKET_MAX_BYTES
