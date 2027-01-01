"""Independent data-only checks for draft PAN state continuation recordings.

No PAN runtime, simulator, or checkpoint implementation is imported. This
checks record integrity, prescribed input binding, feedback from prior
recorded states, and bit-exact equality, not correctness of PAN equations.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import struct
from pathlib import Path
from typing import Any, cast


def encoded(value: object) -> bytes:
    """Independent implementation of the documented typed binary format."""

    def block(tag: bytes, content: bytes) -> bytes:
        return tag + len(content).to_bytes(8, "big") + content

    if value is None:
        return b"N"
    if type(value) is bool:
        return b"T" if value else b"F"
    if type(value) is int:
        return block(b"I", str(value).encode("ascii"))
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError("Nonfinite recorded state")
        return b"D" + struct.pack(">d", value)
    if type(value) is str:
        return block(b"S", value.encode("utf-8"))
    if isinstance(value, list):
        items = cast(list[object], value)
        return (
            b"L" + len(items).to_bytes(8, "big") + b"".join(encoded(x) for x in items)
        )
    if isinstance(value, dict):
        items_map = cast(dict[object, object], value)
        if not all(type(key) is str for key in items_map):
            raise ValueError("Non-string state field")
        typed = cast(dict[str, object], items_map)
        keys = sorted(typed, key=lambda x: x.encode("utf-8"))
        return (
            b"M"
            + len(keys).to_bytes(8, "big")
            + b"".join(encoded(k) + encoded(typed[k]) for k in keys)
        )
    raise ValueError("Unknown recorded value type")


def _hash(value: object) -> str:
    return hashlib.sha256(encoded(value)).hexdigest()


def _checkpoint(
    value: dict[str, Any],
    cursor: int,
    config_digest: str,
    input_digest: str,
    input_length: int,
) -> None:
    if (
        value.get("schema") != "mhrn-pan-cpu-state-only-checkpoint-v1"
        or type(value.get("version")) is not int
        or value["version"] != 1
        or value.get("contract_status") != "DRAFT_NOT_FROZEN"
        or value.get("contract_id") != "mhrn-pan-hyperstate-v0.1-draft"
        or value.get("input_length") != input_length
        or value.get("update_order")
        != [
            "feedback_projection",
            "prescribed_input",
            "activity_ema",
            "energy",
            "information_proxy",
            "stress_and_health",
            "consolidation",
            "amplitude",
            "hyperstate_vector",
            "apoptosis_eligibility",
            "population_reduction",
            "feedback_history",
            "cursor",
        ]
        or type(value.get("cursor")) is not int
        or value["cursor"] != cursor
        or type(value.get("tick")) is not int
        or value["tick"] != cursor
        or value.get("config_digest") != config_digest
        or value.get("input_sha256") != input_digest
        or _hash(value.get("config")) != config_digest
        or _hash({k: v for k, v in value.items() if k != "state_digest"})
        != value.get("state_digest")
    ):
        raise ValueError("Checkpoint identity/digest mismatch")
    cfg = value["config"]
    runtime = value["runtime"]
    states = value["states"]
    n, d = cfg["n_neurons"], cfg["dimensions"]
    if (
        len(states) != n
        or len(runtime["feedback_weights"]) != n
        or len(runtime["random_target_mask"]) != n
    ):
        raise ValueError("Population shape mismatch")
    if len(runtime["population_vector"]) != d or any(
        len(row) != d for row in runtime["feedback_weights"]
    ):
        raise ValueError("Feedback dimensions mismatch")
    history = runtime["feedback_history"]
    if len(history) != min(cursor, max(2, cfg["feedback_delay"] + 2)) or any(
        len(row) != d for row in history
    ):
        raise ValueError("Feedback history missing or wrong shape")
    if encoded(runtime["population_vector"]) != encoded(
        history[-1] if history else [0.0] * d
    ):
        raise ValueError("Population/history mismatch")
    if runtime["feedback_samples"] != (cursor * n if cfg["closed_loop"] else 0):
        raise ValueError("Feedback sample count mismatch")
    if [s["pan_neuron_id"] for s in states] != list(range(n)) or any(
        len(s["pan_x_hd"]) != d for s in states
    ):
        raise ValueError("Neuron identity/order mismatch")


def _feedback(previous: dict[str, Any]) -> tuple[list[float], list[float]]:
    """Independently project the prior recorded state, not the PAN update."""
    cfg, r = previous["config"], previous["runtime"]
    d, n = cfg["dimensions"], cfg["n_neurons"]
    delay = cfg["feedback_delay"]
    history = r["feedback_history"]
    if not delay:
        vec = list(r["population_vector"])
    elif len(history) > delay:
        vec = list(history[-1 - delay])
    else:
        vec = [0.0] * d
    source = cfg["feedback_source"]
    if source == "layer":
        vec = [v if i < max(1, d // 2) else 0.0 for i, v in enumerate(vec)]
    elif source == "subset":
        vec = [v if i % 2 == 0 else 0.0 for i, v in enumerate(vec)]
    elif source == "hypervector":
        vec = [math.tanh(v) for v in vec]
    current: list[float] = []
    if not cfg["closed_loop"]:
        return vec, [0.0] * n
    for i, weights in enumerate(r["feedback_weights"]):
        enabled = True
        if cfg["feedback_target"] == "layer":
            enabled = i < max(1, n // 4)
        elif cfg["feedback_target"] == "random_subset":
            enabled = r["random_target_mask"][i]
        raw = 0.0
        for coordinate in range(d):
            raw += weights[coordinate] * vec[coordinate]
        nonlinearity = cfg["feedback_nonlinearity"]
        if nonlinearity == "tanh":
            raw = math.tanh(raw)
        elif nonlinearity == "sign":
            raw = 1.0 if raw > 0 else (-1.0 if raw < 0 else 0.0)
        elif nonlinearity == "clip":
            raw = max(-1.0, min(1.0, raw))
        if abs(raw) < cfg["feedback_threshold"]:
            raw = 0.0
        result = cfg["feedback_gain"] * raw if enabled else 0.0
        current.append(
            max(-cfg["feedback_saturation"], min(cfg["feedback_saturation"], result))
        )
    return vec, current


def verify_trace(
    initial: dict[str, Any],
    trace: list[dict[str, Any]],
    schedule: list[dict[str, Any]],
    expected_sha: str,
    expected_config_digest: str,
    *,
    require_complete: bool = True,
) -> None:
    raw = json.dumps(
        schedule,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()
    if (
        hashlib.sha256(raw).hexdigest() != expected_sha
        or len(trace) > len(schedule)
        or (require_complete and len(trace) != len(schedule))
    ):
        raise ValueError("Input schedule/hash/trace length mismatch")
    cfg = expected_config_digest
    _checkpoint(initial, 0, cfg, expected_sha, len(schedule))
    previous = initial
    for tick, (row, frame) in enumerate(
        zip(trace, schedule[: len(trace)], strict=True)
    ):
        if (
            type(row.get("tick")) is not int
            or row["tick"] != tick
            or row.get("input_cursor") != tick + 1
            or row.get("scientific_evidence") is not False
        ):
            raise ValueError("Tick order/evidence classification mismatch")
        prescribed = {**frame, "v": [float(x) for x in frame["v"]]}
        if frame["intervention"] is not None:
            event = frame["intervention"]
            prescribed["intervention"] = {
                **event,
                **{
                    k: float(event[k])
                    for k in ("pan_activity_ema", "pan_energy", "pan_health")
                },
            }
        if encoded(row.get("input_frame")) != encoded(prescribed):
            raise ValueError("Input receipt mismatch")
        state = row["state"]
        _checkpoint(state, tick + 1, cfg, expected_sha, len(schedule))
        if state["state_digest"] != row.get("state_digest") or encoded(
            [s["v"] for s in state["states"]]
        ) != encoded(prescribed["v"]):
            raise ValueError("Input membrane receipt/state mismatch")
        vector, currents = _feedback(previous)
        if encoded(vector) != encoded(row.get("feedback_vector")) or encoded(
            currents
        ) != encoded(row.get("feedback_currents")):
            raise ValueError("Feedback projection mismatch")
        old = previous["runtime"]
        new = state["runtime"]
        expected_total = old["feedback_abs_total"]
        if previous["config"]["closed_loop"]:
            for current in currents:
                expected_total += abs(current)
        if encoded(expected_total) != encoded(new["feedback_abs_total"]):
            raise ValueError("Feedback accumulated dose mismatch")
        if encoded(old["feedback_weights"]) != encoded(
            new["feedback_weights"]
        ) or encoded(old["random_target_mask"]) != encoded(new["random_target_mask"]):
            raise ValueError("Static feedback parameter changed")
        if encoded(old["apoptosis_events"]) != encoded(
            new["apoptosis_events"][: len(old["apoptosis_events"])]
        ):
            raise ValueError("Apoptosis event history rewritten")
        previous = state


def assert_identical_trace(
    first: list[dict[str, Any]], second: list[dict[str, Any]]
) -> None:
    if len(first) != len(second) or any(
        encoded(a) != encoded(b) for a, b in zip(first, second, strict=True)
    ):
        raise ValueError("Recorded trajectories differ in binary64 state or receipts")


def verify_no_step_pair(
    before: dict[str, Any],
    after: dict[str, Any],
    cursor: int,
    config_digest: str,
    input_digest: str,
    input_length: int,
) -> bool:
    """Validate both complete snapshots independently; unequal is a measured endpoint."""
    _checkpoint(before, cursor, config_digest, input_digest, input_length)
    other_cursor = after.get("cursor")
    if type(other_cursor) is not int or not 0 <= other_cursor <= input_length:
        raise ValueError("Invalid restored cursor")
    _checkpoint(after, other_cursor, config_digest, input_digest, input_length)
    return encoded(before) == encoded(after)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _decode(raw: bytes) -> dict[str, Any]:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            _require(key not in result, "Duplicate raw field")
            result[key] = value
        return result

    value: object = json.loads(raw, object_pairs_hook=pairs)
    _require(isinstance(value, dict), "Raw record is not an object")
    result = cast(dict[str, Any], value)
    encoded(result)
    return result


def verify_arm(
    path: Path,
    config: dict[str, Any],
    schedule: list[dict[str, Any]],
    binding: str,
    arm: str,
    points: tuple[int, ...],
    split: int,
    threshold: float,
) -> tuple[list[dict[str, Any]], str]:
    _require(
        path.is_file() and path.stat().st_size <= 32 * 1024**2,
        "Missing or oversized raw arm",
    )
    rows = [_decode(line) for line in path.read_bytes().splitlines()]
    _require(
        bool(rows)
        and rows[0]["kind"] == "initial"
        and rows[-1]["kind"] == "complete"
        and rows[-1]["scientific_evidence"] is False,
        "Incomplete raw arm",
    )
    initial = rows[0]["state"]
    cfg_digest = _hash(config)
    _require(initial["config_digest"] == cfg_digest, "Planned config mismatch")
    _require(
        all(
            s["v"] == -65.0 and s["pan_threshold"] == threshold
            for s in initial["states"]
        ),
        "Initial membrane/threshold differs from plan",
    )
    stopped = rows[-1].get("outcome") == "VALID_A_DIFFERENCE"
    end_cursor = rows[-1]["ticks"]
    _require(
        type(end_cursor) is int
        and 0 <= end_cursor <= len(schedule)
        and (stopped or end_cursor == len(schedule)),
        "Invalid complete marker",
    )
    for index, state in enumerate(initial["states"]):
        expected_state = {
            "pan_health": 1.0,
            "pan_amplitude": 1.0,
            "pan_energy": 1.0,
            "pan_activity_ema": 0.01,
            "pan_consolidation": 0.0,
            "pan_alive": True,
            "pan_information_proxy": 0.0,
            "pan_x_hd": [0.0] * config["dimensions"],
            "pan_neuron_id": index,
            "v": -65.0,
            "pan_threshold": threshold,
        }
        _require(
            encoded(state) == encoded(expected_state),
            "Initial PAN state differs from declared initializer",
        )
    rng = random.Random(config["seed"] ^ 0x50414E)
    target_rng = random.Random(config["seed"] ^ 0xFADE)
    scale = 1.0 / math.sqrt(config["dimensions"])
    expected_weights = [
        [rng.uniform(-scale, scale) for _ in range(config["dimensions"])]
        for _ in range(config["n_neurons"])
    ]
    expected_mask = [target_rng.random() < 0.5 for _ in range(config["n_neurons"])]
    _require(
        encoded(initial["runtime"]["feedback_weights"]) == encoded(expected_weights)
        and encoded(initial["runtime"]["random_target_mask"]) == encoded(expected_mask),
        "Seed-bound initial feedback parameters differ",
    )
    trace: list[dict[str, Any]] = []
    offset = 1
    found_difference = False
    for cursor in range(end_cursor + 1):
        if cursor in points:
            record = rows[offset]
            offset += 1
            _require(
                record["kind"] == "pack_restore_no_step"
                and record["cursor"] == cursor
                and encoded(record["before"])
                == encoded(initial if cursor == 0 else trace[-1]["state"]),
                "Invalid A checkpoint receipt",
            )
            equal = verify_no_step_pair(
                record["before"],
                record["after"],
                cursor,
                cfg_digest,
                binding,
                len(schedule),
            )
            if not equal:
                _require(
                    stopped and cursor == end_cursor,
                    "Unrecorded A difference or continued after difference",
                )
                found_difference = True
                break
            if arm == "split_restore_at_cursor_128" and cursor == split:
                record = rows[offset]
                offset += 1
                _require(
                    record["kind"] == "split_restore"
                    and record["cursor"] == cursor
                    and encoded(record["state"]) == encoded(trace[-1]["state"]),
                    "Invalid split receipt",
                )
        if cursor < end_cursor:
            record = rows[offset]
            offset += 1
            _require(record["kind"] == "step", "Unknown raw record")
            trace.append(record["receipt"])
    _require(
        offset == len(rows) - 1 and stopped == found_difference,
        "Unexpected extra raw records or unverified stop",
    )
    verify_trace(
        initial, trace, schedule, binding, cfg_digest, require_complete=not stopped
    )
    return trace, "different" if found_difference else "equal"
