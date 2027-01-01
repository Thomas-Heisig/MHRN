"""Standalone P0 data-only reducer. Loads only the stdlib observation verifier."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path
from typing import Any

PLAN_SHA = "857314b4e676ca5cd302d23d2f8fc69c7bfac4ed39c53a8f22595bcce33551fb"
ARMS = ("uninterrupted", "fresh_exact_repeat", "split_restore_at_cursor_128")
POINTS = (0, 8, 64, 128, 256)
ROOT = Path(__file__).resolve().parents[1]
# Independent, byte-pinned formula defaults of pan_contract.py used by the
# proposed P0. If source or plan changes, this reducer needs new review.
FORMULA = {
    "activity_decay": 0.97,
    "activity_spike_gain": 0.03,
    "energy_recovery": 0.015,
    "energy_spike_cost": 0.035,
    "target_activity": 0.02,
    "energy_stress_floor": 0.35,
    "information_bits_scale": 8.0,
    "health_stress_loss": 0.0015,
    "health_recovery_gain": 0.0005,
    "consolidation_decay": 0.995,
    "consolidation_spike_gain": 0.005,
    "amplitude_floor": 0.2,
    "amplitude_health_gain": 0.8,
    "excitability_scale_mv": 5.0,
    "neuromodulation_period_ticks": 64,
}


def need(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read(path: Path, limit: int = 2 * 1024**2) -> dict[str, Any]:
    need(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= limit,
        "Missing/oversized or linked record",
    )
    value = json.loads(path.read_bytes())
    need(isinstance(value, dict), "Record not an object")
    return value


def config(p0: dict[str, Any], d: int, seed: int) -> dict[str, Any]:
    keys = (
        "n_neurons",
        "closed_loop",
        "coordinates",
        "degree",
        "feedback_gain",
        "health_decay",
        "apoptosis_threshold",
        "feedback_source",
        "feedback_target",
        "feedback_nonlinearity",
        "feedback_threshold",
        "feedback_saturation",
    )
    return {
        **{k: p0[k] for k in keys},
        "dimensions": d,
        "seed": seed,
        "dt_ms": float(p0["dt_ms"]),
        "feedback_delay": p0["feedback_delay_ticks"],
        "formula_parameters": FORMULA,
    }


def reduce(plan: Path, run: Path) -> dict[str, Any]:
    # Bypass the Playground package's eager __init__ (it imports the simulator).
    # Load the standalone stdlib-only verifier directly as a file module.
    spec = importlib.util.spec_from_file_location(
        "pan_p0_data_only", ROOT / "src/playground/pan/state_trace_validation.py"
    )
    if spec is None or spec.loader is None:
        raise ValueError("Missing independent verifier")
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    raw = plan.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == PLAN_SHA, "Pilot plan identity mismatch")
    package = json.loads(raw)
    p0 = package["PAN_SEM_001_state_only"]
    source_hash = package["source"]["files"]["src/homeostasis/pan_contract.py"][
        "develop_sha256"
    ]
    need(
        hashlib.sha256(
            (ROOT / "src/homeostasis/pan_contract.py").read_bytes()
        ).hexdigest()
        == source_hash,
        "Formula source mismatch",
    )
    need(
        run.resolve().is_relative_to((ROOT / "artifacts/pan-p0/runs").resolve())
        and not run.is_symlink(),
        "Unsafe campaign path",
    )
    manifest = read(run / "manifest.json")
    final = read(run / "final.json")
    need(
        manifest["scientific_evidence"] is False
        and final["scientific_evidence"] is False
        and final["registered"] is False
        and manifest["freeze"]["plan_sha256"] == PLAN_SHA
        and final["planned_arms"] == 108,
        "Campaign identity/classification mismatch",
    )
    freeze = manifest["freeze"]
    need(freeze["campaign"] == run.name, "Campaign name does not match freeze")
    approval = run.parent.parent / "authorization" / (run.name + ".json")
    consumed = approval.with_suffix(".consumed.json")
    auth = read(approval)
    used = read(consumed)
    need(
        all(auth.get(k) == v for k, v in freeze.items())
        and used["campaign"] == run.name
        and hashlib.sha256(approval.read_bytes()).hexdigest() == used["approval_sha256"]
        and hashlib.sha256(consumed.read_bytes()).hexdigest()
        == manifest["approval_consumed_sha256"],
        "Owner approval or consumption provenance differs",
    )
    source = freeze["source"]
    head = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True, timeout=30
    ).strip()
    need(head == source["commit"], "Review requires the exact recorded source checkout")
    for name, value in source["files"].items():
        candidate = ROOT / name
        need(
            candidate.resolve().is_relative_to(ROOT)
            and not candidate.is_symlink()
            and candidate.is_file()
            and hashlib.sha256(candidate.read_bytes()).hexdigest() == value,
            "Recorded source file hash mismatch",
        )
    expected = [
        (d, seed, arm) for d in p0["dimensions"] for seed in p0["seeds"] for arm in ARMS
    ]
    results = final["results"]
    need(len(results) == final["valid_arms"] <= 108, "Invalid result count")
    traces: dict[tuple[int, int], list[dict[str, Any]]] = {}
    verified: list[dict[str, Any]] = []
    for index, result in enumerate(results):
        d, seed, arm = expected[index]
        directory = run / f"arm-{index:03d}"
        need(not directory.is_symlink(), "Linked arm directory")
        recorded = directory / "observations.jsonl"
        supervised = read(directory / "supervision.json")
        need(
            supervised["status"] == "completed"
            and supervised["returncode"] == 0
            and not recorded.is_symlink()
            and recorded.stat().st_size <= 32 * 1024**2
            and recorded.stat().st_size == result["raw_bytes"]
            and hashlib.sha256(recorded.read_bytes()).hexdigest()
            == result["raw_sha256"],
            "Arm receipt/hash mismatch",
        )
        row = next(r for r in p0["schedules"] if r["seed"] == seed)
        trace, a = verifier.verify_arm(
            recorded,
            config(p0, d, seed),
            row["inputs"],
            row["schedule_sha256"],
            arm,
            POINTS,
            128,
            p0["pan_threshold"],
        )
        key = (d, seed)
        b = "not_assessed"
        if a == "equal":
            if arm == ARMS[0]:
                traces[key] = trace
                b = "reference"
            else:
                try:
                    verifier.assert_identical_trace(traces[key], trace)
                    b = "equal"
                except ValueError:
                    b = "different"
            if arm == ARMS[2]:
                del traces[key]
        need(
            result["index"] == index
            and result["dimension"] == d
            and result["seed"] == seed
            and result["arm"] == arm
            and result["A"] == a
            and result["B"] == b
            and read(directory / "verification.json") == result,
            "Persisted endpoint mismatch",
        )
        verified.append({"index": index, "A": a, "B": b})
    if final["status"] == "COMPLETE_UNREVIEWED":
        need(len(verified) == 108, "Incomplete purported complete campaign")
    else:
        need(
            len(verified) < 108 or final["failure"] is not None, "Invalid prefix claim"
        )
    return {
        "classification": "INDEPENDENT_DATA_ONLY_REVIEW_CANDIDATE",
        "scientific_evidence": False,
        "registered": False,
        "planned_arms": 108,
        "verified_valid_arms": len(verified),
        "recorded_status": final["status"],
        "endpoints": verified,
        "human_review_required": True,
        "contract_status": "DRAFT_NOT_FROZEN",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    print(json.dumps(reduce(args.plan, args.run), indent=2))
