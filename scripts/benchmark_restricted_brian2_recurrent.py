#!/usr/bin/env python3
"""Restricted non-plastic recurrent Brian2 Synapses engineering adapter.

Fixed dimensionless four-cell directed ring only; no arbitrary equations, scientific
catalog registration, data promotion, plasticity, or broad performance claim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import time
import tracemalloc
from pathlib import Path
from threading import current_thread, main_thread
from typing import Any

import numpy as np

from src.acceleration.cuda.recurrent.state import stable_digest
from src.core.network import Brain5DConfig, NeuralNetwork, SimulationConfig
from src.core.neuron import NeuronConfig
from src.core.synapse import SynapseConfig
from src.verification.parity import exact_spike_parity, state_vector_parity

ROOT = Path(__file__).resolve().parents[1]
# Separate, fixed adapter fixture; do not mutate the previously locked Stage-1 manifests.
FIXTURE: dict[str, Any] = {
    "schema_version": 1,
    "neurons": 4,
    "ticks": 12,
    "dt_ms": 1.0,
    "brian2_version": "2.10.1",
    "target": "numpy",
    "edges": [[0, 1, 55.0, 1], [1, 2, 55.0, 2], [2, 3, 55.0, 1], [3, 0, 55.0, 2]],
    "external_currents": [[100.0, 0.0, 0.0, 0.0]] + [[0.0] * 4 for _ in range(11)],
    "delay_mapping": "Brian2 event delay=(MHRN integer delay ticks - 1)*ms; store pending current after integration and consume next start",
    "units": "dimensionless numeric mapping; dt=1 ms; not physiological equivalence",
    "rng": "no stochastic input or topology; explicit directed graph",
    "plasticity": False,
    "absolute_tolerance": 1e-12,
}
FIXTURE_SHA256 = "2872001693b02412f2c0492cf77dc1a493df27b37937696b5023d177eb578789"
STATE_FIELDS = ("v", "u", "threshold_adaptation", "firing_rate_estimate")


def _config() -> NeuronConfig:
    return NeuronConfig(
        model="izhikevich-2003",
        dt_ms=1.0,
        a=0.02,
        b=0.2,
        c=-65.0,
        d=8.0,
        initial_v=-65.0,
        initial_u=-13.0,
        izhikevich_threshold=30.0,
        refractory_ticks=0,
        threshold_adaptation_rate=0.01,
        threshold_adaptation_decay=0.999,
        target_rate_hz=10.0,
        firing_rate_tau_ms=1000.0,
        homeostasis_learning_rate=0.001,
        enable_threshold_adaptation=True,
        enable_energy_dynamics=True,
        enable_traces=True,
        enable_homeostasis=True,
    )


def _run_native() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    started = time.perf_counter()
    net = NeuralNetwork(
        Brain5DConfig(
            dimensions=(4, 1, 1, 1, 1),
            simulation=SimulationConfig(dt_ms=1.0, max_delay=2),
            neuron=_config(),
            synapse=SynapseConfig(w_min=0.0, w_max=200.0),
        ),
        random.Random(1),
    )
    build = time.perf_counter() - started
    started = time.perf_counter()
    ids = [net.add_neuron((i, 0, 0, 0, 0)) for i in range(4)]
    for pre, post, weight, delay in FIXTURE["edges"]:
        net.connect(ids[pre], ids[post], weight=weight, delay=delay)
    init = time.perf_counter() - started
    rows = []
    started = time.perf_counter()
    for tick, currents in enumerate(FIXTURE["external_currents"]):
        for neuron, current in zip(ids, currents, strict=True):
            if current:
                net.inject_current(neuron, current)
        result = net.step()
        rows.append(
            {
                "tick": tick,
                "spike_ids": [
                    i for i, nid in enumerate(ids) if nid in result.spike_ids
                ],
                "delivered_events": result.delivered_events,
                **{
                    field: [float(getattr(net.neurons[nid], field)) for nid in ids]
                    for field in STATE_FIELDS
                },
            }
        )
    return rows, {
        "build_seconds": build,
        "initialization_seconds": init,
        "simulation_and_capture_seconds": time.perf_counter() - started,
        "codegen_preparation_seconds": None,
    }


def _run_brian2() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if current_thread() is not main_thread():
        raise RuntimeError(
            "Brian2 engineering reference requires a dedicated main thread"
        )
    import brian2 as b

    if str(b.__version__) != FIXTURE["brian2_version"]:
        raise RuntimeError("Brian2 version does not match restricted fixture")
    b.start_scope()
    previous_target = b.prefs.codegen.target
    try:
        b.prefs.codegen.target = "numpy"
        started = time.perf_counter()
        external = b.TimedArray(
            np.array(FIXTURE["external_currents"], dtype=np.float64), dt=b.ms
        )
        group = b.NeuronGroup(
            4,
            model="""
            v : 1
            u : 1
            current : 1
            pending_current : 1
            pending_events : integer
            delivered_events : integer
            threshold_adaptation : 1
            firing_rate_estimate : 1
            spike_seen : integer
            """,
            threshold="v >= 30 + threshold_adaptation",
            reset="""
            v = -65
            u = u + 8
            threshold_adaptation = threshold_adaptation + 0.01
            spike_seen = 1
            """,
            dt=b.ms,
            namespace={"external": external},
        )
        group.run_regularly(
            """
            spike_seen = 0
            current = external(t, i) + pending_current
            delivered_events = pending_events
            pending_current = 0
            pending_events = 0
            """,
            dt=b.ms,
            when="start",
            order=-10,
        )
        group.run_regularly(
            """
            v = v + 0.5 * (0.04*v*v + 5*v + 140 - u + current)
            v = v + 0.5 * (0.04*v*v + 5*v + 140 - u + current)
            u = u + 0.02 * (0.2*v - u)
            """,
            dt=b.ms,
            when="groups",
            order=-1,
        )
        group.run_regularly(
            """
            firing_rate_estimate = exp(-0.001)*firing_rate_estimate + spike_seen*(1-exp(-0.001))*1000
            threshold_adaptation = threshold_adaptation * 0.999
            threshold_adaptation = clip(threshold_adaptation + 0.001*(firing_rate_estimate - 10), -10, 10)
            """,
            dt=b.ms,
            when="after_resets",
            order=1,
        )
        synapses = b.Synapses(
            group,
            group,
            model="weight : 1",
            on_pre="pending_current_post += weight; pending_events_post += 1",
            dt=b.ms,
        )
        monitor = b.StateMonitor(
            group,
            (*STATE_FIELDS, "spike_seen", "delivered_events"),
            record=True,
            when="end",
        )
        network = b.Network(group, synapses, monitor)
        build = time.perf_counter() - started
        started = time.perf_counter()
        group.v = -65.0
        group.u = -13.0
        group.threshold_adaptation = 0.0
        group.firing_rate_estimate = 0.0
        group.current = 0.0
        group.pending_current = 0.0
        group.pending_events = 0
        group.delivered_events = 0
        group.spike_seen = 0
        edges = FIXTURE["edges"]
        synapses.connect(i=[edge[0] for edge in edges], j=[edge[1] for edge in edges])
        synapses.weight = [edge[2] for edge in edges]
        synapses.delay = np.array([edge[3] - 1 for edge in edges], dtype=float) * b.ms
        init = time.perf_counter() - started
        started = time.perf_counter()
        network.run(0 * b.ms)
        preparation = time.perf_counter() - started
        started = time.perf_counter()
        network.run(FIXTURE["ticks"] * b.ms)
        simulation = time.perf_counter() - started
        rows = []
        for tick in range(len(monitor.t)):
            rows.append(
                {
                    "tick": tick,
                    "spike_ids": [i for i in range(4) if monitor.spike_seen[i, tick]],
                    "delivered_events": sum(
                        int(x) for x in monitor.delivered_events[:, tick]
                    ),
                    **{
                        field: [float(x) for x in getattr(monitor, field)[:, tick]]
                        for field in STATE_FIELDS
                    },
                }
            )
        return rows, {
            "build_seconds": build,
            "initialization_seconds": init,
            "codegen_preparation_seconds": preparation,
            "simulation_and_capture_seconds": simulation,
        }
    finally:
        b.prefs.codegen.target = previous_target


def compare(
    native: list[dict[str, Any]], reference: list[dict[str, Any]]
) -> dict[str, Any]:
    ticks, cells = FIXTURE["ticks"], FIXTURE["neurons"]
    for rows in (native, reference):
        if len(rows) != ticks or [row["tick"] for row in rows] != list(range(ticks)):
            raise ValueError("incomplete restricted trajectory")
        for row in rows:
            if row["spike_ids"] != sorted(set(row["spike_ids"])) or any(
                type(i) is not int or not 0 <= i < cells for i in row["spike_ids"]
            ):
                raise ValueError("invalid spike identity")
            if type(row["delivered_events"]) is not int or row["delivered_events"] < 0:
                raise ValueError("invalid delivery count")
            for field in STATE_FIELDS:
                if len(row[field]) != cells or not all(
                    type(v) in (float, int) and math.isfinite(v) for v in row[field]
                ):
                    raise ValueError("invalid or nonfinite state observation")

    def events(rows: list[dict[str, Any]]) -> list[tuple[int, int]]:
        return [(row["tick"], index) for row in rows for index in row["spike_ids"]]

    native_events, ref_events = events(native), events(reference)
    d1 = exact_spike_parity(native_events, ref_events)
    d2 = {
        field: state_vector_parity(
            [value for row in native for value in row[field]],
            [value for row in reference for value in row[field]],
            tolerance=FIXTURE["absolute_tolerance"],
        )
        for field in STATE_FIELDS
    }
    deliveries_match = [r["delivered_events"] for r in native] == [
        r["delivered_events"] for r in reference
    ]
    active = bool(
        native_events and ref_events and sum(r["delivered_events"] for r in native) > 0
    )
    return {
        "passed": active
        and deliveries_match
        and d1.passed
        and all(x.passed for x in d2.values()),
        "nonempty_activity": active,
        "delivery_counts_match": deliveries_match,
        "spikes": d1.to_mapping(),
        "state": {field: result.to_mapping() for field, result in d2.items()},
    }


def run_fixture() -> dict[str, Any]:
    if stable_digest(FIXTURE) != FIXTURE_SHA256:
        raise ValueError("restricted fixture changed; refuse execution")
    if tracemalloc.is_tracing():
        raise RuntimeError(
            "run in a clean process for isolated Python allocation measurements"
        )
    data = {}
    timing = {}
    for name, run in (("native", _run_native), ("brian2", _run_brian2)):
        tracemalloc.start()
        try:
            rows, phases = run()
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        data[name] = rows
        timing[name] = {**phases, "python_peak_memory_bytes": peak}
    checks = compare(data["native"], data["brian2"])
    return {
        "classification": "ENGINEERING_VERIFICATION",
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "fixture": FIXTURE,
        "fixture_sha256": stable_digest(FIXTURE),
        "checks": checks,
        "passed": checks["passed"],
        "raw": data,
        "timing": timing,
        "provenance": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "source_sha256": {
                rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
                for rel in (
                    "scripts/benchmark_restricted_brian2_recurrent.py",
                    "src/core/network.py",
                    "src/core/neuron.py",
                    "src/core/neuron_models.py",
                    "src/core/synapse.py",
                )
            },
        },
        "limitations": [
            "Fixed four-cell recurrent Synapses mapping only; no plasticity, framework parity claim, DATA/EVID or biological equivalence.",
            "Reference codegen preparation via zero-duration run; simulation includes monitoring/dispatch; native simulation includes Python capture. Python tracemalloc is not RSS.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("report path already exists")
    try:
        report = run_fixture()
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        report = {
            "classification": "ENGINEERING_VERIFICATION",
            "scientific_evidence": False,
            "automatic_evidence_promotion": False,
            "fixture_sha256": FIXTURE_SHA256,
            "status": "failed",
            "passed": False,
            "error": {"type": type(exc).__name__, "message": str(exc)},
        }
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
