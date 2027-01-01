"""Tests for Phase 21: Central version consistency.

Ensures the canonical version source is consistent across:
- pyproject.toml
- src/version.py
- Dashboard server version
- Snapshot metadata
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from src.version import BRAIN5D_VERSION, BRAIN5D_VERSION_DISPLAY


def _read_pyproject_version() -> str:
    """Extract version from pyproject.toml."""
    text = Path("pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if match:
        return match.group(1)
    raise AssertionError("version not found in pyproject.toml")


def _alpha_display_of_canonical_version(version: str) -> str:
    """Require the exact normalized PEP440 alpha form used by this project."""
    match = re.fullmatch(
        r"((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))a(0|[1-9][0-9]*)",
        version,
    )
    assert match is not None, f"invalid canonical alpha version: {version!r}"
    return f"{match.group(1)}-alpha.{match.group(2)}"


@pytest.mark.parametrize(
    "malformed",
    [
        "0.7.0",
        "0.7.0-alpha.1",
        "0.7.0a",
        "0.7.0a01",
        "v0.7.0a1",
        "0.07.0a1",
        "0.7.0b1",
        "0.7.0a1junk",
    ],
)
def test_malformed_canonical_alpha_version_is_rejected(malformed: str) -> None:
    with pytest.raises(AssertionError, match="invalid canonical alpha version"):
        _alpha_display_of_canonical_version(malformed)


class TestVersionConsistency:
    """Version strings are consistent across the project."""

    def test_version_matches_pyproject(self) -> None:
        """BRAIN5D_VERSION matches pyproject.toml."""
        pyproject_version = _read_pyproject_version()
        assert BRAIN5D_VERSION == pyproject_version, (
            f"src/version.py has {BRAIN5D_VERSION!r} "
            f"but pyproject.toml has {pyproject_version!r}"
        )

    def test_display_format(self) -> None:
        """BRAIN5D_VERSION_DISPLAY is a valid alpha display string."""
        expected = _alpha_display_of_canonical_version(_read_pyproject_version())
        assert BRAIN5D_VERSION_DISPLAY == expected
        current = json.loads(Path("releases/current.json").read_text(encoding="utf-8"))
        assert current["version"] == expected
        assert current["target_tag"] == f"v{expected}"

    def test_dashboard_server_uses_central_version(self) -> None:
        """Dashboard server version is derived from central source."""
        from src.dashboard.server import DashboardRequestHandler

        assert BRAIN5D_VERSION_DISPLAY in DashboardRequestHandler.server_version

    def test_dashboard_defaults_use_central_version(self) -> None:
        """Dashboard package and empty snapshots use the canonical version."""
        from src.dashboard import __version__
        from src.dashboard.models import DashboardSnapshot

        assert __version__ == BRAIN5D_VERSION_DISPLAY
        assert DashboardSnapshot().version == BRAIN5D_VERSION_DISPLAY

    def test_main_py_uses_central_version(self) -> None:
        """main.py imports and uses BRAIN5D_VERSION_DISPLAY."""
        text = Path("src/main.py").read_text(encoding="utf-8")
        assert "from src.version import" in text
        assert "BRAIN5D_VERSION_DISPLAY" in text
