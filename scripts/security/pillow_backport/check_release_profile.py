"""Fail-closed structural contract for a bounded, source-only MHRN release.

This never labels a global wheel or unverified OS ready. The native artifact and
its installed bytes must additionally pass the existing real CI/calibration.
"""

from __future__ import annotations

import argparse
import json
import tomllib
from pathlib import Path

LOCK = "Pillow==13.0.0+mhrn.cve2026137940.1"
PROFILE = "scoped_source_native_installer"
PLATFORMS = ["linux-x86_64-cpython313-native", "windows-amd64-cpython313-native"]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check(root: Path, require_release_metadata: bool = False) -> None:
    directory = root / "scripts/security/pillow_backport"
    marker, patch = (
        directory / "public-distribution.json",
        directory / "upstream-f1d7ae175.patch.b64",
    )
    if not marker.exists() and not patch.exists():
        return  # independently reviewed official-release path is separate
    require(marker.is_file() and patch.is_file(), "Inconsistent temporary patch state")
    state = json.loads(marker.read_text(encoding="utf-8"))
    require(
        state.get("temporary_backport_active") is True
        and state.get("advisory") == "CVE-2026-137940"
        and state.get("temporary_auto_update_disabled") is True
        and state.get("exact_required_distribution") == LOCK
        and state.get("default_resolver_policy")
        == "fail_closed_without_exact_verified_local_wheel"
        and state.get("temporary_release_profile") == PROFILE
        and state.get("verified_runtime_scope") == PLATFORMS
        and state.get("global_release_authorized") is False
        and state.get("public_default_resolver_verified") is False
        and bool(state.get("unverified_public_targets")),
        "No verified bounded distribution profile; global public release not authorized",
    )
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    require(
        [d for d in project["dependencies"] if d.lower().startswith("pillow")]
        == [LOCK],
        "Package dependency can resolve an unverified Pillow",
    )
    requirements = (root / "requirements.txt").read_text(encoding="utf-8").splitlines()
    require(
        [d for d in requirements if d.lower().startswith("pillow")] == [LOCK],
        "Requirements do not pin the exact local version",
    )
    dependabot = (root / ".github/dependabot.yml").read_text(encoding="utf-8")
    require(
        'ignore:\n      - dependency-name: "pillow"' in dependabot,
        "Automatic Pillow update is not frozen",
    )
    if require_release_metadata:
        release = json.loads(
            (root / "releases/current.json").read_text(encoding="utf-8")
        )
        scope = release.get("release_distribution", {})
        require(
            scope.get("profile") == PROFILE
            and scope.get("supported_platforms") == PLATFORMS
            and scope.get("global_release_authorized") is False
            and scope.get("public_package_upload") is False
            and scope.get("pillow_lock") == LOCK
            and release.get("pep440") == project["version"],
            "Release metadata must explicitly prohibit unrestricted package publishing and match the pinned scope",
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-release-metadata", action="store_true")
    args = parser.parse_args()
    check(Path.cwd().resolve(), args.require_release_metadata)
    print(
        "Scoped native source release lock verified structurally; native CI remains required."
    )


if __name__ == "__main__":
    main()
