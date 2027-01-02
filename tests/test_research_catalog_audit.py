import subprocess
from pathlib import Path

from src.research.catalog_audit import audit_research_catalog
from src.research.registry import ResearchRegistry


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_catalog_audit_reports_unregistered_references(tmp_path: Path) -> None:
    registry_dir = tmp_path / "research" / "registry"
    registry_dir.mkdir(parents=True)
    _write(
        registry_dir / "questions.yaml",
        "- id: RQ-TEST-001\n  domain: Test\n  question: Registered?\n  relevance: test\n  hypotheses: [H-TEST-001-A]\n  status: open\n",
    )
    _write(
        registry_dir / "hypotheses.yaml",
        "- id: H-TEST-001-A\n  research_question: RQ-TEST-001\n  hypothesis: Registered hypothesis\n",
    )
    _write(tmp_path / "docs" / "notes.md", "RQ-TEST-001 RQ-MISSING-001 H-MISSING-001")

    registry = ResearchRegistry(registry_dir).load_all()
    audit = audit_research_catalog(tmp_path, registry)

    assert audit.missing_questions == ("RQ-MISSING-001",)
    assert audit.missing_hypotheses == ("H-MISSING-001",)
    assert not audit.clean


def test_repo_audit_recognizes_canonical_msba_entries() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    audit = audit_research_catalog(repo_root)

    assert "RQ-MSBA-E01" not in audit.missing_questions
    assert "H-MSBA-E01-A" not in audit.missing_hypotheses


def test_materialized_document_inventories_are_not_citation_sources(
    tmp_path: Path,
) -> None:
    registry_dir = tmp_path / "research" / "registry"
    _write(registry_dir / "questions.yaml", "[]\n")
    _write(registry_dir / "hypotheses.yaml", "[]\n")
    # A generated inventory path can include a research-looking filename;
    # it is not a citation by that file or by its underlying source.
    _write(
        tmp_path / "docs" / "DOCUMENT_CATALOG.json",
        '{"files": [{"path": "docs/RQ-MISSING-001.md"}]}',
    )
    _write(
        tmp_path / "research" / "RESEARCH_CATALOG.json",
        '{"files": [{"path": "research/H-MISSING-001.json"}]}',
    )
    registry = ResearchRegistry(registry_dir).load_all()
    assert audit_research_catalog(tmp_path, registry).clean

    # Real unregistered references in ordinary source remain blocking,
    # including a similarly named but non-generated catalog file.
    source = tmp_path / "docs" / "notes.md"
    other = tmp_path / "research" / "notes" / "RESEARCH_CATALOG.json"
    _write(source, "RQ-MISSING-001")
    _write(other, "H-MISSING-001")
    audit = audit_research_catalog(tmp_path, registry)
    assert not audit.clean
    assert audit.missing_questions == ("RQ-MISSING-001",)
    assert audit.missing_hypotheses == ("H-MISSING-001",)
    assert [r.path for r in audit.question_references] == ["docs/notes.md"]
    assert [r.path for r in audit.hypothesis_references] == [
        "research/notes/RESEARCH_CATALOG.json"
    ]


def test_underscore_endpoint_labels_preserve_complete_registry_ids(
    tmp_path: Path,
) -> None:
    registry_dir = tmp_path / "research" / "registry"
    _write(
        registry_dir / "questions.yaml",
        "- id: RQ-TEST-001\n  domain: Test\n  question: Registered?\n  relevance: test\n  hypotheses: [H-TEST-001-A]\n  status: open\n",
    )
    _write(
        registry_dir / "hypotheses.yaml",
        "- id: H-TEST-001-A\n  research_question: RQ-TEST-001\n  hypothesis: Registered hypothesis\n",
    )
    _write(
        tmp_path / "research" / "protocols" / "fixture.json",
        '{"endpoints": ["H-TEST-001-A_local_replay", "RQ-TEST-001_scope", "H-MISSING-001_unregistered"]}',
    )
    audit = audit_research_catalog(tmp_path)
    assert audit.missing_questions == ()
    assert audit.missing_hypotheses == ("H-MISSING-001",)
    assert {r.identifier for r in audit.hypothesis_references} == {
        "H-TEST-001-A",
        "H-MISSING-001",
    }


def test_catalog_distinguishes_archived_node_ids_and_real_references(
    tmp_path: Path,
) -> None:
    registry_dir = tmp_path / "research" / "registry"
    _write(registry_dir / "questions.yaml", "[]\n")
    _write(registry_dir / "hypotheses.yaml", "[]\n")
    log = tmp_path / "research/reports/archive-test-collection.txt"
    _write(
        log,
        "tests/test_scope.py::test_pair[RQ-MISSING-001"
        "-H-MISSING-001]\n\n1 test collected in 0.1s\n",
    )
    assert audit_research_catalog(tmp_path).clean
    _write(log, log.read_text() + "RQ-MISSING-001\n")
    assert not audit_research_catalog(tmp_path).clean


def test_catalog_resolves_local_path_and_explicit_hypothesis_family(
    tmp_path: Path,
) -> None:
    registry_dir = tmp_path / "research" / "registry"
    _write(
        registry_dir / "questions.yaml",
        "- id: RQ-TEST-001\n  domain: Test\n  question: Registered?\n  relevance: test\n  hypotheses: [H-TEST-001-A, H-"
        "TEST-001-B]\n  status: open\n",
    )
    _write(
        registry_dir / "hypotheses.yaml",
        "- id: H-TEST-001-A\n  research_question: RQ-TEST-001\n  hypothesis: A\n- id: H-"
        "TEST-001-B\n  research_question: RQ-TEST-001\n  hypothesis: B\n",
    )
    doc = tmp_path / "research/reports/note.md"
    _write(doc.parent / "RQ-MISSING-001.json", "{}")
    _write(doc, "[Original](RQ-MISSING-001.json) H-" "TEST-001 A/B\n")
    audit = audit_research_catalog(tmp_path)
    assert audit.clean
    _write(doc, "[RQ-MISSING-001](RQ-MISSING-001.json) H-" "TEST-001 A/C\n")
    audit = audit_research_catalog(tmp_path)
    assert audit.missing_questions == ("RQ-MISSING-001",)
    assert audit.missing_hypotheses == ("H-" "TEST-001",)


def test_git_catalog_excludes_only_ignored_untracked_archives(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    registry_dir = tmp_path / "research" / "registry"
    _write(registry_dir / "questions.yaml", "[]\n")
    _write(registry_dir / "hypotheses.yaml", "[]\n")
    _write(tmp_path / ".gitignore", "artifacts/\n")
    _write(tmp_path / "artifacts" / "local-copy.md", "RQ-" "IGNORED-001")
    tracked = tmp_path / "artifacts" / "tracked.md"
    _write(tracked, "H-" "TRACKED-001")
    subprocess.run(
        ["git", "-C", str(tmp_path), "add", "-f", "artifacts/tracked.md"],
        check=True,
    )
    _write(tmp_path / "docs" / "new-source.md", "RQ-" "UNTRACKED-001")
    audit = audit_research_catalog(tmp_path)
    assert audit.missing_questions == ("RQ-" "UNTRACKED-001",)
    assert audit.missing_hypotheses == ("H-" "TRACKED-001",)
