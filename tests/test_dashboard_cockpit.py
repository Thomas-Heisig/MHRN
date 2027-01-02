"""Complete canonical route -> seven-area presentation mapping."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

STATIC = Path("src/dashboard/static/frontend")


def test_every_existing_route_gets_one_cockpit_home() -> None:
    source = (STATIC / "workspace-router.js").read_text(encoding="utf-8")
    taxonomy = (STATIC / "cockpit-navigation.js").read_text(encoding="utf-8")
    raw = taxonomy.split("Object.freeze(", 1)[1].split(");", 1)[0]
    groups = json.loads(raw)
    routes = []
    area = ""
    for line in source.splitlines():
        match = re.match(r"^  ([a-z]+): \{$", line)
        if match:
            area = match.group(1)
        match = re.match(r'^\s*\["([a-z0-9-]+)", "[^"]+", "[^"]+"', line)
        if match:
            routes.append(f"{area}/{match.group(1)}")
    mapped = [key for group in groups for _, keys in group["sections"] for key in keys]
    assert len(groups) == 7
    assert len(routes) == len(set(routes)) == len(mapped) == len(set(mapped)) == 77
    assert set(mapped) == set(routes)
    assert all(
        group["default"] in sum((section[1] for section in group["sections"]), [])
        for group in groups
    )


def test_cockpit_is_read_only_and_ci_is_source_bound() -> None:
    overview = (STATIC / "cockpit-overview.js").read_text(encoding="utf-8")
    assert '"/api/experiment/workflow/catalog"' in overview
    assert '"/api/research/reviews"' in overview
    assert '"/api/releases/current"' in overview
    assert 'method: "POST"' not in overview
    assert "ciPresentation(gate)" in overview
    assert "Quell-CI" in overview and "CI am aktuellen SHA" in overview
    footer = (STATIC / "components/status-bar.js").read_text(encoding="utf-8")
    assert "ciPresentation(gate)" in footer
    assert "HEAD-CI" in footer
    html = (STATIC.parent / "index.html").read_text(encoding="utf-8")
    assert 'data-gs-wrap="ci"><b>CI extern</b>' in html
    assert 'data-gs-wrap="local"><b>Lokal</b>' in html
    assert 'data-gs-wrap="release"><b>Release</b>' in html
    assert "local_source_bound_qa_not_ci_or_release" in footer
    assert "release?.ready === true" in footer
    assert "manifest_scan_complete" in overview
    assert "progress" in overview and "EVID-Verweis ≠ bestätigte Evidenz" in overview


def test_ci_presentation_distinguishes_source_receipt_from_head() -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node is required for the frontend runtime contract")
    source = (STATIC / "core/ci-presentation.js").read_text(encoding="utf-8")
    program = """
import assert from "node:assert/strict";
const {ciPresentation} = await import(
  "data:text/javascript;base64," + Buffer.from(process.argv[1]).toString("base64")
);
const tested = "a".repeat(40);
const head = "b".repeat(40);
const digest = "c".repeat(64);
const unchanged = {
  source_freeze: {
    tested_commit: tested, current_commit: head,
    expected_tree_digest: digest, current_tree_digest: digest,
    dirty_relevant_paths: [], untracked_relevant_paths: [],
    mismatching_files: [], stale_reason: null
  },
  ci_status: {status: "passed", source: "phase_b_gate_status", head_sha: tested},
  release_readiness: {overall: "not_ready"}
};
// The proof artifact publication changes HEAD without changing tested source.
assert.deepEqual(ciPresentation(unchanged), {
  sourceStatus: "passed", headStatus: "nicht separat bestätigt", testedCommit: tested
});
const variant = (patch, ci = unchanged.ci_status) => ({
  ...unchanged, source_freeze: {...unchanged.source_freeze, ...patch}, ci_status: ci
});
assert.equal(ciPresentation(variant({current_commit: tested})).headStatus, "passed");
// A real source change must not be hidden by an earlier green receipt.
assert.equal(ciPresentation(variant({current_tree_digest: "d".repeat(64)})).sourceStatus, "stale");
assert.equal(ciPresentation(variant({dirty_relevant_paths: ["src/runtime/backend.py"]})).sourceStatus, "stale");
assert.equal(ciPresentation(variant({untracked_relevant_paths: ["src/new.py"]})).sourceStatus, "stale");
assert.equal(ciPresentation(variant({stale_reason: "working_tree_content_diff"})).sourceStatus, "stale");
// Missing, unrelated or malformed provenance stays unknown.
assert.equal(ciPresentation(undefined).sourceStatus, "unknown");
assert.equal(ciPresentation(variant({}, null)).sourceStatus, "unknown");
assert.equal(ciPresentation(variant({}, {...unchanged.ci_status, head_sha: head})).sourceStatus, "unknown");
assert.equal(ciPresentation(variant({}, {...unchanged.ci_status, source: "not_reported"})).sourceStatus, "unknown");
assert.equal(ciPresentation(variant({current_tree_digest: null})).sourceStatus, "unknown");
// Presentation never changes release readiness.
assert.equal(unchanged.release_readiness.overall, "not_ready");
"""
    subprocess.run(
        [node, "--input-type=module", "-e", program, source],
        check=True,
        capture_output=True,
        text=True,
    )


def test_capability_taxonomy_has_explicit_science_and_storage_homes() -> None:
    source = (STATIC / "cockpit-navigation.js").read_text(encoding="utf-8")
    groups = json.loads(source.split("Object.freeze(", 1)[1].split(");", 1)[0])
    assert [g["id"] for g in groups] == [
        "cockpit",
        "simulation",
        "being",
        "research",
        "review",
        "playground",
        "system",
    ]
    assert all("number" not in g for g in groups)
    homes = {
        key: group["id"]
        for group in groups
        for _, keys in group["sections"]
        for key in keys
    }
    assert homes["old/science-cellmodel"] == "simulation"
    assert homes["old/wesen-cognition"] == "being"
    assert homes["old/dashboard-snapshot"] == homes["old/wesen-profile"] == "system"
    assert homes["science/experiments"] == "research"
    assert homes["review/inbox"] == "review"
    assert homes["playground/pan"] == "playground"
    quick = (STATIC / "quick-navigation.js").read_text(encoding="utf-8")
    assert "COCKPIT_LAYOUT.map" in quick
    css = (STATIC / "styles/mhrn.css").read_text(encoding="utf-8")
    for token in (
        "--ev-live",
        "--ev-stale",
        "--ev-unknown",
        "--ev-not-evid",
        "--ev-negative",
        "--ev-gate-pass",
    ):
        assert token in css
    assert "prefers-reduced-motion" in css and "focus-visible" in css
    status = (STATIC / "components/capability-status.js").read_text(encoding="utf-8")
    assert "apiPost" not in status and 'method: "POST"' not in status
    assert "ciPresentation(gate)" in status
