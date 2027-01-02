"""Engineering-only fixtures for the empty edition export."""

from __future__ import annotations

import json
import subprocess

import pytest
import yaml

from scripts.export_clean_template import (
    MANDATORY,
    CleanExportError,
    action_for,
    export,
    inventory,
    reset_preregistration,
    reset_registry,
    reset_scientific_progress,
)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


@pytest.fixture
def source(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "Fixture")
    content = {path: "source only\n" for path in MANDATORY}
    content.update(
        {
            "research/registry/questions.yaml": "- id: RQ-TEST-001\n  domain: fixture\n  question: Can it?\n  relevance: Test\n  evidence: [EVID-PERSONAL]\n  status: answered\n  answer: {current: PRIVATE_RESULT, confidence: high}\n  experiment_status: completed\n  evidence_status: strong\n",
            "research/registry/hypotheses.yaml": "- id: H-TEST-001-A\n  research_question: RQ-TEST-001\n  hypothesis: Fixture\n  status: supported\n  evidence: [EVID-PERSONAL]\n",
            "research/registry/claims.yaml": "- id: CLAIM-FIXTURE\n  claim: Fixture\n  status: supported\n  evidence: [EVID-PERSONAL]\n  experiments: [EXP-PERSONAL]\n  confidence: high\n",
            "research/protocols/fixture.operational.json": "{}",
            "research/preregistrations/fixture.json": json.dumps(
                {
                    "hypothesis": "Fixture",
                    "execution_authorized": True,
                    "authorization_scope": "PRIVATE_RUN",
                    "predecessor_result_status": "PRIVATE_RESULT",
                    "execution": {
                        "authorized": True,
                        "authorization_rule": "Fresh local authorization required",
                    },
                }
            ),
            "research/preregistrations/old.freeze.json": "PRIVATE_RESULT",
            "research/preregistrations/frozen/attestation.json": "PRIVATE_RESULT",
            "research/preregistrations/authorizations/fixture.json": "PRIVATE_SECRET",
            "research/preregistrations/fixture_execution_log.json": "PRIVATE_RESULT",
            "research/registry/evidence/EVID-PERSONAL.json": "PRIVATE_RESULT",
            "research/experiments/EXP-PERSONAL/result.json": "PRIVATE_RESULT",
            "research/generated/review.md": "PRIVATE_RESULT",
            "research/reviews/PRIVATE.json": "PRIVATE_RESULT",
            "research/workflows/EXP-BATCH-PRIVATE.json": "PRIVATE_RESULT",
            "artifacts/model.b5d": "PRIVATE_MODEL",
            "pyproject.toml": '[project]\nversion = "0.6.0a9"\n',
            "releases/current.json": json.dumps(
                {
                    "version": "0.6.0-alpha.9",
                    "pep440": "0.6.0a9",
                    "gate": "PRIVATE_GATE",
                    "release_distribution": {
                        "profile": "scoped_source_native_installer",
                        "supported_platforms": [
                            "linux-x86_64-cpython313-native",
                            "windows-amd64-cpython313-native",
                        ],
                        "global_release_authorized": False,
                        "public_package_upload": False,
                        "pillow_lock": "Pillow==13.0.0+mhrn.cve2026137940.1",
                    },
                }
            ),
            "README.md": "PRIVATE_RESULT",
            "configs/.env": "PRIVATE_SECRET",
            "tests/fixture.py": "# approved fixture",
        }
    )
    for name, value in content.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Synthetic source fixture")
    commit = git(root, "rev-parse", "HEAD")
    (root / "src/dashboard/server.py").write_text("UNCOMMITTED_SECRET")
    return root, commit


def approve(source):
    root, commit = source
    manifest = inventory(root, commit)
    manifest["reviewed"] = True
    manifest["release_review_reference"] = "fixture-review"
    for row in manifest["entries"]:
        row["approved"] = True
    return manifest


def test_empty_export_exact_git_bytes_and_no_inherited_records(source, tmp_path):
    root, commit = source
    output = tmp_path / "clean"
    receipt = export(root, commit, approve(source), output)
    assert receipt["gate_status"].startswith("not_inherited")
    assert (
        receipt["preregistration_status"]
        == "new_review_and_local_source_freeze_required"
    )
    prereg = json.loads((output / "research/preregistrations/fixture.json").read_text())
    assert prereg["execution_authorized"] is False
    assert prereg["execution"]["authorized"] is False
    assert (
        prereg["execution"]["authorization_rule"]
        == "Fresh local authorization required"
    )
    assert "authorization_scope" not in prereg
    assert "predecessor_result_status" not in prereg
    release = json.loads((output / "releases/current.json").read_text())
    assert release["gate"] == "unknown" and release["version"] == "0.6.0-alpha.9"
    assert not release["release_distribution"]["global_release_authorized"]
    assert (output / "src/dashboard/server.py").read_text() == "source only\n"
    assert (root / "src/dashboard/server.py").read_text() == "UNCOMMITTED_SECRET"
    assert (root / "research/experiments/EXP-PERSONAL/result.json").exists()
    assert not list((output / "research/experiments").iterdir())
    assert not list((output / "research/registry/evidence").iterdir())
    assert not list((output / "research/reviews").iterdir())
    assert not list((output / "research/workflows").iterdir())
    assert not (output / ".git").exists()
    for path in output.rglob("*"):
        if path.is_file():
            assert b"PRIVATE_" not in path.read_bytes()
    question = yaml.safe_load(
        (output / "research/registry/questions.yaml").read_text()
    )[0]
    assert question["status"] == "open"
    assert question["experiment_status"] == "not_started"
    assert question["evidence_status"] == "none"
    assert question["answer"]["current"] is None
    assert question["evidence"] == []
    claim = yaml.safe_load((output / "research/registry/claims.yaml").read_text())[0]
    assert claim["status"] == "untested" and claim["experiments"] == []
    assert json.loads((output / "CLEAN_TEMPLATE.json").read_text()) == receipt


