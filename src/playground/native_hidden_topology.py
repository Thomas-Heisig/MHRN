"""Deterministic, target-blind, degree-matched hidden wiring for D01-V3.

This is an engineering adapter. It does not claim learning or autonomous
structure formation. The original D01 graph remains the default.
"""

from __future__ import annotations

import json
from hashlib import sha256
from random import Random

Wiring = tuple[tuple[int, ...], ...]
SENSORS = 16
HIDDEN = 16
DEGREE = 8
SWAP_PROPOSALS = 4096
SCHEMA = "MHRN_D01V3_DEGREE_MATCHED_WIRING_V1"


def validate_wiring(wiring: Wiring) -> None:
    if type(wiring) is not tuple or len(wiring) != HIDDEN:
        raise ValueError("one immutable row per hidden neuron is required")
    degree = [0] * SENSORS
    for row in wiring:
        if (
            type(row) is not tuple
            or len(row) != DEGREE
            or any(type(i) is not int or not 0 <= i < SENSORS for i in row)
            or tuple(sorted(set(row))) != row
        ):
            raise ValueError("hidden row must contain eight sorted distinct sensor IDs")
        for i in row:
            degree[i] += 1
    if degree != [DEGREE] * SENSORS:
        raise ValueError("sensor outdegree must be eight")


def original_wiring() -> Wiring:
    rows = tuple(
        tuple(range(4 * a, 4 * a + 4)) + tuple(range(8 + 4 * b, 12 + 4 * b))
        for a in range(2)
        for b in range(2)
        for _ in range(4)
    )
    validate_wiring(rows)
    return rows


def degree_matched_wiring(seed: int) -> Wiring:
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    rows = [set(row) for row in original_wiring()]
    digest = sha256(f"{SCHEMA}:{seed}:topology".encode()).digest()
    rng = Random(int.from_bytes(digest, "big"))
    # Fixed number of proposals; no acceptance-count target, no activity,
    # label, task, outcome, or seed selection is used.
    for _ in range(SWAP_PROPOSALS):
        i, j = rng.sample(range(HIDDEN), 2)
        a, b = rng.sample(range(SENSORS), 2)
        if a in rows[i] and b in rows[j] and b not in rows[i] and a not in rows[j]:
            rows[i].remove(a)
            rows[j].remove(b)
            rows[i].add(b)
            rows[j].add(a)
    out = tuple(tuple(sorted(row)) for row in rows)
    validate_wiring(out)
    return out


def wiring_digest(wiring: Wiring) -> str:
    validate_wiring(wiring)
    return sha256(json.dumps(wiring, separators=(",", ":")).encode()).hexdigest()
