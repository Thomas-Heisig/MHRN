from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from scripts import benchmark_restricted_brian2_recurrent as reference


def _rows() -> list[dict[str, Any]]:
    return [
        {
            "tick": tick,
            "spike_ids": [0] if tick == 0 else [],
            "delivered_events": 1 if tick == 1 else 0,
            **{field: [0.0] * 4 for field in reference.STATE_FIELDS},
        }
        for tick in range(12)
    ]


def test_restricted_comparison_rejects_mismatch_and_missing_state() -> None:
    a = _rows()
    b = deepcopy(a)
    assert reference.compare(a, b)["passed"] is True
    b[1]["v"][1] = 100.0
    assert reference.compare(a, b)["passed"] is False
    with pytest.raises(ValueError, match="incomplete"):
        reference.compare(a, b[:-1])
    b[1]["v"][1] = float("nan")
    with pytest.raises(ValueError, match="nonfinite"):
        reference.compare(a, b)


def test_restricted_fixture_mutation_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(reference.FIXTURE, "ticks", 99)
    with pytest.raises(ValueError, match="fixture changed"):
        reference.run_fixture()


def test_restricted_four_cell_real_engineering_fixture() -> None:
    brian = pytest.importorskip("brian2")
    assert brian.__version__ == reference.FIXTURE["brian2_version"]
    report = reference.run_fixture()
    assert report["scientific_evidence"] is False
    assert report["automatic_evidence_promotion"] is False
    assert len(report["raw"]["native"]) == len(report["raw"]["brian2"]) == 12
    assert report["checks"]["nonempty_activity"] is True
    assert report["checks"]["delivery_counts_match"] is True
    assert report["passed"] is True
