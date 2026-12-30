from __future__ import annotations

from pathlib import Path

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


def test_matched_r2_execution_is_fail_closed_without_freeze(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(
        "scripts.run_5d_matched_r2.FREEZE",
        tmp_path / "missing.freeze.json",
    )
    with pytest.raises(RuntimeError, match="freeze artifact is missing"):
        run_evaluation()


def test_one_sided_exact_sign_test() -> None:
    from scripts.verify_5d_matched_r2 import one_sided_sign_test

    assert one_sided_sign_test([0.0] * 30) == (1.0, 0)
    assert one_sided_sign_test([1.0] * 5 + [0.0] * 25) == (1 / 32, 5)
    assert one_sided_sign_test([-1.0] * 5) == (1.0, 5)
    assert one_sided_sign_test([1.0, -1.0]) == (0.75, 2)


def test_trace_fixture_native_runtime_and_verifier() -> None:
    from scripts.matched_5d_campaign import run_trace
    from scripts.verify_5d_matched_r2 import trace_metrics

    for arm in ARMS:
        row = run_trace(arm, 31)
        metrics = trace_metrics(row)
        assert row["learning_updates"] == 0
        assert row["weights_fixed"] is True
        assert len(row["edges"]) == 246
        assert 0 <= metrics["activation_auc_0_32"] <= 32
        assert sum(metrics["out_degree"]) == sum(metrics["in_degree"]) == 246
        row["deliveries_by_tick"][0] += 1
        with pytest.raises(ValueError, match="delivered event"):
            trace_metrics(row)


def test_r2_incomplete_grid_refused(tmp_path) -> None:
    from scripts.verify_5d_matched_r2 import verify_rows

    with pytest.raises(ValueError, match="180 complete"):
        verify_rows(tmp_path, {"runs": []})


def test_worker_rejects_non_evaluation_seed(tmp_path) -> None:
    from scripts.matched_5d_campaign import checked_worker, run_trace

    with pytest.raises(RuntimeError, match="exact frozen"):
        checked_worker("5d", 31, tmp_path)
    with pytest.raises(RuntimeError, match="synthetic trace rejects"):
        run_trace("5d", 96001)


def test_exhausted_budget_stops_before_spawning(tmp_path) -> None:
    from scripts.matched_5d_campaign import run_cell

    with pytest.raises(RuntimeError, match="resource budget"):
        run_cell(tmp_path, "5d", 31, 0)
    assert not list(tmp_path.iterdir())


def test_oversized_artifact_refused_before_write(tmp_path, monkeypatch) -> None:
    from scripts import matched_5d_campaign as campaign

    monkeypatch.setattr(campaign, "OUTPUT_LIMIT", 4)
    with pytest.raises(RuntimeError, match="output limit"):
        campaign.write_json(tmp_path / "synthetic.json", {"trace": "oversized"})
    assert not list(tmp_path.iterdir())


def test_unexpected_completed_artifact_refused(tmp_path, monkeypatch) -> None:
    from scripts import run_5d_matched_r2 as runner
    from scripts.verify_5d_matched_r2 import verify_rows

    monkeypatch.setattr(runner, "EVALUATION_SEEDS", (31,))
    (tmp_path / "manifest.json").touch()
    for arm in ARMS:
        (tmp_path / f"31-{arm}.json").touch()
        (tmp_path / f"31-{arm}.stderr").touch()
    (tmp_path / "foreign.txt").touch()
    with pytest.raises(ValueError, match="unexpected or missing"):
        verify_rows(
            tmp_path,
            {"runs": [{"seed": 31, "arm": arm} for arm in ARMS]},
        )


def test_failed_cell_retains_partial_artifact_and_not_tested(
    tmp_path, monkeypatch
) -> None:
    import json

    from scripts import matched_5d_campaign as campaign
    from scripts import run_5d_matched_r2 as runner

    output = tmp_path / "synthetic-campaign"
    freeze_path = tmp_path / "synthetic-freeze.json"
    freeze = {"source_bindings": {}, "environment": {}}
    freeze_path.write_text(json.dumps(freeze), encoding="utf-8")
    auth_path = tmp_path / "synthetic-authorization.json"
    authorization = {
        "protocol_id": "PREREG-5D-MATCHED-R2",
        "execution_authorized": True,
        "freeze_sha256": runner.sha256(freeze_path),
        "output_directory": str(output.resolve()),
        "authorized_by": "SYNTHETIC TEST",
        "authorized_at": "2026-01-01T00:00:00Z",
    }
    auth_path.write_text(json.dumps(authorization), encoding="utf-8")
    monkeypatch.setattr(runner, "FREEZE", freeze_path)
    monkeypatch.setattr(runner, "AUTHORIZATION", auth_path)
    monkeypatch.setattr(runner, "EVALUATION_SEEDS", (31,))
    monkeypatch.setattr(runner, "load_freeze", lambda: freeze)
    monkeypatch.setattr(runner, "git", lambda *args: "")
    monkeypatch.setattr(campaign, "validate_package", lambda freeze: None)
    monkeypatch.setattr(campaign, "seed_freshness", lambda: {"collisions": []})
    monkeypatch.setattr(campaign, "RSS_LIMIT", 1)
    monkeypatch.setattr(campaign, "OUTPUT_LIMIT", 100_000)

    def failed_cell(path, arm, seed, remaining_cpu):
        assert seed == 31
        (path / f"{seed}-{arm}.pending").write_text(
            "synthetic failure", encoding="utf-8"
        )
        raise RuntimeError("synthetic worker failed")

    monkeypatch.setattr(campaign, "run_cell", failed_cell)
    with pytest.raises(RuntimeError, match="partial artifacts retained"):
        campaign.run_campaign(output, freeze=freeze, authorization=authorization)
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "NOT_TESTED"
    assert "synthetic worker failed" in manifest["error"]
    assert manifest["scientific_evidence"] is False
    assert not (output / "analysis.json").exists()
    assert (output / "31-1d.pending").read_text(encoding="utf-8") == "synthetic failure"


def test_r2_parent_refuses_wrong_output_or_missing_auth(tmp_path, monkeypatch) -> None:
    import json

    from scripts import run_5d_matched_r2 as runner

    freeze = tmp_path / "freeze.json"
    freeze.write_text(
        json.dumps(
            {
                "protocol_id": "PREREG-5D-MATCHED-R2",
                "freeze_status": "FROZEN_EXECUTABLE",
                "execution_authorized": False,
                "protocol_sha256": runner.sha256(runner.PROTOCOL),
                "runner_sha256": runner.sha256(Path(runner.__file__)),
            }
        ),
        encoding="utf-8",
    )
    authorization = tmp_path / "authorization.json"
    monkeypatch.setattr(runner, "FREEZE", freeze)
    monkeypatch.setattr(runner, "AUTHORIZATION", authorization)
    with pytest.raises(RuntimeError, match="separate R2 execution authorization"):
        runner.run_evaluation(tmp_path / "output")
    authorization.write_text(
        json.dumps(
            {
                "protocol_id": "PREREG-5D-MATCHED-R2",
                "execution_authorized": True,
                "freeze_sha256": runner.sha256(freeze),
                "output_directory": str((tmp_path / "other").resolve()),
                "authorized_by": "SYNTHETIC TEST",
                "authorized_at": "2026-01-01T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="bind the output"):
        runner.run_evaluation(tmp_path / "output")
    assert not (tmp_path / "output").exists()
