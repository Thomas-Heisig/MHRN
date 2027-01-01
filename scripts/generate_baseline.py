"""Run the complete suite and publish an honest, source-bound test baseline.

Ordinary pytest invocations never update tracked verification artifacts. This
explicit command enables their publication and rejects failed/interrupted runs
or a source tree that changes while verification is running.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = REPO_ROOT / "tests" / "test_baseline.json"
sys.path.insert(0, str(REPO_ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--junit-output",
        type=Path,
        help="Optional new raw JUnit file outside repository",
    )
    args = parser.parse_args()
    junit_output = args.junit_output
    if junit_output is not None:
        if (
            not junit_output.is_absolute()
            or junit_output.resolve().is_relative_to(REPO_ROOT)
            or junit_output.exists()
            or junit_output.is_symlink()
        ):
            print("ERROR: JUnit export must be a new absolute file outside checkout")
            return 1
    from src.dashboard.gate_a_receipt import (
        BASELINE_COMMAND,
        NODE_RECEIPT_SCOPE,
        junit_node_results,
        receipt_digest,
        tally_nodes,
    )
    from src.dashboard.verification import (
        SCIENTIFIC_PATHS,
        TEST_PATHS,
        canonical_source_file_bytes,
        compute_source_tree_digest,
        current_git_head,
        inspect_source_tree,
        source_digest_paths,
    )

    if os.environ.get("PYTEST_ADDOPTS") or os.environ.get("PYTEST_PLUGINS"):
        print("ERROR: External pytest selection or plugins are not permitted")
        return 1
    initial_scope = inspect_source_tree(REPO_ROOT, NODE_RECEIPT_SCOPE)
    initial_commit = current_git_head(REPO_ROOT)
    if (
        not initial_commit
        or not initial_scope.git_available
        or initial_scope.mismatching_files
        or not initial_scope.digest
    ):
        print("ERROR: Gate A requires a clean committed verification scope")
        return 1
    initial_inspection = inspect_source_tree(REPO_ROOT)
    if initial_inspection.mismatching_files:
        print(
            "ERROR: Source freeze must be generated from a clean relevant tree: "
            + ", ".join(initial_inspection.mismatching_files)
        )
        return 1
    digest = compute_source_tree_digest(REPO_ROOT)
    if digest is None:
        print("ERROR: Cannot compute source digest")
        return 1
    with tempfile.TemporaryDirectory(prefix="brain5d-baseline-") as directory:
        report = Path(directory) / "pytest.xml"
        command = [
            sys.executable,
            "-m",
            "pytest",
            "tests/",
            "-q",
            "-ra",
            "-p",
            "scripts.baseline_nodeids",
            f"--junitxml={report}",
        ]
        environment = {**os.environ, "BRAIN5D_WRITE_VERIFICATION_ARTIFACTS": "1"}
        result = subprocess.run(
            command,
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=900,
        )
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
        if not report.is_file():
            print("ERROR: pytest produced no machine-readable results")
            return 1
        xml_root = ElementTree.parse(report).getroot()
        suites = xml_root.findall(".//testsuite")
        tests = sum(int(suite.get("tests", "0")) for suite in suites)
        failed = sum(int(suite.get("failures", "0")) for suite in suites)
        errors = sum(int(suite.get("errors", "0")) for suite in suites)
        skipped = sum(int(suite.get("skipped", "0")) for suite in suites)
        expected_failures = sum(
            1 for item in xml_root.iter("skipped") if item.get("type") == "pytest.xfail"
        )
        unexpected_pass_counts = re.findall(r"(\d+) xpassed", result.stdout)
        unexpected_passes = (
            int(unexpected_pass_counts[-1]) if unexpected_pass_counts else 0
        )
        passed = tests - failed - errors - skipped - unexpected_passes
        try:
            nodes = junit_node_results(xml_root)
        except ValueError as exc:
            print(f"ERROR: Cannot verify exact JUnit node outcomes: {exc}")
            return 1
        counts = tally_nodes(nodes)
        if (
            len(nodes) != tests
            or counts["passed"] != passed
            or counts["failed"] != failed
            or counts["error"] != errors
            or counts["skipped"] != skipped - expected_failures
            or counts["xfailed"] != expected_failures
            or counts["xpassed"] != unexpected_passes
        ):
            print("ERROR: JUnit node outcomes disagree with the actual suite summary")
            return 1
        final_scope = inspect_source_tree(REPO_ROOT, NODE_RECEIPT_SCOPE)
        final_inspection = inspect_source_tree(REPO_ROOT)
        unchanged = (
            final_inspection.digest == digest
            and not final_inspection.mismatching_files
            and final_scope.digest == initial_scope.digest
            and not final_scope.mismatching_files
            and current_git_head(REPO_ROOT) == initial_commit
        )
        success = (
            result.returncode == 0
            and passed > 0
            and errors == 0
            and failed == 0
            and unexpected_passes == 0
            and unchanged
        )
        baseline: dict[str, Any] = {
            "schema_version": 3,
            "tested_commit": initial_commit,
            "tested_tree_digest": digest,
            "tree_digest_paths": [
                "src/",
                "configs/",
                "research/schemas/",
                "pyproject.toml",
                "tests/",
            ],
            "tree_digest_excludes": ["tests/test_baseline.json"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "python": platform.python_version(),
            "platform": platform.platform(),
            "source_unchanged_during_run": unchanged,
            "full_collection": {
                "status": "passed" if success else "failed",
                "collected": tests,
                "collection_errors": errors,
            },
            "full_suite": {
                "command": BASELINE_COMMAND,
                "status": "passed" if success else "failed",
                "exit_code": result.returncode,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "skipped": skipped - expected_failures,
                "xfailed": expected_failures,
                "xpassed": unexpected_passes,
                "skipped_reasons": [
                    element.text or "" for element in xml_root.iter("skipped")
                ],
            },
        }
        receipt = {
            "schema_version": 1,
            "tested_commit": initial_commit,
            "tested_tree_digest": digest,
            "scope_digest": initial_scope.digest,
            "clean_input": True,
            "source_unchanged_during_run": unchanged,
            "command": BASELINE_COMMAND,
            "selection": "complete tests/; no filters or ignored paths",
            "junit_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            "nodes": nodes,
        }
        baseline["node_receipt"] = receipt
        baseline["node_receipt_sha256"] = receipt_digest(receipt)
        if junit_output is not None:
            with junit_output.open("xb") as target:
                target.write(report.read_bytes())
    baseline["source_files"] = {
        relative: hashlib.sha256(
            canonical_source_file_bytes(REPO_ROOT, relative)
        ).hexdigest()
        for relative in source_digest_paths(REPO_ROOT, SCIENTIFIC_PATHS + TEST_PATHS)
    }
    BASELINE_PATH.write_text(
        json.dumps(baseline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"Baseline: {passed} passed, {failed} failed, {errors} errors, {skipped} skipped; unchanged={unchanged}"
    )
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
