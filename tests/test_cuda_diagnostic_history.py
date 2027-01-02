# pyright: reportPrivateUsage=false
# Direct unit test of private checksum and bounded history helpers.
from pathlib import Path
from typing import cast

from src.dashboard import playground_api


def test_cuda_diagnostic_history_preserves_valid_receipts_and_reports_corruption(
    tmp_path: Path,
) -> None:
    assert playground_api._cuda_diagnostic_history(tmp_path)["status"] == "empty"
    record = {
        "schema_version": "mhrn.cuda-diagnostic.v1",
        "artifact_id": "a" * 32,
        "route": "/api/playground/cuda/smoke",
        "scientific_evidence": False,
        "execution_status": "completed",
        "outcome": "passed",
        "completed_at": "2027-01-02T12:00:00+00:00",
        "duration_seconds": 1.0,
        "provenance": {"git_commit": "abc", "working_tree_digest": "b" * 64},
        "hardware_identity": {
            "status": "captured",
            "model": "Test GPU",
            "private_id": "omit",
        },
        "result": {"passed": True, "raw": [1, 2]},
    }
    path, digest = playground_api._write_cuda_diagnostic_artifact(tmp_path, record)
    (path.parent / ("c" * 32 + ".json")).write_text("{}", encoding="utf-8")
    history = playground_api._cuda_diagnostic_history(tmp_path)
    assert history["status"] == "available"
    assert history["invalid"] == 1
    assert history["scientific_evidence"] is False
    assert history["current_source_verification"] is False
    rows = history["records"]
    assert isinstance(rows, list)
    rows = cast(list[object], rows)
    assert len(rows) == 1
    row = cast(dict[str, object], rows[0])
    assert row["artifact_sha256"] == digest
    assert row["artifact_url"] == f"/api/playground/cuda/diagnostics/{'a' * 32}"
    assert row["outcome"] == "passed"
    assert "private_id" not in row and "result" not in row
    assert (
        playground_api._load_cuda_diagnostic_artifact(tmp_path, "a" * 32)[
            "artifact_sha256"
        ]
        == digest
    )
