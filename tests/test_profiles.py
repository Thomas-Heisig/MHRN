from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import pytest

from src.profiles import (
    ProfileError,
    ProfileService,
    ProfileValidationError,
)
from src.version import MHRN_VERSION


def test_create_digest_revision_lineage_and_snapshot_binding(tmp_path: Path) -> None:
    service = ProfileService(tmp_path / "profiles")
    profile = service.create(name="Wesen Alpha")
    assert service.runtime_version == MHRN_VERSION
    assert profile["runtime"]["runtime_version"] == MHRN_VERSION
    assert profile["provenance"]["runtime_version"] == MHRN_VERSION
    assert profile["profile_id"] == "WESEN-0001"
    assert profile["provenance"]["profile_digest"]
    assert profile["gateway"]["productive_gateway_lock"] is True
    assert profile["provenance"]["autonomous_profile_mutation"]["enabled"] is False

    updated = service.update(
        "WESEN-0001",
        {"name": "Wesen Alpha v2", "resources": {"max_neurons": 5000}},
        reason="test_update",
    )
    assert updated["revision"] == 2
    assert (
        updated["provenance"]["profile_digest"]
        != profile["provenance"]["profile_digest"]
    )
    assert len(updated["provenance"]["history"]) == 1

    clone = service.clone("WESEN-0001", name="Wesen Beta")
    assert clone["profile_id"] == "WESEN-0002"
    assert clone["parent_profile_id"] == "WESEN-0001"
    assert clone["snapshot_binding"] is None

    snapshot = tmp_path / "latest.b5d"
    snapshot.write_bytes(b"snapshot")
    bound = service.save_state("WESEN-0001", snapshot)
    assert bound["snapshot_binding"]["digest"]
    assert service.history("WESEN-0001")["current_revision"] == 3
    loaded = service.load("WESEN-0001", with_state=True)
    assert loaded["mode"] == "profile_with_state"

    service.update("WESEN-0001", {"learning": {"stdp": {"enabled": True}}})
    with pytest.raises(ProfileError, match="compatible snapshot"):
        service.load("WESEN-0001", with_state=True)


def test_profile_load_modes_and_safe_archive_delete(tmp_path: Path) -> None:
    service = ProfileService(tmp_path / "profiles")
    service.create(name="Disposable")
    assert service.load("WESEN-0001")["mode"] == "profile_only"
    with pytest.raises(ProfileError, match="no compatible snapshot"):
        service.load("WESEN-0001", with_state=True)
    archived = service.archive("WESEN-0001")
    assert archived["status"] == "archived"
    with pytest.raises(ProfileError, match="archived"):
        service.load("WESEN-0001")

    service.create(name="With provenance")
    snapshot = tmp_path / "state.b5d"
    snapshot.write_bytes(b"state")
    service.save_state("WESEN-0002", snapshot)
    with pytest.raises(ProfileError, match="provenance"):
        service.delete("WESEN-0002")


def test_profile_state_accepts_only_complete_canonical_restore_binding(
    tmp_path: Path,
) -> None:
    service = ProfileService(tmp_path / "profiles")
    service.create(name="Canonical Restore")
    snapshot = tmp_path / "state.b5d"
    snapshot.write_bytes(b"state")
    journal = tmp_path / "state.b5d.journal"
    journal.write_bytes(b"journal")
    checkpoint = tmp_path / "state.checkpoint.json"
    checkpoint.write_text("{}", encoding="utf-8")
    config = tmp_path / "runtime.json"
    config.write_text("{}", encoding="utf-8")
    recovered = tmp_path / "recovered.b5d"

    bound = service.save_state(
        "WESEN-0001",
        snapshot,
        restore_artifacts={
            "journal_path": journal,
            "checkpoint_path": checkpoint,
            "config_path": config,
            "recovered_path": recovered,
        },
    )
    binding = bound["snapshot_binding"]
    assert binding["kind"] == "canonical_restore"
    assert binding["snapshot_path"] == str(snapshot)
    assert binding["journal_path_digest"]
    assert service.load("WESEN-0001", with_state=True)["runtime_applied"] is False


def test_profile_schema_and_security_boundaries(tmp_path: Path) -> None:
    service = ProfileService(tmp_path / "profiles")
    profile = service.create()
    invalid = json.loads(json.dumps(profile))
    invalid["gateway"]["productive_gateway_lock"] = False
    with pytest.raises(ProfileValidationError):
        service.update("WESEN-0001", {"gateway": invalid["gateway"]})

    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("manifest.json", "{}")
        zipped.writestr("../escape.json", "bad")
    with pytest.raises(ProfileValidationError, match="unsafe"):
        service.import_zip(archive.getvalue(), profile_id="WESEN-0002")


def test_autonomous_profile_mutation_remains_locked_and_rollback_is_explicit(
    tmp_path: Path,
) -> None:
    service = ProfileService(tmp_path / "profiles")
    original = service.create(name="Original")

    tampered = json.loads(json.dumps(original))
    tampered["provenance"]["autonomous_profile_mutation"] = {
        "enabled": True,
        "status": "unlocked",
    }
    with pytest.raises(ProfileValidationError, match="locked"):
        service.create(
            tampered,
            profile_id="WESEN-0002",
            name="Tampered",
        )

    revised = service.update(
        "WESEN-0001",
        {"name": "Operator Revision"},
        reason="operator_test",
    )
    rolled_back = service.rollback("WESEN-0001", 1)
    assert rolled_back["revision"] == revised["revision"] + 1
    assert rolled_back["name"] == "Original"
    assert rolled_back["provenance"]["autonomous_profile_mutation"] == {
        "enabled": False,
        "status": "locked",
    }


def test_profile_export_import_roundtrip(tmp_path: Path) -> None:
    source = ProfileService(tmp_path / "source")
    source.create(name="Exported")
    exported = source.export_zip("WESEN-0001")
    target = ProfileService(tmp_path / "target")
    imported = target.import_zip(exported, profile_id="WESEN-0007")
    assert imported["profile_id"] == "WESEN-0007"
    assert target.get("WESEN-0007")["name"] == "Exported"
