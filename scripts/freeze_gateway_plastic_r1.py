#!/usr/bin/env python3
"""Freeze the Gateway Plastic R1 runner and require separate human authorization."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.json"
CATALOG = ROOT / "research/protocols/catalog-completion.operational.json"
RUNNER = ROOT / "src/research/experiment_suite.py"
OUTPUT = ROOT / "research/preregistrations/PREREG-GW-PLASTIC-FUNCTIONAL-R1.freeze.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-date", type=date.fromisoformat, required=True)
    parser.add_argument("--human-review-artifact", type=Path)
    args = parser.parse_args()
    for path in (PREREG, CATALOG, RUNNER):
        if not path.is_file():
            raise FileNotFoundError(path)
    if git("status", "--porcelain"):
        raise RuntimeError("Gateway Plastic R1 freeze requires a clean source tree")

    protocol = json.loads(PREREG.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    entries = catalog.get("protocols")
    if not isinstance(entries, list):
        raise RuntimeError("operational protocol catalog is malformed")
    match = next(
        (
            item
            for item in entries
            if isinstance(item, dict)
            and item.get("id") == "gateway_plastic_functional_r1"
        ),
        None,
    )
    if match is None:
        raise RuntimeError("functional Gateway Plastic protocol is not registered")
    if match.get("execution_kind") != "functional_experiment":
        raise RuntimeError("registered protocol is not functional")
    if match.get("direct_test_of_hypothesis") is not True:
        raise RuntimeError("registered protocol is not a direct hypothesis test")
    if protocol.get("execution_authorized") is not None:
        raise RuntimeError("execution authorization field is ambiguous")

    approved = False
    reviewer = None
    reviewed_at = None
    if args.human_review_artifact is not None:
        review = json.loads(args.human_review_artifact.read_text(encoding="utf-8"))
        approved = (
            review.get("review_status") == "accepted_as_interpretation"
            and isinstance(review.get("reviewer"), str)
            and bool(review["reviewer"].strip())
        )
        reviewer = review.get("reviewer")
        reviewed_at = review.get("reviewed_at")

    freeze = {
        "schema_version": 1,
        "protocol_id": "gateway_plastic_functional_r1",
        "research_question": "RQ-GW-001",
        "hypothesis": "H-GW-001-A",
        "freeze_status": "FROZEN" if approved else "REVIEW_READY_NOT_FROZEN",
        "execution_authorized": False,
        "freeze_date": args.freeze_date.isoformat(),
        "source_commit": git("rev-parse", "HEAD"),
        "source_tree_clean": True,
        "preregistration_sha256": sha(PREREG),
        "catalog_sha256": sha(CATALOG),
        "runner_sha256": sha(RUNNER),
        "minimum_independent_seeds": 12,
        "fixed_tick_count": 64,
        "fixed_input_frames": 4,
        "human_review": {
            "status": "approved" if approved else "NOT_PERFORMED",
            "reviewer": reviewer,
            "reviewed_at": reviewed_at,
        },
        "automatic_evidence_promotion": False,
        "scientific_evidence": False,
    }
    OUTPUT.write_text(
        json.dumps(freeze, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(freeze, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
