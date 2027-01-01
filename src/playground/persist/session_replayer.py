"""Read-only replay of active and archived non-canonical Playground sessions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

from .._isolation import PlaygroundIsolation
from .session_recorder import (
    ARCHIVE_DIR,
    DEFAULT_SESSION_ROOT,
    HISTORY_LOCK,
    MAX_SESSION_BYTES,
    validate_session_id,
)


def replay_session(
    session_id: str, root: Path = DEFAULT_SESSION_ROOT
) -> dict[str, object]:
    validate_session_id(session_id)
    root = PlaygroundIsolation.assert_safe_read(root)
    with HISTORY_LOCK:
        active = root / f"{session_id}.json"
        archive = root / ARCHIVE_DIR
        archived = archive / active.name
        if active.is_symlink() or archive.is_symlink() or archived.is_symlink():
            raise ValueError("unsafe Playground session path")
        path = PlaygroundIsolation.assert_safe_read(
            active if active.exists() else archived
        )
        if not path.is_file():
            raise FileNotFoundError(f"playground session not found: {session_id}")
        if path.stat().st_size > MAX_SESSION_BYTES:
            raise ValueError("oversized Playground session")
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("invalid playground session payload")
        data = cast(dict[str, object], data)
        manifest = data.get("manifest", {})
        if (
            not isinstance(manifest, dict)
            or cast(dict[str, object], manifest).get("class") != "PLAYGROUND"
        ):
            raise ValueError("refusing to replay non-playground payload")
        return data
