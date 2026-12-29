from __future__ import annotations

import json

import pytest

from scripts.prepare_simulator_benchmark_suite import (
    MANIFEST,
    load_manifest,
    manifest_digest,
    prepare_report,
)


def test_locked_early_suite_manifest_has_all_bounded_workloads() -> None:
    manifest = load_manifest()
    assert manifest["suite_id"] == "mhrn-early-simulator-benchmark-v1"
    assert set(manifest["workloads"]) == {
        "point_neuron",
        "fixed_delay_recurrent_edge",
        "bounded_recurrent",
        "sparse_scaling",
        "bounded_plastic_network",
    }
    assert manifest["global_mapping"]["dt_ms"] == 1.0
    assert manifest["global_mapping"]["delay"] != ""
    assert manifest["global_mapping"]["rng"] != ""


def test_early_suite_manifest_rejects_modified_workload(tmp_path) -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["workloads"]["point_neuron"]["ticks"] = 9
    modified = tmp_path / "modified.json"
    modified.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="locked digest"):
        load_manifest(modified)


def test_prepare_report_is_engineering_only_and_bindable() -> None:
    report = prepare_report()
    assert report["classification"] == "ENGINEERING_PREPARATION"
    assert report["scientific_evidence"] is False
    assert report["automatic_evidence_promotion"] is False
    assert report["workload_count"] == 5
    assert len(report["manifest_sha256"]) == 64
    assert len(report["source_sha256"]["scripts/prepare_simulator_benchmark_suite.py"]) == 64
