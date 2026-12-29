"""Executable byte-accounting contract for the 10% semantic-memory compression study."""

from __future__ import annotations

import hashlib
import json
import random
import struct
from dataclasses import dataclass
from enum import StrEnum
from typing import Iterable, Mapping


class MemoryCompressionError(ValueError):
    """Raised when byte accounting or compression capacity is invalid."""


class ReplayArm(StrEnum):
    RAW_FULL = "raw_full"
    SEMANTIC_10 = "semantic_10"
    RAW_10 = "raw_10"
    RANDOM_PROTOTYPE_10 = "random_prototype_10"
    NO_REPLAY = "no_replay"
    LEARNING_OFF = "learning_off"


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    category: str
    bytes_used: int
    record_count: int


@dataclass(frozen=True, slots=True)
class MemoryBudgetSnapshot:
    arm: ReplayArm
    task: int
    boundary_bytes: int
    peak_bytes: int
    b100: int
    b10: int
    workspace_peak_bytes: int
    ledger: tuple[LedgerEntry, ...]


def _uint64(value: int) -> bytes:
    if type(value) is not int or value < 0 or value > 0xFFFFFFFFFFFFFFFF:
        raise MemoryCompressionError("uint64 value out of range")
    return struct.pack("<Q", value)


def serialize_raw_record(
    *,
    features: Iterable[int],
    label: int,
    task_id: int,
    record_index: int,
    provenance_id: bytes,
    rng_state: bytes,
) -> bytes:
    ids = tuple(sorted(set(features)))
    if any(type(value) is not int or value < 0 for value in ids):
        raise MemoryCompressionError("feature identifiers must be non-negative integers")
    if type(label) is not int or not 0 <= label <= 0xFFFFFFFF:
        raise MemoryCompressionError("label out of uint32 range")
    if type(task_id) is not int or not 0 <= task_id <= 0xFFFFFFFF:
        raise MemoryCompressionError("task ID out of uint32 range")
    if type(record_index) is not int or record_index < 0:
        raise MemoryCompressionError("record index must be non-negative")
    header = b"MHRNR1\x01"
    header += _uint64(len(ids))
    header += struct.pack("<II", label, task_id)
    header += _uint64(record_index)
    header += _uint64(len(provenance_id))
    header += _uint64(len(rng_state))
    header += b"".join(struct.pack("<I", value) for value in ids)
    header += provenance_id
    header += rng_state
    return header


