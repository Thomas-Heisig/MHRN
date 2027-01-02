"""Short answers are source-checked display summaries, never promotions."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from src.research.catalog_answers import SUMMARY_FILE, catalog_answers
from src.research.catalog_status import question_facets
from src.research.registry import ResearchRegistry

RESEARCH = Path(__file__).resolve().parents[1] / "research"
EXP = "EXP-S1-TEMP-PROMO-R1-20260927"


@pytest.fixture
def source_tree(tmp_path: Path) -> Path:
    for folder in ("registry", "protocols", "preregistrations"):
        shutil.copytree(RESEARCH / folder, tmp_path / folder)
    (tmp_path / SUMMARY_FILE).parent.mkdir()
    shutil.copyfile(RESEARCH / SUMMARY_FILE, tmp_path / SUMMARY_FILE)
    shutil.copytree(RESEARCH / "experiments" / EXP, tmp_path / "experiments" / EXP)
    return tmp_path


def _rows(root: Path) -> dict:
    return {
        row["id"]: row
        for row in question_facets(root, ResearchRegistry(root / "registry").load_all())
    }


def test_scoped_answer_and_other_questions_unknown(source_tree: Path) -> None:
    rows = _rows(source_tree)
    temporal = rows["RQ-TEMP-002"]
    assert temporal["answer_state"] == "bounded_reviewed"
    assert temporal["answer_outcome"] == "supports"
    assert temporal["answer_evidence_ids"] == ["EVID-2026-20"]
    assert temporal["answer_human_review_recorded"] is True
    assert temporal["answer_independent_authorship_replication"] is False
    assert "kein Lernen" in temporal["answer_summary"]
    assert "Sechs-Neuronen" in temporal["answer_summary"]
    for rq in ("RQ-MSBA-E01", "RQ-EVAL-006", "RQ-STORAGE-001"):
        assert rows[rq]["answer_state"] == "unknown"
        assert rows[rq]["answer_summary"] == "Noch keine belastbare Antwort"
        assert rows[rq]["answer_outcome"] is None


@pytest.mark.parametrize(
    "filename",
    [
        "manifest.json",
        "human_review.json",
        "data/evaluation.json",
        "analysis/statistics.json",
        "EVIDENCE_PROMOTION_STATUS.json",
    ],
)
def test_source_tamper_fails_closed(source_tree: Path, filename: str) -> None:
    path = source_tree / "experiments" / EXP / filename
    path.write_bytes(path.read_bytes() + b"\n")
    assert _rows(source_tree)["RQ-TEMP-002"]["answer_state"] == "unknown"


def test_missing_answer_keeps_hash_checked_measurement_pending(
    source_tree: Path,
) -> None:
    (source_tree / SUMMARY_FILE).unlink()
    temporal = _rows(source_tree)["RQ-TEMP-002"]
    assert temporal["answer_summary"] == "Noch keine belastbare Antwort"
    assert (
        "Messdaten liegen vor (Dateihash geprüft)"
        in temporal["answer_measurement_status"]
    )
    (source_tree / "experiments" / EXP / "data/evaluation.json").write_text("{}")
    temporal = _rows(source_tree)["RQ-TEMP-002"]
    assert (
        temporal["answer_measurement_status"]
        == "Abgeschlossene Laufdatensätze vorhanden; Datenprüfung offen"
    )


def test_outcome_declared_by_review_not_guessed(source_tree: Path) -> None:
    # Engineering fixture: simulate an otherwise identical contract with a
    # negative decision. This copy is not scientific data or a real review.
    root = source_tree
    contract_path = root / SUMMARY_FILE
    contract = json.loads(contract_path.read_text())
    entry = contract["answers"][0]
    for outcome in ("refutes", "inconclusive"):
        evidence_path = root / "registry/evidence/EVID-2026-20.json"
        review_path = root / "experiments" / EXP / "human_review.json"
        evidence = json.loads(evidence_path.read_text())
        review = json.loads(review_path.read_text())
        evidence["status"] = outcome
        review["decision"] = outcome
        evidence["verification"]["human_review"] = review
        review_path.write_text(json.dumps(review))
        evidence_path.write_text(json.dumps(evidence))
        entry["outcome"] = outcome
        entry["sha256"]["evidence"] = hashlib.sha256(
            evidence_path.read_bytes()
        ).hexdigest()
        entry["sha256"]["human_review"] = hashlib.sha256(
            review_path.read_bytes()
        ).hexdigest()
        entry["answer_summary"] = "Engineering fixture only"
        contract_path.write_text(json.dumps(contract))
        assert _rows(root)["RQ-TEMP-002"]["answer_outcome"] == outcome
    entry["outcome"] = "supports"  # content mismatch must not silently turn positive
    contract_path.write_text(json.dumps(contract))
    assert _rows(root)["RQ-TEMP-002"]["answer_outcome"] is None


def test_duplicate_contract_is_unknown(source_tree: Path) -> None:
    path = source_tree / SUMMARY_FILE
    contract = json.loads(path.read_text())
    contract["answers"].append(contract["answers"][0])
    path.write_text(json.dumps(contract))
    assert not catalog_answers(
        source_tree, ResearchRegistry(source_tree / "registry").load_all()
    )


def test_original_topology_summary_preserves_nulls_and_boundaries() -> None:
    answers = catalog_answers(
        RESEARCH, ResearchRegistry(RESEARCH / "registry").load_all()
    )
    topology = answers["RQ-SNN-003"]
    assert topology["answer_evidence_ids"] == ["EVID-2026-19"]
    assert topology["answer_outcome"] == "supports"
    assert (
        "7/10" in topology["answer_summary"]
        and "3 Latenzvergleiche nicht" in topology["answer_summary"]
    )
    assert "Kein belegter 5D-Vorteil" in topology["answer_summary"]
    assert topology["answer_independent_authorship_replication"] is False
    assert set(answers) == {"RQ-SNN-003", "RQ-TEMP-002"}


def _candidate_fixture(root: Path, success: bool = True) -> Path:
    from src.research.catalog_answers import DATA_CANDIDATE_FILE

    folder = root / "reports" / "synthetic-candidate"
    (folder / "original-run").mkdir(parents=True)
    made = {}

    def put(key, path, value):
        target = folder / path
        target.write_text(json.dumps(value), encoding="utf-8")
        made[key] = hashlib.sha256(target.read_bytes()).hexdigest()

    source = "1" * 40
    protocol = "2" * 64
    conditions = {"learning_on": 9 if success else 0, "learning_off": 0}
    put("freeze", "original-run/frozen.json", {"protocol_sha256": protocol})
    put(
        "analysis",
        "original-run/analysis.json",
        {
            "source_commit": source,
            "frozen_sha256": made["freeze"],
            "evidence_promoted": False,
            "episodes": 20,
            "all_predeclared_requirements_met": success,
            "correct_total_by_condition": conditions,
        },
    )
    put(
        "recount",
        "SYNTHETIC-RECOUNT.json",
        {
            "classification": "AI_TECHNICAL_RECOUNT_NOT_HUMAN_REVIEW_NOT_EVID",
            "complete": True,
            "source_commit": source,
            "analysis_sha256": made["analysis"],
            "frozen_sha256": made["freeze"],
            "episodes_recounted": 20,
            "independent_seed_signflip_recount": True,
            "result": {
                "all_predeclared_requirements_met": success,
                "correct_total_by_condition": conditions,
            },
        },
    )
    put(
        "candidate",
        "EVIDENCE-REVIEW-CANDIDATE.json",
        {
            "schema_version": 1,
            "kind": "LOCAL_EVIDENCE_REVIEW_CANDIDATE_NOT_EVID",
            "research_question": "RQ-GEN-001",
            "hypothesis_id": "H-GEN-001-A",
            "experiment_id": "EXP-SYNTHETIC-TEST",
            "review_state": "AI_TECHNICAL_VERIFIED_HUMAN_REVIEW_PENDING",
            "evidence_id": None,
            "reviewer": None,
            "decision": None,
            "evidence_promoted": False,
            "external_independent_authorship_replication": False,
            "source_commit": source,
            "protocol_sha256": protocol,
            "freeze_sha256": made["freeze"],
            "analysis_sha256": made["analysis"],
            "recount_sha256": made["recount"],
            "episodes": 20,
            "conditions": conditions,
            "all_predeclared_requirements_met": success,
        },
    )
    path = root / DATA_CANDIDATE_FILE
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "answers": [
                    {
                        "question_id": "RQ-GEN-001",
                        "hypothesis_id": "H-GEN-001-A",
                        "experiment_id": "EXP-SYNTHETIC-TEST",
                        "report": "synthetic-candidate",
                        "recount": "SYNTHETIC-RECOUNT.json",
                        "sha256": made,
                        "answer_summary": "Engineering fixture only; not a scientific answer.",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return folder


@pytest.mark.parametrize("success", [True, False])
def test_local_data_candidate_distinct_from_reviewed_evidence(source_tree, success):
    _candidate_fixture(source_tree, success)
    rows = _rows(source_tree)
    g = rows["RQ-GEN-001"]
    assert g["answer_state"] == "bounded_data_candidate"
    assert g["answer_outcome"] is None and g["answer_evidence_ids"] == []
    assert g["answer_human_review_recorded"] is False
    assert g["answer_candidate_result"] == (
        "criteria_met" if success else "criteria_not_met"
    )
    assert g["evidence_status"] == "none"
    assert rows["RQ-TEMP-002"]["answer_state"] == "bounded_reviewed"


@pytest.mark.parametrize(
    "filename",
    [
        "EVIDENCE-REVIEW-CANDIDATE.json",
        "SYNTHETIC-RECOUNT.json",
        "original-run/frozen.json",
        "original-run/analysis.json",
    ],
)
def test_local_data_candidate_tampering_blocks_display(source_tree, filename):
    folder = _candidate_fixture(source_tree)
    path = folder / filename
    path.write_bytes(path.read_bytes() + b"\n")
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "unknown"


def test_candidate_review_claim_even_when_rehashed_blocks_display(source_tree):
    from src.research.catalog_answers import DATA_CANDIDATE_FILE

    folder = _candidate_fixture(source_tree)
    path = folder / "EVIDENCE-REVIEW-CANDIDATE.json"
    d = json.loads(path.read_bytes())
    d["reviewer"] = "Pretended human"
    d["decision"] = "supports"
    path.write_text(json.dumps(d), encoding="utf-8")
    note = source_tree / DATA_CANDIDATE_FILE
    index = json.loads(note.read_bytes())
    index["answers"][0]["sha256"]["candidate"] = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()
    note.write_text(json.dumps(index), encoding="utf-8")
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "unknown"


def test_candidate_duplicate_and_path_traversal_fail_closed(source_tree):
    from src.research.catalog_answers import DATA_CANDIDATE_FILE

    _candidate_fixture(source_tree)
    path = source_tree / DATA_CANDIDATE_FILE
    v = json.loads(path.read_bytes())
    v["answers"].append(v["answers"][0])
    path.write_text(json.dumps(v))
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "unknown"
    v["answers"] = v["answers"][:1]
    v["answers"][0]["report"] = "../synthetic-candidate"
    path.write_text(json.dumps(v))
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "unknown"


def _working_fixture(root: Path, owner_basis: bool = False) -> tuple[Path, Path]:
    import yaml

    from src.research.catalog_answers import WORKING_ANSWER_INDEX

    path = root / "registry/questions.yaml"
    q = yaml.safe_load(path.read_text(encoding="utf-8"))
    row = next(x for x in q if x["id"] == "RQ-GEN-001")
    row["answer"][
        "current"
    ] = "Source-bound engineering fixture, not scientific evidence"
    path.write_text(yaml.safe_dump(q, allow_unicode=True), encoding="utf-8")
    folder = root / "reports" / "synthetic-working"
    folder.mkdir(parents=True)
    source = folder / "source.json"
    source.write_text(json.dumps({"record": "technical fixture"}))
    bundle = folder / "ANSWER-SOURCES.json"
    bundle.write_text(
        json.dumps(
            {
                "kind": "BOUNDED_RQ_ANSWER_SYNTHESIS_NOT_NEW_EVID",
                "evidence_promoted": False,
                "answers": [
                    {
                        "rq": "RQ-GEN-001",
                        "answer": row["answer"]["current"],
                        "basis": (
                            "owner_accepted_bounded_technical_interpretation"
                            if owner_basis
                            else "ai_verified_data_human_review_pending"
                        ),
                        "source_files": [
                            {
                                "path": "research/reports/synthetic-working/source.json",
                                "sha256": hashlib.sha256(
                                    source.read_bytes()
                                ).hexdigest(),
                            }
                        ],
                    }
                ],
            }
        )
    )
    index = root / WORKING_ANSWER_INDEX
    index.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "bundles": [
                    {
                        "path": "reports/synthetic-working/ANSWER-SOURCES.json",
                        "sha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
                    }
                ],
            }
        )
    )
    return source, bundle


def test_working_answer_requires_exact_registry_and_sources(source_tree):
    src, _ = _working_fixture(source_tree)
    row = _rows(source_tree)["RQ-GEN-001"]
    assert row["answer_state"] == "bounded_working_answer"
    assert row["answer_outcome"] is None and row["answer_evidence_ids"] == []
    assert row["answer_human_review_recorded"] is False
    assert row["answer_verified_source_files"] == [
        {
            "path": "research/" + src.relative_to(source_tree).as_posix(),
            "sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        }
    ]
    src.write_bytes(src.read_bytes() + b"\n")
    rejected = _rows(source_tree)["RQ-GEN-001"]
    assert rejected["answer_state"] == "unknown"
    assert not rejected.get("answer_verified_source_files")


def test_working_owner_basis_without_actual_owner_record_is_unknown(source_tree):
    _working_fixture(source_tree, owner_basis=True)
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "unknown"


def test_working_data_candidate_precedence(source_tree):
    _working_fixture(source_tree)
    _candidate_fixture(source_tree)
    assert _rows(source_tree)["RQ-GEN-001"]["answer_state"] == "bounded_data_candidate"
