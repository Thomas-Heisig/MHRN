"""Non-canonical Playground history, with non-destructive retention."""

from __future__ import annotations

import json
import os
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Mapping, cast

from .._isolation import PlaygroundIsolation

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SESSION_ROOT = REPO_ROOT / "playground_sessions"

MAX_SESSION_BYTES = 50 * 1024 * 1024
RETENTION_DAYS = 30
MAX_SESSION_FILES = 200
MAX_PAGE_SIZE = 100
ARCHIVE_DIR = "archived"
HISTORY_LOCK = threading.RLock()


def validate_session_id(session_id: str) -> None:
    if (
        not session_id
        or len(session_id) > 160
        or not session_id.replace("-", "").replace("_", "").isalnum()
    ):
        raise ValueError("invalid playground session id")


def _safe_files(root: Path) -> list[Path]:
    if not root.is_dir() or root.is_symlink():
        return []
    return [p for p in root.glob("*.json") if p.is_file() and not p.is_symlink()]


def _archive_eligible_sessions(root: Path, now: float | None = None) -> None:
    """Retain age/count as active-tier limits; never discard an artifact."""
    root = PlaygroundIsolation.assert_safe_write(root)
    if not root.exists():
        return
    archive = root / ARCHIVE_DIR
    if archive.is_symlink():
        return  # Do not follow a potentially external archive index.
    current = time.time() if now is None else now
    cutoff = current - RETENTION_DAYS * 24 * 60 * 60
    with HISTORY_LOCK:
        files = sorted(
            _safe_files(root),
            key=lambda path: (path.stat().st_mtime, path.name),
            reverse=True,
        )
        for index, path in enumerate(files):
            if index < MAX_SESSION_FILES and path.stat().st_mtime >= cutoff:
                continue
            try:
                # Publishing the identical inode under an exclusive archive name
                # is atomic and cannot overwrite a pre-existing artifact.
                archive.mkdir(exist_ok=True)
                destination = PlaygroundIsolation.assert_safe_write(archive / path.name)
                os.link(path, destination)
                path.unlink()
            except OSError:
                # If the filesystem cannot safely archive or the name exists,
                # leave the original intact rather than deleting it.
                continue


def record_session(
    session_id: str,
    payload: Mapping[str, object],
    root: Path = DEFAULT_SESSION_ROOT,
) -> Path:
    validate_session_id(session_id)
    root = PlaygroundIsolation.assert_safe_write(root)
    record = dict(payload)
    record.pop(
        "persisted_path", None
    )  # local receipt, not part of the persisted result
    content = json.dumps(
        record, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False
    ).encode("utf-8")
    if len(content) > MAX_SESSION_BYTES:
        raise ValueError(
            f"Playground session exceeds {MAX_SESSION_BYTES} byte persistence limit"
        )
    with HISTORY_LOCK:
        root.mkdir(parents=True, exist_ok=True)
        target = root / f"{session_id}.json"
        archive_root = root / ARCHIVE_DIR
        if archive_root.is_symlink() or target.is_symlink():
            raise ValueError("unsafe Playground session path")
        archived = archive_root / target.name
        # Never overwrite existing history, even if a caller reuses a filename.
        for existing in (target, archived):
            if existing.is_symlink():
                raise ValueError("unsafe Playground session path")
            if existing.exists():
                if existing.is_file() and existing.read_bytes() == content:
                    return existing
                raise FileExistsError(
                    f"Playground session already exists: {session_id}"
                )
        # Complete atomic publication, with the temporary file confined to the
        # same directory and no overwriting on a competing writer.
        fd, temporary_name = tempfile.mkstemp(
            prefix=".session-", suffix=".tmp", dir=root
        )
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
        _archive_eligible_sessions(root)
        return target if target.exists() else archived


def _index(root: Path) -> list[tuple[Path, str]]:
    active = _safe_files(root)
    active_names = {p.name for p in active}
    archived = [
        p for p in _safe_files(root / ARCHIVE_DIR) if p.name not in active_names
    ]
    return sorted(
        [(p, "active") for p in active] + [(p, "archive") for p in archived],
        key=lambda item: (item[0].stat().st_mtime, item[0].name),
        reverse=True,
    )


def list_session_page(
    root: Path = DEFAULT_SESSION_ROOT, *, page: int = 1, limit: int = MAX_PAGE_SIZE
) -> dict[str, object]:
    """Pure read: no cleanup, archive move, or other write when browsing."""
    if (
        type(page) is not int
        or page < 1
        or type(limit) is not int
        or not 1 <= limit <= MAX_PAGE_SIZE
    ):
        raise ValueError("invalid Playground session page or limit")
    root = PlaygroundIsolation.assert_safe_read(root)
    with HISTORY_LOCK:
        files = _index(root)
        total = len(files)
        pages = max(1, (total + limit - 1) // limit)
        entries: list[dict[str, object]] = []
        for path, storage in files[(page - 1) * limit : page * limit]:
            data: dict[str, Any] = {}
            readable = True
            try:
                if path.stat().st_size > MAX_SESSION_BYTES:
                    raise ValueError("oversized session")
                raw = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    raise ValueError("invalid session")
                data = cast(dict[str, Any], raw)
            except (OSError, ValueError):
                readable = False
            config = data.get("config")
            config = cast(dict[str, Any], config) if isinstance(config, dict) else {}
            manifest = data.get("manifest")
            manifest = (
                cast(dict[str, Any], manifest) if isinstance(manifest, dict) else {}
            )
            entries.append(
                {
                    # File basename is the validated replay identifier, not arbitrary
                    # metadata from a historical record.
                    "session_id": path.stem,
                    "name": config.get("name"),
                    "created_at": data.get("created_at"),
                    "path": (
                        str(path.relative_to(REPO_ROOT))
                        if path.is_relative_to(REPO_ROOT)
                        else str(path)
                    ),
                    "class": manifest.get("class"),
                    "storage": storage,
                    "readable": readable,
                    "run_status": data.get("run_status", "legacy_unspecified"),
                }
            )
        return {
            "sessions": entries,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": pages,
            },
            "retention": {
                "mode": "archive",
                "active_days": RETENTION_DAYS,
                "active_max_files": MAX_SESSION_FILES,
                "active_count": sum(storage == "active" for _, storage in files),
                "archive_count": sum(storage == "archive" for _, storage in files),
                "auto_delete": False,
            },
        }


def list_sessions(root: Path = DEFAULT_SESSION_ROOT) -> list[dict[str, object]]:
    """Compatibility first-page reader; use list_session_page for all history."""
    return cast(list[dict[str, object]], list_session_page(root)["sessions"])
