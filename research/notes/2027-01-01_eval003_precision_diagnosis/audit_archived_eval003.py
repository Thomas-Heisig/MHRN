"""Read-only retrospective DATA audit; no model, Brian2 or experiment run.

Usage: python audit_archived_eval003.py /path/to/EXP-EMP-20260910/027-brian2_single_neuron_v1
Outputs only JSON to stdout. Archive and review records are never written.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path

SEEDS = (20001, 20002, 20003)
TICKS, CELLS = 1000, 5
ARCHIVE_SHA = "059a003186bafc271be0a40b803a46b5a816b5d9d39be33f72a7a4c6425194b0"
RAW_SHA = "e37f96578a52ba28856960429248326c6c6e650546055ebf0abcfce49f9ed1ea"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def finite_matrix(value: object) -> list[list[float]]:
    require(isinstance(value, list) and len(value) == TICKS, "wrong tick count")
    out: list[list[float]] = []
    for row in value:  # type: ignore[union-attr]
        require(isinstance(row, list) and len(row) == CELLS, "wrong cell count")
        require(all(type(v) in (float, int) and math.isfinite(v) for v in row), "invalid finite observation")
        out.append(row)
    return out


def spike_set(value: object) -> set[tuple[int, int]]:
    require(isinstance(value, list), "spikes not a list")
    result: set[tuple[int, int]] = set()
    for event in value:  # type: ignore[union-attr]
        require(isinstance(event, list) and len(event) == 2 and all(type(i) is int for i in event), "bad spike event")
        tick, cell = event
        require(0 <= tick < TICKS and 0 <= cell < CELLS, "spike outside budget")
        require((tick, cell) not in result, "duplicate spike")
        result.add((tick, cell))
    return result


def transition_residual(vs: list[list[float]], us: list[list[float]], stimulus: list[list[float]], spikes: set[tuple[int, int]]) -> dict[str, object]:
    """Use each output's recorded own predecessor; never propagate a new state."""
    max_v = max_u = 0.0
    mismatch = []
    for tick in range(TICKS):
        for cell in range(CELLS):
            v = vs[tick - 1][cell] if tick else -65.0
            u = us[tick - 1][cell] if tick else -13.0
            i = stimulus[tick][cell]
            v += 0.5 * (0.04 * v * v + 5.0 * v + 140.0 - u + i)
            v += 0.5 * (0.04 * v * v + 5.0 * v + 140.0 - u + i)
            u += 0.02 * (0.2 * v - u)
            predicted = v >= 30.0
            actual = (tick, cell) in spikes
            if predicted != actual:
                mismatch.append({"tick": tick, "cell": cell, "predicted": predicted, "observed": actual})
            if predicted:
                v = -65.0
                u += 8.0
            max_v = max(max_v, abs(v - vs[tick][cell]))
            max_u = max(max_u, abs(u - us[tick][cell]))
    return {"recorded_transition_pairs": TICKS * CELLS, "maximum_post_reset_voltage_residual": max_v, "maximum_post_reset_recovery_residual": max_u, "threshold_decision_mismatches": mismatch}


