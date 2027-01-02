"""Adapter export and truthful capability regression."""

from pathlib import Path

import pytest

from src.research.benchmark_exchange import capability_catalog, export_brian2_archive


def test_adapters_distinguish_operating_status():
    cat = capability_catalog()
    assert not cat["launch_allowed"]
    by = {x["id"]: x for x in cat["adapters"]}
    assert by["brian2_cpu"]["status"] == "measured_scoped"
    assert by["brian2cuda"]["status"] == "planned_not_verified"
    assert not cat["scientific_evidence"]


def test_reject_destination_in_source(tmp_path: Path):
    with pytest.raises(ValueError, match="outside immutable source"):
        export_brian2_archive(tmp_path, tmp_path / "export")
