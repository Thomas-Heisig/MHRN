from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_prior_art_external_review_gate_is_pending_and_not_promoting() -> None:
    source = ROOT / "research/reviews/PRIOR_ART_REVIEW_20261024.md"
    request = ROOT / "research/reviews/PRIOR_ART_EXTERNAL_REVIEW_REQUEST.json"

    assert source.is_file()
    payload = json.loads(request.read_text(encoding="utf-8"))
    assert payload["status"] == "PENDING"
    assert payload["reviewer"] is None
    assert payload["independence_claim"] == "not_established"
    assert payload["automatic_evidence_promotion"] is False
