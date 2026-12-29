"""Resolve an actual successful CI run for the current trusted develop head.

Run from the workflow definition's trusted checkout with a read-only Actions
and contents token. No pull-request artifacts or source checkout are needed.
The GitHub API host is fixed, redirects are not followed, and no credentials
or arbitrary response text are written to logs or job outputs.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, cast

from src.ci_provenance import (
    REPOSITORY,
    WORKFLOW_NAME,
    WORKFLOW_PATH,
    positive_int,
    valid_ci_receipt,
    valid_sha,
)

GetJSON = Callable[[str], dict[str, Any]]
API_ROOT = f"/repos/{REPOSITORY}"


def require_object(value: object, description: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"Missing {description}")
    return cast(dict[str, Any], value)


def require_repo(value: object, description: str) -> None:
    if require_object(value, description).get("full_name") != REPOSITORY:
        raise ValueError(f"Unexpected {description}")


def develop_head(get_json: GetJSON) -> str:
    ref = get_json(f"{API_ROOT}/git/ref/heads/develop")
    obj = require_object(ref.get("object"), "develop ref target")
    sha = obj.get("sha")
    if (
        ref.get("ref") != "refs/heads/develop"
        or obj.get("type") != "commit"
        or not valid_sha(sha)
    ):
        raise ValueError("Invalid develop ref")
    return cast(str, sha)


def select_run(
    event_name: str,
    event: Mapping[str, Any],
    ref: str,
    event_sha: str,
    current_sha: str,
) -> int:
    require_repo(event.get("repository"), "event repository")
    if event_name == "workflow_run":
        run = require_object(event.get("workflow_run"), "workflow run event")
        require_repo(run.get("head_repository"), "event head repository")
        if (
            run.get("event") != "push"
            or run.get("head_branch") != "develop"
            or run.get("head_sha") != current_sha
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
            or run.get("name") != WORKFLOW_NAME
            or not positive_int(run.get("id"))
        ):
            raise ValueError(
                "Only successful current trusted develop push CI is accepted"
            )
        return cast(int, run["id"])
    if event_name == "workflow_dispatch":
        inputs = require_object(event.get("inputs"), "manual inputs")
        selected = inputs.get("ci_run_id")
        if (
            ref != "refs/heads/develop"
            or event_sha != current_sha
            or not isinstance(selected, str)
            or re.fullmatch(r"[1-9][0-9]{0,19}", selected) is None
        ):
            raise ValueError(
                "Dispatch must select the current develop and exact CI run ID"
            )
        return int(selected)
    raise ValueError("Untrusted verification trigger")


def receipt_for_run(
    run: Mapping[str, Any],
    workflow: Mapping[str, Any],
    run_id: int,
    current_sha: str,
) -> dict[str, Any]:
    require_repo(run.get("repository"), "CI repository")
    require_repo(run.get("head_repository"), "CI head repository")
    if (
        run.get("id") != run_id
        or run.get("name") != WORKFLOW_NAME
        or run.get("path")
        not in (
            WORKFLOW_PATH,
            f"{WORKFLOW_PATH}@develop",
            f"{WORKFLOW_PATH}@refs/heads/develop",
        )
        or workflow.get("name") != WORKFLOW_NAME
        or workflow.get("path") != WORKFLOW_PATH
        or not positive_int(workflow.get("id"))
        or run.get("workflow_id") != workflow.get("id")
        or run.get("head_sha") != current_sha
        or run.get("head_branch") != "develop"
        or run.get("event") != "push"
        or run.get("status") != "completed"
        or run.get("conclusion") != "success"
        or not positive_int(run.get("run_attempt"))
        or not positive_int(run.get("run_number"))
    ):
        raise ValueError("CI run does not match the successful current develop source")
    return {
        "repository": REPOSITORY,
        "workflow_name": WORKFLOW_NAME,
        "workflow_path": WORKFLOW_PATH,
        "workflow_id": workflow["id"],
        "workflow": f"{WORKFLOW_NAME} #{run['run_number']}",
        "run_id": run_id,
        "run_number": run["run_number"],
        "run_attempt": run["run_attempt"],
        "head_sha": current_sha,
        "event": "push",
        "head_branch": "develop",
        "status": "completed",
        "conclusion": "success",
    }


def require_latest_run(
    get_json: GetJSON, receipt: Mapping[str, Any], current_sha: str
) -> None:
    data = get_json(
        f"{API_ROOT}/actions/workflows/ci.yml/runs?branch=develop&event=push"
        f"&head_sha={current_sha}&per_page=100&page=1"
    )
    total = data.get("total_count")
    raw_runs = data.get("workflow_runs")
    if not positive_int(total) or not isinstance(raw_runs, list):
        raise ValueError("Missing or incomplete exact-source push CI run history")
    items = cast(list[Any], raw_runs)
    if len(items) != total:
        raise ValueError("Missing or incomplete exact-source push CI run history")
    runs = [require_object(raw, "CI run history item") for raw in items]
    for run in runs:
        if (
            run.get("workflow_id") != receipt.get("workflow_id")
            or run.get("event") != "push"
            or run.get("head_branch") != "develop"
            or run.get("head_sha") != current_sha
            or not positive_int(run.get("run_number"))
        ):
            raise ValueError("Unexpected run in exact-source CI history")
    latest = max(runs, key=lambda run: cast(int, run["run_number"]))
    if latest.get("id") != receipt.get("run_id"):
        raise ValueError("A newer push CI run exists for this source")


def verify_completed_ci(
    get_json: GetJSON, run_id: int, current_sha: str
) -> dict[str, Any]:
    """Verify the complete latest actual push CI for an exact source commit."""
    if not positive_int(run_id) or not valid_sha(current_sha):
        raise ValueError("Invalid CI run or source identity")
    workflow = get_json(f"{API_ROOT}/actions/workflows/ci.yml")
    run_url = f"{API_ROOT}/actions/runs/{run_id}"
    receipt = receipt_for_run(get_json(run_url), workflow, run_id, current_sha)
    require_latest_run(get_json, receipt, current_sha)
    jobs: dict[str, Any] = {}
    attempt = receipt["run_attempt"]
    total: int | None = None
    for page in range(1, 21):
        data = get_json(f"{run_url}/attempts/{attempt}/jobs?per_page=100&page={page}")
        current_total = data.get("total_count")
        if not positive_int(current_total) or (
            total is not None and current_total != total
        ):
            raise ValueError("Missing or inconsistent CI job count")
        total = cast(int, current_total)
        raw_jobs = data.get("jobs")
        if not isinstance(raw_jobs, list):
            raise ValueError("Missing CI jobs")
        for raw in cast(list[Any], raw_jobs):
            job = require_object(raw, "CI job")
            name = job.get("name")
            if not isinstance(name, str) or not name or name in jobs:
                raise ValueError("Missing or duplicated CI job name")
            jobs[name] = {
                key: job.get(key)
                for key in (
                    "id",
                    "run_id",
                    "run_attempt",
                    "head_sha",
                    "status",
                    "conclusion",
                )
            }
        if len(jobs) == total:
            break
        if len(jobs) > total or not raw_jobs:
            raise ValueError("Incomplete CI job list")
    if len(jobs) != total:
        raise ValueError("Incomplete CI job list")
    receipt["jobs"] = jobs
    if not valid_ci_receipt(receipt, current_sha):
        raise ValueError("CI required job missing, skipped, failed or mismatched")
    # Detect a new attempt or a moving develop ref during the API reads.
    checked = receipt_for_run(get_json(run_url), workflow, run_id, current_sha)
    if checked != {key: value for key, value in receipt.items() if key != "jobs"}:
        raise ValueError("CI run changed during validation")
    require_latest_run(get_json, receipt, current_sha)
    return receipt


def resolve_ci_receipt(
    get_json: GetJSON,
    event_name: str,
    event: Mapping[str, Any],
    ref: str,
    event_sha: str,
) -> dict[str, Any]:
    current_sha = develop_head(get_json)
    run_id = select_run(event_name, event, ref, event_sha, current_sha)
    receipt = verify_completed_ci(get_json, run_id, current_sha)
    if develop_head(get_json) != current_sha:
        raise ValueError("Develop changed during CI validation")
    return receipt


def api_getter(token: str) -> GetJSON:
    if not token:
        raise ValueError("Missing read-only GitHub token")

    def get_json(path: str) -> dict[str, Any]:
        if not path.startswith(API_ROOT + "/"):
            raise ValueError("Unexpected GitHub API path")
        conn = http.client.HTTPSConnection("api.github.com", timeout=30)
        try:
            conn.request(
                "GET",
                path,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28",
                    "User-Agent": "MHRN-verification-refresh",
                },
            )
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError(f"GitHub API request failed ({response.status})")
            raw = response.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError("GitHub API response too large")
            return require_object(json.loads(raw), "GitHub API object")
        finally:
            conn.close()

    return get_json


def main() -> int:
    try:
        if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
            raise ValueError("Unexpected workflow repository")
        event = require_object(
            json.loads(
                Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8")
            ),
            "GitHub event",
        )
        receipt = resolve_ci_receipt(
            api_getter(os.environ["GH_TOKEN"]),
            os.environ["GITHUB_EVENT_NAME"],
            event,
            os.environ["GITHUB_REF"],
            os.environ["GITHUB_SHA"],
        )
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
            output.write(f"source_sha={receipt['head_sha']}\n")
            output.write(
                f"receipt={json.dumps(receipt, sort_keys=True, separators=(',', ':'))}\n"
            )
        print(
            f"Verified completed CI run {receipt['run_id']} attempt {receipt['run_attempt']} on {receipt['head_sha']}"
        )
        return 0
    except ValueError as exc:
        print(f"Verification CI resolution failed: {exc}", file=sys.stderr)
        return 1
    except (KeyError, OSError, http.client.HTTPException) as exc:
        print(
            f"Verification CI resolution failed: {type(exc).__name__}", file=sys.stderr
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
