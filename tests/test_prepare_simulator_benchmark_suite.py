from __future__ import annotations

import hashlib
import json
from copy import deepcopy

import pytest

from scripts.benchmark_brian2_reference import load_manifest as load_fixture
from scripts.benchmark_ladder import build_network, run_tier
from scripts.benchmark_plastic_network import run_benchmark
from scripts.prepare_simulator_benchmark_suite import (
    MANIFEST,
    load_manifest,
    manifest_digest,
    prepare_report,
    validate_fixture_mapping,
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
        "bounded_plastic_network_learning_on",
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
    assert report["workload_count"] == 6
    assert report["manifest_sha256"] == manifest_digest()
    assert (
        len(report["source_sha256"]["scripts/prepare_simulator_benchmark_suite.py"])
        == 64
    )


def test_prepare_binds_actual_manifest_bytes(tmp_path) -> None:
    alternate = tmp_path / "manifest.json"
    alternate.write_text(json.dumps(load_manifest()), encoding="utf-8")
    report = prepare_report(alternate)
    expected = hashlib.sha256(alternate.read_bytes()).hexdigest()
    assert report["manifest_file_sha256"] == expected
    assert report["source_sha256"][str(alternate.resolve())] == expected


def test_fixture_mapping_rejects_mismatched_currents() -> None:
    suite = deepcopy(load_manifest())
    suite["workloads"]["point_neuron"]["parameters"]["currents"][0] = 0.0
    with pytest.raises(ValueError, match="fixture mappings do not match"):
        validate_fixture_mapping(suite, load_fixture())


def test_prepared_workload_metrics_match_existing_adapters() -> None:
    workloads = load_manifest()["workloads"]
    recurrent = workloads["bounded_recurrent"]
    params = recurrent["parameters"]
    report = run_tier(
        recurrent["neurons"], 2, recurrent["seed"], params["connections_per_neuron"]
    )
    assert report["synapses"] == recurrent["expected_synapses"]
    assert set(recurrent["required_metrics"]).issubset(report)
    assert set(workloads["sparse_scaling"]["required_metrics"]).issubset(report)
    network = build_network(
        recurrent["neurons"], recurrent["seed"], params["connections_per_neuron"]
    )
    delays = [edge.delay for edges in network.synapses.values() for edge in edges]
    assert min(delays) == 1 and max(delays) == 5
    plastic = workloads["bounded_plastic_network"]
    plastic_report = run_benchmark(
        neuron_count=plastic["neurons"],
        synapse_count=plastic["synapses"],
        epochs=plastic["epochs"],
        seed=plastic["seed"],
        plasticity_mode=plastic["parameters"]["plasticity_mode"],
    )
    assert set(plastic["required_metrics"]).issubset(plastic_report)
