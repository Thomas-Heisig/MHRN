"""Append-only audit records for external embodiment actions."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from time import time_ns
from typing import cast

from .models import ActionCommand, ActuatorResult, JSONValue


@dataclass(frozen=True, slots=True)
class ActionAuditRecord:
    """Immutable, hash-linked record of an attempted action."""

    sequence: int
    timestamp_ns: int
    connection_id: str
    command: ActionCommand
    result: ActuatorResult
    accepted: bool
    reason: str
    previous_digest: str
    digest: str


class ActionAuditTrail:
    """In-memory append-only audit trail with tamper-evident chaining."""

    def __init__(self, journal_path: Path | None = None) -> None:
        self._records: list[ActionAuditRecord] = []
        self._digest = "0" * 64
        self._journal_path = journal_path
        if journal_path is not None and journal_path.exists():
            self._load(journal_path)

    @property
    def records(self) -> tuple[ActionAuditRecord, ...]:
        return tuple(self._records)

    def append(
        self,
        connection_id: str,
        command: ActionCommand,
        result: ActuatorResult,
        *,
        accepted: bool,
        reason: str,
    ) -> ActionAuditRecord:
        sequence = len(self._records)
        timestamp_ns = time_ns()
        payload = _payload(
            sequence,
            timestamp_ns,
            connection_id,
            command,
            accepted,
            reason,
            self._digest,
        )
        digest = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        record = ActionAuditRecord(
            sequence,
            timestamp_ns,
            connection_id,
            command,
            result,
            accepted,
            reason,
            self._digest,
            digest,
        )
        self._records.append(record)
        self._digest = digest
        if self._journal_path is not None:
            self._journal_path.parent.mkdir(parents=True, exist_ok=True)
            with self._journal_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(_record_json(record), sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
        return record

    def verify(self) -> bool:
        previous = "0" * 64
        for sequence, record in enumerate(self._records):
            if (
                record.sequence != sequence
                or record.timestamp_ns < 0
                or record.previous_digest != previous
            ):
                return False
            payload = _payload(
                record.sequence,
                record.timestamp_ns,
                record.connection_id,
                record.command,
                record.accepted,
                record.reason,
                previous,
            )
            if (
                hashlib.sha256(
                    json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest()
                != record.digest
            ):
                return False
            previous = record.digest
        return previous == self._digest

    def state_dict(self) -> dict[str, object]:
        """Return the complete verifiable action history for a checkpoint."""

        return {
            "records": [_record_json(record) for record in self._records],
            "digest": self._digest,
        }

    @classmethod
    def from_state_dict(cls, state: dict[str, object]) -> ActionAuditTrail:
        """Restore only a complete, correctly chained audit history."""

        if set(state) != {"records", "digest"}:
            raise ValueError("invalid action audit state fields")
        raw_records = state["records"]
        digest = state["digest"]
        if not isinstance(raw_records, list) or not isinstance(digest, str):
            raise ValueError("invalid action audit state")
        trail = cls()
        for raw in cast(list[object], raw_records):
            if not isinstance(raw, dict):
                raise ValueError("action audit record must be an object")
            trail._records.append(_decode_record(cast(dict[str, object], raw)))
        trail._digest = digest
        if not trail.verify():
            raise ValueError("action audit chain verification failed")
        return trail

    def restore_state(self, state: dict[str, object]) -> None:
        """Restore audit state without replacing an independently durable journal."""

        restored = self.validate_restore_state(state)
        if self._journal_path is not None:
            return
        self._records = list(restored._records)
        self._digest = restored._digest

    def validate_restore_state(self, state: dict[str, object]) -> ActionAuditTrail:
        """Validate an audit snapshot and its compatibility with any journal."""

        restored = self.from_state_dict(state)
        if self._journal_path is not None:
            if self._records != restored._records:
                raise ValueError("durable action journal does not match checkpoint")
        return restored

    def _load(self, journal_path: Path) -> None:
        try:
            with journal_path.open(encoding="utf-8") as stream:
                for line in stream:
                    raw = json.loads(line)
                    if not isinstance(raw, dict):
                        raise ValueError("action journal record must be an object")
                    record = _decode_record(cast(dict[str, object], raw))
                    self._records.append(record)
                    self._digest = record.digest
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ValueError("invalid action journal") from exc
        if not self.verify():
            raise ValueError("action journal chain verification failed")


def _decode_record(raw: dict[str, object]) -> ActionAuditRecord:
    command_raw = raw.get("command")
    if not isinstance(command_raw, dict):
        raise ValueError("action journal command must be an object")
    command_data = cast(dict[str, object], command_raw)
    actuator_id = command_data.get("actuator_id")
    tick = command_data.get("tick")
    action = command_data.get("action")
    if (
        not isinstance(actuator_id, str)
        or type(tick) is not int
        or not isinstance(action, str)
    ):
        raise ValueError("invalid action journal command")
    if (
        type(raw.get("sequence")) is not int
        or type(raw.get("timestamp_ns")) is not int
        or not isinstance(raw.get("connection_id"), str)
        or type(raw.get("result_accepted")) is not bool
        or not isinstance(raw.get("result_message"), str)
        or type(raw.get("accepted")) is not bool
        or not isinstance(raw.get("reason"), str)
        or not isinstance(raw.get("previous_digest"), str)
        or not isinstance(raw.get("digest"), str)
    ):
        raise ValueError("invalid action journal record")
    return ActionAuditRecord(
        cast(int, raw["sequence"]),
        cast(int, raw["timestamp_ns"]),
        cast(str, raw["connection_id"]),
        ActionCommand(
            actuator_id,
            tick,
            action,
            cast(JSONValue, command_data.get("payload")),
        ),
        ActuatorResult(
            cast(bool, raw["result_accepted"]),
            cast(str, raw["result_message"]),
        ),
        cast(bool, raw["accepted"]),
        cast(str, raw["reason"]),
        cast(str, raw["previous_digest"]),
        cast(str, raw["digest"]),
    )


def _payload(
    sequence: int,
    timestamp_ns: int,
    connection_id: str,
    command: ActionCommand,
    accepted: bool,
    reason: str,
    previous_digest: str,
) -> dict[str, JSONValue]:
    return {
        "sequence": sequence,
        "timestamp_ns": timestamp_ns,
        "connection_id": connection_id,
        "command": {
            "actuator_id": command.actuator_id,
            "tick": command.tick,
            "action": command.action,
            "payload": command.payload,
        },
        "accepted": accepted,
        "reason": reason,
        "previous_digest": previous_digest,
    }


def _record_json(record: ActionAuditRecord) -> dict[str, JSONValue]:
    return {
        **_payload(
            record.sequence,
            record.timestamp_ns,
            record.connection_id,
            record.command,
            record.accepted,
            record.reason,
            record.previous_digest,
        ),
        "result_accepted": record.result.accepted,
        "result_message": record.result.message,
        "digest": record.digest,
    }
