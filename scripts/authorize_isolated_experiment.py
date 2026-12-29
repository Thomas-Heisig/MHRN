"""Authorize the reusable isolated experiment workflow without shell inputs.

Existing immutable DATA is verified, never re-executed or overwritten. A new
execution requires an explicitly allowlisted preregistration, exact clean
source freeze, independently validated successful CI and global release gate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from scripts.resolve_verification_ci import (
    GetJSON,
    api_getter,
    develop_head,
    verify_completed_ci,
)
from src.ci_provenance import REPOSITORY, valid_ci_receipt, valid_sha


@dataclass(frozen=True)
class Protocol:
    experiment_id: str
    runner: str
    verifier: str
    regression_tests: tuple[str, ...]
    preregistration: str
    preregistration_sha256: str
    preregistration_id: str
    protocol: str
    research_question: str
    hypothesis: str


# This exact reusable workflow contract is currently registered by
# snn005-holdout-r2.yml. Additional protocols require an explicit reviewed entry.
AUTHORIZED = {
    "EXP-SNN005-HOLDOUT-R2-20260919": Protocol(
        experiment_id="EXP-SNN005-HOLDOUT-R2-20260919",
        runner="scripts/run_snn005_holdout_r2.py",
        verifier="scripts/verify_snn005_holdout_r2.py",
        regression_tests=(
            "tests/test_empirical_evaluation.py",
            "tests/test_stdp_integration.py",
            "tests/test_gate_status.py",
            "tests/test_source_digest.py",
        ),
        preregistration="research/preregistrations/PREREG-SNN005-HOLDOUT-R2.json",
        preregistration_sha256="5fbd5ed81e3760e215694d075dea120e7a7ba97f0a56a61f073b0f3b6b6eef7a",
        preregistration_id="PREREG-SNN005-HOLDOUT-R2",
        protocol="snn005_native_association_holdout_r2",
        research_question="RQ-SNN-005",
        hypothesis="H-SNN-005-A",
    )
}
VERIFICATION_ONLY_PATHS = frozenset(
    {
        "tests/test_baseline.json",
        "research/generated/verification/determinism_infrastructure.json",
        "research/generated/verification/phase_b_gate_status.json",
        "research/generated/verification/restore_determinism.json",
        "research/generated/verification/single_listener.json",
        "research/generated/verification/structural_e2e.json",
        "research/generated/verification/structural_live_loop.json",
    }
)


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=root, text=True, timeout=30
    ).strip()


def require_clean(root: Path) -> None:
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Scientific checkout must be clean")


def read_json(path: Path) -> dict[str, Any]:
    raw: Any = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Invalid scientific authorization record")
    return cast(dict[str, Any], raw)


def resolve_protocol(
    root: Path, runner: str, verifier: str, experiment_id: str, regression_tests: str
) -> Protocol:
    protocol = AUTHORIZED.get(experiment_id)
    if protocol is None or (runner, verifier, tuple(regression_tests.split())) != (
        protocol.runner,
        protocol.verifier,
        protocol.regression_tests,
    ):
        raise ValueError(
            "Unregistered isolated experiment command or regression selection"
        )
    for relative in (
        protocol.runner,
        protocol.verifier,
        protocol.preregistration,
        *protocol.regression_tests,
    ):
        path = root / relative
        if path.resolve() != path or not path.is_file():
            raise ValueError("Missing or unsafe registered experiment path")
    prereg_path = root / protocol.preregistration
    if (
        hashlib.sha256(prereg_path.read_bytes()).hexdigest()
        != protocol.preregistration_sha256
    ):
        raise ValueError("Preregistered protocol bytes changed; new review required")
    prereg = read_json(prereg_path)
    if (
        prereg.get("preregistration_id") != protocol.preregistration_id
        or prereg.get("protocol") != protocol.protocol
        or prereg.get("research_question") != protocol.research_question
        or prereg.get("hypothesis") != protocol.hypothesis
        or prereg.get("execution_authorized") is not True
        or prereg.get("scientific_evidence") is not False
        or prereg.get("automatic_evidence_promotion") is not False
        or prereg.get("human_review_required") is not True
    ):
        raise ValueError("Protocol is not authorized by its exact preregistration")
    return protocol


def existing_data(root: Path, protocol: Protocol) -> bool:
    target = root / "research" / "experiments" / protocol.experiment_id
    if (
        target.is_symlink()
        or target.resolve() != target
        or (target.exists() and not target.is_dir())
    ):
        raise ValueError("Unsafe archived DATA location")
    return target.is_dir()


def require_gate(root: Path) -> tuple[str, dict[str, Any]]:
    # Protocol selection must work before dependency installation.
    from src.dashboard.gate_status import GateStatusBuilder
    from src.dashboard.verification import compute_source_tree_digest

    artifact = read_json(
        root / "research/generated/verification/phase_b_gate_status.json"
    )
    freeze_raw = artifact.get("source_freeze")
    receipt_raw = artifact.get("continuous_integration")
    if not isinstance(freeze_raw, dict) or not isinstance(receipt_raw, dict):
        raise ValueError("No source-bound release verification")
    freeze = cast(dict[str, Any], freeze_raw)
    receipt = cast(dict[str, Any], receipt_raw)
    source_commit = freeze.get("commit")
    digest = compute_source_tree_digest(root)
    if (
        artifact.get("schema_version") != 2
        or not valid_sha(source_commit)
        or digest is None
        or freeze.get("tested_tree_digest") != digest
        or not valid_ci_receipt(receipt, source_commit)
    ):
        raise ValueError("Stale or incomplete CI/source provenance")
    status = GateStatusBuilder(repo_root=root).build()
    scientific = cast(dict[str, Any], status["scientific_gate"])
    ci = cast(dict[str, Any], status["ci_status"])
    release = cast(dict[str, Any], status["release_readiness"])
    if (
        scientific.get("overall") != "passed"
        or ci.get("status") != "passed"
        or ci.get("global_release_authorized") is not True
        or release.get("ready") is not True
        or artifact.get("release_readiness") != "ready"
    ):
        raise ValueError(
            "New execution requires actual passed scientific, CI and global release gates"
        )
    return cast(str, source_commit), receipt


def authorize_new(
    root: Path, protocol: Protocol, get_json: GetJSON, repository: str, ref: str
) -> None:
    if repository != REPOSITORY or ref != "refs/heads/develop":
        raise ValueError(
            "New isolated execution requires the trusted current develop checkout"
        )
    require_clean(root)
    if existing_data(root, protocol):
        raise ValueError("Already persisted DATA must be verified, not re-executed")
    head = git(root, "rev-parse", "HEAD")
    if not valid_sha(head) or develop_head(get_json) != head:
        raise ValueError("Develop moved or checkout is not the current trusted source")
    source_commit, receipt = require_gate(root)
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", source_commit, head],
        cwd=root,
        check=True,
        timeout=30,
    )
    changed = set(git(root, "diff", "--name-only", source_commit, head).splitlines())
    if not changed <= VERIFICATION_ONLY_PATHS:
        raise ValueError(
            "Checkout differs from verified source outside generated proofs"
        )
    actual = verify_completed_ci(get_json, cast(int, receipt["run_id"]), source_commit)
    if actual != receipt or develop_head(get_json) != head:
        raise ValueError("Actual CI receipt or current develop changed")
    require_clean(root)


def clean_child_env() -> dict[str, str]:
    # Never hand workflow/control credentials to runner, verifier or tests.
    return {
        key: value
        for key, value in os.environ.items()
        if key
        not in {
            "GH_TOKEN",
            "GITHUB_TOKEN",
            "GITHUB_ENV",
            "GITHUB_OUTPUT",
            "GITHUB_PATH",
            "GITHUB_STEP_SUMMARY",
            "ACTIONS_RUNTIME_TOKEN",
            "ACTIONS_RUNTIME_URL",
            "ACTIONS_RESULTS_URL",
            "ACTIONS_ID_TOKEN_REQUEST_TOKEN",
            "ACTIONS_ID_TOKEN_REQUEST_URL",
        }
    }


def run_python(root: Path, args: list[str]) -> None:
    subprocess.run([sys.executable, *args], cwd=root, env=clean_child_env(), check=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode", choices=("protocol", "regressions", "verify-existing", "execute")
    )
    args = parser.parse_args()
    try:
        root = Path.cwd().resolve()
        protocol = resolve_protocol(
            root,
            os.environ["MHRN_RUNNER"],
            os.environ["MHRN_VERIFIER"],
            os.environ["MHRN_EXPERIMENT_ID"],
            os.environ["MHRN_REGRESSION_TESTS"],
        )
        require_clean(root)
        if args.mode == "protocol":
            with Path(os.environ["GITHUB_OUTPUT"]).open(
                "a", encoding="utf-8"
            ) as output:
                output.write(
                    f"persisted={'true' if existing_data(root, protocol) else 'false'}\n"
                )
                output.write(f"experiment_id={protocol.experiment_id}\n")
        elif args.mode == "regressions":
            run_python(root, ["-m", "pytest", "-q", *protocol.regression_tests])
        elif args.mode == "verify-existing":
            if not existing_data(root, protocol):
                raise ValueError("No existing archived DATA to verify")
            run_python(root, [protocol.verifier])
        else:
            get_json = api_getter(os.environ["GH_TOKEN"])
            repository, ref = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_REF"]
            authorize_new(root, protocol, get_json, repository, ref)
            export = Path(os.environ["RUNNER_TEMP"]).resolve() / "isolated-experiment"
            if export.exists() or export.is_symlink():
                raise ValueError("New isolated export must be absent")
            run_python(
                root,
                [
                    "scripts/run_experiment_isolated.py",
                    "--runner",
                    protocol.runner,
                    "--verifier",
                    protocol.verifier,
                    "--experiment-id",
                    protocol.experiment_id,
                    "--export-dir",
                    str(export),
                ],
            )
            # Refuse publication if any required gate changed during execution.
            authorize_new(root, protocol, get_json, repository, ref)
        require_clean(root)
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(f"Isolated experiment blocked: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
