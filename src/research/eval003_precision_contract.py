"""Frozen EVAL003-V2 proposal contract and data-only checks.

No numerical engine is imported here. Only a separate local authorization can
launch the registered runner. Original EVAL003-V1 remains immutable.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import random
import struct
from pathlib import Path
from typing import Any, Sequence, cast

PROTOCOL = "brian2_precision_diagnostic_v2"
QUESTION = "RQ-EVAL-007"
HYPOTHESES = ("H-EVAL-007-A", "H-EVAL-007-B")
PREREG = "preregistrations/operational/brian2_precision_diagnostic_v2.json"
PLAN_SHA256 = "709fe3a596945548b5652c601262a0e7e1cff99ab13a298739da5e3f682c118a"
PREREG_SHA256 = "05bb09bc85642a6112a3995a9848f77791b743a7da3dcfe1661af17dc25a3414"
SEEDS = tuple(range(930301, 930313))
TICKS, CELLS, STATES = 1000, 5, 64
TOL = 1e-8
CLOCK_TOL = 1e-10  # round representation of the declared integer-ms clock only
GIB = 1024**3
TIMEOUT_SECONDS = 1800
MAX_RAW_BYTES = 64 * 1024 * 1024
ENVELOPES = ("free_matched_legacy_envelope", "free_seeded_envelope")
STAGES = (
    "local_common_state",
    *ENVELOPES,
    "common_predecessor_replay",
    "native_self_repeat",
    "ordered_scalar_control",
    "phase_shift_negative_control",
)
FIXED_STATES = (
    (-65.0, -13.0, 0.0),
    (-65.0, -13.0, 10.0),
    (-65.0, -13.0, 50.0),
    (-40.0, -10.0, 20.0),
    (25.0, -5.0, 20.0),
    (29.9, -5.0, 20.0),
)
TRACE_FIELDS = ("pre_v", "pre_u", "post_v", "post_u")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def exact_prereg(research_root: Path) -> Path:
    path = research_root / PREREG
    require(
        path.is_file() and not path.is_symlink() and file_digest(path) == PREREG_SHA256,
        "Approved EVAL003 V2 preregistration bytes changed or missing",
    )
    return path


def validate_budget(seeds: Sequence[int], ticks: int) -> None:
    require(
        tuple(seeds) == SEEDS and all(type(seed) is int for seed in seeds),
        "Exact frozen 12-seed sequence required",
    )
    require(type(ticks) is int and ticks == TICKS, "Exact 1000-tick envelope required")


def local_states(seed: int) -> list[list[float]]:
    require(seed in SEEDS, "unregistered seed")
    rng = random.Random(seed)
    return [list(row) for row in FIXED_STATES] + [
        [rng.uniform(-80.0, 29.9), rng.uniform(-25.0, 20.0), rng.uniform(-10.0, 80.0)]
        for _ in range(STATES - len(FIXED_STATES))
    ]


def currents(seed: int, envelope: str) -> list[list[float]]:
    require(seed in SEEDS and envelope in ENVELOPES, "unregistered seed or envelope")
    rng = random.Random(seed)
    if envelope == ENVELOPES[0]:
        return [
            [2.0, 5.0, 10.0, 20.0, rng.choice((0.0, 10.0, 50.0))] for _ in range(TICKS)
        ]
    return [
        [rng.choice((0.0, 2.0, 5.0, 10.0, 20.0, 50.0)) for _ in range(CELLS)]
        for _ in range(TICKS)
    ]


def matrix(value: object, rows: int, cols: int) -> list[list[float]]:
    require(
        isinstance(value, list) and len(cast(list[object], value)) == rows,
        "matrix row budget mismatch",
    )
    result: list[list[float]] = []
    for row in cast(list[object], value):
        require(
            isinstance(row, list) and len(cast(list[object], row)) == cols,
            "matrix column budget mismatch",
        )
        numbers: list[float] = []
        for item in cast(list[object], row):
            require(type(item) in (float, int), "non-numeric observation")
            n = float(cast(float | int, item))
            require(math.isfinite(n), "nonfinite observation")
            numbers.append(n)
        result.append(numbers)
    return result


def binary64_digest(rows: Sequence[Sequence[float]]) -> str:
    h = hashlib.sha256()
    h.update(struct.pack("<Q", len(rows)))
    for row in rows:
        h.update(struct.pack("<Q", len(row)))
        for value in row:
            require(math.isfinite(value), "nonfinite digest input")
            h.update(struct.pack("<d", value))
    return h.hexdigest()


def spike_events(value: object, rows: int, cols: int) -> list[list[int]]:
    require(isinstance(value, list), "missing spike events")
    events: list[list[int]] = []
    seen: set[tuple[int, int]] = set()
    for event in cast(list[object], value):
        require(
            isinstance(event, list) and len(cast(list[object], event)) == 2,
            "malformed spike event",
        )
        tick, cell = cast(list[object], event)
        require(type(tick) is int and type(cell) is int, "non-integer spike event")
        t, c = cast(int, tick), cast(int, cell)
        require(
            0 <= t < rows and 0 <= c < cols and (t, c) not in seen,
            "out of bounds or duplicate spike",
        )
        seen.add((t, c))
        events.append([t, c])
    # Event order is preserved for the actual strict endpoint (not silently sorted).
    require(
        all(x[0] <= y[0] for x, y in zip(events, events[1:])),
        "nonmonotonic spike clock",
    )
    return events


def trace_digest(trace: dict[str, Any]) -> str:
    return digest(
        json_bytes(
            {
                **{field: binary64_digest(trace[field]) for field in TRACE_FIELDS},
                "spikes": trace["spikes"],
                "consumed_inputs": binary64_digest(trace["consumed_inputs"]),
                "interval_indices": trace["interval_indices"],
            }
        )
    )


def validated_trace(
    trace: object, inputs: list[list[float]], *, brian: bool = False
) -> dict[str, Any]:
    require(isinstance(trace, dict), "missing trace object")
    value = cast(dict[str, Any], trace)
    rows, cols = len(inputs), len(inputs[0])
    result: dict[str, Any] = {
        field: matrix(value.get(field), rows, cols) for field in TRACE_FIELDS
    }
    result["consumed_inputs"] = matrix(value.get("consumed_inputs"), rows, cols)
    require(
        binary64_digest(result["consumed_inputs"]) == binary64_digest(inputs),
        "actual consumed inputs differ from frozen matrix",
    )
    require(
        value.get("interval_indices") == list(range(rows)),
        "interval index/phase mismatch",
    )
    result["interval_indices"] = list(range(rows))
    result["spikes"] = spike_events(value.get("spikes"), rows, cols)
    if brian:
        for name in ("threshold_clock_ms", "end_clock_ms"):
            times = matrix([value.get(name)], 1, rows)[0]
            require(
                all(abs(t - index) <= CLOCK_TOL for index, t in enumerate(times)),
                "Brian2 clock interval mismatch",
            )
        require(
            value.get("dtype") == {"v": "float64", "u": "float64", "I": "float64"},
            "reference dtype mismatch",
        )
        require(
            value.get("code_capture_sha256") is not None, "actual code capture missing"
        )
    # Check threshold and reset semantics directly against the stored pre/post states.
    events = {tuple(event) for event in result["spikes"]}
    contract_mismatches = 0
    for t in range(rows):
        for c in range(cols):
            v, u = result["pre_v"][t][c], result["pre_u"][t][c]
            predicted = v >= 30.0
            expected_v, expected_u = (-65.0, u + 8.0) if predicted else (v, u)
            if (
                predicted != ((t, c) in events)
                or abs(expected_v - result["post_v"][t][c]) > TOL
                or abs(expected_u - result["post_u"][t][c]) > TOL
            ):
                contract_mismatches += 1
    result["threshold_reset_mismatches"] = contract_mismatches
    result["trace_sha256"] = trace_digest(result)
    return result


def quantiles(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    return {
        f"p{int(p*100)}": ordered[round(p * (len(ordered) - 1))]
        for p in (0.5, 0.95, 0.99, 1.0)
    }


def compare(
    native: dict[str, Any], brian: dict[str, Any], *, per_cell_details: bool = True
) -> dict[str, Any]:
    """Independent reduction from raw observations; no simulation/engine invocation."""
    rows, cols = len(native["post_v"]), len(native["post_v"][0])
    errors = {
        field: [
            abs(x - y)
            for a, b in zip(native[field], brian[field])
            for x, y in zip(a, b)
        ]
        for field in TRACE_FIELDS
    }
    maxima = {field: max(values) for field, values in errors.items()}
    equal = native["spikes"] == brian["spikes"]
    n_events = {tuple(ev) for ev in native["spikes"]}
    b_events = {tuple(ev) for ev in brian["spikes"]}
    per_cell: list[dict[str, Any]] = []
    for c in range(cols) if per_cell_details else range(0):
        post = [
            max(errors["post_v"][t * cols + c], errors["post_u"][t * cols + c])
            for t in range(rows)
        ]
        nonzero = next((i for i, v in enumerate(post) if v > 0), None)
        first_tol = next((i for i, v in enumerate(post) if v > TOL), None)
        differing = sorted(t for t, x in n_events ^ b_events if x == c)
        n_ticks = sorted(t for t, x in n_events if x == c)
        b_ticks = sorted(t for t, x in b_events if x == c)
        first_bad = min(
            [
                x
                for x in (first_tol, differing[0] if differing else None)
                if x is not None
            ],
            default=None,
        )
        per_cell.append(
            {
                "cell": c,
                "first_nonzero_post_error_tick": nonzero,
                "first_post_error_gt_1e_8_tick": first_tol,
                "first_spike_difference_tick": differing[0] if differing else None,
                "initial_small_error_precedes_divergence": first_bad is not None
                and nonzero is not None
                and nonzero < first_bad
                and post[nonzero] <= TOL,
                "diverged": first_bad is not None,
                "native_spike_count": len(n_ticks),
                "native_spike_rate_hz": len(n_ticks) * 1000.0 / rows,
                "brian2_spike_count": len(b_ticks),
                "brian2_spike_rate_hz": len(b_ticks) * 1000.0 / rows,
                "spike_event_symmetric_difference": len(differing),
                "ordinal_spike_offsets_brian_minus_native_ticks": [
                    b - a for a, b in zip(n_ticks, b_ticks)
                ],
                "unpaired_native": n_ticks[len(b_ticks) :],
                "unpaired_brian2": b_ticks[len(n_ticks) :],
                "max_post_v_error": max(
                    errors["post_v"][t * cols + c] for t in range(rows)
                ),
                "max_post_u_error": max(
                    errors["post_u"][t * cols + c] for t in range(rows)
                ),
            }
        )
    # The free-running V1 criterion is based on post states (not new pre endpoints).
    return {
        "max_errors": maxima,
        "error_quantiles": {field: quantiles(vals) for field, vals in errors.items()},
        "spike_events_equal": equal,
        "local_supported": equal
        and all(v <= TOL for v in maxima.values())
        and not native["threshold_reset_mismatches"]
        and not brian["threshold_reset_mismatches"],
        "strict_free_supported": equal
        and maxima["post_v"] <= TOL
        and maxima["post_u"] <= TOL,
        "native_threshold_reset_mismatches": native["threshold_reset_mismatches"],
        "brian_threshold_reset_mismatches": brian["threshold_reset_mismatches"],
        "native_min_abs_threshold_margin": min(
            abs(v - 30.0) for row in native["pre_v"] for v in row
        ),
        "brian_min_abs_threshold_margin": min(
            abs(v - 30.0) for row in brian["pre_v"] for v in row
        ),
        "native_near_threshold_count": sum(
            abs(v - 30.0) <= TOL for row in native["pre_v"] for v in row
        ),
        "brian_near_threshold_count": sum(
            abs(v - 30.0) <= TOL for row in brian["pre_v"] for v in row
        ),
        "per_cell": per_cell,
    }


def common_predecessors(
    initial: list[list[float]], inputs: list[list[float]], native: dict[str, Any]
) -> tuple[list[list[float]], list[list[float]]]:
    rows, cols = len(inputs), len(inputs[0])
    starts: list[list[float]] = []
    stim: list[float] = []
    for t in range(rows):
        for c in range(cols):
            starts.append(
                list(initial[c])
                if t == 0
                else [native["post_v"][t - 1][c], native["post_u"][t - 1][c]]
            )
            stim.append(inputs[t][c])
    return starts, [stim]


def write_json(path: Path, value: object) -> None:
    with path.open("xb") as stream:
        stream.write(json_bytes(value) + b"\n")


def failure_observation(path: Path, value: object) -> None:
    """Retain invalid observations with explicit non-finite tags, never as valid DATA."""

    def tagged(item: object) -> object:
        if isinstance(item, float) and not math.isfinite(item):
            return {"NONFINITE": repr(item)}
        if isinstance(item, dict):
            return {
                str(k): tagged(v) for k, v in cast(dict[object, object], item).items()
            }
        if isinstance(item, (list, tuple)):
            return [tagged(v) for v in cast(Sequence[object], item)]
        return item

    raw = json_bytes(
        {
            "record_kind": "failed_diagnostic_observation_not_valid_DATA",
            "scientific_evidence": False,
            "observations": tagged(value),
        }
    )
    require(
        len(raw) <= MAX_RAW_BYTES, "failed observation exceeded diagnostic byte budget"
    )
    with path.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream, mode="wb", mtime=0) as zipped:
            zipped.write(raw)


def write_raw(path: Path, value: object) -> str:
    raw = json_bytes(value)
    require(len(raw) <= MAX_RAW_BYTES, "raw observation exceeds bounded file size")
    with path.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream, mode="wb", mtime=0) as zipped:
            zipped.write(raw)
    return file_digest(path)


def read_raw(path: Path, expected_digest: str) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and file_digest(path) == expected_digest,
        "raw observation hash mismatch",
    )
    with gzip.open(path, "rb") as stream:
        raw = stream.read(MAX_RAW_BYTES + 1)
    require(len(raw) <= MAX_RAW_BYTES, "raw observation exceeds read budget")
    value: object = json.loads(raw)
    require(isinstance(value, dict), "invalid raw object")
    json_bytes(value)  # rejects NaN/Inf accepted by json.loads
    return cast(dict[str, Any], value)


def keys_for_stage(stage: str) -> list[tuple[str, int]]:
    require(stage in STAGES, "unknown stage")
    if stage == "local_common_state" or stage in ENVELOPES:
        return [(stage, seed) for seed in SEEDS]
    return [(envelope, seed) for envelope in ENVELOPES for seed in SEEDS]


def raw_name(stage: str, envelope: str, seed: int) -> str:
    require((envelope, seed) in keys_for_stage(stage), "unknown result identity")
    return f"{stage}__{envelope}__{seed}.json.gz"
