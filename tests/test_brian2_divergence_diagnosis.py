from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_brian2_diagnosis_preserves_all_evidence_boundaries() -> None:
    diagnosis = json.loads(
        (ROOT / "research/brian2_divergence_diagnosis.json").read_text(
            encoding="utf-8"
        )
    )
    assert diagnosis["status"].startswith("DIAGNOSIS_COMPLETE")
    assert diagnosis["single_neuron"]["conformance_within_1e_8"] is True
    translation = diagnosis["stage1_r2_translation"]
    assert translation["integrator_pass"] is True
    assert translation["reset_pass"] is True
    assert translation["synapse_delay_pass"] is True
    assert translation["topology_mapping_pass"] is True
    assert translation["dynamics_reuse_pass"] is True
    assert diagnosis["r1_history"]["r1_reference_data_exists"] is False
    execution = diagnosis["r2_execution"]
    assert execution["human_review_status"] == "PENDING"
    assert execution["independent_authorship_replication"] is False
    assert execution["automatic_evid_promotion"] is False
