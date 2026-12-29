from pathlib import Path

import pytest

from src.storage.structural_journal import (
    StructuralChangeKind,
    StructuralChangeRecord,
    StructuralJournal,
    StructuralJournalError,
    StructuralSnapshotLifecycle,
)


def record(sequence: int, tick: int = 1) -> StructuralChangeRecord:
    return StructuralChangeRecord(
        sequence=sequence,
        tick=tick,
        kind=StructuralChangeKind.NEURON_ADD,
        neuron_id=sequence,
        coord=(1, 2, 3, 4, 5),
    )


def test_append_commit_reopen(tmp_path: Path) -> None:
    path = tmp_path / "structural.journal"
    journal = StructuralJournal(path)
    journal.append_and_commit(record(1))
    reopened = StructuralJournal(path)
    assert reopened.history() == (record(1),)


def test_uncommitted_tail_is_ignored(tmp_path: Path) -> None:
    journal = StructuralJournal(tmp_path / "structural.journal")
    journal.append(record(1))
    scan = journal.scan()
    assert scan.committed == ()
    assert scan.uncommitted_records == 1


@pytest.mark.parametrize("tail", ["header", "payload"])
def test_truncated_tail_cannot_hide_new_records(tmp_path: Path, tail: str) -> None:
    journal = StructuralJournal(tmp_path / "structural.journal")
    journal.append_and_commit(record(1))
    if tail == "header":
        with journal.path.open("ab") as handle:
            handle.write(b"\x01")
    else:
        journal.append(record(2))
        data = journal.path.read_bytes()
        journal.path.write_bytes(data[:-1])
    original = journal.path.read_bytes()

    scan = journal.scan()
    assert scan.truncated_tail
    assert scan.committed == (record(1),)
    with pytest.raises(StructuralJournalError, match="truncated"):
        journal.append(record(2))
    with pytest.raises(StructuralJournalError, match="truncated"):
        journal.commit(1, 1)
    assert journal.path.read_bytes() == original


def test_non_monotonic_sequence_rejected(tmp_path: Path) -> None:
    journal = StructuralJournal(tmp_path / "structural.journal")
    with pytest.raises(StructuralJournalError):
        journal.append(record(2))


def test_snapshot_lifecycle_persists_in_required_order(tmp_path: Path) -> None:
    events: list[str] = []

    class RecordingJournal(StructuralJournal):
        def flush(self) -> None:
            super().flush()
            events.append("structural")

    lifecycle = StructuralSnapshotLifecycle(
        RecordingJournal(tmp_path / "structural.journal"),
        lambda: events.append("snapshot"),
        lambda: events.append("checkpoint"),
        lambda: events.append("complete"),
    )

    lifecycle()

    assert events == ["structural", "snapshot", "checkpoint", "complete"]
