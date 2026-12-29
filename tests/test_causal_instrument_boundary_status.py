from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_causal_instrument_status_preserves_native_and_blocked_boundaries() -> None:
    status = json.loads(
        (
            ROOT
            / "research/causal_instrument_boundary_status.json"
        ).read_text(encoding="utf-8")
    )
    assert status["automatic_evidence_promotion"] is False
    assert len(status["native_causal_or_observational_instruments"]) == 6
    assert len(status["protected_blocked_instruments"]) == 6
    assert set(status["protected_blocked_instruments"]) == {
        "embodied_mapping_learning_v1",
        "embodied_sensor_compensation_v1",
        "embodied_homeostasis_v1",
        "embodied_efference_copy_v1",
        "embodied_morphology_transfer_v1",
        "connectome_reference_replication_v1",
    }
