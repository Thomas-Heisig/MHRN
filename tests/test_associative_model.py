"""Small engineering fixtures only; no scientific campaign or evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from scripts.associative_model import main
from src.research import associative_model as assoc
from src.research.associative_model import NativeAssociativeModel, encode_mask


@pytest.mark.parametrize("mask", [[-1], [192], [1, 1], [True], [4.1]])
def test_encoder_rejects_invalid_input(mask: list[int]) -> None:
    with pytest.raises(ValueError):
        encode_mask(mask)


def test_encoder_canonical_sparse_input() -> None:
    assert encode_mask([191, 7, 0]) == (0, 7, 191)
    assert encode_mask([]) == ()
    with pytest.raises(ValueError):
        encode_mask([], allow_empty=False)


def test_native_learning_and_explicit_controls() -> None:
    model = NativeAssociativeModel(class_to_output=(2, 0, 3, 1))
    original = model.state.weights
    for condition in ("off", "sham"):
        receipt = model.train(range(48), 0, condition=condition)
        assert not receipt.changed_weights and not receipt.reward_weight_updates
        assert model.state.weights == original
    receipt = model.train(range(48), 0)
    assert receipt.teacher_output == 2 and receipt.steps == 6
    assert receipt.reward_weight_updates > 0 and receipt.changed_weights > 0
    assert receipt.before_sha256 != receipt.after_sha256
    assert model.state.weights != original
    assert model.state.training_episodes_since_creation == 3
    assert model.inspect()["scientific_evidence"] is False
    # The following is not a classification/accuracy assertion.
    before = model.state
    probe = model.predict(range(36))
    assert probe.steps == 6
    assert model.state == before


def test_native_probe_is_not_a_teaching_episode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("Probe instantiated a LearningEngine")

    model = NativeAssociativeModel()
    monkeypatch.setattr(assoc, "LearningEngine", forbidden)
    original = model.state
    probe = model.predict([])
    assert probe.status == "silent" and probe.predicted_class is None
    assert model.state == original


def test_prediction_abstains_for_multiple_or_silent() -> None:
    # Deterministic outputs supplied here test only the decision boundary.
    mapping = (2, 0, 3, 1)
    repeated = assoc._prediction(((), (2,), (), (2,), (), ()), mapping, "a" * 64)
    assert repeated.status == "unique" and repeated.predicted_class == 0
    multiple = assoc._prediction(((), (2,), (1,), (), (), ()), mapping, "a" * 64)
    assert multiple.status == "multiple" and multiple.predicted_output is None
    assert multiple.predicted_class is None and multiple.output_indices == (1, 2)
    silent = assoc._prediction(((), (), (), (), (), ()), mapping, "a" * 64)
    assert silent.status == "silent" and silent.predicted_output is None
    with pytest.raises(NotImplementedError):
        NativeAssociativeModel(competition="inhibitory")


def test_exact_checkpoint_roundtrip_and_weight_carry(tmp_path: Path) -> None:
    model = NativeAssociativeModel(seed=840005)
    model.train(range(48), 1)
    artifact = tmp_path / "checkpoint.json"
    assert model.save(artifact) == hashlib.sha256(artifact.read_bytes()).hexdigest()
    clone = NativeAssociativeModel.load(artifact)
    assert clone.state == model.state
    assert clone.predict(range(36)) == model.predict(range(36))
    assert clone.train(range(48), 1) == model.train(range(48), 1)
    assert clone.state == model.state
    with pytest.raises(FileExistsError):
        model.save(artifact)


def test_corrupt_and_wrong_source_checkpoint_rejected(tmp_path: Path) -> None:
    model = NativeAssociativeModel()
    artifact = tmp_path / "checkpoint.json"
    model.save(artifact)
    envelope = json.loads(artifact.read_text())
    envelope["payload"]["state"]["weights"][0] = 0.9
    artifact.write_text(json.dumps(envelope))
    with pytest.raises(ValueError, match="payload checksum"):
        NativeAssociativeModel.load(artifact)
    envelope["payload"]["source_sha256"] = "0" * 64
    envelope["payload_sha256"] = assoc.json_digest(envelope["payload"])
    artifact.write_text(json.dumps(envelope))
    with pytest.raises(ValueError, match="source identity"):
        NativeAssociativeModel.load(artifact)


def test_legacy_import_checks_source_and_artifact_before_import(tmp_path: Path) -> None:
    """Synthetic schema fixture, not an actual operator model or V84 result."""
    source_lock = {
        file.relative_to(assoc.ROOT)
        .as_posix(): hashlib.sha256(file.read_bytes())
        .hexdigest()
        for subdir in ("src/core", "src/learning")
        for file in (assoc.ROOT / subdir).rglob("*.py")
    }
    source_lock[assoc.CONFIG_PATH] = assoc.CONFIG_SHA256
    lock_file = tmp_path / "source-lock.json"
    lock_file.write_bytes(assoc.json_bytes(source_lock))
    weights = [0.05] * 768
    weights[1] = 0.1
    export = {
        "schema_version": 1,
        "model_type": assoc.MODEL_TYPE,
        "model_id": "engineering-fixture",
        "source_commit": assoc.V84_SOURCE_COMMIT,
        "source_lock_sha256": assoc.json_digest(source_lock),
        "config_sha256": assoc.CONFIG_SHA256,
        "protocol_sha256": assoc.V84_PROTOCOL_SHA256,
        "training_seed": 840001,
        "shared_active_inputs": 0,
        "dimensions": list(assoc.DIMENSIONS),
        "input_count": 192,
        "output_count": 4,
        "weight_layout": assoc.WEIGHT_LAYOUT,
        "weights": weights,
        "weights_sha256": assoc.json_digest(weights),
        "initial_weight": 0.05,
        "weight_min": 0,
        "weight_max": 1,
        "delay_ticks": 1,
        "input_pulse_current": 100,
        "input_pulse_tick": 0,
        "probe_ticks": 6,
        "teacher_tick_for_training_only": 5,
        "class_to_output": [2, 0, 3, 1],
        "training_patterns": [list(range(g * 48, (g + 1) * 48)) for g in range(4)],
        "training_presentations_per_class": 24,
    }
    artifact = tmp_path / "operator-model.json"
    artifact.write_bytes(assoc.json_bytes(export))
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    imported = NativeAssociativeModel.import_v84(
        artifact, lock_file, artifact_sha256=digest
    )
    assert imported.state.weights == tuple(weights)
    assert imported.state.class_to_output == (2, 0, 3, 1)
    assert imported.state.training_episodes_since_creation == 0
    assert imported.inspect()["scientific_evidence"] is False
    with pytest.raises(ValueError, match="artifact checksum"):
        NativeAssociativeModel.import_v84(artifact, lock_file, artifact_sha256="0" * 64)
    source_lock["src/core/network.py"] = "0" * 64
    lock_file.write_bytes(assoc.json_bytes(source_lock))
    export["source_lock_sha256"] = assoc.json_digest(source_lock)
    artifact.write_bytes(assoc.json_bytes(export))
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="source-lock mismatch"):
        NativeAssociativeModel.import_v84(artifact, lock_file, artifact_sha256=digest)


def test_cli_flow(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    initial = tmp_path / "new.json"
    taught = tmp_path / "taught.json"
    assert main(["new", "--output", str(initial)]) == 0
    assert json.loads(capsys.readouterr().out)["model"]["weight_count"] == 768
    args = ",".join(str(i) for i in range(48))
    assert (
        main(
            [
                "train",
                "--model",
                str(initial),
                "--input-indices",
                args,
                "--teacher-class",
                "3",
                "--output",
                str(taught),
            ]
        )
        == 0
    )
    assert (
        json.loads(capsys.readouterr().out)["training_receipt"]["changed_weights"] > 0
    )
    assert main(["predict", "--model", str(taught), "--input-indices", ""]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "silent"
    assert main(["inspect", "--model", str(taught)]) == 0
    assert json.loads(capsys.readouterr().out)["scientific_evidence"] is False
