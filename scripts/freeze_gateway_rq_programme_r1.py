#!/usr/bin/env python3
"""Freeze the Gateway RQ programme only after human review; never authorize execution."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "research/preregistrations/gateway_rq_programme_r1.json"
FREEZE = ROOT / "research/preregistrations/gateway_rq_programme_r1.freeze.json"
CATALOG = ROOT / "research/protocols/catalog-completion.operational.json"
RUNNER = ROOT / "src/research/experiment_suite.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-date", type=date.fromisoformat, required=True)
    parser.add_argument("--human-review-artifact", type=Path)
    args = parser.parse_args()
    if git("status", "--porcelain"):
        raise RuntimeError("Gateway RQ freeze requires a clean tracked source tree")
    for path in (PREREG, CATALOG, RUNNER):
        if not path.is_file():
            raise FileNotFoundError(path)

    protocol = json.loads(PREREG.read_text(encoding="utf-8"))
    if set(protocol["research_questions"]) != {
        "RQ-GW-001",
        "RQ-GW-002",
        "RQ-GW-003",
        "RQ-GW-004",
        "RQ-GW-005",
        "RQ-GW-006",
        "RQ-GW-007",
    }:
        raise RuntimeError("Gateway RQ programme question set is incomplete")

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

    payload = {
        "schema_version": 1,
        "protocol_id": "gateway_rq_programme_r1",
        "freeze_status": "FROZEN" if approved else "REVIEW_READY_NOT_FROZEN",
        "execution_authorized": False,
        "freeze_date": args.freeze_date.isoformat(),
        "source_commit": git("rev-parse", "HEAD"),
        "source_tree_clean": True,
        "preregistration_sha256": sha(PREREG),
        "catalog_sha256": sha(CATALOG),
        "runner_sha256": sha(RUNNER),
        "minimum_independent_seeds": 12,
        "human_review": {
            "status": "approved" if approved else "NOT_PERFORMED",
            "reviewer": reviewer,
            "reviewed_at": reviewed_at,
        },
        "automatic_evidence_promotion": False,
        "scientific_evidence": False,
    }
    FREEZE.write_text(
        json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
