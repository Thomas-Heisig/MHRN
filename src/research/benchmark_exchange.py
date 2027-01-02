"""Read-only interoperability adapter registry and validated Brian2 trace export.

The source is an existing immutable measurement; export never launches a
scientific experiment, changes its validity or promotes evidence.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from typing import Any, cast

SCHEMA = "MHRN_BENCHMARK_EXCHANGE_V1"
MAX_UNCOMPRESSED = 64 * 1024 * 1024


def capability_catalog() -> dict[str, Any]:
    supported = [
        {
            "id": "mhrn_native_cpu",
            "status": "operational_scoped",
            "source": "src/core/network.py",
            "capabilities": ["native simulation", "trace", "checkpoint"],
        },
        {
            "id": "mhrn_cuda_scalar_reference",
            "status": "engineering_scoped_physical",
            "source": "src/playground/signal_gate_cuda.py",
            "capabilities": ["typed scalar graph reference"],
            "limitations": ["not general native learning runtime", "engineering only"],
        },
        {
            "id": "brian2_cpu",
            "status": "measured_scoped",
            "source": "src/research/brian2_worker.py",
            "capabilities": [
                "single-neuron split-Euler comparison",
                "scoped four-cell recurrent comparator",
                "open trace export",
            ],
            "limitations": [
                "conformance is workload-specific",
                "negative results retained",
            ],
        },
    ]
    desired = [
        (
            "brian2cuda",
            "https://doi.org/10.3389/fninf.2022.883700",
            ["GPU code generation"],
        ),
        (
            "brian2genn",
            "https://doi.org/10.1038/s41598-019-54957-7",
            ["GPU code generation"],
        ),
        (
            "nest_nestml",
            "https://nestml.readthedocs.io/en/latest/",
            ["point neuron models", "distributed execution", "model language"],
        ),
        (
            "neuron",
            "https://www.neuronsimulator.org/en/latest/",
            ["multi-compartment", "biophysical models"],
        ),
        (
            "annarchy",
            "https://annarchy.readthedocs.io/",
            ["rate and spike models", "CPU/GPU"],
        ),
        (
            "bindsnet",
            "https://github.com/BindsNET/bindsnet",
            ["PyTorch SNN", "reinforcement learning"],
        ),
        (
            "snntorch",
            "https://snntorch.readthedocs.io/en/stable/",
            ["surrogate gradients", "PyTorch SNN"],
        ),
        (
            "pynn",
            "https://neuralensemble.org/PyNN/",
            ["standard cell models", "portable model specification"],
        ),
        ("neuroml", "https://docs.neuroml.org/", ["model interchange"]),
        (
            "neurotrain",
            "https://arxiv.org/abs/2605.15058",
            ["local learning benchmarks"],
        ),
        ("step", "https://arxiv.org/abs/2505.11151", ["spiking transformer benchmark"]),
        (
            "tempo",
            "https://doi.org/10.1088/2634-4386/ae84f7",
            ["temporal robustness benchmark"],
        ),
    ]
    return {
        "schema": SCHEMA,
        "scientific_evidence": False,
        "launch_allowed": False,
        "adapters": supported
        + [
            {
                "id": key,
                "status": "planned_not_verified",
                "source": url,
                "capabilities": caps,
                "limitations": ["not implemented or operationally verified"],
            }
            for key, url, caps in desired
        ],
    }


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(data: bytes) -> Any:
    def bad_constant(value: str) -> None:
        raise ValueError(f"nonfinite JSON value: {value}")

    return json.loads(data, parse_constant=bad_constant)


def _matrix(value: object, ticks: int, cells: int) -> list[list[int | float]]:
    if not isinstance(value, list):
        raise ValueError("invalid tick count")
    rows = cast(list[object], value)
    if len(rows) != ticks:
        raise ValueError("invalid tick count")
    for record in rows:
        if not isinstance(record, list):
            raise ValueError("invalid neuron count")
        row = cast(list[object], record)
        if len(row) != cells:
            raise ValueError("invalid neuron count")
        for x in row:
            if type(x) not in (int, float) or not math.isfinite(cast(int | float, x)):
                raise ValueError("nonfinite/non-numeric source signal")
    return cast(list[list[int | float]], value)


def _spikes(value: object, ticks: int, cells: int) -> set[tuple[int, int]]:
    if not isinstance(value, list):
        raise ValueError("invalid spikes")
    result: set[tuple[int, int]] = set()
    for entry in cast(list[object], value):
        if not isinstance(entry, list):
            raise ValueError("invalid or duplicate spike")
        row = cast(list[object], entry)
        if len(row) != 2 or any(type(v) is not int for v in row):
            raise ValueError("invalid or duplicate spike")
        pair = (cast(int, row[0]), cast(int, row[1]))
        if not 0 <= pair[0] < ticks or not 0 <= pair[1] < cells or pair in result:
            raise ValueError("invalid or duplicate spike")
        result.add(pair)
    return result


def export_brian2_archive(source: Path, destination: Path) -> dict[str, Any]:
    """Verify source receipt hashes and export explicit paired tick rows.

    Only the fixed known protocol is supported. Unit metadata states that
    model magnitudes are dimensionless in Brian2; dt is ms. No physical
    calibration or independent replication is inferred.
    """
    source = source.resolve()
    target = destination.resolve()
    if target.exists() or target.is_relative_to(source):
        raise ValueError("destination must be a new directory outside immutable source")
    files = {
        name: (source / name).read_bytes()
        for name in ("manifest.json", "receipt.json", "selection.json", "runs.json.gz")
    }
    receipt, manifest, selection = (
        _json(files[k]) for k in ("receipt.json", "manifest.json", "selection.json")
    )
    if (
        receipt.get("status") != "completed"
        or receipt.get("protocol") != "brian2_single_neuron_v1"
        or manifest.get("experiment_status") != "completed"
        or manifest.get("git", {}).get("dirty") is not False
        or manifest.get("validity", {}).get("valid") is not True
        or selection.get("protocol") != "brian2_single_neuron_v1"
    ):
        raise ValueError("not a supported valid source-bound completed Brian2 archive")
    if _digest(files["runs.json.gz"]) != receipt["compressed_data_sha256"]:
        raise ValueError("compressed source hash mismatch")
    with gzip.open(source / "runs.json.gz", "rb") as f:
        raw = f.read(MAX_UNCOMPRESSED + 1)
    if (
        len(raw) > MAX_UNCOMPRESSED
        or _digest(raw) != receipt["uncompressed_data_sha256"]
    ):
        raise ValueError("uncompressed source size/hash mismatch")
    data = _json(raw)
    if (
        data.get("status") != "completed"
        or data.get("runtime_errors")
        or data.get("nonfinite_paths")
        or data.get("coverage_errors")
    ):
        raise ValueError("invalid source measurements")
    runs = data["runs"]
    if (
        len(runs) != receipt["run_count"]
        or [r["seed"] for r in runs] != selection["seeds"]
    ):
        raise ValueError("run/seed coverage mismatch")
    rows: list[list[Any]] = []
    summaries: list[dict[str, Any]] = []
    events: list[list[Any]] = []
    for r in runs:
        if r["runtime_error"] is not None:
            raise ValueError("invalid run")
        m = r["metrics"]
        n, t = m["cells"], m["ticks_executed"]
        dt = m["dt_ms"]
        if (
            type(n) is not int
            or type(t) is not int
            or n <= 0
            or t <= 0
            or not math.isfinite(dt)
            or dt <= 0
        ):
            raise ValueError("invalid dimensions")
        fields = [
            "input_currents",
            "native_voltages",
            "brian2_voltages",
            "native_recovery",
            "brian2_recovery",
        ]
        values = [_matrix(m[k], t, n) for k in fields]
        ns, bs = _spikes(m["native_spikes"], t, n), _spikes(m["brian2_spikes"], t, n)
        max_v = max(
            abs(a - b) for ra, rb in zip(values[1], values[2]) for a, b in zip(ra, rb)
        )
        max_u = max(
            abs(a - b) for ra, rb in zip(values[3], values[4]) for a, b in zip(ra, rb)
        )
        equal = m["native_spikes"] == m["brian2_spikes"]
        if (
            max_v != m["max_abs_voltage_error"]
            or max_u != m["max_abs_recovery_error"]
            or equal is not m["spike_events_equal"]
            or (equal and max_v <= 1e-8 and max_u <= 1e-8)
            is not m["conformance_within_1e_8"]
        ):
            raise ValueError("source summary does not match raw signals")
        for tick in range(t):
            for cell in range(n):
                rows.append(
                    [
                        r["seed"],
                        tick,
                        dt,
                        cell,
                        *[v[tick][cell] for v in values],
                        int((tick, cell) in ns),
                        int((tick, cell) in bs),
                    ]
                )
        for engine, field in (("native", "native_spikes"), ("brian2", "brian2_spikes")):
            events.extend(
                [r["seed"], engine, i, tick, cell]
                for i, (tick, cell) in enumerate(m[field])
            )
        summaries.append(
            {
                "seed": r["seed"],
                "max_abs_voltage_error": max_v,
                "max_abs_recovery_error": max_u,
                "spike_events_equal": equal,
                "conformance_within_1e_8": m["conformance_within_1e_8"],
                "native_spikes": len(ns),
                "brian2_spikes": len(bs),
                "backend": m["backend"],
                "version": m["brian2_version"],
                "scope": m["interpretation_limit"],
            }
        )
    target.mkdir(parents=True, exist_ok=False)
    trace = target / "trace.csv"
    with trace.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "seed",
                "source_tick",
                "dt_ms",
                "cell_index",
                "input_model_units",
                "native_v",
                "brian2_v",
                "native_u",
                "brian2_u",
                "native_spike",
                "brian2_spike",
            ]
        )
        w.writerows(rows)
    event_path = target / "spikes.csv"
    with event_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["seed", "engine", "source_event_index", "source_tick", "cell_index"]
        )
        w.writerows(events)
    report: dict[str, Any] = {
        "schema": SCHEMA,
        "classification": "Derived read-only export of existing DATA",
        "new_measurement": False,
        "EVID_promoted": False,
        "external_replication": False,
        "source_experiment": manifest["experiment_id"],
        "source_commit": manifest["git"]["commit"],
        "source_protocol": receipt["protocol"],
        "source_sha256": {k: _digest(v) for k, v in files.items()},
        "source_uncompressed_sha256": _digest(raw),
        "rows": len(rows),
        "runs": len(runs),
        "units": {
            "dt_ms": "ms",
            "native_v": "model units",
            "brian2_v": "model units (dimensionless Brian2 variable)",
            "native_u": "model units",
            "brian2_u": "model units",
            "input_model_units": "model units",
            "source_tick": "zero-based source tick index; end-of-step state and source spike index preserved",
        },
        "summaries": summaries,
        "spike_events": len(events),
        "outputs": {
            "trace.csv": _digest(trace.read_bytes()),
            "spikes.csv": _digest(event_path.read_bytes()),
        },
    }
    (target / "manifest.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return report
