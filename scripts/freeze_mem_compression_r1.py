#!/usr/bin/env python3
"""Produce the immutable R1 freeze artifact only after all executable gates pass."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.md"
MODULE = ROOT / "src/memory/compression.py"
TEST = ROOT / "tests/test_semantic_memory.py"
OUTPUT = ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.freeze.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-date", type=date.fromisoformat, required=True)
    parser.add_argument("--human-review-artifact", type=Path)
    args = parser.parse_args()

    for path in (PROTOCOL, MODULE, TEST):
        if not path.is_file():
            raise FileNotFoundError(path)
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    if git("status", "--porcelain"):
        raise RuntimeError("R1 freeze requires a clean tracked source tree")

    protocol = PROTOCOL.read_text(encoding="utf-8")
    required = (
        "B100",
        "B10=floor(B100/10)",
        "20,000 resamples",
        "analysis RNG seed 20261024",
        "Thirty seeds",
        "retain SemanticMemory",
    )
    missing = [text for text in required if text not in protocol]
    if missing:
        raise RuntimeError(f"protocol freeze text incomplete: {missing}")

    human_review = args.human_review_artifact
    approved = False
    reviewer = None
    reviewed_at = None
    if human_review is not None:
        payload = json.loads(human_review.read_text(encoding="utf-8"))
        approved = (
            payload.get("review_status") == "accepted_as_interpretation"
            and isinstance(payload.get("reviewer"), str)
            and bool(payload["reviewer"].strip())
        )
        reviewer = payload.get("reviewer")
        reviewed_at = payload.get("reviewed_at")

    freeze = {
        "schema_version": 1,
        "object_id": "OBJ-MEM-COMPRESSION-001",
        "protocol_id": "PREREG-MEM-COMPRESSION-R1",
        "research_question": "RQ-MEM-COMP-001",
        "hypothesis": "H-MEM-COMP-001-A",
        "freeze_status": "FROZEN" if approved else "REVIEW_READY_NOT_FROZEN",
        "execution_authorized": False,
        "freeze_date": args.freeze_date.isoformat(),
        "source_commit": git("rev-parse", "HEAD"),
        "source_tree_clean": True,
        "protocol_sha256": sha(PROTOCOL),
        "accounting_module_sha256": sha(MODULE),
        "accounting_test_sha256": sha(TEST),
        "budget": {
            "compression_ratio": 0.10,
            "acceptable_relative_loss": 0.05,
            "bootstrap_resamples": 20_000,
            "bootstrap_seed": 20261024,
            "seeds": "95001-95030",
            "paired_seeds": 30,
        },
        "decision_rule": {
            "retain": "all gates pass",
            "decenter": "not all gates pass",
            "inconclusive": "missing or invalid data",
        },
        "human_review": {
            "required": True,
            "status": "approved" if approved else "not_performed",
            "reviewer": reviewer,
            "reviewed_at": reviewed_at,
        },
        "automatic_evidence_promotion": False,
    }
    OUTPUT.write_text(
        json.dumps(freeze, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(freeze, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
