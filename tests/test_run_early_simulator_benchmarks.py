from __future__ import annotations

import json
import sys

import pytest

from scripts import run_early_simulator_benchmarks as runner
from scripts.prepare_simulator_benchmark_suite import MANIFEST, manifest_digest


@pytest.mark.parametrize("workload", runner.RUNNABLE_WORKLOADS)
def test_bounded_workloads_run_with_locked_parameters(workload: str) -> None:
    report = runner.run_workload(workload)
    assert report["workload"] == workload
    assert report["manifest_sha256"] == manifest_digest()
    assert report["classification"] == "ENGINEERING_VERIFICATION"
    assert report["scientific_evidence"] is False
    assert report["automatic_evidence_promotion"] is False
    assert report["passed"] is True
    assert all(report["checks"].values())
    assert (
        "scripts/run_early_simulator_benchmarks.py"
        in report["provenance"]["source_sha256"]
    )
    json.dumps(report, allow_nan=False)


def test_unsupported_workload_is_rejected_without_running(monkeypatch) -> None:
    def unexpected(*args, **kwargs):
        pytest.fail("unselected workload was executed")

    monkeypatch.setattr(runner, "run_tier", unexpected)
    with pytest.raises(ValueError, match="not available"):
        runner.run_workload("sparse_scaling")


def test_changed_manifest_is_blocked_before_execution(tmp_path, monkeypatch) -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["workloads"]["bounded_recurrent"]["neurons"] = 101
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    def unexpected(*args, **kwargs):
        pytest.fail("modified manifest was executed")

    monkeypatch.setattr(runner, "run_tier", unexpected)
    with pytest.raises(ValueError, match="locked digest"):
        runner.run_workload("bounded_recurrent", path)


def test_failed_plastic_invariant_is_not_reported_as_success(monkeypatch) -> None:
    original = runner.run_benchmark

    def failed_benchmark(**kwargs):
        result = original(**kwargs)
        result["numeric_stability_passed"] = False
        return result

    monkeypatch.setattr(runner, "run_benchmark", failed_benchmark)
    report = runner.run_workload("bounded_plastic_network")
    assert report["checks"]["numeric_stability"] is False
    assert report["passed"] is False


def test_missing_required_metrics_fail_closed(monkeypatch) -> None:
    monkeypatch.setattr(runner, "run_tier", lambda *_: {})
    with pytest.raises(ValueError, match="missing required metrics"):
        runner.run_workload("bounded_recurrent")


def test_cli_exits_nonzero_for_failed_checks(monkeypatch, capsys) -> None:
    monkeypatch.setattr(runner, "run_workload", lambda *_: {"passed": False})
    monkeypatch.setattr(sys, "argv", ["benchmark", "--workload", "bounded_recurrent"])
    assert runner.main() == 1
    assert json.loads(capsys.readouterr().out)["passed"] is False
