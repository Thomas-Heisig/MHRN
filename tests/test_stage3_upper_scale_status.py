from __future__ import annotations

from pathlib import Path

from src.dashboard.integration_status import IntegrationStatusBuilder
from src.dashboard.models import DashboardSnapshot


def _snapshot() -> DashboardSnapshot:
    return DashboardSnapshot()


def test_stage3_upper_scale_status_is_fail_closed(tmp_path: Path) -> None:
    root = tmp_path
    (root / "research").mkdir()
    (root / "research/stage3_upper_scale_host_authorization.json").write_text(
        """{
          "schema_version": 1,
          "status": "NOT_AUTHORIZED",
          "upper_point": {"neurons": 100000, "synapses": 10000000, "estimated_peak_gib": 19.45},
          "execution": {"authorized": false}
        }""",
        encoding="utf-8",
    )
    builder = IntegrationStatusBuilder(_snapshot(), repo_root=root)
    status = builder._build_stage3_upper_scale_status()
    assert status["status"] == "blocked"
    assert status["authorized"] is False
    assert status["estimated_peak_gib"] == 19.45
