"""Build a reviewed, data-empty source template from immutable Git objects.

No checkout files, Git history, local state, experiment results, or approved
scientific claims are copied. The review manifest is an independent, explicit
per-blob allowlist; it is not generated as an approval by this tool.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import subprocess
import tomllib
import unicodedata
from pathlib import Path, PurePosixPath
from typing import Any, cast

import yaml


class CleanExportError(ValueError):
    """The release export cannot be justified as a clean template."""


FULL_COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
ROOT_FILES = {
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "AUTHORS.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "package.json",
    "package-lock.json",
    "playwright.config.js",
    "start.cmd",
    "start.ps1",
    "stop.cmd",
    "stop.ps1",
    "Dockerfile",
    ".gitignore",
    ".github/dependabot.yml",
}
MANDATORY = {
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "pyproject.toml",
    "requirements.txt",
    ".github/dependabot.yml",
    "releases/current.json",
    "src/dashboard/server.py",
    "src/research/registry.py",
    "src/research/protocol_registry.py",
    "research/registry/questions.yaml",
    "research/registry/hypotheses.yaml",
    "research/registry/claims.yaml",
    "research/registry/methods.yaml",
    "research/registry/sources.yaml",
    "scripts/security/pillow_backport/install_guard.py",
    "scripts/security/pillow_backport/calibrate.py",
    "scripts/security/pillow_backport/public-distribution.json",
    "scripts/security/pillow_backport/upstream-f1d7ae175.patch.b64",
    "scripts/security/pillow_backport/README.md",
}
EMPTY_DIRS = (
    "artifacts",
    "artifacts/runs",
    "artifacts/snapshots",
    "research/experiments",
    "research/registry/evidence",
    "research/generated",
    "research/reviews",
    "research/workflows",
    "research/reports",
    "research/external_review",
)
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 128 * 1024 * 1024
DANGEROUS_SUFFIXES = {
    ".b5d",
    ".ckpt",
    ".pkl",
    ".pickle",
    ".pt",
    ".pth",
    ".npy",
    ".npz",
    ".safetensors",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".pem",
    ".key",
    ".pfx",
    ".p12",
    ".zip",
    ".tar",
    ".gz",
    ".whl",
}
# The exact prospective V2 definition suffix is allowed, not arbitrary
# numeric/hyphenated research reports or historical response collections.
REGISTRY = re.compile(
    r"research/registry/(questions|hypotheses)(?:\.(?:[a-z_]+|eval003-precision-v2|design-20270102))?\.yaml"
)
SOURCE_REGISTRY = re.compile(r"research/registry/sources(?:\.[a-z_]+)?\.yaml")


def _git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise CleanExportError("Git object lookup failed; no export was authorized.")
    return result.stdout


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def action_for(path: str) -> str | None:
    """Return possible eligibility, not permission to copy a file."""
    parts = PurePosixPath(path).parts
    if (
        not parts
        or path != PurePosixPath(path).as_posix()
        or path.startswith("/")
        or "\\" in path
        or any(p in {".", ".."} or ":" in p for p in parts)
        or any(
            p.casefold().startswith((".env", ".git", "credentials", "secrets"))
            for p in parts
        )
        and path not in {".gitignore", ".github/dependabot.yml"}
        or any(ord(c) < 32 for c in path)
        or any(
            p != p.rstrip(" .")
            or p.split(".")[0].upper()
            in {
                "CON",
                "PRN",
                "AUX",
                "NUL",
                *(f"COM{i}" for i in range(1, 10)),
                *(f"LPT{i}" for i in range(1, 10)),
            }
            for p in parts
        )
        or PurePosixPath(path).suffix.casefold() in DANGEROUS_SUFFIXES
    ):
        return None
    if path.startswith(
        (
            "research/preregistrations/authorizations/",
            "research/preregistrations/frozen/",
            "research/protocols/authorizations/",
        )
    ) or (
        path.startswith(("research/preregistrations/", "research/protocols/"))
        and any(
            token in PurePosixPath(path).stem.casefold()
            for token in (
                "execution_log",
                "execution_receipt",
                "result",
                "review_receipt",
            )
        )
    ):
        return None
    if path.startswith("research/preregistrations/") and path.endswith(".freeze.json"):
        return None
    if path.startswith("research/preregistrations/") and path.endswith(".json"):
        return "reset_preregistration"
    if path == "releases/current.json":
        return "reset_release_identity"
    if path == "src/dashboard/static/scientific-progress.json":
        return "reset_scientific_progress"
    if path == "research/registry/claims.yaml" or REGISTRY.fullmatch(path):
        return "reset_registry"
    if path in ROOT_FILES or SOURCE_REGISTRY.fullmatch(path):
        return "copy"
    if path in {
        "research/registry/methods.yaml",
        "research/registry/directions.yaml",
        "research/registry/directions.lock.json",
        "research/registry/catalog_audit_allow_list.yaml",
    }:
        return "copy"
    if parts[0] in {
        "src",
        "mhrn_playground",
        "review_portal",
        "configs",
        "deploy",
        "scripts",
        "tests",
        "docs",
        "reference",
    }:
        if any(
            p.casefold()
            in {
                "archive",
                "archives",
                "results",
                "reports",
                "generated",
                "snapshots",
                "runs",
            }
            for p in parts[1:]
        ):
            return None
        return "copy"
    if (
        len(parts) >= 3
        and parts[0] == "research"
        and parts[1]
        in {
            "schemas",
            "protocols",
            "preregistrations",
            "specifications",
            "ethics",
            "literature",
        }
    ):
        return "copy"
    return None


def _entries(repo: Path, commit: str) -> dict[str, tuple[str, str]]:
    if not FULL_COMMIT.fullmatch(commit):
        raise CleanExportError("Use the full immutable 40-character release commit.")
    if (
        _git(repo, "rev-parse", "--verify", f"{commit}^{{commit}}").decode().strip()
        != commit
    ):
        raise CleanExportError("Commit identity did not verify.")
    result: dict[str, tuple[str, str]] = {}
    seen: set[str] = set()
    for entry in _git(repo, "ls-tree", "-r", "-z", commit).split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        path = raw_path.decode("utf-8", errors="strict")
        if action_for(path) is None:
            continue
        if mode not in {"100644", "100755"} or kind != "blob":
            raise CleanExportError("Eligible tree contains a non-regular file.")
        normalized = unicodedata.normalize("NFC", path).casefold()
        if normalized in seen:
            raise CleanExportError("Case-insensitive path collision.")
        seen.add(normalized)
        result[path] = (mode, oid)
    return result


def _blob(repo: Path, oid: str) -> bytes:
    if int(_git(repo, "cat-file", "-s", oid)) > MAX_FILE_BYTES:
        raise CleanExportError("File exceeds the reviewed source-size bound.")
    return _git(repo, "cat-file", "blob", oid)


def inventory(repo: Path, commit: str) -> dict[str, Any]:
    """Inventory eligible paths; no entries are automatically approved."""
    return {
        "schema_version": 1,
        "edition": "clean",
        "source_commit": commit,
        "release_review_reference": "",
        "reviewed": False,
        "entries": [
            {
                "path": path,
                "git_blob": oid,
                "action": action_for(path),
                "sha256": _digest(_blob(repo, oid)),
                "approved": False,
            }
            for path, (_, oid) in sorted(_entries(repo, commit).items())
        ],
    }


def reset_registry(path: str, data: bytes) -> bytes:
    """Retain registered definitions; strip inherited evaluation fields only."""
    rows = yaml.safe_load(data)
    if not isinstance(rows, list):
        raise CleanExportError(f"Unknown registry structure: {path}")
    common = {"id", "status", "evidence", "created", "updated"}
    fields = {
        "questions": common
        | {
            "domain",
            "question",
            "relevance",
            "literature",
            "hypotheses",
            "answer",
            "registry_status",
            "experiment_status",
            "evidence_status",
        },
        "hypotheses": common | {"research_question", "hypothesis"},
        "claims": common
        | {
            "claim",
            "research_question",
            "hypothesis",
            "experiments",
            "sources",
            "confidence",
            "required_evidence",
            "minimum_runs",
        },
    }
    kind = PurePosixPath(path).name.split(".")[0]
    for raw_row in cast(list[object], rows):
        if not isinstance(raw_row, dict):
            raise CleanExportError(f"Unknown registry row structure: {path}")
        row = cast(dict[str, Any], raw_row)
        if set(row) - fields[kind] or "id" not in row:
            raise CleanExportError(f"Unknown registry fields: {path}")
        row["evidence"] = []
        if kind == "questions":
            # Preserve governance deprecation/supersession: these are not results.
            row["status"] = (
                "superseded" if row.get("status") == "superseded" else "open"
            )
            row["answer"] = {"current": None, "confidence": "none", "limitations": None}
            if "experiment_status" in row:
                row["experiment_status"] = "not_started"
            if "evidence_status" in row:
                row["evidence_status"] = "none"
        else:
            row["status"] = "untested"
            if kind == "claims":
                row["experiments"] = []
                row["confidence"] = "none"
    return yaml.safe_dump(rows, allow_unicode=True, sort_keys=False).encode("utf-8")


def reset_preregistration(path: str, data: bytes) -> bytes:
    """Retain design; remove historical per-run authority, evaluation and freeze receipts."""
    raw: object = json.loads(data)
    if not isinstance(raw, dict):
        raise CleanExportError(f"Unknown preregistration structure: {path}")
    record = cast(dict[str, Any], raw)
    original = copy.deepcopy(record)
    changed = False
    # Historical top-level authorizations/receipts are bound to an old source or
    # run. They are never authority for a new independent installation.
    historical = {
        "authorization_scope",
        "authorization_basis",
        "execution_authorization",
        "prefreeze_review_record",
        "freeze_authorization",
        "predecessor_result_status",
    }
    for key in historical:
        if key in record:
            record.pop(key)
            changed = True

    def reset(value: object) -> None:
        nonlocal changed
        if isinstance(value, dict):
            fields = cast(dict[str, Any], value)
            for key, child in list(fields.items()):
                if key in {
                    "execution_authorized",
                    "plan_owner_approved",
                    "scientific_evidence",
                    "automatic_evidence_promotion",
                }:
                    if not isinstance(child, bool):
                        raise CleanExportError(f"Unknown authority field {key}: {path}")
                    if child:
                        fields[key] = False
                        changed = True
                elif key == "execution" and isinstance(child, dict):
                    execution = cast(dict[str, Any], child)
                    if "authorized" in execution:
                        if not isinstance(execution["authorized"], bool):
                            raise CleanExportError(
                                f"Unknown execution authority: {path}"
                            )
                        if execution["authorized"]:
                            execution["authorized"] = False
                            changed = True
                    reset(execution)
                else:
                    reset(child)
        elif isinstance(value, list):
            for child in cast(list[object], value):
                reset(child)

    reset(record)

    def verify_design(
        before: object, after: object, path_parts: tuple[str, ...] = ()
    ) -> None:
        # A separate invariant checks every changed path: no hypothesis, seed,
        # condition, metric, threshold, stop rule, or other design field can
        # disappear or change through this transformation.
        if isinstance(before, dict) and isinstance(after, dict):
            old, new = cast(dict[str, object], before), cast(dict[str, object], after)
            if set(new) - set(old):
                raise CleanExportError(
                    "Preregistration transformation added unexpected fields."
                )
            for key, old_value in old.items():
                if key not in new:
                    if path_parts or key not in historical:
                        raise CleanExportError(
                            "Preregistration transformation removed a design field."
                        )
                    continue
                verify_design(old_value, new[key], (*path_parts, key))
        elif isinstance(before, list) and isinstance(after, list):
            old_list, new_list = cast(list[object], before), cast(list[object], after)
            if len(old_list) != len(new_list):
                raise CleanExportError(
                    "Preregistration transformation changed design list length."
                )
            for index, (old_value, new_value) in enumerate(
                zip(old_list, new_list, strict=True)
            ):
                verify_design(old_value, new_value, (*path_parts, str(index)))
        elif before != after:
            authority = path_parts[-1] in {
                "execution_authorized",
                "plan_owner_approved",
                "scientific_evidence",
                "automatic_evidence_promotion",
            } or path_parts[-2:] == ("execution", "authorized")
            if not authority or before is not True or after is not False:
                raise CleanExportError(
                    "Preregistration transformation changed a design value."
                )

    verify_design(original, record)
    if not changed:
        return data
    return (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode()


def reset_scientific_progress(data: bytes) -> bytes:
    """Retain the public stage/rubric definition, not the precomputed assessments."""
    raw: object = json.loads(data)
    if not isinstance(raw, dict):
        raise CleanExportError("Malformed scientific progress source.")
    original = cast(dict[str, Any], raw)
    labels = {
        "research_question": "Forschungsfrage und Hypothese",
        "protocol": "Präregistriertes Protokoll",
        "data": "Messdaten (DATA)",
        "reviewed_evidence": "Begutachtete Evidenz (EVID)",
        "independent_replication": "Unabhängige Replikation",
        "attribution": "Quellen und Attribution",
    }
    raw_stages: object = original.get("stages")
    weights: object = original.get("weights")
    status_scale: object = original.get("status_scale")
    if (
        original.get("schema_version") != 1
        or not isinstance(raw_stages, list)
        or not isinstance(weights, dict)
        or set(cast(dict[str, object], weights)) != set(labels)
        or not isinstance(status_scale, dict)
        or status_scale != {"met": 1, "partial": 0.5, "open": 0, "not_applicable": None}
    ):
        raise CleanExportError("Scientific scoring schema changed; review required.")
    stages: list[dict[str, Any]] = []
    for index, value in enumerate(cast(list[object], raw_stages)):
        if not isinstance(value, dict):
            raise CleanExportError("Malformed scientific stage.")
        stage = cast(dict[str, Any], value)
        if stage.get("stage") != index or not isinstance(stage.get("name"), str):
            raise CleanExportError("Stage identities changed or unordered.")
        raw_criteria: object = stage.get("criteria")
        if not isinstance(raw_criteria, list):
            raise CleanExportError("Stage criteria missing.")
        criterion_ids: list[str] = []
        for value in cast(list[object], raw_criteria):
            if not isinstance(value, dict):
                raise CleanExportError("Malformed scientific criterion.")
            identifier = cast(dict[str, object], value).get("id")
            if not isinstance(identifier, str) or identifier not in labels:
                raise CleanExportError("Scientific criterion changed.")
            criterion_ids.append(identifier)
        if len(criterion_ids) != len(labels) or set(criterion_ids) != set(labels):
            raise CleanExportError("Scientific rubric changed.")
        stages.append(
            {
                "stage": index,
                "name": stage["name"],
                "score": None,
                "status": "unassessed",
                "claim_boundary": "In dieser unabhängigen Installation noch nicht bewertet.",
                "criteria": [
                    {
                        "id": name,
                        "status": "unassessed",
                        "label": labels[name],
                        "sources": [],
                    }
                    for name in criterion_ids
                ],
                "next_scientific_steps": [
                    "Neue lokale Fragestellung, Präregistrierung und unabhängige Prüfung vorbereiten."
                ],
            }
        )
    if len(stages) != 11:
        raise CleanExportError("Expected eleven scientific development stages.")
    return (
        json.dumps(
            {
                "schema_version": 1,
                "edition": "clean",
                "title": "MHRN wissenschaftliche Reife — nicht bewertet",
                "scope_note": "Keine übernommenen wissenschaftlichen Ergebnisse, Bewertungen oder Nachweise. Die Stufen und Gewichte sind die unveränderte Bewertungsmethode.",
                "integrity_note": "Neue lokale Prüfung erforderlich; keine geerbte Evidenz oder Freigabe.",
                "status_scale": status_scale,
                "weights": weights,
                "stages": stages,
                "calculation_method": original["calculation_method"],
                "method_document": original["method_document"],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    ).encode()


def reset_release_identity(data: bytes, commit: str) -> bytes:
    """Preserve version + existing bounded dependency distribution, not results."""
    raw = json.loads(data)
    if not isinstance(raw, dict):
        raise CleanExportError("Malformed source release metadata.")
    record = cast(dict[str, Any], raw)
    version, pep440 = record.get("version"), record.get("pep440")
    scope = record.get("release_distribution")
    if (
        not isinstance(version, str)
        or not re.fullmatch(r"[0-9][0-9A-Za-z.+-]*", version)
        or not isinstance(pep440, str)
        or not re.fullmatch(r"[0-9][0-9A-Za-z.+-]*", pep440)
        or scope
        != {
            "profile": "scoped_source_native_installer",
            "supported_platforms": [
                "linux-x86_64-cpython313-native",
                "windows-amd64-cpython313-native",
            ],
            "global_release_authorized": False,
            "public_package_upload": False,
            "pillow_lock": "Pillow==13.0.0+mhrn.cve2026137940.1",
        }
    ):
        raise CleanExportError("Release dependency scope changed; new review required.")
    return (
        json.dumps(
            {
                "schema_version": 1,
                "edition": "clean",
                "version": version,
                "pep440": pep440,
                "commit": commit,
                "title": "MHRN Clean edition",
                "status": "unassessed_local_instance",
                "gate": "unknown",
                "release_distribution": scope,
                "note": "This independent installation inherits no scientific results or local verification.",
            },
            indent=2,
        )
        + "\n"
    ).encode()


def export(
    repo: Path, commit: str, manifest: dict[str, Any], output: Path
) -> dict[str, Any]:
    """Validate all approved input bytes before creating a new output directory."""
    if (
        manifest.get("schema_version") != 1
        or manifest.get("edition") != "clean"
        or manifest.get("source_commit") != commit
        or manifest.get("reviewed") is not True
        or not isinstance(manifest.get("release_review_reference"), str)
        or not manifest["release_review_reference"].strip()
        or not isinstance(manifest.get("entries"), list)
    ):
        raise CleanExportError("Explicit release/allowlist review is required.")
    entries = _entries(repo, commit)
    # Destination must be outside any source checkout, and not previously exist.
    if output.is_symlink():
        raise CleanExportError("Output must not be a symbolic link.")
    output = output.resolve()
    repo = repo.resolve()
    if output == repo or repo in output.parents or output.exists():
        raise CleanExportError(
            "Choose a new output directory outside the source checkout."
        )
    used: set[str] = set()
    approved: dict[str, tuple[str, bytes, str]] = {}
    total = 0
    for raw_row in cast(list[object], manifest["entries"]):
        if not isinstance(raw_row, dict):
            raise CleanExportError("Unknown manifest entry structure.")
        row = cast(dict[str, Any], raw_row)
        if set(row) != {
            "path",
            "git_blob",
            "action",
            "sha256",
            "approved",
        }:
            raise CleanExportError("Unknown manifest entry structure.")
        path = row["path"]
        if not isinstance(path, str) or path in used or path not in entries:
            raise CleanExportError("Unknown, excluded or duplicated manifest path.")
        used.add(path)
        if row["approved"] is not True:
            if row["approved"] is False:
                continue
            raise CleanExportError("Approval must be an explicit Boolean.")
        mode, oid = entries[path]
        if (
            row["git_blob"] != oid
            or row["action"] != action_for(path)
            or not isinstance(row["sha256"], str)
            or not SHA256.fullmatch(row["sha256"])
        ):
            raise CleanExportError(
                "Reviewed Git blob, action or SHA-256 does not match."
            )
        data = _blob(repo, oid)
        if _digest(data) != row["sha256"]:
            raise CleanExportError("Source byte hash mismatch.")
        if row["action"] == "reset_registry":
            data = reset_registry(path, data)
        elif row["action"] == "reset_preregistration":
            data = reset_preregistration(path, data)
        elif row["action"] == "reset_scientific_progress":
            data = reset_scientific_progress(data)
        elif row["action"] == "reset_release_identity":
            data = reset_release_identity(data, commit)
        total += len(data)
        if total > MAX_TOTAL_BYTES:
            raise CleanExportError("Reviewed output exceeds source-size bound.")
        approved[path] = (mode, data, row["sha256"])
    # These are runtime dependencies, not implicit approvals. If an item is not
    # safely exportable a reviewer must resolve it, never silently omit it.
    required = MANDATORY | {
        path
        for path in entries
        if path.startswith(
            (
                "src/",
                "mhrn_playground/",
                "research/schemas/",
                "scripts/security/pillow_backport/",
            )
        )
        or (
            path.startswith(("research/protocols/", "research/preregistrations/"))
            and PurePosixPath(path).suffix in {".json", ".yaml", ".yml"}
        )
        or action_for(path) == "reset_registry"
        or SOURCE_REGISTRY.fullmatch(path)
    }
    missing = required - approved.keys()
    if missing:
        raise CleanExportError(
            "Required reviewed source missing: " + ", ".join(sorted(missing)[:10])
        )
    project = tomllib.loads(approved["pyproject.toml"][1].decode("utf-8"))["project"]
    release = json.loads(approved["releases/current.json"][1])
    if project.get("version") != release["pep440"]:
        raise CleanExportError("Release version and package version differ.")
    # No delete/overwrite. Completion marker is written last; a failed write
    # leaves an incomplete *new* directory, never a partial eligible release.
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    for path in EMPTY_DIRS:
        (output / path).mkdir(parents=True, exist_ok=True)
    with (output / "README.md").open("x", encoding="utf-8") as file:
        file.write(
            "# MHRN — Clean edition\n\n"
            f"Source commit: `{commit}`\n\n"
            "This is an empty source installation. No inherited local results, evidence, models, reviews, or gate receipts. "
            "Scientific claims remain unassessed in this instance. Verify the supported native Pillow profile before installation; "
            "see scripts/security/pillow_backport/README.md. Create new work in this isolated installation; do not copy credentials "
            "or a Research edition state directory. See CLEAN_TEMPLATE.json for file provenance. "
            "The maintained Research edition and its history are separate and unchanged.\n"
        )
    file_receipts: list[dict[str, str]] = []
    for path, (mode, data, source_hash) in sorted(approved.items()):
        destination = output / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as file:
            file.write(data)
        destination.chmod(0o755 if mode == "100755" else 0o644)
        file_receipts.append(
            {
                "path": path,
                "source_sha256": source_hash,
                "output_sha256": _digest(data),
                "transformation": str(action_for(path)),
            }
        )
    receipt: dict[str, Any] = {
        "schema_version": 1,
        "edition": "clean",
        "source_commit": commit,
        "version": release["version"],
        "release_review_reference": manifest["release_review_reference"],
        "scientific_status": "unassessed_local_instance",
        "preregistration_status": "new_review_and_local_source_freeze_required",
        "gate_status": "not_inherited_requires_local_verification",
        "data": "none_inherited",
        "files": file_receipts,
        "warning": "Not a scientific result, local gate receipt, or release authorization. Native dependency and startup validation still required.",
    }
    with (output / "CLEAN_TEMPLATE.json").open("x", encoding="utf-8") as file:
        json.dump(receipt, file, indent=2, ensure_ascii=False)
        file.write("\n")
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--commit", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--inventory", action="store_true")
    options = parser.parse_args()
    try:
        if options.inventory:
            if options.output is not None:
                raise CleanExportError("Inventory cannot produce an export.")
            with options.manifest.open("x", encoding="utf-8") as file:
                json.dump(inventory(options.repo, options.commit), file, indent=2)
                file.write("\n")
        else:
            if options.output is None:
                raise CleanExportError("Specify a new output directory.")
            result = export(
                options.repo,
                options.commit,
                json.loads(options.manifest.read_text(encoding="utf-8")),
                options.output,
            )
            print(
                f"Reviewed clean source export: {len(result['files'])} files. Runtime/release validation pending."
            )
    except (CleanExportError, OSError, UnicodeError, yaml.YAMLError) as exc:
        parser.exit(1, f"Clean export refused: {exc}\n")


if __name__ == "__main__":
    main()
