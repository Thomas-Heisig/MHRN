"""Read-only catalog facets; execution progress never grants evidence status."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, cast

from .catalog_answers import (
    MAX_ARTIFACT,
    MAX_MEASUREMENT_BYTES,
    catalog_answers,
    catalog_data_candidates,
    catalog_working_answers,
    verified_measurement_bytes,
)
from .cognition_governance import PREFIXES
from .connectome_governance import PROTECTED_QUESTIONS
from .protocol_registry import protocol_catalog
from .registry import ResearchRegistry

MAX_MANIFESTS = 4096
MAX_RECORD_BYTES = 262144
CATALOG_FACET_FIELDS = (
    "domain",
    "status",
    "evidence_status",
    "experiment_progress",
)
SAFETY_QUESTION_PREFIXES = ("RQ-SAFE-",)
_REVIEW_DECISIONS = {"supports", "refutes", "inconclusive"}
_NON_HUMAN_REVIEWERS = {
    "ai",
    "artificial intelligence",
    "bot",
    "ki",
    "machine",
    "system",
}


def _record(path: Path) -> dict[str, Any]:
    try:
        if path.is_symlink() or path.stat().st_size > MAX_RECORD_BYTES:
            return {}
        value: Any = json.loads(path.read_text(encoding="utf-8"))
        return cast(dict[str, Any], value) if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def _mapping(value: object) -> dict[str, Any]:
    return cast(dict[str, Any], value) if isinstance(value, dict) else {}


def _text(value: object) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _completed_validity(record: dict[str, Any]) -> str:
    """Manifest metadata only, not a validation or promotion of scientific DATA."""
    validity = _mapping(record.get("validity"))
    runtime_errors = record.get("runtime_errors")
    counts = [validity.get(key) for key in ("runtime_error_count", "fatal_error_count")]
    if validity.get("valid") is False or (
        isinstance(runtime_errors, list) and runtime_errors
    ):
        return "invalid"
    if any(type(value) is int and value > 0 for value in counts):
        return "invalid"
    if (
        validity.get("valid") is True
        and all(type(value) is int and value == 0 for value in counts)
        and isinstance(runtime_errors, list)
    ):
        return "valid_reported"
    return "unknown"


def _evidence_record(evidence_id: str, record: dict[str, Any]) -> dict[str, Any]:
    """Expose recorded decisions, never infer a human or independent review."""
    result: dict[str, Any] = {
        "id": evidence_id,
        "record_available": bool(record),
        "recorded_evidence_outcome": None,
        "human_review_recorded": False,
        "human_review_decision": None,
        "reviewer": None,
        "review_date": None,
        "decision_scope": None,
        "independent_authorship_replication": None,
    }
    outcome = _text(record.get("status"))
    if outcome in _REVIEW_DECISIONS:
        result["recorded_evidence_outcome"] = outcome
    verification = _mapping(record.get("verification"))
    review = _mapping(verification.get("human_review"))
    reviewer = _text(review.get("reviewer"))
    decision = _text(review.get("decision"))
    review_date = _text(review.get("review_date")) or _text(review.get("reviewed_at"))
    experiment_id = _text(record.get("experiment_id"))
    date_valid = False
    if review_date:
        try:
            datetime.fromisoformat(review_date)
            date_valid = True
        except ValueError:
            pass
    if (
        reviewer
        and reviewer.casefold().replace("_", " ") not in _NON_HUMAN_REVIEWERS
        and decision in _REVIEW_DECISIONS
        and date_valid
        and experiment_id
        and review.get("experiment_id") == experiment_id
    ):
        result.update(
            human_review_recorded=True,
            human_review_decision=decision,
            reviewer=reviewer,
            review_date=review_date,
            decision_scope=_text(review.get("decision_scope"))
            or _text(review.get("scope")),
        )
    # Separate axis: report the explicit field(s), but never infer from review.
    independent = verification.get("independent_authorship_replication")
    review_independent = review.get("independent_authorship_replication")
    if type(independent) is bool and (
        review_independent is None or independent is review_independent
    ):
        result["independent_authorship_replication"] = independent
    elif (
        independent is None
        and result["human_review_recorded"]
        and type(review_independent) is bool
    ):
        result["independent_authorship_replication"] = review_independent
    return result


def question_facets(root: Path, registry: ResearchRegistry) -> list[dict[str, Any]]:
    """Join bounded manifest metadata with canonical questions and protocols.

    EVID files without a matching recorded human review remain unknown.
    This projection does not invoke promotion, modify the registry or claim
    that a completed run supports its hypothesis.
    """
    protocols = protocol_catalog(root)
    operational = {str(item["research_question"]) for item in protocols}
    local_authorization = {
        str(item["research_question"])
        for item in protocols
        if item.get("local_authorization_required") is True
    }
    counts: dict[str, Counter[str]] = {key: Counter() for key in registry.questions}
    completed_validity: dict[str, Counter[str]] = {
        key: Counter() for key in registry.questions
    }
    answers = catalog_working_answers(root, registry)
    answers.update(catalog_data_candidates(root, registry))
    answers.update(catalog_answers(root, registry))
    measured: set[str] = set()
    measurement_budget = MAX_MEASUREMENT_BYTES
    manifests = sorted((root / "experiments").glob("*/manifest.json"))
    scan_complete = len(manifests) <= MAX_MANIFESTS
    for path in manifests[:MAX_MANIFESTS]:
        record = _record(path)
        questions = record.get("research_questions", [])
        if not isinstance(questions, list):
            continue
        status = str(record.get("experiment_status", "unknown"))
        linked_questions = {
            item
            for item in cast(list[object], questions)
            if isinstance(item, str) and item in counts
        }
        if (
            status == "completed"
            and linked_questions - measured
            and _completed_validity(record) == "valid_reported"
            and _mapping(record.get("artifacts")).get("evaluation_data")
            == "data/evaluation.json"
            and measurement_budget > 0
        ):
            # Charge the entire maximum before attempting any file to bound even failed reads.
            allowance = min(measurement_budget, MAX_ARTIFACT)
            measurement_budget -= allowance
            if verified_measurement_bytes(root, record, path.parent, allowance):
                measured.update(linked_questions)
        for question_id in linked_questions:
            if question_id in counts:
                counts[question_id][status] += 1
                if status == "completed":
                    completed_validity[question_id][_completed_validity(record)] += 1
    evidence: dict[str, set[str]] = {key: set() for key in registry.questions}
    for question in registry.questions.values():
        evidence[question.id].update(question.evidence)
        for hypothesis in registry.hypotheses_for_question(question.id):
            evidence[question.id].update(hypothesis.evidence)
    records: dict[str, dict[str, Any]] = {}
    for path in sorted((root / "registry" / "evidence").glob("EVID-*.json")):
        record = _record(path)
        # Filename and declared identity must agree before presenting review details.
        if record.get("evidence_id") != path.stem:
            continue
        records[path.stem] = record
        hypothesis_id = record.get("hypothesis_id")
        linked_hypothesis = registry.hypotheses.get(str(hypothesis_id))
        if linked_hypothesis and linked_hypothesis.research_question in evidence:
            evidence[linked_hypothesis.research_question].add(
                str(record.get("evidence_id", path.stem))
            )
    result: list[dict[str, Any]] = []
    for question in registry.questions.values():
        progress = counts[question.id]
        is_operational = question.id in operational
        blocked_design = not is_operational and (
            question.id.startswith(PREFIXES)
            or question.id.startswith(SAFETY_QUESTION_PREFIXES)
            or question.id in PROTECTED_QUESTIONS
        )
        state = "not_run"
        if progress:
            state = "data_available" if progress["completed"] else "incomplete"
            if progress["running"]:
                state = "running"
        answer = answers.get(
            question.id,
            {
                "answer_summary": "Noch keine belastbare Antwort",
                "answer_state": "unknown",
                "answer_outcome": None,
                "answer_evidence_ids": [],
            },
        )
        answer_measurement_status = (
            "DATA nachgerechnet; menschliche Review und EVID offen"
            if answer["answer_state"] == "bounded_data_candidate"
            else (
                "Quellengebundene Arbeitsantwort; keine neue EVID"
                if answer["answer_state"] == "bounded_working_answer"
                else (
                    "Messdaten liegen vor (Dateihash geprüft); fachliche Auswertung/Review offen"
                    if question.id in measured and answer["answer_state"] == "unknown"
                    else (
                        "Abgeschlossene Laufdatensätze vorhanden; Datenprüfung offen"
                        if progress["completed"] and answer["answer_state"] == "unknown"
                        else None
                    )
                )
            )
        )
        result.append(
            {
                **answer,
                "answer_measurement_status": answer_measurement_status,
                "id": question.id,
                "label": question.question,
                "domain": question.domain,
                "status": question.status,
                "literature_ids": list(question.literature),
                "literature_sources": [
                    {
                        "id": source.source_id,
                        "title": source.title,
                        "year": source.year,
                        "authors": source.authors,
                        "doi": source.doi,
                        "url": source.metadata.get("url"),
                    }
                    for source in registry.sources_for_question(question.id)
                ],
                "literature_is_not_evidence": True,
                "protocol_binding_status": (
                    "registered_native_protocol"
                    if is_operational
                    else "no_registered_native_protocol"
                ),
                "operational": is_operational,
                "workflow_selectable": not blocked_design,
                "execution_status": (
                    "BLOCKED_ADAPTER_AND_REVIEW_REQUIRED"
                    if blocked_design
                    else (
                        "REVIEW_READY_LOCAL_SOURCE_ENVIRONMENT_AUTHORIZATION_REQUIRED"
                        if question.id in local_authorization
                        else "existing_workflow_contract"
                    )
                ),
                "consciousness_inference": "not_established",
                "evidence_status": (
                    "review_required" if evidence[question.id] else "none"
                ),
                # Existing flags are legacy API values, not semantic approval states.
                "evidence_ids": sorted(evidence[question.id]),
                "evidence_linkage": "linked" if evidence[question.id] else "none",
                "evidence_records": [
                    _evidence_record(eid, records.get(eid, {}))
                    for eid in sorted(evidence[question.id])
                ],
                "experiment_progress": state,
                "experiment_counts": dict(progress),
                "completed_manifest_count": progress["completed"],
                "completed_manifest_validity_counts": {
                    key: completed_validity[question.id][key]
                    for key in ("valid_reported", "invalid", "unknown")
                },
                "manifest_scan_complete": scan_complete,
                "progress_is_not_evidence": True,
            }
        )
    return result


def question_facet_options(rows: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Return stable option values for the catalog's backend-owned facets."""
    return {
        field: sorted(
            {
                str(row[field])
                for row in rows
                if row.get(field) is not None and str(row[field])
            }
        )
        for field in CATALOG_FACET_FIELDS
    }
