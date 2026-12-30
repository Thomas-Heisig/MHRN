from __future__ import annotations

import hashlib
import json
from pathlib import Path

from src.research.reproduction_inventory import build_reproduction_inventory


def test_duplicate_embedded_ids_preserved_and_archive_outcomes(tmp_path: Path) -> None:
    root = tmp_path
    first = root / "experiments/EXP-TEST-1/manifest.json"
    second = root / "experiments/nested/alias/manifest.json"
    for path, valid in ((first, True), (second, False)):
        path.parent.mkdir(parents=True)
        path.write_text(
            json.dumps(
                {
                    "experiment_id": "EXP-TEST-1",
                    "experiment_status": "completed",
                    "validity": {"valid": valid},
                }
            ),
            encoding="utf-8",
        )
    index = root / "archive/experiment_index.json"
    index.parent.mkdir()
    index.write_text(
        json.dumps(
            {
                "experiments": {
                    "one": {
                        "original_path": "experiments/EXP-TEST-1",
                        "manifest_sha256": hashlib.sha256(
                            first.read_bytes()
                        ).hexdigest(),
                    },
                    "two": {
                        "original_path": "experiments/nested/alias",
                        "manifest_sha256": "stale",
                    },
                    "three": {"original_path": "workflows/other"},
                }
            }
        ),
        encoding="utf-8",
    )
    prior = {path: path.read_bytes() for path in (first, second, index)}
    result = build_reproduction_inventory(root)
    assert result["manifest_count"] == 2
    assert result["duplicate_embedded_ids"] == {"EXP-TEST-1": 2}
    assert result["completed_invalid"] == 1
    assert result["archive_outcomes"] == {
        "exact_path_digest_match": 1,
        "manifest_digest_changed": 1,
        "archive_only_or_workflow_path": 1,
    }
    assert {path: path.read_bytes() for path in prior} == prior
