from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_nonblocking_backlog_contract_preserves_evidence_boundaries() -> None:
    contract = json.loads(
        (ROOT / "research/nonblocking_backlog_status.json").read_text(
            encoding="utf-8"
        )
    )
    assert contract["status"] == "FUTURE_RESEARCH_BACKLOG"
    assert contract["release_blocking"] is False
    assert contract["backlog_closure"] == (
        "COMPLETED_AS_BOUNDARY_AND_PROGRAMME_REGISTRATION"
    )
    assert contract["r0_catalog"]["status"] == "closed"
    assert contract["r0_catalog"]["operational_protocol_count"] == 97
    assert contract["r0_catalog"]["disallowed_missing"] == 0
    assert set(contract["tracks"]) >= {
        "R1_recurrence",
        "R2_productive_learning",
        "R3_closed_loop_embodiment",
        "R4_neural_symbiosis_msba",
        "N_D_storage_migration",
        "R6_R12_tracks",
        "learning_studio",
        "alpha8_loopback",
        "self_model_thinking",
    }
    assert "claim_boundary" in contract


def test_catalog_audit_report_is_clean_with_allow_listed_missing_ids() -> None:
    report = json.loads(
        (
            ROOT
            / "research/generated/CATALOG_AUDIT_REPORT.json"
        ).read_text(encoding="utf-8")
    )
    assert report["status"] == "clean"
    assert report["disallowed_missing"] == {}
    assert report["stale_allow_list"] == []
