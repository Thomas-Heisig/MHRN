"""Tests for locked, engineering-only Brian2 reference fixtures."""

import json
from copy import deepcopy

import pytest

from scripts.benchmark_brian2_reference import (
    MANIFEST,
    compare_delay,
    compare_single,
    load_manifest,
    run_benchmark,
    verify_locked_sources,
)


def _row(*, spiked: bool = False) -> dict[str, float | bool]:
    return {
        "v": -65.0,
        "u": -13.0,
        "threshold_adaptation": 0.0,
        "firing_rate_estimate": 0.0,
        "spiked": spiked,
    }


def test_locked_manifest_rejects_modified_workload(tmp_path) -> None:
    manifest = load_manifest()
    manifest["cases"]["fixed_delay"]["delay_ticks"] = 2
    modified = tmp_path / "modified.json"
    modified.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="locked digest"):
        load_manifest(modified)


def test_locked_fixture_rejects_source_drift(tmp_path) -> None:
    manifest = load_manifest()
    for source in manifest["source_sha256"]:
        target = tmp_path / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((MANIFEST.parents[3] / source).read_bytes())
    verify_locked_sources(manifest, tmp_path)
    source = next(iter(manifest["source_sha256"]))
    (tmp_path / source).write_text("changed\n", encoding="utf-8")
    with pytest.raises(ValueError, match="locked fixture source changed"):
        verify_locked_sources(manifest, tmp_path)


def test_single_comparison_rejects_missing_spikes_bad_state_and_short_runs() -> None:
    native = [_row(spiked=i == 0) for i in range(8)]
    reference = deepcopy(native)
    assert compare_single(native, reference, 1e-12)["passed"] is True
    reference[0]["spiked"] = False
    assert compare_single(native, reference, 1e-12)["passed"] is False
    reference = deepcopy(native)
    reference[1]["v"] = float("nan")
    assert compare_single(native, reference, 1e-12)["passed"] is False
    with pytest.raises(ValueError, match="eight ticks"):
        compare_single(native, reference[:-1], 1e-12)
    assert MANIFEST.is_file()


def test_delay_comparison_rejects_wrong_event_timing() -> None:
    native = [
        {
            "tick": tick,
            "source_spiked": tick == 0,
            "target_spiked": False,
            "delivered_events": [0, 1, 0][tick],
            **{
                f"target_{key}": value
                for key, value in _row().items()
                if key != "spiked"
            },
        }
        for tick in range(3)
    ]
    reference = [
        {
            "tick": tick,
            "source": _row(spiked=tick == 0),
            "target": _row(),
            "delivered_events": [0, 1, 0][tick],
            "target_synaptic_current": [0.0, 55.0, 0.0][tick],
        }
        for tick in range(3)
    ]
    assert compare_delay(native, reference, 1e-12)["passed"] is True
    reference[1]["delivered_events"] = 0
    assert compare_delay(native, reference, 1e-12)["passed"] is False
    reference[1]["delivered_events"] = 1
    reference[1]["target_synaptic_current"] = 54.0
    assert compare_delay(native, reference, 1e-12)["passed"] is False


def test_real_brian2_fixtures_are_engineering_only() -> None:
    pytest.importorskip("brian2")
    result = run_benchmark()
    assert result["passed"] is True
    assert result["cases"]["single_neuron"]["passed"] is True
    assert result["cases"]["fixed_delay"]["passed"] is True
    assert result["scientific_evidence"] is False
    assert result["automatic_evidence_promotion"] is False
    assert result["timing"]["simulation_only_seconds"] is None
