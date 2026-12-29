"""Playground-to-MHRN promotion contract tests."""

from __future__ import annotations

from src.embodiment.neural_io_adapter import NeuralIOAreaAdapter
from src.embodiment.neural_io_codecs import encode_input as canonical_encode_input
from src.embodiment.neural_io_contracts import BoundaryFrame as CanonicalBoundaryFrame
from src.embodiment.neural_io_contracts import (
    CodecStreamState as CanonicalCodecStreamState,
)
from src.playground.integration import integration_catalog, transfer_element
from src.playground.neural_io.adapter import PlaygroundIOAreaAdapter
from src.playground.neural_io.codecs import encode_input as playground_encode_input
from src.playground.neural_io.contracts import BoundaryFrame as PlaygroundBoundaryFrame
from src.playground.neural_io.contracts import (
    CodecStreamState as PlaygroundCodecStreamState,
)


def test_playground_neural_io_contracts_are_canonical_reexports() -> None:
    assert PlaygroundBoundaryFrame is CanonicalBoundaryFrame
    assert PlaygroundCodecStreamState is CanonicalCodecStreamState


def test_integration_catalog_is_non_evidentiary_and_directional() -> None:
    catalog = integration_catalog()
    assert catalog["classification"] == "PLAYGROUND_TO_MHRN_INTEGRATION_CATALOG"
    assert catalog["scientific_evidence"] is False
    assert catalog["runtime_source_mutation"] is False
    assert (
        catalog["dependency_rule"]
        == "PLAYGROUND_USES_MHRN_MHRN_DOES_NOT_IMPORT_PLAYGROUND"
    )
    candidates = {item["element_id"]: item for item in catalog["candidates"]}
    assert candidates["neural_io_contracts"]["status"] == "INTEGRATED"
    assert candidates["execution_backend"]["status"] == "INTEGRATED"
    assert candidates["parity_determinism"]["status"] == "INTEGRATED"
    assert candidates["cuda_execution"]["status"] == "INTEGRATED"
    assert (
        candidates["closed_loop"]["status"]
        == "FE3_LIVE_ADAPTER_IMPLEMENTED_HARDWARE_ACCEPTANCE_PENDING"
    )
    assert candidates["closed_loop"]["next_gate"] == "PHYSICAL_FE3_HARDWARE_ACCEPTANCE"
    assert (
        candidates["pan_hyperstate"]["status"]
        == "WAVE5B_PREFLIGHT_READY_CONTRACT_DRAFT"
    )
    assert candidates["pan_hyperstate"]["next_gate"] == (
        "PAN_CONTRACT_FREEZE_REVIEW_AND_PHYSICAL_FE3_HARDWARE_ACCEPTANCE"
    )
    assert candidates["old_frontend_views"]["status"] == "RETAINED_NOT_CORE"
    assert "science-snn" in candidates["old_frontend_views"]["old_routes"]


def test_transfer_endpoint_is_idempotent_verification_not_runtime_code_mutation() -> (
    None
):
    result = transfer_element({"element_id": "neural_io_contracts"})
    assert result["status"] == "INTEGRATED"
    assert result["applied"] is True
    assert result["same_contract_object"] is True
    assert result["runtime_source_mutation"] is False


def test_wave7_learning_transfer_plan_exposes_draft_blockers() -> None:
    result = transfer_element({"element_id": "learning_synapse"})
    assert result["applied"] is False
    assert result["status"] == "WAVE7_CONTRACT_DRAFT"
    assert result["next_gate"] == "LEARNING_CONTRACT_FREEZE_AND_CPU_CUDA_ALIGNMENT"
    assert result["learning_contract_self_check"] is True
    status = result["learning_contract_status"]
    assert isinstance(status, dict)
    assert status["ready_for_cross_backend_learning"] is False
    assert "LEARNING_CONTRACT_NOT_FROZEN" in status["blockers"]


def test_wave6_structural_transfer_plan_exposes_fail_closed_draft() -> None:
    result = transfer_element({"element_id": "structural_approval"})
    assert result["applied"] is False
    assert result["status"] == "WAVE6_CONTRACT_DRAFT"
    assert result["next_gate"] == "STRUCTURAL_BARRIER_ALIGNMENT_AND_REVIEW"
    assert result["structural_approval_self_check"] is True
    status = result["structural_approval_status"]
    assert isinstance(status, dict)
    assert status["ready_for_mutation"] is False


def test_playground_neural_io_codecs_are_canonical_reexports() -> None:
    assert playground_encode_input is canonical_encode_input
    result = transfer_element({"element_id": "neural_io_codecs"})
    assert result["status"] == "INTEGRATED"
    assert result["applied"] is True
    assert result["same_codec_function"] is True


def test_playground_adapter_wraps_canonical_network_area_adapter() -> None:
    assert issubclass(PlaygroundIOAreaAdapter, NeuralIOAreaAdapter)
    adapter = PlaygroundIOAreaAdapter()
    assert adapter.area_id == "playground.io.reference"
    assert adapter.process({"value": 1}, 0) == {"value": 1}
    result = transfer_element({"element_id": "neural_io_adapter"})
    assert result["status"] == "INTEGRATED"
    assert result["applied"] is True
    assert result["playground_wrapper_subclasses_canonical"] is True
    assert result["network_area_adapter_contract"] is True


def test_wave3_execution_backend_and_parity_are_canonical_consumers() -> None:
    backend = transfer_element({"element_id": "execution_backend"})
    assert backend["status"] == "INTEGRATED"
    assert backend["applied"] is True
    assert backend["backend_neutral_state"] is True

    parity = transfer_element({"element_id": "parity_determinism"})
    assert parity["status"] == "INTEGRATED"
    assert parity["applied"] is True
    assert parity["same_parity_function"] is True
    assert parity["same_counter_rng_function"] is True

    cuda = transfer_element({"element_id": "cuda_execution"})
    assert cuda["status"] == "INTEGRATED"
    assert cuda["applied"] is True
    assert cuda["same_recurrent_execute_function"] is True
    assert cuda["execution_backend_contract"] is True
    assert cuda["execution_mode"] == "BOUNDED_REPLAY_REFERENCE"
    assert cuda["plasticity_semantics"] == "NON_CANONICAL_DRAFT"
    assert cuda["d3_complete"] is False
    assert cuda["next_gate"] == "WAVE5_RESIDENT_PAN_AND_ENVIRONMENT"


def test_pan_wave5b_transfer_plan_exposes_preflight_without_promotion() -> None:
    result = transfer_element({"element_id": "pan_hyperstate"})
    assert result["status"] == "WAVE5B_PREFLIGHT_READY_CONTRACT_DRAFT"
    assert result["applied"] is False
    assert result["next_gate"] == (
        "PAN_CONTRACT_FREEZE_REVIEW_AND_PHYSICAL_FE3_HARDWARE_ACCEPTANCE"
    )
    assert result["pan_contract_id"] == "mhrn-pan-hyperstate-v0.1-draft"
    assert result["pan_contract_status"] == "DRAFT_NOT_FROZEN"
    assert result["pan_contract_self_check"] is True
    assert result["pan_parity_contract_self_check"] is True
    preflight = result["wave5b_preflight"]
    assert isinstance(preflight, dict)
    assert preflight["preflight_ready"] is True
    assert preflight["ready_for_execution"] is False
