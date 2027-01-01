#!/usr/bin/env python3
"""Freeze the executable package for matched 5D R2 without authorizing execution."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.md"
CONFIG = ROOT / "configs/learning_experiment.yaml"
RUNNER = ROOT / "scripts/run_5d_matched_r2.py"
TEST = ROOT / "tests/test_5d_matched_r2.py"
OUTPUT = ROOT / "research/preregistrations/PREREG-5D-MATCHED-R2.executable.freeze.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-date", required=True)
    args = parser.parse_args()
    for path in (PROTOCOL, CONFIG, RUNNER, TEST):
        if not path.is_file():
            raise FileNotFoundError(path)
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    if git("status", "--porcelain"):
        raise RuntimeError("R2 executable freeze requires a clean tracked source tree")

    import sys

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.matched_5d_campaign import (
        environment_identity,
        seed_freshness,
        source_bindings,
    )

    freshness = seed_freshness()
    freeze = {
        "schema_version": 1,
        "protocol_id": "PREREG-5D-MATCHED-R2",
        "object_id": "OBJ-5D-MATCHED-R2",
        "research_question": "RQ-5D-005",
        "hypothesis": "H-5D-005-A",
        "freeze_status": "FROZEN_EXECUTABLE",
        "execution_authorized": False,
        "freeze_date": args.freeze_date,
        "source_commit": git("rev-parse", "HEAD"),
        "protocol_sha256": sha(PROTOCOL),
        "config_sha256": sha(CONFIG),
        "runner_sha256": sha(RUNNER),
        "test_sha256": sha(TEST),
        "source_tree_clean": True,
        "source_bindings": source_bindings(),
        "environment": environment_identity(),
        "seed_freshness": freshness,
        "evaluation_seeds": "96001-96030",
        "automatic_evidence_promotion": False,
    }
    OUTPUT.write_text(
        json.dumps(freeze, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(freeze, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
