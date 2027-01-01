"""Static plan/source identity check only. Never executes PAN or grants authority."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

PLAN_SHA256 = "857314b4e676ca5cd302d23d2f8fc69c7bfac4ed39c53a8f22595bcce33551fb"
BASE_COMMIT = "a83b5343be5d8e0d5f9031b91219eeacc371ab0d"
MAIN_COMMIT = "102f7a256bb5508a53e35651a3a827d8a8f67868"


def check(path: Path, repo: Path) -> dict[str, Any]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PLAN_SHA256:
        raise ValueError("Exact reviewed pilot package SHA-256 mismatch")
    package = json.loads(raw)
    if (
        package.get("schema") != "MHRN_PROPOSED_A0_PAN_SEMANTIC_PILOT_V1"
        or package.get("status") != "PROPOSED_NOT_REGISTERED_NOT_AUTHORIZED"
        or package.get("execution_authorized") is not False
        or package.get("automatic_evidence_promotion") is not False
        or package.get("scientific_evidence") is not False
        or package.get("no_protected_protocol_modification") is not True
    ):
        raise ValueError("Unexpected pilot governance state")
    source = package["source"]
    if source["develop_commit"] != BASE_COMMIT or source["main_commit"] != MAIN_COMMIT:
        raise ValueError("Unexpected source binding")
    repo = repo.resolve()
    for name, hashes in source["files"].items():
        candidate = repo / name
        if (
            not candidate.resolve().is_relative_to(repo)
            or candidate.is_symlink()
            or not candidate.is_file()
        ):
            raise ValueError(f"Source file unavailable: {name}")
        observed = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if observed != hashes["develop_sha256"] or observed != hashes["main_sha256"]:
            raise ValueError(f"Source file identity mismatch: {name}")
    p0 = package["PAN_SEM_001_state_only"]
    if (
        p0["status"] != "ADAPTER_REQUIRED_NO_REGISTERED_RUNNER"
        or p0["n_neurons"] != 8
        or p0["ticks"] != 256
        or p0["dt_ms"] != 1
        or p0["dimensions"] != [5, 10, 32]
        or p0["seeds"] != list(range(970301, 970313))
        or p0["trajectories"]
        != ["uninterrupted", "fresh_exact_repeat", "split_restore_at_cursor_128"]
        or p0["no_step_pack_restore_cursor_points"] != [0, 8, 64, 128, 256]
        or p0["total_trajectories"] != 108
        or p0["pan_update_calls"] != 27648
        or p0["cell_update_slots"] != 221184
    ):
        raise ValueError("P0 declared design mismatch")
    for row, seed in zip(p0["schedules"], p0["seeds"], strict=True):
        frames = row["inputs"]
        encoded = json.dumps(
            frames,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode()
        if (
            row["seed"] != seed
            or len(frames) != 256
            or hashlib.sha256(encoded).hexdigest() != row["schedule_sha256"]
        ):
            raise ValueError("P0 input binding mismatch")
        if [f["tick"] for f in frames] != list(range(256)) or any(
            len(f["v"]) != 8 for f in frames
        ):
            raise ValueError("P0 input shape/order mismatch")
        if [f["tick"] for f in frames if f["intervention"] is not None] != [128]:
            raise ValueError("P0 intervention tick mismatch")
    return {
        "classification": "STATIC_PLAN_CHECK_NO_EXECUTION",
        "plan_sha256": PLAN_SHA256,
        "baseline": BASE_COMMIT,
        "source_files_verified": len(source["files"]),
        "schedules_verified": len(p0["schedules"]),
        "planned_trajectories": 108,
        "executed_trajectories": 0,
        "execution_authorized": False,
        "scientific_evidence": False,
        "status": "DRAFT_NOT_FROZEN",
        "runner_status": "PROSPECTIVE_LOCAL_RUNNER_PRESENT_NOT_REGISTERED_OR_AUTHORIZED",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    print(json.dumps(check(args.plan, args.repo), indent=2))