def audit(root: Path) -> dict[str, object]:
    compressed = (root / "runs.json.gz").read_bytes()
    require(digest(compressed) == ARCHIVE_SHA, "archive hash mismatch")
    raw = gzip.decompress(compressed)
    require(digest(raw) == RAW_SHA, "uncompressed hash mismatch")
    manifest = json.loads((root / "manifest.json").read_text())
    receipt = json.loads((root / "receipt.json").read_text())
    require(receipt["compressed_data_sha256"] == ARCHIVE_SHA and receipt["uncompressed_data_sha256"] == RAW_SHA and manifest["provenance_digests"]["data"] == RAW_SHA, "receipt mismatch")
    require(manifest["experiment_status"] == "completed" and manifest["validity"]["valid"] is True and manifest["runtime_errors"] == [] and manifest["results"]["accepted_evidence"] is False, "archived status changed")
    payload = json.loads(raw)
    require(payload["nonfinite_paths"] == [] and payload["runtime_errors"] == [] and payload["status"] == "completed", "invalid raw record")
    require(tuple(row["seed"] for row in payload["runs"]) == SEEDS, "seed mismatch")
    result = []
    constant_rows: dict[str, list[list[float]]] | None = None
    for row in payload["runs"]:
        m = row["metrics"]
        require(m["ticks_executed"] == TICKS and m["cells"] == CELLS and m["dt_ms"] == 1 and m["brian2_version"] == "2.10.1" and m["backend"] == "numpy", "protocol metadata mismatch")
        source = finite_matrix(m["input_currents"])
        n_v, n_u, b_v, b_u = [finite_matrix(m[name]) for name in ("native_voltages", "native_recovery", "brian2_voltages", "brian2_recovery")]
        n, b = spike_set(m["native_spikes"]), spike_set(m["brian2_spikes"])
        current_constant = {k: [r[:4] for r in v] for k, v in (("input", source), ("native_v", n_v), ("native_u", n_u), ("brian_v", b_v), ("brian_u", b_u))}
        if constant_rows is not None:
            require(constant_rows == current_constant, "constant-current cells differ across seeds")
        constant_rows = current_constant
        cells = []
        for cell in range(CELLS):
            ev = [abs(x[cell] - y[cell]) for x, y in zip(n_v, b_v)]
            eu = [abs(x[cell] - y[cell]) for x, y in zip(n_u, b_u)]
            changed_spikes = sorted(t for t, c in n ^ b if c == cell)
            cells.append({"cell": cell, "first_nonzero_tick": next((t for t, (v, u) in enumerate(zip(ev, eu)) if max(v, u) > 0), None), "first_error_gt_1e_8_tick": next((t for t, (v, u) in enumerate(zip(ev, eu)) if max(v, u) > 1e-8), None), "first_spike_difference_tick": changed_spikes[0] if changed_spikes else None, "maximum_voltage_error": max(ev), "maximum_recovery_error": max(eu), "native_spikes": sum(c == cell for _, c in n), "brian2_spikes": sum(c == cell for _, c in b), "symmetric_spike_event_difference_count": len(changed_spikes)})
        max_v, max_u = max(c["maximum_voltage_error"] for c in cells), max(c["maximum_recovery_error"] for c in cells)
        equal = m["native_spikes"] == m["brian2_spikes"]
        passed = equal and max_v <= 1e-8 and max_u <= 1e-8
        require(max_v == m["max_abs_voltage_error"] and max_u == m["max_abs_recovery_error"] and equal == m["spike_events_equal"] and passed == m["conformance_within_1e_8"], "raw outcome mismatch")
        result.append({"seed": row["seed"], "max_v": max_v, "max_u": max_u, "spike_events_equal": equal, "conformance_within_1e_8": passed, "native_spike_count": len(n), "brian2_spike_count": len(b), "symmetric_spike_event_difference_count": len(n ^ b), "cells": cells, "native_local_residual": transition_residual(n_v, n_u, source, n), "brian2_local_residual": transition_residual(b_v, b_u, source, b)})
    return {"report_kind": "retrospective_archived_DATA_integrity_and_numerical_diagnosis", "scientific_run_performed": False, "evidence_promotion": False, "original_experiment_id": manifest["experiment_id"], "compressed_sha256": ARCHIVE_SHA, "uncompressed_sha256": RAW_SHA, "original_disposition": "NEGATIVE_RETAINED", "passes": sum(r["conformance_within_1e_8"] for r in result), "seeds": list(SEEDS), "constant_current_cells_0_to_3_exactly_repeat_across_seeds": True, "limitations": ["Archived observations are post-reset states; no directly recorded pre-reset voltage.","Own-predecessor arithmetic check is not independent replication or new simulated trajectory.","Binary64 expression ordering is a plausible source of tiny drift; actual historical generated NumPy code was not captured."], "rows": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.archive_directory), indent=2, allow_nan=False))
