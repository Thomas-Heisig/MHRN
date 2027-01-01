"""Data-only independent reducer for the approved EVAL003-V2 diagnosis.

Every declared raw file, input, event and source-code receipt is rechecked.
Finite disagreement is a negative observation, not an execution failure.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, cast

from .eval003_precision_contract import (
    CELLS,
    ENVELOPES,
    HYPOTHESES,
    SEEDS,
    STAGES,
    STATES,
    TICKS,
    binary64_digest,
    common_predecessors,
    compare,
    currents,
    digest,
    file_digest,
    json_bytes,
    keys_for_stage,
    local_states,
    matrix,
    raw_name,
    read_raw,
    require,
    validated_trace,
)


def _json(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size <= 4 * 1024 * 1024,
        "missing or too-large observation receipt",
    )
    raw: object = json.loads(path.read_bytes())
    require(isinstance(raw, dict), "invalid observation receipt")
    json_bytes(raw)
    return cast(dict[str, Any], raw)


def _equal_matrix(value: object, expected: list[list[float]]) -> bool:
    return binary64_digest(
        matrix(value, len(expected), len(expected[0]))
    ) == binary64_digest(expected)


def _row(
    execution: Path,
    files: dict[str, str],
    stage: str,
    envelope: str,
    seed: int,
    experiment_id: str,
) -> dict[str, Any]:
    path = f"{stage}/{raw_name(stage,envelope,seed)}"
    require(path in files, "declared observation is absent")
    row = read_raw(execution / path, files[path])
    require(
        row.get("schema_version") == 1
        and row.get("experiment_id") == experiment_id
        and row.get("stage") == stage
        and row.get("envelope") == envelope
        and row.get("seed") == seed
        and row.get("scientific_evidence") is False,
        "raw observation identity mismatch",
    )
    if stage not in ENVELOPES and stage != "local_common_state":
        key = f"{envelope}/{raw_name(envelope,envelope,seed)}"
        require(
            row.get("prior_raw_sha256") == files.get(key),
            "control is not bound to exact free trajectory",
        )
    return row


def _record_inputs(
    row: dict[str, Any], initial: list[list[float]], inputs: list[list[float]]
) -> None:
    require(
        _equal_matrix(row.get("initial"), initial)
        and _equal_matrix(row.get("inputs"), inputs),
        "frozen initial state or input differs",
    )


def _native(
    row: dict[str, Any],
    initial: list[list[float]],
    inputs: list[list[float]],
    config_sha256: str,
) -> dict[str, Any]:
    raw = cast(dict[str, Any], row["native"])
    require(
        _equal_matrix(raw.get("actual_initial"), initial),
        "actual native initial values differ",
    )
    require(
        digest(json_bytes(raw.get("actual_config"))) == config_sha256,
        "actual native isolation config differs",
    )
    require(
        raw.get("native_step_ticks") == list(range(1, len(inputs) + 1)),
        "native actual tick labels differ",
    )
    result = validated_trace(raw, inputs)
    # Recorded helper vs actual step is re-derived from raw pre/post and events.
    # A finite disagreement is a negative, not an invalid/missing run.
    events = {tuple(ev) for ev in result["spikes"]}
    exact_disagreements: list[list[int]] = []
    for t, (vs, us) in enumerate(zip(result["pre_v"], result["pre_u"])):
        for c, (v, u) in enumerate(zip(vs, us)):
            predicted = v >= 30.0
            expected = (-65.0, u + 8.0) if predicted else (v, u)
            if predicted != ((t, c) in events) or expected != (
                result["post_v"][t][c],
                result["post_u"][t][c],
            ):
                exact_disagreements.append([t, c])
    require(
        raw.get("helper_step_disagreements") == exact_disagreements,
        "native helper/step receipt inconsistent with raw observation",
    )
    result["native_exact_helper_disagreement_count"] = len(exact_disagreements)
    return result


def _brian(
    execution: Path,
    code_files: dict[str, str],
    row: dict[str, Any],
    initial: list[list[float]],
    inputs: list[list[float]],
) -> dict[str, Any]:
    raw = cast(dict[str, Any], row["brian"])
    require(
        _equal_matrix(raw.get("actual_initial"), initial),
        "actual Brian2 initial values differ",
    )
    key = f"{row['stage']}/code__{row['envelope']}__{row['seed']}.json"
    require(
        key in code_files
        and raw.get("code_capture_sha256") == code_files[key]
        and file_digest(execution / key) == code_files[key],
        "actual generated code hash mismatch",
    )
    capture = _json(execution / key)
    require(
        capture.get("captured_before_first_groups_step") is True
        and capture.get("brian2") == "2.10.1"
        and capture.get("backend") == "numpy"
        and capture.get("clock_start_ms") == 0.0
        and capture.get("clock_dt_ms") == 1.0
        and capture.get("dtype") == {"v": "float64", "u": "float64", "I": "float64"},
        "reference actual generated-code receipt mismatch",
    )
    require(
        capture.get("actual_initial_sha256") == binary64_digest(initial)
        and capture.get("frozen_input_sha256") == binary64_digest(inputs),
        "generated-code input binding mismatch",
    )
    schedule = capture.get("schedule")
    require(
        isinstance(schedule, list)
        and all(
            phase in schedule
            for phase in ("start", "groups", "thresholds", "resets", "end")
        ),
        "reference schedule missing phases",
    )
    sched = cast(list[str], schedule)
    require(
        [
            sched.index(phase)
            for phase in ("start", "groups", "thresholds", "resets", "end")
        ]
        == sorted(
            sched.index(phase)
            for phase in ("start", "groups", "thresholds", "resets", "end")
        ),
        "reference phases out of order",
    )
    objects = cast(dict[str, Any], capture["objects"])
    phases = {
        "membrane_update": "groups",
        "threshold": "thresholds",
        "reset": "resets",
        "pre_monitor": "thresholds",
        "post_monitor": "end",
        "spike_monitor": "thresholds",
    }
    for label, phase in phases.items():
        obj = objects[label]
        require(
            obj["when"] == phase
            and isinstance(obj.get("code_objects"), list)
            and bool(obj["code_objects"]),
            "reference phase/code object receipt incomplete",
        )
        require(
            all(
                isinstance(record.get("blocks"), dict) and bool(record["blocks"])
                for record in obj["code_objects"]
            ),
            "reference generated source absent",
        )
    require(
        objects["pre_monitor"]["order"] > objects["threshold"]["order"],
        "pre-reset monitor misordered",
    )
    result = validated_trace(raw, inputs, brian=True)
    spike_ms = cast(list[float], raw["spike_clock_ms"])
    require(
        len(spike_ms) == len(result["spikes"])
        and all(
            math.isfinite(t) and abs(t - spike[0]) <= 1e-10
            for t, spike in zip(spike_ms, result["spikes"])
        ),
        "actual reference spike clock inconsistent",
    )
    return result


def _edge_test(value: object) -> bool:
    if not isinstance(value, list) or len(cast(list[object], value)) != 3:
        return False
    rows = cast(list[dict[str, Any]], value)
    for item, v, wants_spike in zip(
        rows,
        (math.nextafter(30.0, -math.inf), 30.0, math.nextafter(30.0, math.inf)),
        (False, True, True),
    ):
        if (
            item.get("v") != v
            or item.get("u") != -13.0
            or item.get("threshold") != 30.0
            or item.get("spike") is not wants_spike
            or item.get("post_v") != (-65.0 if wants_spike else v)
            or item.get("post_u") != (-5.0 if wants_spike else -13.0)
        ):
            return False
    return True


def classify(
    local: list[dict[str, Any]],
    free: list[dict[str, Any]],
    replay: list[dict[str, Any]],
    controls: list[dict[str, Any]],
) -> dict[str, Any]:
    require(
        len(local) == len(SEEDS)
        and len(free) == len(SEEDS) * 2
        and len(replay) == len(SEEDS) * 2
        and len(controls) == len(SEEDS) * 2,
        "incomplete declared evaluation rows",
    )
    a = all(
        row["local_supported"]
        and row["native_exact_helper_disagreement_count"] == 0
        and row["edge_control_pass"]
        for row in local
    )
    replay_ok = all(
        row["local_supported"] and row["native_exact_helper_disagreement_count"] == 0
        for row in replay
    )
    controls_ok = all(
        row["native_self_repeat_bit_exact"]
        and row["ordered_scalar_bit_exact"]
        and row["phase_shift_guard_detected"]
        and row["native_exact_helper_disagreement_count"] == 0
        for row in controls
    )
    free_contract_ok = all(
        row["native_threshold_reset_mismatches"] == 0
        and row["brian_threshold_reset_mismatches"] == 0
        and row["native_exact_helper_disagreement_count"] == 0
        for row in free
    )
    failures = [row for row in free if not row["strict_free_supported"]]
    divergence = [
        cell for row in failures for cell in row["per_cell"] if cell["diverged"]
    ]
    # A pure event-order difference with no cell-level numerical divergence does
    # not support amplification. Each failed trajectory must have a divergent
    # cell and every such cell must show a smaller earlier residual.
    accumulated = (
        bool(failures)
        and bool(divergence)
        and all(any(cell["diverged"] for cell in row["per_cell"]) for row in failures)
        and all(cell["initial_small_error_precedes_divergence"] for cell in divergence)
    )
    if not (a and replay_ok and controls_ok and free_contract_ok):
        b = "NO_SUPPORT"
    elif not failures:
        b = "INCONCLUSIVE"
    elif accumulated:
        b = "SUPPORTS_BOUNDED_DIAGNOSIS"
    else:
        b = "NO_SUPPORT"
    return {
        HYPOTHESES[0]: {
            "decision": "SUPPORTS_BOUNDED_LOCAL_CONFORMANCE" if a else "NO_SUPPORT",
            "rows": len(local),
            "states_per_seed": STATES,
        },
        HYPOTHESES[1]: {
            "decision": b,
            "same_predecessor_replay_supported": replay_ok,
            "engineering_controls_pass": controls_ok,
            "free_threshold_reset_contract_pass": free_contract_ok,
            "observed_accumulation_pattern": accumulated,
        },
        "strict_free_envelopes": {
            envelope: {
                "passes": sum(
                    row["strict_free_supported"]
                    for row in free
                    if row["envelope"] == envelope
                ),
                "declared_seeds": len(SEEDS),
                "criterion": "exact spike event sequence AND post-state max |v|,|u| error <= 1e-8",
            }
            for envelope in ENVELOPES
        },
        "original_V1": "PRESERVED_NEGATIVE_UNCHANGED",
        "scientific_evidence": False,
        "independent_authorship_replication": False,
    }


def reduce_observations(
    execution: Path,
    files: dict[str, str],
    code_files: dict[str, str],
    experiment_id: str,
    config_sha256: str,
) -> dict[str, Any]:
    """Complete reduction, checks all raw files; incomplete/invalid input fails closed."""
    expected = {
        f"{stage}/{raw_name(stage,envelope,seed)}"
        for stage in STAGES
        for envelope, seed in keys_for_stage(stage)
    }
    expected_code = {
        f"{stage}/code__{envelope}__{seed}.json"
        for stage in ("local_common_state", *ENVELOPES, "common_predecessor_replay")
        for envelope, seed in keys_for_stage(stage)
    }
    require(
        set(files) == expected and set(code_files) == expected_code,
        "declared raw / generated code coverage incomplete",
    )
    local: list[dict[str, Any]] = []
    free: list[dict[str, Any]] = []
    replay: list[dict[str, Any]] = []
    controls: list[dict[str, Any]] = []
    for seed in SEEDS:
        states = local_states(seed)
        initial = [row[:2] for row in states]
        inputs = [[row[2] for row in states]]
        row = _row(
            execution,
            files,
            "local_common_state",
            "local_common_state",
            seed,
            experiment_id,
        )
        _record_inputs(row, initial, inputs)
        n = _native(row, initial, inputs, config_sha256)
        b = _brian(execution, code_files, row, initial, inputs)
        local.append(
            {
                "seed": seed,
                **compare(n, b, per_cell_details=False),
                "edge_control_pass": _edge_test(row.get("threshold_edge_control")),
                "native_exact_helper_disagreement_count": n[
                    "native_exact_helper_disagreement_count"
                ],
            }
        )
        for envelope in ENVELOPES:
            initial = [[-65.0, -13.0] for _ in range(CELLS)]
            inputs = currents(seed, envelope)
            row = _row(execution, files, envelope, envelope, seed, experiment_id)
            _record_inputs(row, initial, inputs)
            n = _native(row, initial, inputs, config_sha256)
            b = _brian(execution, code_files, row, initial, inputs)
            free.append(
                {
                    "seed": seed,
                    "envelope": envelope,
                    **compare(n, b),
                    "native_exact_helper_disagreement_count": n[
                        "native_exact_helper_disagreement_count"
                    ],
                }
            )
            starts, stim = common_predecessors(initial, inputs, n)
            rr = _row(
                execution,
                files,
                "common_predecessor_replay",
                envelope,
                seed,
                experiment_id,
            )
            _record_inputs(rr, starts, stim)
            rn = _native(rr, starts, stim, config_sha256)
            rb = _brian(execution, code_files, rr, starts, stim)
            replay.append(
                {
                    "seed": seed,
                    "envelope": envelope,
                    "predecessors": len(starts),
                    **compare(rn, rb, per_cell_details=False),
                    "native_exact_helper_disagreement_count": rn[
                        "native_exact_helper_disagreement_count"
                    ],
                }
            )
            self_raw = _row(
                execution, files, "native_self_repeat", envelope, seed, experiment_id
            )
            _record_inputs(self_raw, initial, inputs)
            self_trace = _native(self_raw, initial, inputs, config_sha256)
            scalar = _row(
                execution,
                files,
                "ordered_scalar_control",
                envelope,
                seed,
                experiment_id,
            )
            _record_inputs(scalar, initial, inputs)
            require(
                _equal_matrix(scalar["scalar"]["actual_initial"], initial),
                "scalar initial state mismatch",
            )
            scalar_trace = validated_trace(scalar["scalar"], inputs)
            shift = _row(
                execution,
                files,
                "phase_shift_negative_control",
                envelope,
                seed,
                experiment_id,
            )
            require(
                shift.get("shift_ticks") == 1
                and shift.get("reference_interval_indices") == list(range(TICKS - 1))
                and shift.get("shifted_interval_indices") == list(range(1, TICKS)),
                "phase negative control did not retain approved +1 shift",
            )
            require(
                _equal_matrix(shift.get("shifted_post_v"), n["post_v"][1:])
                and _equal_matrix(shift.get("shifted_post_u"), n["post_u"][1:]),
                "phase negative control was not derived from stored raw trace",
            )
            controls.append(
                {
                    "seed": seed,
                    "envelope": envelope,
                    "native_self_repeat_bit_exact": self_trace["trace_sha256"]
                    == n["trace_sha256"],
                    "ordered_scalar_bit_exact": scalar_trace["trace_sha256"]
                    == n["trace_sha256"],
                    "phase_shift_guard_detected": shift["reference_interval_indices"]
                    != shift["shifted_interval_indices"],
                    "native_exact_helper_disagreement_count": self_trace[
                        "native_exact_helper_disagreement_count"
                    ],
                    "phase_control_class": "mismatched indices; not a scientific alternative",
                }
            )
    return {
        "analysis_schema_version": 1,
        "experiment_id": experiment_id,
        "results": classify(local, free, replay, controls),
        "local_common_state": local,
        "free": free,
        "common_predecessor_replay": replay,
        "controls": controls,
        "raw_observation_files": len(files),
        "generated_code_receipts": len(code_files),
        "constant_current_strata_independent": False,
        "no_p_values": True,
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
    }
