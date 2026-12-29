"""Fail-closed offline contract for an observed, completed develop push CI run.

The privileged verification workflow validates the receipt against GitHub's API
before running repository code. The dashboard subsequently checks this receipt
and its source-tree digest; legacy self-reported refresh runs cannot establish
release readiness. This is not a substitute for the release-branch policy.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any, cast

REPOSITORY = "Thomas-Heisig/MHRN"
WORKFLOW_PATH = ".github/workflows/ci.yml"
WORKFLOW_NAME = "Continuous Integration"
REQUIRED_JOBS = frozenset(
    {
        "lint-format",
        "wave4-contracts",
        "fe-contracts",
        "type-check",
        "security",
        "tests (3.13)",
        "large-storage",
        "cuda-ptxas",
        "scientific-integrity",
        "catalog-audit",
        "browser",
        "build",
        "docker",
        "docs",
        "ci-status",
    }
)
OPTIONAL_SKIP_JOB = "large-storage"


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def valid_sha(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value) is not None


def valid_ci_receipt(receipt: Mapping[str, Any], source_commit: object) -> bool:
    """Only a complete successful CI receipt for this exact source is acceptable."""
    if not valid_sha(source_commit) or receipt.get("head_sha") != source_commit:
        return False
    if (
        receipt.get("repository") != REPOSITORY
        or receipt.get("workflow_name") != WORKFLOW_NAME
        or receipt.get("workflow_path") != WORKFLOW_PATH
        or receipt.get("workflow") != f"{WORKFLOW_NAME} #{receipt.get('run_number')}"
        or receipt.get("event") != "push"
        or receipt.get("head_branch") != "develop"
        or receipt.get("status") != "completed"
        or receipt.get("conclusion") != "success"
        or not all(
            positive_int(receipt.get(key))
            for key in ("run_id", "run_number", "run_attempt", "workflow_id")
        )
    ):
        return False
    raw_jobs = receipt.get("jobs")
    if not isinstance(raw_jobs, dict):
        return False
    jobs = cast(dict[object, Any], raw_jobs)
    if not REQUIRED_JOBS.issubset(jobs):
        return False
    ids: set[int] = set()
    for name, raw_job in jobs.items():
        if not isinstance(name, str) or not name or not isinstance(raw_job, dict):
            return False
        job = cast(dict[str, Any], raw_job)
        job_id = job.get("id")
        if (
            not positive_int(job_id)
            or job_id in ids
            or job.get("status") != "completed"
            or job.get("run_id") != receipt.get("run_id")
            or job.get("run_attempt") != receipt.get("run_attempt")
            or job.get("head_sha") != source_commit
        ):
            return False
        ids.add(cast(int, job_id))
        conclusion = job.get("conclusion")
        if conclusion != "success" and not (
            name == OPTIONAL_SKIP_JOB and conclusion == "skipped"
        ):
            return False
    return True


def valid_linux_verification_environment(receipt: Mapping[str, Any]) -> bool:
    """Recognize the temporary, attested CP313 Linux technical-runtime backport.

    This is deliberately not a cross-platform release authorization. Future
    official package installation must establish its own verified provenance.
    """
    return (
        receipt.get("decision") == "VERIFIED_LINUX_TECHNICAL_RUNTIME_ONLY"
        and receipt.get("backport") == "13.0.0+mhrn.cve2026137940.1"
        and receipt.get("published_base") == "13.0.0"
        and receipt.get("native_abi_version") == "13.0.0"
        and receipt.get("advisory") == "CVE-2026-137940"
        and receipt.get("python_abi") == "cp313"
        and receipt.get("official_release") is False
        and receipt.get("global_release_authorized") is False
        and receipt.get("native_rebuild_byte_identical") is True
        and receipt.get("wheel_rebuild_byte_identical") is True
        and receipt.get("independent_rebuild_verified") is True
        and receipt.get("installed_wheel_and_record") == "verified"
        and receipt.get("actual_native_regression") == "passed"
        and receipt.get("pip_check") == "passed"
        and receipt.get("upstream_commit") == "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08"
        and receipt.get("official_source_sha256")
        == "cdcd1ba258178f7356d74170c9a81ba4eab6a5d55748bc402a5a2a6fe6be3510"
        and receipt.get("upstream_patch_sha256")
        == "53975af1d4e10057ac91a745343b91dc259d60ce4ee101f68459c107fedce035"
        and receipt.get("official_wheel_sha256")
        == "5f56499c1a74d2b862beb0c33b8016f99d095858455df9d21583bbbc1c15b582"
        and all(
            isinstance(receipt.get(key), str)
            and re.fullmatch(r"[0-9a-f]{64}", cast(str, receipt[key])) is not None
            for key in (
                "wheel_sha256",
                "patched_extension_sha256",
                "actual_loaded_extension_sha256",
            )
        )
        and receipt.get("actual_loaded_extension_sha256")
        == receipt.get("patched_extension_sha256")
    )
