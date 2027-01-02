"""Tests for the documentation-backed release timeline."""

from pathlib import Path

from src.dashboard.release_timeline import build_release_timeline

ROOT = Path(__file__).resolve().parents[1]


def test_release_timeline_reads_all_canonical_sources() -> None:
    payload = build_release_timeline(ROOT)

    assert [source["name"] for source in payload["sources"]] == [
        "TODO",
        "TODO_ARCHIVE",
        "ROADMAP",
        "CHANGELOG",
        "RELEASE",
    ]
    assert all(source["available"] for source in payload["sources"])
    assert payload["entries"]
    assert {entry.get("phase") for entry in payload["entries"]} == {
        "past",
        "current",
        "future",
    }
    assert any(
        entry["title"] == "0.1.0 · Historical tagged release"
        for entry in payload["entries"]
    )
    archived = next(
        entry
        for entry in payload["entries"]
        if entry["title"] == "Experiment archive follow-up"
    )
    assert "TODO_ARCHIVE" in archived["sources"]
    assert any(item["done"] is True for item in archived["items"])


def test_release_timeline_merges_same_milestone_and_keeps_checklist_state() -> None:
    payload = build_release_timeline(ROOT)
    matching = [
        entry
        for entry in payload["entries"]
        if entry["title"] == "Full-stack dashboard E2E verification"
    ]

    assert len(matching) == 1
    entry = matching[0]
    assert entry["date"] == "2026-09-07"
    assert entry["sources"] == ["ROADMAP", "CHANGELOG"]
    assert any(
        any(item["done"] is True for item in timeline_entry["items"])
        for timeline_entry in payload["entries"]
    )


def test_timeline_explicit_open_and_unclassified_roadmap_are_not_done(
    tmp_path: Path,
) -> None:
    roadmap = tmp_path / "docs" / "08-roadmap"
    roadmap.mkdir(parents=True)
    changelog = tmp_path / "docs" / "07-changelog"
    changelog.mkdir(parents=True)
    (roadmap / "TODO.md").write_text(
        "## 2027-01-02 Milestone\n- [ ] Verify runtime\n- [x] Conflicting item\n",
        encoding="utf-8",
    )
    (roadmap / "ROADMAP.md").write_text(
        "## 2027-01-02 Milestone\n- Verify runtime\n- [ ] Conflicting item\n- Future narrative\n",
        encoding="utf-8",
    )
    (changelog / "CHANGELOG.md").write_text(
        "## 2027-01-02 Milestone\n- Verify runtime\n- Historical change\n",
        encoding="utf-8",
    )
    entry = next(
        e
        for e in build_release_timeline(tmp_path)["entries"]
        if e["title"] == "Milestone"
    )
    assert {i["text"]: i["done"] for i in entry["items"]} == {
        "Verify runtime": False,
        "Conflicting item": False,
        "Future narrative": None,
        "Historical change": True,
    }


def test_timeline_projected_current_release_keeps_open_and_scope_separate(
    tmp_path: Path,
) -> None:
    import json

    releases = tmp_path / "releases"
    releases.mkdir()
    record = {
        "version": "0.7.0-alpha.1",
        "title": "Candidate",
        "status": "release_candidate",
        "date": "2027-01-02",
        "completed": ["Verified local item"],
        "open": ["Keep open"],
        "scope": ["Scope not automatically verified"],
    }
    current = releases / "current.json"
    current.write_text(json.dumps(record), encoding="utf-8")
    before = current.read_bytes()
    entry = next(
        e
        for e in build_release_timeline(tmp_path)["entries"]
        if e["title"].endswith("Candidate")
    )
    assert entry.get("phase") == "current"
    assert {i["text"]: i["done"] for i in entry["items"]} == {
        "Verified local item": True,
        "Keep open": False,
        "Scope not automatically verified": None,
    }
    assert current.read_bytes() == before
