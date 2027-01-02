from __future__ import annotations

import json
from datetime import datetime, timezone
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from typing import Any
from unittest.mock import patch

import pytest

from src.dashboard.development_timeline import build_development_timeline
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore
from src.dashboard.verification import BaselineEvaluation

ROOT = Path(__file__).resolve().parents[1]


def _baseline(*, stale: bool) -> BaselineEvaluation:
    """Keep unit-test inputs independent of the generated repository baseline."""
    return BaselineEvaluation(
        available=True,
        stale=stale,
        passed=1,
        failed=0,
        skipped=0,
        collection_errors=0,
        tested_commit=None,
        current_commit=None,
        tested_tree_digest=None,
        current_tree_digest=None,
    )


@pytest.mark.parametrize(
    ("stale", "stage_floor", "stage_next", "current_stage"),
    [(True, 5, 6, 5.56), (False, 5, 6, 5.75)],
    ids=["stale-baseline", "current-baseline"],
)
def test_development_timeline_separates_engineering_verification_and_evidence(
    stale: bool, stage_floor: int, stage_next: int, current_stage: float
) -> None:
    with patch(
        "src.dashboard.development_timeline.evaluate_test_baseline",
        return_value=_baseline(stale=stale),
    ):
        payload = build_development_timeline(
            ROOT,
            now=datetime(2026, 9, 9, tzinfo=timezone.utc),
        )

    assert len(payload["stages"]) == 11
    assert payload["stage_floor"] == stage_floor
    assert payload["stage_next"] == stage_next
    assert payload["current_stage"] == current_stage
    assert payload["scientific_stage"] < payload["current_stage"]
    assert payload["engineering_score"] != payload["verification_score"]
    assert payload["verification_score"] != payload["scientific_evidence_score"]
    assert payload["consciousness_claim"] == "unsupported"
    assert "consciousness" in payload["scientific_note"].lower()

    stage_four = next(stage for stage in payload["stages"] if stage["stage"] == 4)
    assert stage_four["status"] == "reached"
    assert stage_four["implementation_score"] == 1.0
    assert all(item["status"] == "verified" for item in stage_four["criteria"])
    assert any("100k-neuron/10M-edge" in item for item in stage_four["known_limits"])

    stage_five = next(stage for stage in payload["stages"] if stage["stage"] == 5)
    assert stage_five["status"] == "reached"
    assert stage_five["implementation_score"] == 1.0
    assert stage_five["verification_score"] == 1.0
    assert all(item["status"] == "verified" for item in stage_five["criteria"])
    assert any("H-EMB-001-B" in item for item in stage_five["known_limits"])


def test_baseline_refresh_does_not_promote_scientific_evidence() -> None:
    with patch(
        "src.dashboard.development_timeline.evaluate_test_baseline",
        return_value=_baseline(stale=True),
    ):
        stale = build_development_timeline(ROOT)
    with patch(
        "src.dashboard.development_timeline.evaluate_test_baseline",
        return_value=_baseline(stale=False),
    ):
        current = build_development_timeline(ROOT)

    assert current["verification_score"] > stale["verification_score"]
    assert current["scientific_evidence_score"] == stale["scientific_evidence_score"]
    assert (
        current["consciousness_claim"] == stale["consciousness_claim"] == "unsupported"
    )


def test_planned_features_do_not_count_as_implemented() -> None:
    payload = build_development_timeline(ROOT)
    stage_eight = next(stage for stage in payload["stages"] if stage["stage"] == 8)
    assert stage_eight["status"] == "planned"
    assert all(item["status"] == "planned" for item in stage_eight["criteria"])
    assert payload["scientific_evidence_score"] <= 1.0


def test_memory_identity_foundations_are_counted_without_overclaiming() -> None:
    with patch(
        "src.dashboard.development_timeline.evaluate_test_baseline",
        return_value=_baseline(stale=True),
    ):
        payload = build_development_timeline(ROOT)
    stage_six = next(stage for stage in payload["stages"] if stage["stage"] == 6)
    assert stage_six["implementation_score"] == 0.562
    assert stage_six["status"] == "active"
    assert (
        next(item for item in stage_six["criteria"] if item["id"] == "semantic_memory")[
            "status"
        ]
        == "planned"
    )
    stage_seven = next(stage for stage in payload["stages"] if stage["stage"] == 7)
    assert stage_seven["implementation_score"] == 0.417
    assert stage_seven["status"] == "active"
    assert (
        next(
            item
            for item in stage_seven["criteria"]
            if item["id"] == "self_model_backend"
        )["status"]
        == "planned"
    )
    assert (
        next(
            item
            for item in stage_seven["criteria"]
            if item["id"] == "causal_action_attribution"
        )["status"]
        == "planned"
    )