@pytest.mark.parametrize(
    "damage", ["unreviewed", "hash", "mandatory", "injected", "wrong_commit"]
)
def test_failed_review_never_creates_output(source, tmp_path, damage):
    root, commit = source
    manifest = approve(source)
    if damage == "unreviewed":
        manifest["reviewed"] = False
    elif damage == "hash":
        manifest["entries"][0]["sha256"] = "0" * 64
    elif damage == "mandatory":
        next(row for row in manifest["entries"] if row["path"] == "LICENSE")[
            "approved"
        ] = False
    elif damage == "injected":
        manifest["entries"].append(
            {
                "path": "research/experiments/EXP-PERSONAL/result.json",
                "git_blob": "0" * 40,
                "sha256": "0" * 64,
                "action": "copy",
                "approved": True,
            }
        )
    elif damage == "wrong_commit":
        manifest["source_commit"] = "0" * 40
    output = tmp_path / "clean"
    with pytest.raises(CleanExportError):
        export(root, commit, manifest, output)
    assert not output.exists()


def test_refuses_existing_destination(source, tmp_path):
    root, commit = source
    output = tmp_path / "existing"
    output.mkdir()
    (output / "private.txt").write_text("existing")
    with pytest.raises(CleanExportError):
        export(root, commit, approve(source), output)
    assert (output / "private.txt").read_text() == "existing"


def test_registry_field_drift_is_not_silently_removed():
    with pytest.raises(CleanExportError):
        reset_registry(
            "research/registry/questions.yaml",
            b"- id: RQ-TEST-002\n  new_private_field: some-data\n",
        )


@pytest.mark.parametrize(
    "path",
    [
        "../x",
        "src/../file",
        "src/.env",
        "src/personal.npz",
        "research/preregistrations/authorizations/a.json",
        "research/preregistrations/a_execution_log.json",
        "research/preregistrations/frozen/old.json",
        "research/preregistrations/old.freeze.json",
        "research/experiments/x.json",
        "research/workflows/EXP-BATCH-PRIVATE.json",
        "artifacts/a.b5d",
        "releases/v0.6.0-alpha.9.json",
    ],
)
def test_denies_non_source_paths(path):
    assert action_for(path) is None


def test_real_source_registry_and_preparation_without_experiment_execution(tmp_path):
    """Use only the exact registered definitions for an engineering API smoke."""
    from pathlib import Path

    from src.dashboard.experiment_workflow import ExperimentWorkflowService
    from src.dashboard.gate_status import GateStatusBuilder
    from src.dashboard.research_source import ResearchSource
    from src.research.protocol_registry import protocol_catalog
    from src.research.registry import ResearchRegistry

    source = Path(__file__).resolve().parents[1] / "research"
    clean = tmp_path / "research"
    for path in source.joinpath("registry").glob("*.yaml"):
        relative = path.relative_to(source)
        name = f"research/{relative.as_posix()}"
        action = action_for(name)
        if action is None:
            continue
        target = clean / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        data = path.read_bytes()
        target.write_bytes(
            reset_registry(name, data) if action == "reset_registry" else data
        )
    for category in ("protocols", "preregistrations", "ethics"):
        for path in source.joinpath(category).rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(source)
            if action_for(f"research/{relative.as_posix()}") is None:
                continue
            target = clean / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            data = path.read_bytes()
            action = action_for(f"research/{relative.as_posix()}")
            target.write_bytes(
                reset_preregistration(f"research/{relative.as_posix()}", data)
                if action == "reset_preregistration"
                else data
            )
    original = ResearchRegistry(source / "registry").load_all()
    empty = ResearchRegistry(clean / "registry").load_all()
    assert set(empty.questions) == set(original.questions)
    assert set(empty.hypotheses) == set(original.hypotheses)
    assert set(empty.claims) == set(original.claims)
    assert all(
        not q.evidence and q.answer.current is None for q in empty.questions.values()
    )
    assert all(
        not h.evidence and h.status == "untested" for h in empty.hypotheses.values()
    )
    assert all(not c.evidence and not c.experiments for c in empty.claims.values())
    assert len(protocol_catalog(clean)) == len(protocol_catalog(source)) > 0
    research = ResearchSource(clean)
    assert research.list_experiments() == []
    assert research.ai_reports() == []
    assert research.generated_reports() == []
    gate = GateStatusBuilder(research_source=research, repo_root=tmp_path).build()
    assert gate["ci_status"]["status"] == "unknown"
    assert gate["release_readiness"]["ready"] is not True
    service = ExperimentWorkflowService(clean)
    selection = service.catalog()
    assert selection["batch_coverage"]["registered_protocols"] == len(
        protocol_catalog(source)
    )
    assert service._batch_authorization()["allowed"] is False
    prepared = service._validate(
        {
            "question_id": "RQ-SNN-001",
            "hypothesis_id": "H-SNN-001-A",
            "title": "Engineering smoke preparation",
            "conditions": "No execution",
            "ticks": 1,
            "protocol": "runtime_ticks_v1",
            "seeds": [1],
        }
    )
    assert prepared.experiment_id.startswith("EXP-")
    assert research.list_experiments() == []


