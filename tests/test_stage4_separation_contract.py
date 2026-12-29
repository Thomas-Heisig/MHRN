from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_stage4_engineering_is_separated_from_open_scientific_work() -> None:
    contract = json.loads(
        (ROOT / "research/stage4_separation_contract.json").read_text(
            encoding="utf-8"
        )
    )
    assert contract["stage"] == 4
    assert contract["status"] == "ENGINEERING_COMPLETE_SCIENTIFIC_REMAINDER_SEPARATED"
    assert contract["engineering_completion"]["status"] == "verified"
    assert contract["engineering_completion"]["automatic_evidence_promotion"] is False

    remainder = contract["separate_workstreams"]
    assert remainder["scientific_evid_promotion"]["status"] == "open"
    assert remainder["independent_review"]["status"] == "open"
    assert remainder["dynamic_large_scale_multimodal_benchmark"]["status"] == "open"
    assert remainder["scientific_evid_promotion"]["accepted_evid_created"] is False
    assert (
        remainder["dynamic_large_scale_multimodal_benchmark"][
            "dynamic_scale_execution_verified"
        ]
        is False
    )
    assert contract["automatic_promotion"] is False
