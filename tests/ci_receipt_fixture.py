"""Synthetic CI receipts used only in unit tests; never release evidence."""

from typing import Any

from src.ci_provenance import REPOSITORY, REQUIRED_JOBS, WORKFLOW_NAME, WORKFLOW_PATH


def synthetic_ci_receipt(head_sha: str) -> dict[str, Any]:
    run_id = 123
    attempt = 2
    return {
        "repository": REPOSITORY,
        "workflow_name": WORKFLOW_NAME,
        "workflow_path": WORKFLOW_PATH,
        "workflow_id": 9,
        "workflow": f"{WORKFLOW_NAME} #4",
        "run_id": run_id,
        "run_number": 4,
        "run_attempt": attempt,
        "head_sha": head_sha,
        "event": "push",
        "head_branch": "develop",
        "status": "completed",
        "conclusion": "success",
        "jobs": {
            name: {
                "id": index + 10,
                "run_id": run_id,
                "run_attempt": attempt,
                "head_sha": head_sha,
                "status": "completed",
                "conclusion": "skipped" if name == "large-storage" else "success",
            }
            for index, name in enumerate(sorted(REQUIRED_JOBS))
        },
    }
