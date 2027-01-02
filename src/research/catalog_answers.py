"""Read-only, versioned short-answer projection; never an evidence promotion.

Only curated summaries with matching, explicitly reviewed and hash-bound source
records are shown as bounded answers. A blank, missing, or stale projection
is unknown, not a negative scientific outcome.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, cast

from .registry import ResearchRegistry

SUMMARY_FILE = "notes/catalog-answer-summaries-v1.json"
MAX_JSON = 262144
MAX_ARTIFACT = 4 * 1024 * 1024
MAX_MEASUREMENT_BYTES = 16 * 1024 * 1024
MAX_SUMMARIES = 128
_ID = re.compile(r"[A-Z0-9][A-Z0-9-]{0,127}")
_SHA = re.compile(r"[a-f0-9]{64}")
_DECISIONS = {"supports", "refutes", "inconclusive"}


def _mapping(value: object) -> dict[str, Any]:
    return cast(dict[str, Any], value) if isinstance(value, dict) else {}


def _read(root: Path, relative: str, limit: int) -> bytes | None:
    """Allow only bounded, non-symlink repository-relative files."""
    parts = relative.split("/")
    if not parts or any(
        not part or part in {".", ".."} or "\\" in part or ":" in part for part in parts
    ):
        return None
    path = root
    try:
        for part in parts:
            path = path / part
            if path.is_symlink():
                return None
        if not path.is_file() or path.stat().st_size > limit:
            return None
        with path.open("rb") as stream:
            value = stream.read(limit + 1)
        return value if len(value) <= limit else None
    except OSError:
        return None


def _json(raw: bytes | None) -> dict[str, Any]:
    if raw is None:
        return {}
    try:
        return _mapping(json.loads(raw))
    except (ValueError, UnicodeError):
        return {}


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _valid_digest(value: object) -> bool:
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def _valid_identity(value: object) -> bool:
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def _valid_metadata(meta: dict[str, Any]) -> bool:
    return meta.get("valid") is True and all(
        type(meta.get(key)) is int and meta[key] == 0
        for key in ("runtime_error_count", "fatal_error_count")
    )


def _bounded_reviewed_answer(
    root: Path, registry: ResearchRegistry, entry: dict[str, Any]
) -> dict[str, Any] | None:
    fields = (
        "question_id",
        "hypothesis_id",
        "claim_id",
        "evidence_id",
        "experiment_id",
    )
    if not all(_valid_identity(entry.get(key)) for key in fields):
        return None
    question_id, hypothesis_id, claim_id, evidence_id, experiment_id = (
        str(entry[key]) for key in fields
    )
    q = registry.questions.get(question_id)
    h = registry.hypotheses.get(hypothesis_id)
    c = registry.claims.get(claim_id)
    if (
        not q
        or not h
        or not c
        or h.research_question != q.id
        or c.research_question != q.id
        or c.hypothesis != h.id
        or h.id not in q.hypotheses
        or evidence_id not in q.evidence
        or evidence_id not in h.evidence
        or evidence_id not in c.evidence
        or experiment_id not in c.experiments
    ):
        return None
    short = entry.get("answer_summary")
    if not isinstance(short, str) or not short.strip() or len(short) > 400:
        return None
    outcome = entry.get("outcome")
    if not isinstance(outcome, str) or outcome not in _DECISIONS:
        return None
    hashes = _mapping(entry.get("sha256"))
    exp = f"experiments/{experiment_id}"
    paths = {
        "evidence": f"registry/evidence/{evidence_id}.json",
        "manifest": f"{exp}/manifest.json",
        "human_review": f"{exp}/human_review.json",
        "evaluation": f"{exp}/data/evaluation.json",
        "statistics": f"{exp}/analysis/statistics.json",
        "promotion": f"{exp}/EVIDENCE_PROMOTION_STATUS.json",
    }
    if set(hashes) != set(paths):
        return None
    checked: dict[str, bytes] = {}
    for key, path in paths.items():
        raw = _read(root, path, MAX_ARTIFACT if key == "evaluation" else MAX_JSON)
        if (
            raw is None
            or not _valid_digest(hashes.get(key))
            or _digest(raw) != hashes[key]
        ):
            return None
        checked[key] = raw
    e, manifest, human, promotion = (
        _json(checked[key])
        for key in ("evidence", "manifest", "human_review", "promotion")
    )
    verification = _mapping(e.get("verification"))
    if (
        e.get("evidence_id") != evidence_id
        or e.get("hypothesis_id") != hypothesis_id
        or e.get("claim_id") != claim_id
        or e.get("experiment_id") != experiment_id
        or e.get("status") != outcome
        or not _valid_metadata(_mapping(e.get("experiment_validity")))
        or verification.get("human_review") != human
        or human.get("experiment_id") != experiment_id
        or human.get("decision") != outcome
    ):
        return None
    reviewer = human.get("reviewer")
    if (
        not isinstance(reviewer, str)
        or not reviewer.strip()
        or " ".join(reviewer.casefold().replace("_", " ").split())
        in {"ai", "ki", "system", "machine", "bot", "artificial intelligence"}
    ):
        return None
    date = human.get("review_date") or human.get("reviewed_at")
    if not isinstance(date, str):
        return None
    try:
        datetime.fromisoformat(date)
    except ValueError:
        return None
    if (
        manifest.get("experiment_id") != experiment_id
        or manifest.get("experiment_status") != "completed"
        or not _valid_metadata(_mapping(manifest.get("validity")))
        or manifest.get("runtime_errors") != []
        or _mapping(manifest.get("git")).get("dirty") is not False
        or question_id not in (manifest.get("research_questions") or [])
        or hypothesis_id not in (manifest.get("hypotheses") or [])
        or not _valid_digest(manifest.get("source_freeze_sha"))
        or manifest.get("source_freeze_sha") != verification.get("source_freeze_sha")
        or _mapping(manifest.get("provenance_digests")).get("data")
        != hashes["evaluation"]
        or _mapping(manifest.get("artifacts")).get("evaluation_data")
        != "data/evaluation.json"
    ):
        return None
    if (
        promotion.get("experiment_id") != experiment_id
        or promotion.get("evidence_id") != evidence_id
        or promotion.get("claim_id") != claim_id
        or promotion.get("hypothesis_id") != hypothesis_id
        or promotion.get("evidence_promotion_status") != "COMPLETED"
        or promotion.get("scientific_evidence") is not True
        or promotion.get("automatic_evidence_promotion") is not False
    ):
        return None
    independence = verification.get("independent_authorship_replication")
    if (
        type(independence) is not bool
        or promotion.get("independent_authorship_replication") is not independence
        or (
            "independent_authorship_replication" in human
            and human["independent_authorship_replication"] is not independence
        )
    ):
        return None
    return {
        "answer_summary": short.strip(),
        "answer_state": "bounded_reviewed",
        "answer_outcome": outcome,
        "answer_evidence_ids": [evidence_id],
        "answer_claim_id": claim_id,
        "answer_experiment_id": experiment_id,
        "answer_human_review_recorded": True,
        "answer_independent_authorship_replication": independence,
        "answer_replication_class": verification.get("replication_class"),
        "answer_source_sha256": hashes["evidence"],
    }


def catalog_answers(
    root: Path, registry: ResearchRegistry
) -> dict[str, dict[str, Any]]:
    """Load only the versioned curated projection; duplicate RQ entries fail closed."""
    payload = _json(_read(root, SUMMARY_FILE, MAX_JSON))
    entries = payload.get("answers")
    if (
        type(payload.get("schema_version")) is not int
        or payload.get("schema_version") != 1
        or not isinstance(entries, list)
        or len(cast(list[object], entries)) > MAX_SUMMARIES
    ):
        return {}
    result: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    for raw in cast(list[object], entries):
        entry = _mapping(raw)
        rq = entry.get("question_id")
        if not isinstance(rq, str):
            continue
        if rq in seen:
            result.pop(rq, None)
            continue
        seen.add(rq)
        try:
            verified = _bounded_reviewed_answer(root, registry, entry)
        except (TypeError, ValueError):
            verified = None
        if verified is not None:
            result[rq] = verified
    return result


DATA_CANDIDATE_FILE = "notes/catalog-data-candidates-v1.json"
_REPORT = re.compile(r"[a-z0-9][a-z0-9-]{0,95}")


def catalog_data_candidates(
    root: Path, registry: ResearchRegistry
) -> dict[str, dict[str, Any]]:
    """Project complete, independently recounted local DATA; never a human review/EVID.

    A versioned, curated note binds the exact review candidate, analysis, freeze
    and independent recount. A source change makes the provisional display unknown.
    Reviewed EVID stays under catalog_answers and takes precedence in the caller.
    """
    payload = _json(_read(root, DATA_CANDIDATE_FILE, MAX_JSON))
    entries = payload.get("answers")
    if (
        type(payload.get("schema_version")) is not int
        or payload.get("schema_version") != 1
        or not isinstance(entries, list)
        or len(cast(list[object], entries)) > MAX_SUMMARIES
    ):
        return {}
    result: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    for raw in cast(list[object], entries):
        e = _mapping(raw)
        rq, h, exp, report, recount = (
            e.get(key)
            for key in (
                "question_id",
                "hypothesis_id",
                "experiment_id",
                "report",
                "recount",
            )
        )
        if not isinstance(rq, str):
            continue
        if rq in seen:
            result.pop(rq, None)
            continue
        seen.add(rq)
        if (
            not all(_valid_identity(value) for value in (rq, h, exp))
            or not isinstance(report, str)
            or not _REPORT.fullmatch(report)
            or not isinstance(recount, str)
            or not re.fullmatch(r"[A-Z0-9][A-Z0-9-]{0,100}\.json", recount)
        ):
            continue
        q = registry.questions.get(rq)
        hypothesis = registry.hypotheses.get(str(h))
        short = e.get("answer_summary")
        if (
            not q
            or not hypothesis
            or hypothesis.research_question != rq
            or hypothesis.id not in q.hypotheses
            or not isinstance(short, str)
            or not short.strip()
            or len(short) > 400
        ):
            continue
        base = f"reports/{report}"
        paths = {
            "candidate": f"{base}/EVIDENCE-REVIEW-CANDIDATE.json",
            "analysis": f"{base}/original-run/analysis.json",
            "freeze": f"{base}/original-run/frozen.json",
            "recount": f"{base}/{recount}",
        }
        hashes = _mapping(e.get("sha256"))
        if set(hashes) != set(paths):
            continue
        checked: dict[str, bytes] = {}
        for key, path in paths.items():
            value = _read(root, path, MAX_ARTIFACT)
            if (
                value is None
                or not _valid_digest(hashes.get(key))
                or _digest(value) != hashes[key]
            ):
                break
            checked[key] = value
        if set(checked) != set(paths):
            continue
        candidate, analysis, freeze, review = (
            _json(checked[key])
            for key in ("candidate", "analysis", "freeze", "recount")
        )
        success = candidate.get("all_predeclared_requirements_met")
        source = candidate.get("source_commit")
        episodes = candidate.get("episodes")
        conditions = _mapping(candidate.get("conditions"))
        if (
            candidate.get("schema_version") != 1
            or candidate.get("kind") != "LOCAL_EVIDENCE_REVIEW_CANDIDATE_NOT_EVID"
            or candidate.get("research_question") != rq
            or candidate.get("hypothesis_id") != h
            or candidate.get("experiment_id") != exp
            or candidate.get("review_state")
            != "AI_TECHNICAL_VERIFIED_HUMAN_REVIEW_PENDING"
            or candidate.get("evidence_id") is not None
            or candidate.get("reviewer") is not None
            or candidate.get("decision") is not None
            or candidate.get("evidence_promoted") is not False
            or candidate.get("external_independent_authorship_replication") is not False
            or not isinstance(source, str)
            or not re.fullmatch(r"[a-f0-9]{40}", source)
            or candidate.get("analysis_sha256") != hashes["analysis"]
            or candidate.get("freeze_sha256") != hashes["freeze"]
            or candidate.get("recount_sha256") != hashes["recount"]
            or not _valid_digest(candidate.get("protocol_sha256"))
            or freeze.get("protocol_sha256") != candidate.get("protocol_sha256")
            or type(success) is not bool
            or analysis.get("all_predeclared_requirements_met") is not success
            or analysis.get("source_commit") != source
            or analysis.get("frozen_sha256") != hashes["freeze"]
            or analysis.get("evidence_promoted") is not False
            or type(episodes) is not int
            or episodes <= 0
            or analysis.get("episodes") != episodes
            or not conditions
            or analysis.get("correct_total_by_condition") != conditions
            or review.get("complete") is not True
            or review.get("classification")
            != "AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID"
            or review.get("source_commit") != source
            or review.get("analysis_sha256") != hashes["analysis"]
            or review.get("frozen_sha256") != hashes["freeze"]
            or review.get("episodes_recounted") != episodes
            or review.get("independent_seed_signflip_recount") is not True
            or _mapping(review.get("result")).get("all_predeclared_requirements_met")
            is not success
            or _mapping(review.get("result")).get("correct_total_by_condition")
            != conditions
        ):
            continue
        result[rq] = {
            "answer_summary": short.strip(),
            "answer_state": "bounded_data_candidate",
            "answer_outcome": None,
            "answer_evidence_ids": [],
            "answer_candidate_result": (
                "criteria_met" if success else "criteria_not_met"
            ),
            "answer_experiment_id": exp,
            "answer_human_review_recorded": False,
            "answer_independent_authorship_replication": False,
            "answer_source_sha256": hashes["analysis"],
            "answer_candidate_sha256": hashes["candidate"],
        }
    return result


WORKING_ANSWER_INDEX = "notes/catalog-working-answer-index-v1.json"
_WORKING_BASES = {
    "owner_accepted_bounded_technical_interpretation",
    "owner_accepted_bounded_negative_interpretation",
    "owner_accepted_bounded_data_interpretation",
    "historical_evid18_original_human_review_preserved",
    "ai_verified_data_human_review_pending",
    "ai_verified_reproduced_negative_data",
}


def catalog_working_answers(
    root: Path, registry: ResearchRegistry
) -> dict[str, dict[str, Any]]:
    """Expose source-bound working answers; keep older owner interpretation, DATA and EVID distinct."""
    index = _json(_read(root, WORKING_ANSWER_INDEX, MAX_JSON))
    bundles = index.get("bundles")
    if (
        index.get("schema_version") != 1
        or not isinstance(bundles, list)
        or len(cast(list[object], bundles)) > 16
    ):
        return {}
    result: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    budget = 32 * 1024 * 1024
    for raw_bundle in cast(list[object], bundles):
        bundle = _mapping(raw_bundle)
        path, digest = bundle.get("path"), bundle.get("sha256")
        if (
            not isinstance(path, str)
            or not re.fullmatch(r"reports/[a-z0-9-]{1,96}/ANSWER-SOURCES\.json", path)
            or not _valid_digest(digest)
        ):
            continue
        value = _read(root, path, min(MAX_ARTIFACT, budget))
        if value is None or _digest(value) != digest:
            continue
        budget -= len(value)
        data = _json(value)
        answers = data.get("answers")
        if (
            data.get("kind") != "BOUNDED_RQ_ANSWER_SYNTHESIS_NOT_NEW_EVID"
            or data.get("evidence_promoted") is not False
            or not isinstance(answers, list)
            or len(cast(list[object], answers)) > MAX_SUMMARIES
        ):
            continue
        for raw in cast(list[object], answers):
            e = _mapping(raw)
            rq = e.get("rq")
            if not isinstance(rq, str):
                continue
            if rq in seen:
                result.pop(rq, None)
                continue
            seen.add(rq)
            q = registry.questions.get(rq)
            answer, basis, sources = (
                e.get("answer"),
                e.get("basis"),
                e.get("source_files"),
            )
            if (
                not q
                or not isinstance(answer, str)
                or not 1 <= len(answer) <= 400
                or q.answer.current != answer
                or not isinstance(basis, str)
                or basis not in _WORKING_BASES
                or not isinstance(sources, list)
                or not 1 <= len(cast(list[object], sources)) <= 10
            ):
                continue
            checked: dict[str, bytes] = {}
            for raw_source in cast(list[object], sources):
                entry = _mapping(raw_source)
                path, sha = entry.get("path"), entry.get("sha256")
                if (
                    not isinstance(path, str)
                    or not path.startswith("research/")
                    or path in checked
                    or not _valid_digest(sha)
                    or budget <= 0
                ):
                    break
                raw_bytes = _read(
                    root, path.removeprefix("research/"), min(MAX_ARTIFACT, budget)
                )
                if raw_bytes is None:
                    break
                budget -= len(raw_bytes)
                if _digest(raw_bytes) != sha:
                    break
                checked[path] = raw_bytes
            if len(checked) != len(cast(list[object], sources)):
                continue
            # Reuse actual recorded scoped owner decisions, never invent a
            # canonical human EVID review from a working answer.
            owner_scope = False
            if basis.startswith("owner_accepted_"):
                for raw_bytes in checked.values():
                    owner = _json(raw_bytes)
                    decision = _mapping(owner.get("decision_source"))
                    if (
                        owner.get("review_status") == "accepted_as_interpretation"
                        and owner.get("human_review_completed_for_this_interpretation")
                        is True
                        and owner.get("canonical_experiment_review") is False
                        and owner.get("automatic_evid_promotion") is False
                        and owner.get("independent_external_review") is False
                        and isinstance(owner.get("reviewer"), str)
                        and bool(owner["reviewer"].strip())
                        and _valid_digest(decision.get("source_confirmation_sha256"))
                        and (
                            owner.get("research_question") is None
                            or owner.get("research_question") == rq
                        )
                    ):
                        owner_scope = True
                if not owner_scope:
                    continue
            if basis == "historical_evid18_original_human_review_preserved":
                # Exact legacy identity with recovered original DATA, not a
                # new promotion and not a reinterpretation of claim status.
                evid = _json(
                    checked.get("research/registry/evidence/EVID-2026-18.json")
                )
                exp = "research/experiments/EXP-STAGE0-20260918-MODEL-CONFORMANCE-V2-PROMO-R1"
                manifest = _json(checked.get(f"{exp}/manifest.json"))
                human = _json(checked.get(f"{exp}/human_review.json"))
                promotion = _json(checked.get(f"{exp}/EVIDENCE_PROMOTION_STATUS.json"))
                original = checked.get(f"{exp}/DATA/confirmatory_result.json")
                e_review = _mapping(
                    _mapping(evid.get("verification")).get("human_review")
                )
                if (
                    rq != "RQ-EVAL-006"
                    or "EVID-2026-18" not in q.evidence
                    or evid.get("evidence_id") != "EVID-2026-18"
                    or evid.get("status") != "supports"
                    or human.get("decision") != "supports"
                    or human.get("reviewer") != e_review.get("reviewer")
                    or not human.get("reviewer")
                    or e_review.get("decision") != "supports"
                    or _mapping(manifest.get("git")).get("dirty") is not False
                    or not _valid_metadata(_mapping(manifest.get("validity")))
                    or original is None
                    or _digest(original)
                    != _mapping(manifest.get("provenance_digests")).get("data")
                    or promotion.get("evidence_id") != "EVID-2026-18"
                    or promotion.get("scientific_evidence") is not True
                    or promotion.get("automatic_evidence_promotion") is not False
                ):
                    continue
            result[rq] = {
                "answer_summary": answer,
                "answer_state": "bounded_working_answer",
                "answer_outcome": None,
                "answer_evidence_ids": [],
                "answer_review_basis": basis,
                "answer_owner_interpretation_recorded": owner_scope,
                "answer_human_review_recorded": False,
                "answer_independent_authorship_replication": False,
                "answer_source_sha256": digest,
                "answer_verified_source_files": [
                    {"path": relative, "sha256": _digest(payload)}
                    for relative, payload in checked.items()
                ],
            }
    return result


def verified_measurement_bytes(
    root: Path, manifest: dict[str, Any], experiment_dir: Path, budget: int
) -> int:
    """Count bytes of one hash-matching declared evaluation dataset, not its validity as evidence."""
    digest = _mapping(manifest.get("provenance_digests")).get("data")
    path = _mapping(manifest.get("artifacts")).get("evaluation_data")
    if (
        not _valid_digest(digest)
        or not isinstance(path, str)
        or path != "data/evaluation.json"
        or budget <= 0
        or manifest.get("experiment_id") != experiment_dir.name
    ):
        return 0
    try:
        relative = f"{experiment_dir.relative_to(root).as_posix()}/{path}"
    except ValueError:
        return 0
    raw = _read(root, relative, min(MAX_ARTIFACT, budget))
    if raw is None or _digest(raw) != digest:
        return 0
    try:
        value: Any = json.loads(raw)
        return len(raw) if isinstance(value, (list, dict)) and value else 0
    except (ValueError, UnicodeError):
        return 0