def test_partial_verified_stage_is_active_not_planned() -> None:
    with patch(
        "src.dashboard.development_timeline.evaluate_test_baseline",
        return_value=_baseline(stale=False),
    ):
        payload = build_development_timeline(ROOT)
    stage_six = next(stage for stage in payload["stages"] if stage["stage"] == 6)
    # The previously missing tests/test_temporal.py now verifies that criterion.
    assert stage_six["implementation_score"] == 0.75
    assert stage_six["verification_score"] == 0.75
    criteria = {item["id"]: item["status"] for item in stage_six["criteria"]}
    assert criteria["temporal_memory"] == "verified"
    assert criteria["semantic_memory"] == "planned"
    assert stage_six["status"] == "active"


def test_runtime_override_and_snapshot_fallback_are_distinct() -> None:
    runtime_payload = build_development_timeline(
        ROOT,
        runtime={"neurons": 12, "synapses": 34},
    )
    assert runtime_payload["current_runtime"]["source"] == "runtime"
    assert runtime_payload["current_runtime"]["status"] == "active"
    assert runtime_payload["current_runtime"]["neurons"] == 12

    snapshot_payload = build_development_timeline(ROOT)
    assert snapshot_payload["current_runtime"]["source"] in {
        "last_observed",
        "unavailable",
    }
    if snapshot_payload["last_observed_runtime"] is not None:
        assert snapshot_payload["last_observed_runtime"]["status"] == "unavailable"


def _request(server: DashboardServer, path: str) -> tuple[int, dict[str, Any]]:
    host, port = server.server_address[:2]
    connection = HTTPConnection(str(host), int(port), timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, json.loads(response.read().decode("utf-8"))
    finally:
        connection.close()


def test_development_timeline_api_is_read_only_and_reachable() -> None:
    server = DashboardServer(("127.0.0.1", 0), DashboardStateStore(), None)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        status, payload = _request(server, "/api/release/development-timeline")
        assert status == 200
        assert payload["schema_version"] == 1
        assert payload["consciousness_claim"] == "unsupported"
        assert len(payload["stages"]) == 11
    finally:
        server.shutdown()
        thread.join(timeout=5)


def test_claim_coverage_excludes_unlinked_retired_and_mismatched(
    tmp_path: Path,
) -> None:
    from src.dashboard.development_timeline import _claim_coverage
    from src.research.registry import Claim, ResearchRegistry

    registry_dir = tmp_path / "research" / "registry"
    evidence_dir = registry_dir / "evidence"
    evidence_dir.mkdir(parents=True)
    registry = ResearchRegistry(registry_dir)
    registry.claims = {
        "A": Claim(
            {
                "id": "A",
                "claim": "first",
                "research_question": "RQ-A",
                "hypothesis": "H-A",
                "evidence": ["EVID-1", "EVID-2", "EVID-3"],
            }
        ),
        "B": Claim(
            {
                "id": "B",
                "claim": "second",
                "research_question": "RQ-B",
                "hypothesis": "H-B",
                "evidence": [],
            }
        ),
    }
    for eid, cid in [
        ("EVID-1", "A"),
        ("EVID-2", "A"),
        ("EVID-3", "B"),
        ("EVID-4", "B"),
    ]:
        (evidence_dir / f"{eid}.json").write_text(
            json.dumps(
                {
                    "evidence_id": eid,
                    "claim_id": cid,
                    "experiment_validity": {"valid": True},
                    "status": "refutes",
                    "evidence_mode": "stochastic_experiment",
                    "verification": {
                        "independent_authorship_replication": eid != "EVID-1"
                    },
                }
            ),
            encoding="utf-8",
        )
    (evidence_dir / "retired_ids.json").write_text(
        json.dumps({"retired_evidence_ids": [{"evidence_id": "EVID-2"}]}),
        encoding="utf-8",
    )
    coverage = _claim_coverage(tmp_path, registry)
    assert coverage["registered_claims"] == 2
    assert coverage["claims_with_linked_evid"] == 1
    assert coverage["linked_evid_records"] == 1
    assert coverage["stochastic_experiment_claims"] == 1
    assert coverage["independent_replication_claims"] == 0
