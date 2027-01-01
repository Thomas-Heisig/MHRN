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
