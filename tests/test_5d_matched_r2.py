from __future__ import annotations

import json

import pytest

from scripts.run_5d_matched_r2 import (
    ARMS,
    build_edge_list,
    run_evaluation,
    validate_preflight,
)


def test_matched_r2_preflight_validates_all_six_arm_topologies() -> None:
    report = validate_preflight()
    assert report["classification"] == "ENGINEERING_PREFLIGHT"
    assert report["execution_authorized"] is False
    assert set(report["arms"]) == set(ARMS)
    assert report["evaluation_seed_range"] == [96001, 96030]
    for arm in report["arms"].values():
        assert arm["edge_count"] == 246
        assert arm["out_degree_cap"] == 4


def test_matched_r2_synthetic_seeds_are_deterministic() -> None:
    first = build_edge_list("5d", 31, (4, 2, 2, 2, 2))
    replay = build_edge_list("5d", 31, (4, 2, 2, 2, 2))
    independent = build_edge_list("5d", 32, (4, 2, 2, 2, 2))
    assert first == replay
    assert first != independent


def test_matched_r2_execution_is_fail_closed_without_freeze(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        "scripts.run_5d_matched_r2.FREEZE",
        tmp_path / "missing.freeze.json",
    )
    with pytest.raises(RuntimeError, match="freeze artifact is missing"):
        run_evaluation()