class CompressionMemoryLedger:
    """Deterministic byte ledger and capacity gate for replay-memory arms."""

    def __init__(self, *, arm: ReplayArm | str, b100: int) -> None:
        try:
            self.arm = ReplayArm(arm)
        except ValueError as error:
            raise MemoryCompressionError("unsupported replay arm") from error
        if type(b100) is not int or b100 < 0:
            raise MemoryCompressionError("B100 must be a non-negative integer")
        self.b100 = b100
        self.b10 = b100 // 10
        self._categories: dict[str, int] = {}
        self._counts: dict[str, int] = {}
        self._peak = 0
        self._workspace_peak = 0
        self._rng_state = b"MHRN-R1-RNG"

    @property
    def boundary_bytes(self) -> int:
        return sum(self._categories.values())

    @property
    def peak_bytes(self) -> int:
        return self._peak

    @property
    def workspace_peak_bytes(self) -> int:
        return self._workspace_peak

    def set_category(self, category: str, bytes_used: int, record_count: int = 0) -> None:
        if not category or type(bytes_used) is not int or bytes_used < 0:
            raise MemoryCompressionError("invalid ledger category")
        if type(record_count) is not int or record_count < 0:
            raise MemoryCompressionError("invalid ledger record count")
        self._categories[category] = bytes_used
        self._counts[category] = record_count
        boundary = self.boundary_bytes
        self._peak = max(self._peak, boundary)
        ceiling = self.b10 if self.arm is not ReplayArm.RAW_FULL else self.b100
        if boundary > ceiling:
            raise MemoryCompressionError(
                f"{self.arm.value} replay-state capacity exceeded: {boundary}>{ceiling}"
            )

    def charge_workspace(self, bytes_used: int) -> None:
        if type(bytes_used) is not int or bytes_used < 0:
            raise MemoryCompressionError("invalid workspace byte count")
        ceiling = self.b10 if self.arm is not ReplayArm.RAW_FULL else self.b100
        if bytes_used > ceiling:
            raise MemoryCompressionError("workspace capacity exceeded")
        self._workspace_peak = max(self._workspace_peak, bytes_used)

    def snapshot(self, task: int) -> MemoryBudgetSnapshot:
        ledger = tuple(
            LedgerEntry(category, bytes_used, self._counts.get(category, 0))
            for category, bytes_used in sorted(self._categories.items())
        )
        return MemoryBudgetSnapshot(
            arm=self.arm,
            task=task,
            boundary_bytes=self.boundary_bytes,
            peak_bytes=self._peak,
            b100=self.b100,
            b10=self.b10,
            workspace_peak_bytes=self._workspace_peak,
            ledger=ledger,
        )

    def restore_digest(self) -> str:
        state = {
            "arm": self.arm.value,
            "b100": self.b100,
            "b10": self.b10,
            "categories": dict(sorted(self._categories.items())),
            "counts": dict(sorted(self._counts.items())),
            "rng_state": self._rng_state.hex(),
        }
        raw = json.dumps(state, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def validate_retention_rule(
    *,
    semantic_retention: Mapping[int, float],
    raw_full_retention: Mapping[int, float],
    raw_10_retention: Mapping[int, float],
    random_retention: Mapping[int, float],
    no_replay_retention: Mapping[int, float],
) -> dict[str, object]:
    seeds = sorted(
        set(semantic_retention)
        & set(raw_full_retention)
        & set(raw_10_retention)
        & set(random_retention)
        & set(no_replay_retention)
    )
    if len(seeds) != 30:
        raise MemoryCompressionError("R1 requires exactly 30 complete paired seeds")
    for arm in (
        semantic_retention,
        raw_full_retention,
        raw_10_retention,
        random_retention,
        no_replay_retention,
    ):
        if any(type(value) is not float or not 0.0 <= value <= 1.0 for value in arm.values()):
            raise MemoryCompressionError("retention values must be floats in [0,1]")
    minimum = 0.95
    raw_full_mean = sum(raw_full_retention[seed] for seed in seeds) / len(seeds)
    differences = {
        "semantic_minus_95_percent_full": [
            semantic_retention[seed] - minimum * raw_full_retention[seed]
            for seed in seeds
        ],
        "semantic_minus_95_percent_raw10": [
            semantic_retention[seed] - minimum * raw_10_retention[seed]
            for seed in seeds
        ],
        "semantic_minus_random": [
            semantic_retention[seed] - random_retention[seed]
            for seed in seeds
        ],
        "raw_full_minus_no_replay": [
            raw_full_retention[seed] - no_replay_retention[seed]
            for seed in seeds
        ],
    }

    def lower_percentile(values: list[float], percentile: float) -> float:
        ordered = sorted(values)
        index = max(0, min(len(ordered) - 1, int(percentile * len(ordered))))
        return ordered[index]

    rng = random.Random(20261024)
    bounds: dict[str, float] = {}
    for name, values in differences.items():
        resamples: list[float] = []
        for _ in range(20_000):
            sample = [
                values[rng.randrange(len(values))]
                for _ in range(len(values))
            ]
            resamples.append(sum(sample) / len(sample))
        bounds[name] = lower_percentile(resamples, 0.025)

    gate_full = bounds["semantic_minus_95_percent_full"] >= 0.0
    gate_raw10 = bounds["semantic_minus_95_percent_raw10"] >= 0.0
    gate_random = bounds["semantic_minus_random"] > 0.0
    gate_replay = (
        raw_full_mean >= 0.50
        and bounds["raw_full_minus_no_replay"] > 0.0
    )
    retain = gate_full and gate_raw10 and gate_random and gate_replay
    return {
        "decision_rule": "retain_only_if_all_three_gates_pass",
        "raw_full_mean_retention": raw_full_mean,
        "paired_differences": differences,
        "bootstrap_lower_bounds": bounds,
        "bootstrap_resamples": 20_000,
        "bootstrap_seed": 20261024,
        "gates": {
            "semantic_vs_raw_full": gate_full,
            "semantic_vs_raw10": gate_raw10,
            "semantic_vs_random": gate_random,
            "raw_full_vs_no_replay": gate_replay,
        },
        "decision": "retain_semantic_memory" if retain else "decenter_semantic_memory",
        "scientific_evidence": False,
        "automatic_promotion": False,
    }
