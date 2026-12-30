"""Read-only public review readiness, isolated from private participant responses."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, cast

_PUBLIC_INSTRUMENT_FILES = (
    "review_portal/catalogue.py",
    "src/dashboard/static/review/instrument.js",
)


def build_external_review_status(repository_root: Path) -> dict[str, Any]:
    """Verify public instrument bytes; neither import the collector nor read responses."""
    unavailable: dict[str, Any] = {
        "available": False,
        "status": "unavailable",
        "human_review_status": "unknown",
        "external_ethics_approval": "not_claimed",
        "automatic_evidence_promotion": False,
        "scientific_evidence": False,
        "response_count": None,
    }
    try:
        raw: object = json.loads(
            (repository_root / "research/external_review/integration.json").read_text(
                encoding="utf-8"
            )
        )
        if not isinstance(raw, dict):
            raise ValueError("Invalid review metadata")
        data = cast(dict[str, Any], raw)
        if (
            data.get("schema_version") != 1
            or data.get("owner") != "research.external_review"
        ):
            raise ValueError("Unknown review metadata schema or owner")
        if data.get("automatic_evidence_promotion") is not False:
            raise ValueError("Review data cannot promote evidence")
        if (
            data.get("human_review_status") != "not_recorded"
            or data.get("external_ethics_approval") != "not_claimed"
        ):
            raise ValueError(
                "This public contract cannot grant review or ethics approval"
            )
        sources_value = data.get("source_files")
        if not isinstance(sources_value, dict):
            raise ValueError("Public instrument sources incomplete")
        sources = cast(dict[str, Any], sources_value)
        if set(sources) != set(_PUBLIC_INSTRUMENT_FILES):
            raise ValueError("Public instrument sources incomplete")
        for relative in _PUBLIC_INSTRUMENT_FILES:
            source = repository_root / relative
            if source.is_symlink() or not source.resolve().is_relative_to(
                repository_root.resolve()
            ):
                raise ValueError("Unsafe public instrument path")
            if hashlib.sha256(source.read_bytes()).hexdigest() != sources[relative]:
                raise ValueError("Public instrument version drift")
        status = {
            **data,
            "available": True,
            "status": "instrument_available_assessment_pending",
            "scientific_evidence": False,
            "response_count": None,
            "response_storage": "private_external_not_accessed",
            "public_deployment": "not_verified_by_dashboard",
        }
        readiness_path = (
            repository_root / "research/external_review/deployment_readiness.json"
        )
        try:
            raw_readiness: object = json.loads(
                readiness_path.read_text(encoding="utf-8")
            )
            if not isinstance(raw_readiness, dict):
                raise ValueError("Invalid deployment readiness")
            readiness = cast(dict[str, Any], raw_readiness)
            if (
                readiness.get("schema_version") != 1
                or readiness.get("owner") != "research.external_review"
                or readiness.get("automatic_collection") is not False
                or readiness.get("automatic_evidence_promotion") is not False
            ):
                raise ValueError("Invalid deployment readiness authority")
            status["deployment_readiness"] = readiness
            public_address: object = readiness.get("public_address", {})
            if not isinstance(public_address, dict):
                raise ValueError("Invalid public review address")
            status["public_deployment"] = (
                cast(dict[str, object], public_address).get("live_verified") is True
            )
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            status["deployment_readiness"] = {
                "status": "UNAVAILABLE",
                "automatic_collection": False,
                "automatic_evidence_promotion": False,
            }
        administration_path = (
            repository_root / "research/external_review/administration_programme.json"
        )
        try:
            raw_administration: object = json.loads(
                administration_path.read_text(encoding="utf-8")
            )
            if not isinstance(raw_administration, dict):
                raise ValueError("Invalid administration programme")
            administration = cast(dict[str, Any], raw_administration)
            if (
                administration.get("schema_version") != 1
                or administration.get("owner") != "research.external_review"
                or administration.get("automatic_collection") is not False
                or administration.get("automatic_evidence_promotion") is not False
            ):
                raise ValueError("Invalid administration programme authority")
            status["administration_programme"] = administration
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            status["administration_programme"] = {
                "status": "UNAVAILABLE",
                "automatic_collection": False,
                "automatic_evidence_promotion": False,
            }
        qualified_status_path = (
            repository_root / "research/external_review/qualified_review_status.json"
        )
        try:
            raw_qualified: object = json.loads(
                qualified_status_path.read_text(encoding="utf-8")
            )
            if not isinstance(raw_qualified, dict):
                raise ValueError("Invalid qualified review status")
            qualified = cast(dict[str, Any], raw_qualified)
            if (
                qualified.get("schema_version") != 1
                or qualified.get("owner") != "research.external_review"
                or qualified.get("automatic_evidence_promotion") is not False
            ):
                raise ValueError("Invalid qualified review authority")
            if qualified.get("status") not in {
                "NOT_OBTAINED",
                "COMPLETED_AI_EXTERNAL_REVIEW",
            }:
                raise ValueError("Unknown qualified review completion status")
            reviews = qualified.get("qualified_reviews")
            if qualified.get("status") == "COMPLETED_AI_EXTERNAL_REVIEW" and (
                not isinstance(reviews, list)
                or reviews != ["AI_QUALIFIED_REVIEW_20261229.json"]
            ):
                raise ValueError("Qualified AI external review artifact mismatch")
            if qualified.get("status") == "NOT_OBTAINED" and reviews != []:
                raise ValueError("Qualified reviews may not be inferred")
            raw_ethics: object = qualified.get("institutional_ethics")
            if not isinstance(raw_ethics, dict):
                raise ValueError("Institutional ethics status is invalid")
            ethics = cast(dict[str, object], raw_ethics)
            if (
                qualified.get("status") == "NOT_OBTAINED"
                and ethics.get("status") != "NOT_RECORDED"
            ):
                raise ValueError("Institutional ethics decision was not recorded")
            if (
                qualified.get("status") == "COMPLETED_AI_EXTERNAL_REVIEW"
                and ethics.get("status") != "NOT_REQUIRED_AT_EXPORT_ONLY_REVIEW_STAGE"
            ):
                raise ValueError(
                    "Institutional ethics status is not bounded to export-only review"
                )
            status["qualified_review_status"] = qualified
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            status["qualified_review_status"] = {
                "status": "UNAVAILABLE",
                "qualified_reviews": [],
                "institutional_ethics": {"status": "UNAVAILABLE"},
                "automatic_evidence_promotion": False,
            }
        return status
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {**unavailable, "reason": str(exc)}
