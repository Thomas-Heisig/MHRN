"""Tests for controlled dashboard experiment workflow publication."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest

from src.dashboard.experiment_evaluation import (
    read_experiment_evaluation,
    write_experiment_evaluation,
)
from src.dashboard.experiment_resources import ExperimentResourceMonitor
from src.dashboard.experiment_workflow import (
    ExperimentWorkflowService,
    WorkflowValidationError,
    _assert_loaded_callable_matches_source,
    write_experiment_summary,
)
from src.dashboard.research_source import ResearchSource
from src.dashboard.review_inbox import build_review_inbox
from src.dashboard.server import DashboardRequestHandler
from src.research_assistant.airr import write_artifact_review


def test_generated_cognition_runner_alias_passes_source_integrity_gate() -> None:
    from src.research import experiment_suite

    runner = experiment_suite.run_cog_cns_101_v1
    source_path = Path(runner.__code__.co_filename)
    runtime_digest, source_digest = _assert_loaded_callable_matches_source(
        runner, source_path, runner.__code__.co_name
    )

    assert runner.__name__ == "run_cog_cns_101_v1"
    assert runner.__code__.co_name == "run"
    assert runtime_digest == source_digest


@pytest.mark.parametrize("observe_resources", [False, True])
def test_conceptual_audit_writes_human_review_request_without_ai_or_evid(
    tmp_path: Path,
    observe_resources: bool,
) -> None:
    research_root = tmp_path / "research"
    _write_registry(research_root)
    registry = research_root / "registry"
    with (registry / "questions.yaml").open("a", encoding="utf-8") as handle:
        handle.write(
            "- id: RQ-CNS-101\n  domain: cognition\n  question: Is a review contract recorded?\n  relevance: governance\n"
        )
    with (registry / "hypotheses.yaml").open("a", encoding="utf-8") as handle:
        handle.write(
            "- id: H-CNS-101-A\n  research_question: RQ-CNS-101\n  hypothesis: The audit records its limits.\n"
        )

    preregistrations = research_root / "preregistrations" / "operational"
    preregistrations.mkdir(parents=True)
    protocol_id = "cog_cns_101_v1"
    preregistration = {
        "schema_version": "1.0",
        "preregistration_id": "PREREG-COG-101-TEST",
        "research_question": "RQ-CNS-101",
        "hypothesis": "H-CNS-101-A",
        "protocol_id": protocol_id,
        "mode": "EXPLORATORY",
        "primary_outcomes": ["audit_complete"],
        "conditions": ["assumption_explicit", "alternative_model"],
        "seed_strategy": {"minimum_independent_seeds": 3},
        "stopping_rule": "three registered seeds",
        "inclusion_criteria": ["registered protocol"],
        "exclusion_criteria": ["none"],
        "analysis_plan": {},
        "freeze": {
            "status": "FROZEN",
            "immutable_after_first_run": True,
            "human_review_required": True,
        },
    }
    (preregistrations / "cognition_bundle_v1.json").write_text(
        json.dumps(preregistration), encoding="utf-8"
    )
    protocols = research_root / "protocols"
    protocols.mkdir()
    (protocols / "EXP_GEN_0021_OPERATIONAL_PROTOCOLS.json").write_text(
        json.dumps(
            {
                "protocols": [
                    {
                        "id": protocol_id,
                        "research_question": "RQ-CNS-101",
                        "hypothesis": "H-CNS-101-A",
                        "runner": "run_cog_cns_101_v1",
                        "preregistration": "preregistrations/operational/cognition_bundle_v1.json",
                        "execution_kind": "conceptual_audit",
                        "adapter_validated": True,
                        "tick_aware": False,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    monitor = ExperimentResourceMonitor(lambda _: {}, lambda: None)
    result = ExperimentWorkflowService(
        research_root, resource_monitor=monitor
    ).run_science(
        {
            "resource_monitoring": observe_resources,
            "experiment_id": "EXP-COG-AUDIT-TEST",
            "question_id": "RQ-CNS-101",
            "hypothesis_id": "H-CNS-101-A",
            "title": "Conceptual audit review contract",
            "conditions": "registered conceptual boundary audit",
            "ticks": 1,
            "seeds": "101-103",
            "protocol": protocol_id,
        }
    )

    experiment_dir = research_root / "experiments" / "EXP-COG-AUDIT-TEST"
    request = json.loads(
        (experiment_dir / "review_request.json").read_text(encoding="utf-8")
    )
    manifest = json.loads(
        (experiment_dir / "manifest.json").read_text(encoding="utf-8")
    )
    inbox = build_review_inbox(research_root)

    assert result["ai_report"]["status"] == "unavailable"
    assert result["epistemic_layers"]["evid"].startswith("not_created")
    assert manifest["artifacts"]["review_request"] == "review_request.json"
    assert manifest["execution_semantics"]["kind"] == "conceptual_audit"
    assert manifest["execution_semantics"]["scientific_evidence"] is False
    if observe_resources:
        assert manifest["resource_observation"]["scientific_evidence"] is False
        assert manifest["resource_observation"]["workload"]["observed_ticks"] is None
        assert monitor.status()["active"] is None
    else:
        assert "resource_observation" not in manifest
    assert request["human_review_status"] == "PENDING"
    assert request["direct_test_of_hypothesis"] is False
    assert inbox["open"] == 1
    assert inbox["items"][0]["artifact_path"] == (
        "experiments/EXP-COG-AUDIT-TEST/review_request.json"
    )


def _report_backend(_prompt: str) -> tuple[dict[str, Any], dict[str, str | float]]:
    return (
        {
            "assessment": "Post-hoc summary",
            "observations": ["The run completed."],
            "effect_direction": "not_determined",
            "methodological_concerns": [],
            "alternative_explanations": [],
            "recommended_experiments": [],
            "requested_evidence": ["Human review"],
            "confidence": 0.1,
        },
        {"provider": "test", "model": "fixture"},
    )


def _write_registry(root: Path) -> None:
    registry = root / "registry"
    registry.mkdir(parents=True)
    (registry / "questions.yaml").write_text(
        "- id: RQ-SNN-001\n  domain: snn\n  question: Does it run?\n  relevance: test\n"
        "- id: RQ-SNN-002\n  domain: snn\n  question: Does it link?\n  relevance: test\n"
        "- id: RQ-TIME-001\n  domain: timing\n  question: Does timing scale?\n  relevance: test\n"
        "- id: RQ-SUITE-001\n  domain: research-infrastructure\n  question: Does the suite execute?\n  relevance: test\n",
        encoding="utf-8",
    )
    (registry / "hypotheses.yaml").write_text(
        "- id: H-SNN-001-A\n  research_question: RQ-SNN-001\n  hypothesis: It advances ticks.\n"
        "- id: H-SNN-002-A\n  research_question: RQ-SNN-002\n  hypothesis: It produces an impulse response.\n"
        "- id: H-TIME-001-A\n  research_question: RQ-TIME-001\n  hypothesis: Timing execution is measurable.\n"
        "- id: H-SUITE-001-A\n  research_question: RQ-SUITE-001\n  hypothesis: The registered suite executes consistently.\n",
        encoding="utf-8",
    )
    (registry / "claims.yaml").write_text("[]\n", encoding="utf-8")


def test_run_writes_traceable_manifest_plan_and_report(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)
    state = {"tick": 10, "neurons": 100, "synapses": 250}

    def run_ticks(ticks: int) -> None:
        state["tick"] += ticks

    result = service.run(
        {
            "experiment_id": "EXP-SNN-0001",
            "question_id": "RQ-SNN-001",
            "hypothesis_id": "H-SNN-001-A",
            "title": "Tick advance",
            "conditions": "seed=7; fixed configuration",
            "ticks": 25,
            "notes": "Expected controlled advance.",
        },
        run_ticks,
        dict(state),
        lambda: dict(state),
    )

    experiment_dir = tmp_path / "experiments" / "EXP-SNN-0001"
    manifest = json.loads(
        (experiment_dir / "manifest.json").read_text(encoding="utf-8")
    )
    report = (experiment_dir / "report.md").read_text(encoding="utf-8")
    assert result["report"] == "experiments/EXP-SNN-0001/report.md"
    assert manifest["experiment_status"] == "completed"
    assert manifest["research_questions"] == ["RQ-SNN-001"]
    assert manifest["hypotheses"] == ["H-SNN-001-A"]
    assert manifest["results"]["observed_ticks"] == 25
    assert manifest["created_at"]
    assert manifest["epistemic_layers"]["ui_state"].startswith("operator/dashboard")
    assert manifest["epistemic_layers"]["data"].startswith("DATA artifacts")
    assert manifest["epistemic_layers"]["evid"].startswith("not_created")
    assert manifest["epistemic_layers"]["interpretation"].startswith("post-hoc")
    assert result["epistemic_layers"] == manifest["epistemic_layers"]
    assert "## Ergebnis" in report
    assert "## Epistemische Ebenen" in report
    assert "## Reproduzierbarkeit" in report
    assert "## Evidenzstatus" in report
    assert "KI-Ausgaben" in report


def _fake_batch_authority(
    service: ExperimentWorkflowService, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        service,
        "_batch_authorization",
        lambda: {
            "allowed": True,
            "source_commit": "synthetic-only",
            "reason": "synthetic fixture",
        },
    )


def test_batch_refuses_generic_runtime_and_unconfirmed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = ExperimentWorkflowService(tmp_path)
    _fake_batch_authority(service, monkeypatch)
    with pytest.raises(WorkflowValidationError, match="Explicit confirmation"):
        service.run_batch({"protocols": ["exploratory:RQ-TEST:H-TEST"]})
    with pytest.raises(WorkflowValidationError, match="no generic runtime fallback"):
        service.run_batch(
            {
                "protocols": ["exploratory:RQ-TEST:H-TEST"],
                "confirm_registered_batch": True,
                "source_commit": "synthetic-only",
            }
        )
    assert not (tmp_path / "experiments").exists()


def test_batch_runs_operational_protocols_in_order_with_per_protocol_options(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import src.dashboard.experiment_workflow as workflow_module

    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)
    _fake_batch_authority(service, monkeypatch)
    monkeypatch.setattr(
        workflow_module,
        "protocol_catalog",
        lambda root: [
            {
                "id": "protocol_a",
                "research_question": "RQ-SNN-001",
                "hypothesis": "H-SNN-001-A",
                "preregistration": "a.json",
                "default_ticks": 12,
                "default_seed_expression": "1-2",
            },
            {
                "id": "protocol_b",
                "research_question": "RQ-SNN-001",
                "hypothesis": "H-SNN-001-A",
                "preregistration": "b.json",
                "default_ticks": 34,
                "default_seed_expression": "7-16",
            },
        ],
    )
    calls = []

    def execute(body, recorder, *, seeds=None):
        calls.append((body["protocol"], body["ticks"], body["seeds"]))
        if body["protocol"] == "protocol_b":
            raise RuntimeError("child failure before execution")
        recorder.mark_completed().save()
        return {"experiment_id": body["experiment_id"], "status": "completed"}

    monkeypatch.setattr(service, "_execute_science", execute)
    request = {
        "batch_id": "EXP-BATCH-CONTRACT",
        "protocols": ["protocol_a", "protocol_b"],
        "confirm_registered_batch": True,
        "source_commit": "synthetic-only",
    }
    result = service.run_batch(request)
    assert calls == [("protocol_a", 12, [1, 2]), ("protocol_b", 34, list(range(7, 17)))]
    assert result["completed"] == 1
    assert result["failed"] == 1
    manifest = json.loads(
        (
            tmp_path / "experiments" / "EXP-BATCH-CONTRACT-02" / "manifest.json"
        ).read_text()
    )
    assert manifest["experiment_status"] == "failed"
    assert manifest["validity"]["valid"] is False
    assert (
        manifest["runtime_errors"][0]["phase"]
        == "workflow.preflight_or_science_execution"
    )
    original = (tmp_path / "workflows" / "EXP-BATCH-CONTRACT.json").read_bytes()
    with pytest.raises(WorkflowValidationError, match="already exists"):
        service.run_batch(request)
    assert (tmp_path / "workflows" / "EXP-BATCH-CONTRACT.json").read_bytes() == original
    with pytest.raises(WorkflowValidationError, match="Duplicate"):
        service.run_batch({**request, "protocols": ["protocol_a", "protocol_a"]})
    with pytest.raises(WorkflowValidationError, match="defaults"):
        service.run_batch(
            {
                **request,
                "batch_id": "EXP-BATCH-PARAMETERS",
                "protocol_options": {"protocol_a": {"ticks": 1}},
            }
        )


def test_run_can_append_ai_report_only_after_completed_run(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)
    state = {"tick": 0, "neurons": 1, "synapses": 1}

    result = service.run(
        {
            "experiment_id": "EXP-SNN-REPORT-0001",
            "question_id": "RQ-SNN-001",
            "hypothesis_id": "H-SNN-001-A",
            "title": "Report hook fixture",
            "conditions": "fixed",
            "ticks": 1,
        },
        lambda ticks: state.__setitem__("tick", state["tick"] + ticks),
        dict(state),
        lambda: dict(state),
    )

    assert result["experiment_id"] == "EXP-SNN-REPORT-0001"
    experiment_dir = tmp_path / "experiments" / "EXP-SNN-REPORT-0001"
    assert (experiment_dir / "manifest.json").is_file()

    handler = cast(Any, DashboardRequestHandler.__new__(DashboardRequestHandler))
    handler.server = SimpleNamespace(
        research_source=ResearchSource(tmp_path),
        research_ai_backend=_report_backend,
    )
    ai_result = handler._append_ai_report(  # pyright: ignore[reportPrivateUsage]
        "EXP-SNN-REPORT-0001"
    )

    assert ai_result["status"] == "generated", ai_result
    report_id = str(ai_result["report_id"])
    report_dir = tmp_path / "experiments" / "EXP-SNN-REPORT-0001" / "reports"
    saved = json.loads((report_dir / f"{report_id}.json").read_text(encoding="utf-8"))
    assert saved["status"] == "review_pending"
    assert saved["scientific_evidence"] is False
    assert (report_dir / f"{report_id}.md").is_file()


def test_human_review_can_be_attached_to_any_experiment_artifact(
    tmp_path: Path,
) -> None:
    artifact = tmp_path / "experiments" / "EXP-REVIEW-0001" / "summary.md"
    artifact.parent.mkdir(parents=True)
    artifact.write_text("# Zusammenfassung\n", encoding="utf-8")

    review_path = write_artifact_review(
        tmp_path,
        "experiments/EXP-REVIEW-0001/summary.md",
        {
            "review_status": "accepted_as_interpretation",
            "reviewer": "Dr. Test",
            "comments": "Inhalt und Zuordnung geprueft.",
        },
    )

    review = json.loads(review_path.read_text(encoding="utf-8"))
    assert review["artifact_path"].endswith("/summary.md")
    assert review["review_status"] == "accepted_as_interpretation"
    assert review["artifact_content_digest"]


def test_posthoc_evaluation_answers_hypothesis_and_links_manifest_artifacts(
    tmp_path: Path,
) -> None:
    experiment_dir = tmp_path / "experiments" / "EXP-POSTHOC-0001"
    experiment_dir.mkdir(parents=True)
    (experiment_dir / "manifest.json").write_text(
        json.dumps(
            {"experiment_status": "completed", "artifacts": {"report": "report.md"}}
        ),
        encoding="utf-8",
    )

    result = write_experiment_evaluation(
        tmp_path,
        {
            "experiment_id": "EXP-POSTHOC-0001",
            "research_question": "Does the intervention change the outcome?",
            "hypothesis": "The intervention changes the outcome.",
            "hypothesis_answer": "inconclusive",
            "evaluator": "Dr. Test",
            "evaluation": "The observed runs do not distinguish the hypothesis from the control.",
            "observations": "Matched seeds were available, but the effect interval overlaps zero.",
            "limitations": "The sample is too small for a stable conclusion.",
            "follow_up": "Run the preregistered replication with independent seeds.",
        },
    )

    assert result["scientific_evidence"] is False
    assert (experiment_dir / "posthoc" / "evaluation.md").is_file()
    saved = read_experiment_evaluation(tmp_path, "EXP-POSTHOC-0001")
    assert saved["hypothesis_answer"] == "inconclusive"
    assert "EVID" in (experiment_dir / "posthoc" / "evaluation.md").read_text(
        encoding="utf-8"
    )
    manifest = json.loads(
        (experiment_dir / "manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["artifacts"]["posthoc_evaluation"] == "posthoc/evaluation.md"
    assert (
        manifest["posthoc_evaluation"]["status"]
        == "recorded_interpretation_not_evidence"
    )


def test_human_review_preserves_existing_ai_artifact_review(tmp_path: Path) -> None:
    artifact = tmp_path / "experiments" / "EXP-REVIEW-AI-0001" / "summary.md"
    artifact.parent.mkdir(parents=True)
    artifact.write_text("# Zusammenfassung\n", encoding="utf-8")
    ai_review = artifact.with_name("summary.md.review.json")
    ai_review.write_text(
        json.dumps(
            {
                "review_status": "accepted_as_interpretation",
                "reviewer": "KI",
                "comments": "AI review only",
            }
        ),
        encoding="utf-8",
    )

    review_path = write_artifact_review(
        tmp_path,
        "experiments/EXP-REVIEW-AI-0001/summary.md",
        {
            "review_status": "accepted_as_interpretation",
            "reviewer": "Thomas Heisig",
            "comments": "Human review completed independently.",
        },
    )

    assert review_path.name == "summary.md.human-review.json"
    assert json.loads(ai_review.read_text(encoding="utf-8"))["reviewer"] == "KI"
    human_review = json.loads(review_path.read_text(encoding="utf-8"))
    assert human_review["reviewer"] == "Thomas Heisig"
    assert human_review["review_status"] == "accepted_as_interpretation"


def test_summary_falls_back_from_empty_airr_lists_to_limitations(
    tmp_path: Path,
) -> None:
    experiment_dir = tmp_path / "experiments" / "EXP-SUMMARY-0001"
    report_dir = experiment_dir / "reports"
    report_dir.mkdir(parents=True)
    (experiment_dir / "manifest.json").write_text(
        json.dumps({"experiment_status": "completed"}), encoding="utf-8"
    )
    (report_dir / "AIRR-2026-0001.json").write_text(
        json.dumps(
            {
                "content": {
                    "executive_summary": "Interpretation only.",
                    "ai_confidence": 0.3,
                    "missing_evidence": [],
                    "recommended_follow_up": [],
                    "interpretation": {
                        "observations": [
                            {"type": "Limitations", "value": "Raw traces are missing."}
                        ]
                    },
                }
            }
        ),
        encoding="utf-8",
    )

    write_experiment_summary(
        tmp_path,
        "EXP-SUMMARY-0001",
        {"status": "generated", "report_id": "AIRR-2026-0001"},
    )

    summary = (experiment_dir / "summary.md").read_text(encoding="utf-8")
    assert "AIRR-Limitation dokumentieren: Raw traces are missing." in summary
    assert "Keine expliziten Folgeexperimente im AIRR angegeben." in summary


def test_experiments_are_listed_by_creation_date(tmp_path: Path) -> None:
    for experiment_id, created_at in (
        ("EXP-OLD", "2026-09-01T00:00:00+00:00"),
        ("EXP-NEW", "2026-09-03T00:00:00+00:00"),
    ):
        directory = tmp_path / "experiments" / experiment_id
        directory.mkdir(parents=True)
        (directory / "manifest.json").write_text(
            json.dumps({"created_at": created_at}), encoding="utf-8"
        )

    experiments = ResearchSource(tmp_path).list_experiments()

    assert [item["id"] for item in experiments] == ["EXP-NEW", "EXP-OLD"]


def test_archived_campaign_indexes_are_hidden_from_work_view(tmp_path: Path) -> None:
    experiment_id = "EXP-EMP-20260910-SCALE-V2"
    experiment_dir = tmp_path / "experiments" / experiment_id
    experiment_dir.mkdir(parents=True)
    (experiment_dir / "manifest.json").write_text(
        json.dumps(
            {
                "record_kind": "campaign_index",
                "experiment_status": "completed",
            }
        ),
        encoding="utf-8",
    )
    archive_dir = tmp_path / "archive"
    archive_dir.mkdir()
    (archive_dir / "experiment_index.json").write_text(
        json.dumps(
            {
                "archive_mode": "metadata_only",
                "experiments": {experiment_id: {"archive_type": "experiment"}},
            }
        ),
        encoding="utf-8",
    )

    assert ResearchSource(tmp_path).list_experiments() == []


def test_run_rejects_hypothesis_from_a_different_question(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    with pytest.raises(WorkflowValidationError, match="does not belong"):
        service.run(
            {
                "experiment_id": "EXP-SNN-0002",
                "question_id": "RQ-SNN-002",
                "hypothesis_id": "H-SNN-001-A",
                "title": "Invalid link",
                "conditions": "fixed",
                "ticks": 1,
            },
            lambda _ticks: None,
            {"tick": 0, "neurons": 0, "synapses": 0},
            lambda: {"tick": 0, "neurons": 0, "synapses": 0},
        )


def test_run_generates_an_id_when_the_ui_field_is_empty(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run(
        {
            "experiment_id": "",
            "question_id": "RQ-SNN-001",
            "hypothesis_id": "H-SNN-001-A",
            "title": "Generated identifier",
            "conditions": "fixed",
            "ticks": 1,
        },
        lambda _ticks: None,
        {"tick": 0, "neurons": 0, "synapses": 0},
        lambda: {"tick": 1, "neurons": 0, "synapses": 0},
    )

    assert result["experiment_id"] == "EXP-GEN-0001"
    assert (tmp_path / "experiments" / "EXP-GEN-0001" / "report.md").is_file()


def test_catalog_publishes_the_next_generated_experiment_id(tmp_path: Path) -> None:
    _write_registry(tmp_path)

    catalog = ExperimentWorkflowService(tmp_path).catalog()

    assert catalog["next_experiment_id"] == "EXP-GEN-0001"
    assert catalog["facet_fields"] == [
        "domain",
        "status",
        "evidence_status",
        "experiment_progress",
    ]
    assert catalog["facets"] == {
        "domain": ["research-infrastructure", "snn", "timing"],
        "status": ["open"],
        "evidence_status": ["none"],
        "experiment_progress": ["not_run"],
    }


def test_science_suite_publishes_all_artifacts_without_unconfigured_ai(
    tmp_path: Path,
) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run_science(
        {
            "experiment_id": "EXP-PING-0001",
            "question_id": "RQ-SNN-002",
            "hypothesis_id": "H-SNN-002-A",
            "title": "Impulse response",
            "conditions": "seed=42; recurrence controlled",
            "ticks": 8,
        },
        seeds=(42,),
    )

    experiment_dir = tmp_path / "experiments" / "EXP-PING-0001"
    manifest = json.loads(
        (experiment_dir / "manifest.json").read_text(encoding="utf-8")
    )
    data = json.loads(
        (experiment_dir / "DATA" / "runs.json").read_text(encoding="utf-8")
    )
    assert result["data_id"] == "DATA-EXP-PING-0001"
    assert manifest["experiment_status"] == "completed"
    assert manifest["artifacts"]["data"] == "DATA/runs_compact.json"
    assert manifest["artifacts"]["workflow"] == "workflow.json"
    assert manifest["artifacts"]["report"] == "report.md"
    assert len(manifest["config"]["sha256"]) == 64
    assert len(manifest["source_freeze_sha"]) == 64
    assert len(manifest["provenance_digests"]["data"]) == 64
    assert len(data) == 2
    assert (experiment_dir / "report.md").is_file()
    assert (experiment_dir / "summary.md").is_file()
    assert (experiment_dir / "workflow.json").is_file()
    assert result["ai_report"] == {
        "status": "unavailable",
        "reason": "AI backend not configured",
    }


def test_science_suite_accepts_generated_experiment_id(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run_science(
        {
            "experiment_id": "EXP-GEN-0001",
            "question_id": "RQ-SNN-002",
            "hypothesis_id": "H-SNN-002-A",
            "title": "Generated impulse response",
            "conditions": "seed=42",
            "ticks": 8,
            "protocol": "science_suite_v1",
        },
        seeds=(42,),
    )

    assert result["experiment_id"] == "EXP-GEN-0001"
    runs = json.loads(
        (tmp_path / "experiments" / "EXP-GEN-0001" / "DATA" / "runs.json").read_text(
            encoding="utf-8"
        )
    )
    assert len(runs) == 2
    assert {run["experiment_id"] for run in runs} == {"EXP-GEN-0001"}


def test_science_suite_uses_selected_seeds_and_ticks(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run_science(
        {
            "experiment_id": "EXP-GEN-0002",
            "question_id": "RQ-SNN-002",
            "hypothesis_id": "H-SNN-002-A",
            "title": "Configured impulse response",
            "conditions": "Seeds 7-8; measurement window 3 ticks",
            "ticks": 3,
            "seeds": "7-8",
            "protocol": "science_suite_v1",
        }
    )

    experiment_dir = tmp_path / "experiments" / "EXP-GEN-0002"
    runs = json.loads(
        (experiment_dir / "DATA" / "runs.json").read_text(encoding="utf-8")
    )
    workflow = json.loads(
        (experiment_dir / "workflow.json").read_text(encoding="utf-8")
    )
    assert result["experiment_id"] == "EXP-GEN-0002"
    assert {run["seed"] for run in runs} == {7, 8}
    assert workflow["seeds"] == [7, 8]
    assert workflow["ticks"] == 3


def test_science_suite_persists_deterministic_spike_sequence_evidence(
    tmp_path: Path,
) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    service.run_science(
        {
            "experiment_id": "EXP-GEN-0003",
            "question_id": "RQ-SNN-002",
            "hypothesis_id": "H-SNN-002-A",
            "title": "Observable impulse response",
            "conditions": "Seeds 42,43,44; identical impulse conditions",
            "ticks": 1000,
            "protocol": "science_suite_v1",
        }
    )

    runs = json.loads(
        (tmp_path / "experiments" / "EXP-GEN-0003" / "DATA" / "runs.json").read_text(
            encoding="utf-8"
        )
    )
    ping_runs = [run for run in runs if run["condition"] == "recurrence_off"]
    assert ping_runs
    assert all(run["metrics"]["spike_sequence"] for run in ping_runs)
    assert all(run["metrics"]["reproducible_across_seeds"] for run in ping_runs)
    assert len({run["metrics"]["spike_sequence_digest"] for run in ping_runs}) == 1


def test_science_all_covers_every_registered_suite_group(tmp_path: Path) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run_science(
        {
            "experiment_id": "EXP-GEN-ALL-0001",
            "question_id": "RQ-SUITE-001",
            "hypothesis_id": "H-SUITE-001-A",
            "title": "Complete science suite",
            "conditions": "All registered science-suite runners",
            "ticks": 2,
            "seeds": "42",
            "protocol": "science_all_v1",
        }
    )

    experiment_dir = tmp_path / "experiments" / "EXP-GEN-ALL-0001"
    runs = json.loads(
        (experiment_dir / "DATA" / "runs.json").read_text(encoding="utf-8")
    )
    workflow = json.loads(
        (experiment_dir / "workflow.json").read_text(encoding="utf-8")
    )
    groups = {run["condition"].split(":", 1)[0] for run in runs}
    assert result["experiment_id"] == "EXP-GEN-ALL-0001"
    assert groups == {
        "ping",
        "temporal",
        "stdp",
        "learning",
        "time",
        "5d",
        "regulation",
    }
    assert workflow["protocol"] == "science_all_v1"


def test_science_protocol_selection_overrides_manual_label_prefix(
    tmp_path: Path,
) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path)

    result = service.run_science(
        {
            "experiment_id": "EXP-MANUAL-0001",
            "question_id": "RQ-TIME-001",
            "hypothesis_id": "H-TIME-001-A",
            "title": "Manual time calibration",
            "conditions": "seed=42",
            "ticks": 100,
            "protocol": "science_time_v1",
        },
        seeds=(42,),
    )

    runs = json.loads(
        (tmp_path / "experiments" / "EXP-MANUAL-0001" / "DATA" / "runs.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["experiment_id"] == "EXP-MANUAL-0001"
    assert len(runs) == 1
    assert {run["condition"] for run in runs} == {"100"}


def test_science_suite_generates_post_hoc_ai_report_with_explicit_backend(
    tmp_path: Path,
) -> None:
    _write_registry(tmp_path)
    service = ExperimentWorkflowService(tmp_path, _report_backend)

    result = service.run_science(
        {
            "experiment_id": "EXP-PING-0001",
            "question_id": "RQ-SNN-002",
            "hypothesis_id": "H-SNN-002-A",
            "title": "Impulse response with AIRR",
            "conditions": "seed=42",
            "ticks": 8,
        },
        seeds=(42,),
    )

    ai_report = cast(dict[str, Any], result["ai_report"])
    assert ai_report["status"] == "generated"
    report_id = str(ai_report["report_id"])
    report_dir = tmp_path / "experiments" / "EXP-PING-0001" / "reports"
    assert (report_dir / f"{report_id}.json").is_file()
    assert (report_dir / f"{report_id}.md").is_file()
    manifest = json.loads(
        (tmp_path / "experiments" / "EXP-PING-0001" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert manifest["artifacts"]["ai_report_json"] == (
        f"experiments/EXP-PING-0001/reports/{report_id}.json"
    )
    summary = (tmp_path / "experiments" / "EXP-PING-0001" / "summary.md").read_text(
        encoding="utf-8"
    )
    assert "# EXP-PING-0001: Wissenschaftliche Zusammenfassung" in summary
    assert "- Experimentstatus: `completed`" in summary
    assert "### Fehlende Nachweise" in summary
    assert "### Empfohlene Folgeexperimente" in summary
    assert f"{report_id}.md" in summary
    assert "wissenschaftliche Evidenz `false`" in summary

    report = json.loads((report_dir / f"{report_id}.json").read_text(encoding="utf-8"))
    assert report["content"]["epistemic_status"]["experiment_data"] == "PRESENT"
    ai_data = report["content"]["data_basis"]["data"]
    assert ai_data["run_count"] >= 1
    assert ai_data["ai_input_policy"] == (
        "compact_only_raw_on_explicit_deterministic_extract"
    )
    assert report["content"]["experimental_design"]["protocol"] == "science_suite_v1"
    assert report["content"]["reproducibility"]["configuration_sha256"] != (
        "NOT_AVAILABLE"
    )


def test_source_bound_stage1_manifest_is_normalized_for_dashboard_review(
    tmp_path: Path,
) -> None:
    experiment = tmp_path / "experiments" / "EXP-S1-TOPO-V2-20260918"
    (experiment / "analysis").mkdir(parents=True)
    (experiment / "data").mkdir(parents=True)
    manifest = {
        "experiment_id": "EXP-S1-TOPO-V2-20260918",
        "stage": 1,
        "research_question": "RQ-SNN-003",
        "hypothesis": "H-SNN-003-B",
        "experiment_status": "completed",
        "results": {"status": "SUPPORTED_WITHIN_PREREGISTERED_PROTOCOL"},
    }
    (experiment / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (experiment / "report.md").write_text("# report\n", encoding="utf-8")
    (experiment / "analysis" / "statistics.json").write_text("{}\n", encoding="utf-8")
    (experiment / "data" / "evaluation.json").write_text("[]\n", encoding="utf-8")
    (experiment / "data" / "calibration.json").write_text("[]\n", encoding="utf-8")
    (experiment / "review_request.json").write_text(
        json.dumps({"human_review_status": "PENDING"}), encoding="utf-8"
    )

    item = ResearchSource(tmp_path).list_experiments()[0]
    projected = cast(dict[str, Any], item["manifest"])

    assert item["created_at"] == "2026-09-18"
    assert projected["research_questions"] == ["RQ-SNN-003"]
    assert projected["hypotheses"] == ["H-SNN-003-B"]
    assert projected["scientific_status"] == "SUPPORTED_WITHIN_PREREGISTERED_PROTOCOL"
    artifacts = cast(dict[str, Any], projected["artifacts"])
    assert artifacts["report"] == "report.md"
    assert artifacts["statistics"] == "analysis/statistics.json"
    assert artifacts["raw_data"] == "data/evaluation.json"
    assert artifacts["calibration"] == "data/calibration.json"
    assert artifacts["review"] == "review_request.json"
