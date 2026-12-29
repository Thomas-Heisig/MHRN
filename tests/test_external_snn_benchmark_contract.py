from __future__ import annotations

import json

from scripts.benchmark_external_snn_frameworks import build_report


def test_external_snn_benchmark_contract_is_fail_closed() -> None:
    report = build_report(neurons=100, synapses=500, ticks=1000, seed=42)
    assert report["benchmark"] == "task_matched_external_snn_long_horizon"
    assert report["status"] == "PREPARED_RUNTIME_DEPENDENCY_BLOCKED"
    assert report["execution_result"] == "not_executed"
    assert report["scientific_evidence"] is False
    assert report["automatic_evidence_promotion"] is False
    assert set(report["frameworks"]) == {"nest", "lava"}
    assert json.loads(json.dumps(report))["task"]["ticks"] == 1000