def test_preregistration_scientific_design_exactly_retained():
    fixture = {
        "hypothesis": "test fixed association",
        "conditions": {"control": [0, 1], "treatment": [1, 0]},
        "seed_strategy": {"minimum_independent_seeds": 3, "seeds": [11, 12, 13]},
        "metrics": [{"name": "spikes", "threshold": 0.1}],
        "stop_rules": {"maximum_ticks": 30, "invalid_sample": "exclude"},
        "execution_authorized": True,
        "execution": {"authorized": True, "authorization_rule": "new human review"},
        "scientific_evidence": True,
        "freeze": {
            "immutable_after_first_run": True,
            "human_review_required": True,
            "status": "FROZEN",
        },
        "freeze_authorization": {"allowed": True},
    }
    clean = json.loads(
        reset_preregistration("fixture.json", json.dumps(fixture).encode())
    )
    for field in (
        "hypothesis",
        "conditions",
        "seed_strategy",
        "metrics",
        "stop_rules",
        "freeze",
    ):
        assert clean[field] == fixture[field]
    assert (
        clean["execution"]["authorization_rule"]
        == fixture["execution"]["authorization_rule"]
    )
    assert clean["execution_authorized"] is False
    assert clean["execution"]["authorized"] is False
    assert clean["scientific_evidence"] is False
    assert "freeze_authorization" not in clean


def test_actual_scientific_progress_export_preserves_stage_rubric_only():
    from pathlib import Path

    original = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "src/dashboard/static/scientific-progress.json"
        ).read_text()
    )
    clean = json.loads(reset_scientific_progress(json.dumps(original).encode()))
    assert clean["weights"] == original["weights"]
    assert clean["status_scale"] == original["status_scale"]
    for first, second in zip(original["stages"], clean["stages"], strict=True):
        assert (first["stage"], first["name"]) == (second["stage"], second["name"])
        assert [c["id"] for c in first["criteria"]] == [
            c["id"] for c in second["criteria"]
        ]
        assert second["score"] is None
        assert second["status"] == "unassessed"
        assert all(
            c["status"] == "unassessed" and c["sources"] == []
            for c in second["criteria"]
        )
    assert "EVID-20" not in json.dumps(clean)
    assert "research/experiments/" not in json.dumps(clean)


def test_prospective_precision_design_is_retained_without_inherited_owner_approval():
    from pathlib import Path

    source = Path(__file__).resolve().parents[1]
    path = "research/preregistrations/operational/brian2_precision_diagnostic_v2.json"
    original = json.loads((source / path).read_bytes())
    cleaned = json.loads(reset_preregistration(path, (source / path).read_bytes()))
    assert original["freeze"]["plan_owner_approved"] is True
    assert cleaned["freeze"]["plan_owner_approved"] is False
    original["freeze"]["plan_owner_approved"] = False
    assert (
        cleaned == original
    )  # No scientific design, seed, condition or scope modification.
    for prefix in ("questions", "hypotheses"):
        assert (
            action_for(f"research/registry/{prefix}.eval003-precision-v2.yaml")
            == "reset_registry"
        )
    assert action_for("research/registry/questions.unreviewed-123.yaml") is None


def test_dated_design_registry_keeps_definitions_without_results():
    path = "research/registry/questions.design-20270102.yaml"
    assert action_for(path) == "reset_registry"
    assert (
        action_for("research/registry/questions.design-20270102-private.yaml") is None
    )
    rows = yaml.safe_load(
        reset_registry(
            path,
            b"- id: RQ-TEST-001\n  status: answered\n  answer: {current: PRIVATE_RESULT, confidence: high}\n  evidence: [EVID-PERSONAL]\n",
        )
    )
    assert rows[0]["id"] == "RQ-TEST-001"
    assert rows[0]["answer"]["current"] is None
    assert rows[0]["evidence"] == []
    assert rows[0]["status"] == "open"
