from pathlib import Path

from tests.dashboard_assets import compact_css

ROOT = Path(__file__).resolve().parents[1]


def test_gate_board_uses_full_release_workspace_width() -> None:
    css = compact_css()
    assert ".gate-board{width:100%;max-width:none;margin:0;}" in css
    assert ".release-gate-panel{width:100%;max-width:none;}" in css


# The published Alpha.8 record does not verify a future source freeze.
def test_todo_distinguishes_published_release_from_current_worktree() -> None:
    todo = (ROOT / "docs/08-roadmap/TODO.md").read_text(encoding="utf-8")
    assert "**Alpha.8 release-blocking backlog:** **0**" in todo
    assert "source freeze and release record are published" in todo
    assert "verify the current working tree or a future release" in todo
    assert "2026-12-29_TODO_COMPLETED.md" in todo
