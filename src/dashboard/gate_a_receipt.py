"""Source-bound, per-node verification for Gate A (engineering only).

A successful aggregate or a file on disk cannot establish an individual test.
The privileged Verification Refresh workflow binds the generated JUnit-derived
receipt into its separately verified CI provenance. Historical baselines remain
readable by Gate B but cannot establish a Gate A node result.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import cast
from xml.etree import ElementTree

from src.ci_provenance import (
    positive_int,
    valid_ci_receipt,
    valid_linux_verification_environment,
    valid_sha,
)
from src.dashboard.verification import (
    SCIENTIFIC_PATHS,
    TEST_PATHS,
    compute_source_tree_digest,
    evaluate_test_baseline,
    inspect_source_tree,
    read_test_baseline,
)

BASELINE_COMMAND = (
    "python -m pytest tests/ -q -ra -p scripts.baseline_nodeids "
    "--junitxml=<temporary-report>"
)
NODE_RECEIPT_SCOPE = (
    SCIENTIFIC_PATHS
    + TEST_PATHS
    + [
        "scripts/generate_baseline.py",
        "scripts/baseline_nodeids.py",
        "scripts/check_verification_publish_scope.py",
        ".github/workflows/verification-refresh.yml",
    ]
)
NODE_RECEIPT_PATH = "tests/test_baseline.json"
CI_ARTIFACT_PATH = "research/generated/verification/phase_b_gate_status.json"

# Exact released CI node IDs; optional 50k storage smoke is intentionally separate.
REQUIRED_TEST_NODES_BY_FILE: dict[str, tuple[str, ...]] = {
    "tests/test_brain5d_launcher.py": (
        "tests/test_brain5d_launcher.py::test_launcher_forwards_integrated_dashboard_bind_arguments",
        "tests/test_brain5d_launcher.py::test_launcher_detects_live_pid_and_occupied_port",
        "tests/test_brain5d_launcher.py::test_dashboard_access_urls_separate_bind_local_and_lan_addresses",
        "tests/test_brain5d_launcher.py::test_parse_listening_pid_from_windows_netstat_output",
        "tests/test_brain5d_launcher.py::test_parse_localized_windows_netstat_listener_state",
        "tests/test_brain5d_launcher.py::test_launcher_starts_exactly_one_process",
    ),
    "tests/test_dashboard_single_instance.py": (
        "tests/test_dashboard_single_instance.py::test_debug_bridge_reports_bridge_and_controller_present",
        "tests/test_dashboard_single_instance.py::test_debug_bridge_reports_absent_without_bridge",
        "tests/test_dashboard_single_instance.py::test_bridge_identity_stable_across_requests",
        "tests/test_dashboard_single_instance.py::test_structural_status_never_reports_bridge_missing_when_attached",
        "tests/test_dashboard_single_instance.py::test_structural_status_reports_missing_when_no_bridge",
        "tests/test_dashboard_single_instance.py::test_unknown_api_paths_return_json_404_not_index_html",
        "tests/test_dashboard_single_instance.py::test_unknown_api_subpath_under_structural_returns_json_404",
        "tests/test_dashboard_single_instance.py::test_only_one_listener_owns_bound_port",
        "tests/test_dashboard_single_instance.py::test_bridge_object_identity_matches_server_attachment",
    ),
    "tests/test_runtime_controller_alpha4.py": (
        "tests/test_runtime_controller_alpha4.py::test_operator_can_run_exact_ticks",
        "tests/test_runtime_controller_alpha4.py::test_alpha5_runtime_aliases_preserve_bounded_execution",
        "tests/test_runtime_controller_alpha4.py::test_runtime_clock_reports_target_and_realtime_ratio",
        "tests/test_runtime_controller_alpha4.py::test_runtime_clock_none_is_unlimited_max_mode",
        "tests/test_runtime_controller_alpha4.py::test_runtime_profile_exposes_all_full_stack_phase_slots",
        "tests/test_runtime_controller_alpha4.py::test_native_batch_preserves_per_tick_homeostasis_and_hook_order[False-False]",
        "tests/test_runtime_controller_alpha4.py::test_native_batch_preserves_per_tick_homeostasis_and_hook_order[True-False]",
        "tests/test_runtime_controller_alpha4.py::test_native_batch_preserves_per_tick_homeostasis_and_hook_order[False-True]",
        "tests/test_runtime_controller_alpha4.py::test_native_batch_preserves_per_tick_homeostasis_and_hook_order[True-True]",
        "tests/test_runtime_controller_alpha4.py::test_native_boundary_preserves_real_network_results_hooks_and_homeostasis",
        "tests/test_runtime_controller_alpha4.py::test_native_boundary_rejects_inconsistent_step_and_batch",
        "tests/test_runtime_controller_alpha4.py::test_native_boundary_uses_network_replaced_by_runtime_restore",
    ),
    "tests/test_dashboard_control_api.py": (
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_run_ticks_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_step_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_pause_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_stop_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_snapshot_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_start_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_resume_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_configure_command",
        "tests/test_dashboard_control_api.py::TestCanonicalContract::test_single_step_command",
        "tests/test_dashboard_control_api.py::TestLegacyContract::test_legacy_step_action",
        "tests/test_dashboard_control_api.py::TestLegacyContract::test_legacy_run_ticks_action",
        "tests/test_dashboard_control_api.py::TestLegacyContract::test_legacy_pause_action",
        "tests/test_dashboard_control_api.py::TestLegacyContract::test_legacy_stop_action",
        "tests/test_dashboard_control_api.py::TestValidation::test_missing_command_returns_400",
        "tests/test_dashboard_control_api.py::TestValidation::test_unknown_command_returns_400",
        "tests/test_dashboard_control_api.py::TestValidation::test_non_dict_body_returns_400",
        "tests/test_dashboard_control_api.py::TestValidation::test_invalid_ticks_type_returns_400",
        "tests/test_dashboard_control_api.py::TestValidation::test_unsupported_content_type_returns_415",
        "tests/test_dashboard_control_api.py::TestControlStatus::test_get_control_status_returns_200",
        "tests/test_dashboard_control_api.py::TestUnknownApiRoutes::test_unknown_get_route_returns_json_404",
        "tests/test_dashboard_control_api.py::TestUnknownApiRoutes::test_unknown_post_route_returns_json_404",
    ),
    "tests/test_dashboard_control_service.py": (
        "tests/test_dashboard_control_service.py::test_control_service_rejects_invalid_action",
        "tests/test_dashboard_control_service.py::test_control_service_steps_runtime",
    ),
    "tests/test_dashboard_completion.py": (
        "tests/test_dashboard_completion.py::test_evidence_scope_digest_ignores_unrelated_dashboard_file",
        "tests/test_dashboard_completion.py::test_scoped_artifact_digest_is_preferred_and_legacy_fallback_remains",
        "tests/test_dashboard_completion.py::test_tick0_dashboard_shows_real_network_size",
        "tests/test_dashboard_completion.py::test_null_storage_metrics_serialize_as_none",
        "tests/test_dashboard_completion.py::test_measured_zero_storage_serializes_as_zero",
        "tests/test_dashboard_completion.py::test_disabled_homeostasis_serializes_enabled_false",
        "tests/test_dashboard_completion.py::test_integration_status_reports_disabled_for_structural_when_not_configured",
        "tests/test_dashboard_completion.py::test_canonical_command_run_ticks_advances_exactly_n_ticks",
        "tests/test_dashboard_completion.py::test_canonical_command_step_advances_exactly_one_tick",
        "tests/test_dashboard_completion.py::test_runtime_clock_can_be_configured_through_control_service",
        "tests/test_dashboard_completion.py::test_legacy_action_still_accepted_for_compat",
        "tests/test_dashboard_completion.py::test_structural_status_unconfigured_when_no_coordinator",
        "tests/test_dashboard_completion.py::test_network_summary_returns_real_counts",
        "tests/test_dashboard_completion.py::test_neuron_inspector_returns_real_5d_coordinates",
        "tests/test_dashboard_completion.py::test_neuron_inspector_pagination_consistent",
        "tests/test_dashboard_completion.py::test_synapse_inspector_returns_real_weights_and_delays",
        "tests/test_dashboard_completion.py::test_projection_endpoint_contains_real_5d_coordinates",
        "tests/test_dashboard_completion.py::test_integration_status_reads_test_baseline",
        "tests/test_dashboard_completion.py::test_stale_tested_commit_detection",
        "tests/test_dashboard_completion.py::test_tree_digest_match_reports_passed",
        "tests/test_dashboard_completion.py::test_unknown_api_route_returns_json_error_not_spa",
        "tests/test_dashboard_completion.py::test_network_inspector_provenance_is_live",
        "tests/test_dashboard_completion.py::test_no_demo_heatmap_source_class_in_inspector_module",
        "tests/test_dashboard_completion.py::test_serve_dashboard_does_not_create_demo_heatmap",
    ),
    "tests/test_b5d_storage.py": (
        "tests/test_b5d_storage.py::test_storage_layout_separates_controlled_roots",
        "tests/test_b5d_storage.py::test_storage_scope_transitions_are_fail_closed",
        "tests/test_b5d_storage.py::test_format_invariants_and_endianness",
        "tests/test_b5d_storage.py::test_restartable_snapshot_roundtrip",
        "tests/test_b5d_storage.py::test_optical_only_snapshot_is_128_bytes_per_neuron",
        "tests/test_b5d_storage.py::test_custom_optical_sidecar_is_persisted",
        "tests/test_b5d_storage.py::test_records_are_sorted_and_binary_searchable",
        "tests/test_b5d_storage.py::test_synapse_range_lookup_is_source_scoped",
        "tests/test_b5d_storage.py::test_duplicate_neuron_ids_in_corrupt_file_are_rejected",
        "tests/test_b5d_storage.py::test_writer_rejects_dangling_synapse_target",
        "tests/test_b5d_storage.py::test_metadata_limit_and_invalid_json_are_rejected",
        "tests/test_b5d_storage.py::test_invalid_magic_version_and_short_header_are_rejected",
        "tests/test_b5d_storage.py::test_truncated_neuron_and_synapse_sections_are_rejected",
        "tests/test_b5d_storage.py::test_non_zero_alignment_padding_is_rejected_by_full_scan",
        "tests/test_b5d_storage.py::test_context_manager_and_close_are_resource_safe",
        "tests/test_b5d_storage.py::test_fixed_timestamp_produces_byte_deterministic_snapshot",
        "tests/test_b5d_storage.py::test_offsets_are_aligned_and_size_is_exact",
    ),
    "tests/test_heatmap.py": (
        "tests/test_heatmap.py::test_all_heatmaps_have_xy_shape_and_finite_values",
        "tests/test_heatmap.py::test_weight_projection_averages_incoming_weights_per_neuron",
        "tests/test_heatmap.py::test_energy_projection_averages_hidden_dimensions",
        "tests/test_heatmap.py::test_activity_uses_recent_spike_decay",
        "tests/test_heatmap.py::test_invalid_heatmap_kind_is_rejected",
    ),
    "tests/test_structural_heatmap.py": (
        "tests/test_structural_heatmap.py::test_structural_heatmap_projects_xy",
    ),
    "tests/test_research_registry.py": (
        "tests/test_research_registry.py::TestRegistryUniqueness::test_no_duplicate_ids_within_each_file",
        "tests/test_research_registry.py::TestRegistryUniqueness::test_no_duplicate_ids_across_files",
        "tests/test_research_registry.py::TestRegistryIdFormat::test_question_ids_have_correct_format",
        "tests/test_research_registry.py::TestRegistryIdFormat::test_hypothesis_ids_have_correct_format",
        "tests/test_research_registry.py::TestRegistryIdFormat::test_claim_ids_have_correct_format",
        "tests/test_research_registry.py::TestRegistryIdFormat::test_source_ids_have_correct_format",
        "tests/test_research_registry.py::TestRegistryReferences::test_hypothesis_references_resolve",
        "tests/test_research_registry.py::TestRegistryReferences::test_claim_references_resolve",
        "tests/test_research_registry.py::TestRegistryReferences::test_question_literature_references_resolve",
        "tests/test_research_registry.py::TestRegistryReferences::test_claim_source_references_resolve",
        "tests/test_research_registry.py::TestRegistryReferences::test_source_question_references_resolve",
        "tests/test_research_registry.py::TestRegistryRequiredFields::test_required_fields_present",
        "tests/test_research_registry.py::TestRegistryOrphans::test_no_unreferenced_hypotheses",
    ),
}

OUTCOMES = frozenset({"passed", "failed", "error", "skipped", "xfailed", "xpassed"})


def receipt_digest(receipt: Mapping[str, object]) -> str:
    """Canonical representation hashed by the independent verification refresh."""
    return hashlib.sha256(
        json.dumps(
            receipt, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()


def scope_digest(repo_root: Path) -> str | None:
    return compute_source_tree_digest(repo_root, NODE_RECEIPT_SCOPE)


def junit_node_results(root: ElementTree.Element) -> list[dict[str, str]]:
    """Extract actual nodes and statuses, rejecting ambiguous/missing identities.

    The pytest plugin annotates each collected item's real nodeid, avoiding
    guesses from display classnames, file paths or parameter suffixes.
    """
    rows: dict[str, dict[str, str]] = {}
    for case in root.iter("testcase"):
        props: dict[str, list[str]] = {}
        for prop in case.findall("./properties/property"):
            name, value = prop.get("name"), prop.get("value")
            if name is not None and value is not None:
                props.setdefault(name, []).append(value)
        ids = props.get("mhrn_node_id", [])
        if len(ids) != 1 or not ids[0].startswith("tests/") or "::" not in ids[0]:
            raise ValueError("JUnit testcase lacks one exact collected node ID")
        node = ids[0]
        if node in rows:
            raise ValueError(f"Duplicate JUnit node: {node}")
        markers = [
            child for child in case if child.tag in {"failure", "error", "skipped"}
        ]
        if len(markers) > 1:
            raise ValueError(f"Ambiguous JUnit outcome: {node}")
        xpass = props.get("mhrn_unexpected_pass", [])
        if len(xpass) > 1 or (xpass and xpass != ["true"]):
            raise ValueError(f"Invalid xpass marker: {node}")
        reason = ""
        if markers:
            mark = markers[0]
            if xpass:
                raise ValueError(f"Conflicting xpass marker: {node}")
            outcome = {"failure": "failed", "error": "error", "skipped": "skipped"}[
                mark.tag
            ]
            if mark.tag == "skipped" and mark.get("type") == "pytest.xfail":
                outcome = "xfailed"
            if outcome in {"skipped", "xfailed"}:
                reason = " ".join(
                    item for item in (mark.get("message", ""), mark.text or "") if item
                ).strip()
                if not reason:
                    raise ValueError(f"Missing skip reason: {node}")
        else:
            outcome = "xpassed" if xpass else "passed"
        rows[node] = {"node_id": node, "outcome": outcome, "skip_reason": reason}
    if not rows:
        raise ValueError("No individually identified JUnit testcases")
    return [rows[node] for node in sorted(rows)]


def tally_nodes(rows: list[dict[str, str]]) -> Counter[str]:
    return Counter(row["outcome"] for row in rows)


def _sha256(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


@dataclass(frozen=True)
class NodeReceipt:
    state: str
    reason: str
    nodes: dict[str, str]

    def evaluate(self, required: tuple[str, ...]) -> tuple[str, str]:
        if self.state not in {"ready", "failed_run"}:
            return self.state, self.reason
        failures = [
            node
            for node in required
            if self.nodes.get(node) in {"failed", "error", "xpassed"}
        ]
        if failures:
            return "failed", "Required test failed: " + ", ".join(failures)
        if self.state == "failed_run":
            return "pending", "Full node receipt did not establish a successful run"
        missing = [node for node in required if self.nodes.get(node) != "passed"]
        if missing:
            return "pending", "Required node missing or skipped: " + ", ".join(missing)
        return "passed", f"{len(required)} individually verified test nodes"


def _json_object(value: object) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None
    mapping = cast(dict[object, object], value)
    if not all(isinstance(key, str) for key in mapping):
        return None
    return cast(dict[str, object], mapping)


def validate_node_receipt(
    baseline: object,
    phase: object,
    *,
    current_tree: str | None,
    current_scope: str | None,
    source_stale: bool,
) -> NodeReceipt:
    """Canonical release receipt; independent hosted proof is mandatory."""
    return _validate_node_receipt(
        baseline,
        phase,
        current_tree=current_tree,
        current_scope=current_scope,
        source_stale=source_stale,
        local_display_only=False,
    )


def _validate_node_receipt(
    baseline: object,
    phase: object,
    *,
    current_tree: str | None,
    current_scope: str | None,
    source_stale: bool,
    local_display_only: bool,
) -> NodeReceipt:
    """Validate identities, counts, source hashes and independent CI binding.

    Offline validation assumes the provenance published by the governed refresh
    workflow, not an arbitrary untrusted JSON document. The actual workflow
    observes GitHub CI before accepting the independent node receipt digest.
    """
    pending = NodeReceipt("pending", "No valid source-bound per-node receipt", {})
    baseline = _json_object(baseline)
    if baseline is None:
        return pending
    receipt = _json_object(baseline.get("node_receipt"))
    if receipt is None:
        return pending
    if not current_tree or not current_scope or source_stale:
        return NodeReceipt("stale", "Source changed since node verification", {})
    if (
        receipt.get("tested_tree_digest") != current_tree
        or receipt.get("scope_digest") != current_scope
    ):
        return NodeReceipt("stale", "Node receipt source/scope digest is stale", {})
    commit = receipt.get("tested_commit")
    if (
        baseline.get("schema_version") != 3
        or receipt.get("schema_version") != 1
        or not valid_sha(commit)
        or baseline.get("tested_commit") != commit
        or baseline.get("tested_tree_digest") != current_tree
        or baseline.get("source_unchanged_during_run") is not True
        or receipt.get("source_unchanged_during_run") is not True
        or receipt.get("clean_input") is not True
        or receipt.get("command") != BASELINE_COMMAND
        or receipt.get("selection") != "complete tests/; no filters or ignored paths"
        or not _sha256(receipt.get("junit_sha256"))
        or baseline.get("node_receipt_sha256") != receipt_digest(receipt)
    ):
        return pending
    rows = receipt.get("nodes")
    if not isinstance(rows, list) or not rows:
        return pending
    nodes: dict[str, str] = {}
    for raw_row in cast(list[object], rows):
        row = _json_object(raw_row)
        if row is None:
            return pending
        node, outcome, reason = (
            row.get("node_id"),
            row.get("outcome"),
            row.get("skip_reason"),
        )
        if (
            set(row) != {"node_id", "outcome", "skip_reason"}
            or not isinstance(node, str)
            or not node.startswith("tests/")
            or "::" not in node
            or node in nodes
            or not isinstance(outcome, str)
            or outcome not in OUTCOMES
            or not isinstance(reason, str)
            or (outcome in {"skipped", "xfailed"}) != bool(reason.strip())
        ):
            return pending
        nodes[node] = outcome
    counts = Counter(nodes.values())
    suite = _json_object(baseline.get("full_suite"))
    collection = _json_object(baseline.get("full_collection"))
    if suite is None or collection is None:
        return pending
    exact_counts = {
        "passed": counts["passed"],
        "failed": counts["failed"],
        "errors": counts["error"],
        "skipped": counts["skipped"],
        "xfailed": counts["xfailed"],
        "xpassed": counts["xpassed"],
    }
    if (
        any(
            type(suite.get(key)) is not int or suite[key] != value
            for key, value in exact_counts.items()
        )
        or suite.get("command") != BASELINE_COMMAND
        or type(collection.get("collected")) is not int
        or collection["collected"] != len(nodes)
        or type(collection.get("collection_errors")) is not int
    ):
        return pending
    if any(counts[key] for key in ("failed", "error", "xpassed")):
        # Exact failure remains visible; never infer a pass from a failed run.
        return NodeReceipt("failed_run", "Exact run reports failures", nodes)
    if (
        suite.get("status") != "passed"
        or type(suite.get("exit_code")) is not int
        or suite["exit_code"] != 0
        or collection.get("status") != "passed"
        or collection["collection_errors"] != 0
    ):
        return pending
    if local_display_only:
        # Never a canonical release receipt. Only the local, source-bound
        # node facts are returned for transparent engineering status display.
        return NodeReceipt(
            "local_verified", "Local source-bound node receipt; no hosted CI", nodes
        )
    phase = _json_object(phase)
    if (
        phase is None
        or phase.get("schema_version") != 2
        or phase.get("status") != "verified"
    ):
        return pending
    freeze = _json_object(phase.get("source_freeze"))
    ci = _json_object(phase.get("continuous_integration"))
    refresh = _json_object(phase.get("verification_refresh"))
    phase_baseline = _json_object(phase.get("baseline"))
    environment = (
        _json_object(refresh.get("environment")) if refresh is not None else None
    )
    if (
        freeze is None
        or freeze.get("commit") != commit
        or freeze.get("tested_tree_digest") != current_tree
        or ci is None
        or not valid_ci_receipt(ci, commit)
        or refresh is None
        or refresh.get("source_commit") != commit
        or refresh.get("proof_status") != "generated"
        or not positive_int(refresh.get("run_id"))
        or not positive_int(refresh.get("run_number"))
        or not valid_sha(refresh.get("workflow_sha"))
        or not _sha256(refresh.get("environment_receipt_sha256"))
        or environment is None
        or not valid_linux_verification_environment(environment)
        or phase_baseline is None
        or phase_baseline.get("artifact") != NODE_RECEIPT_PATH
        or phase_baseline.get("passed") != counts["passed"]
        or phase_baseline.get("failed") != counts["failed"]
        or phase_baseline.get("skipped") != counts["skipped"] + counts["xfailed"]
        or phase_baseline.get("collection_errors") != collection["collection_errors"]
        or phase_baseline.get("gate_a_node_receipt_sha256")
        != baseline["node_receipt_sha256"]
    ):
        return pending
    return NodeReceipt("ready", "Verified exact per-node receipt", nodes)


def load_node_receipt(repo_root: Path) -> NodeReceipt:
    return load_node_receipts(repo_root)[0]


def load_node_receipts(repo_root: Path) -> tuple[NodeReceipt, NodeReceipt]:
    """Return canonical and strictly separate local-display receipts from one source scan."""
    baseline = read_test_baseline(repo_root)
    try:
        phase = json.loads((repo_root / CI_ARTIFACT_PATH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        phase = None
    try:
        evaluation = evaluate_test_baseline(repo_root)
        scope = inspect_source_tree(repo_root, NODE_RECEIPT_SCOPE)
        canonical = validate_node_receipt(
            baseline,
            phase,
            current_tree=evaluation.current_tree_digest,
            current_scope=scope.digest,
            source_stale=evaluation.stale or bool(scope.mismatching_files),
        )
        local = _validate_node_receipt(
            baseline,
            None,
            current_tree=evaluation.current_tree_digest,
            current_scope=scope.digest,
            source_stale=evaluation.stale or bool(scope.mismatching_files),
            local_display_only=True,
        )
        return canonical, local
    except (TypeError, ValueError, OSError):
        pending = NodeReceipt("pending", "Malformed source-bound node receipt", {})
        return pending, pending
