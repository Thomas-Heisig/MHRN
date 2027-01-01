"""Wave-6 descriptor prerequisites, not execution-segment or GPU-barrier proof."""

from dataclasses import fields, replace

import pytest

from src.self_organization.approval import (
    ApprovalMode,
    StructuralPlasticityConfig,
    structural_approval_contract_check,
    structural_approval_contract_status,
    structural_policy_artifact_hash,
)


def _enabled(*, auto: bool = False) -> StructuralPlasticityConfig:
    return StructuralPlasticityConfig(
        enabled=True,
        dry_run=False,
        auto_approval=auto,
    )


def test_structural_policy_hash_is_stable_and_mode_bound() -> None:
    config = _enabled()
    first = structural_policy_artifact_hash(config, mode=ApprovalMode.MANUAL_ONLY)
    second = structural_policy_artifact_hash(config, mode=ApprovalMode.MANUAL_ONLY)
    disabled = structural_policy_artifact_hash(config, mode=ApprovalMode.DISABLED)
    assert first == second
    assert first != disabled


def test_manual_mode_fails_closed_without_explicit_authorization() -> None:
    blocked = structural_approval_contract_status(
        _enabled(),
        mode=ApprovalMode.MANUAL_ONLY,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert blocked.ready_for_mutation is False
    assert "MANUAL_AUTHORIZATION_REQUIRED" in blocked.to_mapping()["blockers"]

    allowed = structural_approval_contract_status(
        _enabled(),
        mode=ApprovalMode.MANUAL_ONLY,
        manual_authorization_present=True,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert allowed.ready_for_mutation is True


def test_preregistered_auto_requires_frozen_policy_artifact() -> None:
    blocked = structural_approval_contract_status(
        _enabled(auto=True),
        mode=ApprovalMode.PREREGISTERED_AUTO,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert blocked.ready_for_mutation is False
    assert "PREREGISTERED_POLICY_NOT_FROZEN" in blocked.to_mapping()["blockers"]

    allowed = structural_approval_contract_status(
        _enabled(auto=True),
        mode=ApprovalMode.PREREGISTERED_AUTO,
        preregistered_policy_frozen=True,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert allowed.ready_for_mutation is True


def test_structural_approval_descriptor_is_non_evidentiary() -> None:
    assert structural_approval_contract_check() is True
    mapping = structural_approval_contract_status().to_mapping()
    assert mapping["scientific_evidence"] is False
    assert mapping["ready_for_mutation"] is False


# Enumerate all policy configuration fields explicitly. If a new field lands,
# the coverage test below requires a corresponding provenance mutation check.
_HASH_CHANGES = {
    "enabled": False,
    "dry_run": True,
    "auto_approval": True,
    "auto_approval_threshold": 0.9,
    "max_changes_per_tick": 6,
    "max_neuron_additions_per_tick": 3,
    "max_neuron_removals_per_tick": 1,
    "max_synapse_additions_per_tick": 6,
    "max_synapse_removals_per_tick": 6,
    "min_neurons": 99,
    "max_neurons": 10001,
    "allow_neuron_pruning": True,
    "allow_synapse_pruning": False,
    "cooldown_ticks": 101,
}


def test_hash_fixture_covers_every_structural_config_field() -> None:
    assert set(_HASH_CHANGES) == {
        field.name for field in fields(StructuralPlasticityConfig)
    }


@pytest.mark.parametrize("field,value", _HASH_CHANGES.items())
def test_policy_hash_changes_for_each_config_field(field: str, value: object) -> None:
    original = _enabled()
    modified = replace(original, **{field: value})
    assert getattr(original, field) != getattr(modified, field)
    assert structural_policy_artifact_hash(original, mode=ApprovalMode.MANUAL_ONLY) != (
        structural_policy_artifact_hash(modified, mode=ApprovalMode.MANUAL_ONLY)
    )


def test_each_mode_has_distinct_policy_identity() -> None:
    mode_hashes = {
        structural_policy_artifact_hash(_enabled(auto=True), mode=mode)
        for mode in ApprovalMode
    }
    assert len(mode_hashes) == len(ApprovalMode)


_HARD_GATES = {
    "topology_changes_permitted": "TOPOLOGY_CHANGES_NOT_PERMITTED",
    "structural_barrier_available": "STRUCTURAL_BARRIER_NOT_AVAILABLE",
    "journal_healthy": "STRUCTURAL_JOURNAL_NOT_HEALTHY",
    "scientific_freeze_allows_mutation": "SCIENTIFIC_FREEZE_BLOCKS_MUTATION",
}


@pytest.mark.parametrize(
    "mode",
    [
        ApprovalMode.MANUAL_ONLY,
        ApprovalMode.POLICY_AUTO,
        ApprovalMode.PREREGISTERED_AUTO,
    ],
)
@pytest.mark.parametrize("gate,blocker", _HARD_GATES.items())
def test_authorization_cannot_bypass_any_barrier_precondition(
    mode: ApprovalMode, gate: str, blocker: str
) -> None:
    # This tests the descriptor's declared host-barrier availability gate only.
    # It does not execute topology mutation or assert real backend synchronization.
    prerequisites = {name: True for name in _HARD_GATES}
    ready = structural_approval_contract_status(
        _enabled(auto=True),
        mode=mode,
        manual_authorization_present=True,
        preregistered_policy_frozen=True,
        **prerequisites,
    )
    assert ready.ready_for_mutation
    prerequisites[gate] = False
    blocked = structural_approval_contract_status(
        _enabled(auto=True),
        mode=mode,
        manual_authorization_present=True,
        preregistered_policy_frozen=True,
        **prerequisites,
    )
    assert not blocked.ready_for_mutation
    assert blocker in blocked.to_mapping()["blockers"]
    assert blocked.policy_artifact_hash == ready.policy_artifact_hash
    assert blocked.to_mapping()["scientific_evidence"] is False


@pytest.mark.parametrize(
    "config",
    [
        StructuralPlasticityConfig(enabled=False, dry_run=False, auto_approval=True),
        StructuralPlasticityConfig(enabled=True, dry_run=True, auto_approval=True),
    ],
)
def test_disabled_or_dry_run_cannot_be_overridden_by_manual_authority(
    config: StructuralPlasticityConfig,
) -> None:
    state = structural_approval_contract_status(
        config,
        mode=ApprovalMode.MANUAL_ONLY,
        manual_authorization_present=True,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert not state.ready_for_mutation
    assert "STRUCTURAL_EXECUTION_DISABLED_OR_DRY_RUN" in state.to_mapping()["blockers"]


def test_disabled_mode_cannot_be_overridden_by_other_authorities() -> None:
    state = structural_approval_contract_status(
        _enabled(auto=True),
        mode=ApprovalMode.DISABLED,
        manual_authorization_present=True,
        preregistered_policy_frozen=True,
        topology_changes_permitted=True,
        structural_barrier_available=True,
        journal_healthy=True,
        scientific_freeze_allows_mutation=True,
    )
    assert not state.ready_for_mutation
    assert "STRUCTURAL_APPROVAL_DISABLED" in state.to_mapping()["blockers"]
