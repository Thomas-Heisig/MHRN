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
