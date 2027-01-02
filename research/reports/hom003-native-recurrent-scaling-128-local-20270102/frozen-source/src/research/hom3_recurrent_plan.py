"""Prospective direct RQ-HOM-001 native CPU protocol; no execution authority."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from random import Random
from typing import Any

from src.homeostasis.synaptic_scaling import SynapticScalingParameters

SCHEMA = "MHRN_HOM001_SYN_SCALING_CPU_V3_128_RECURRENT"
SEEDS = tuple(range(42601, 42613))
CONDITIONS = ("off_fixed", "closed_live", "open_yoked")
SOURCES = tuple(range(32))
TARGETS = tuple(range(32, 128))
PHASE_TICKS = 600
TOTAL_TICKS = 3 * PHASE_TICKS
PERIODS = (20, 10, 20)
CURRENT = 100.0
PARAMS = SynapticScalingParameters()
# Last 300 ms of each 600 ms phase, same duration across phases and arms.
MEASURE_WINDOWS = (3, 4, 5, 9, 10, 11, 15, 16, 17)


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def paired_donor(seed: int) -> int:
    if seed not in SEEDS:
        raise ValueError("Unregistered seed")
    return SEEDS[(SEEDS.index(seed) + 1) % len(SEEDS)]


def wiring(seed: int) -> list[tuple[int, int, float, int]]:
    if seed not in SEEDS:
        raise ValueError("Unregistered seed")
    rng = Random(seed)
    return [
        (source, target, float(rng.randint(10, 14)), rng.randint(1, 3))
        for target in TARGETS
        for source in sorted(rng.sample(SOURCES, 4))
    ]


def recurrent_wiring(seed: int) -> list[tuple[int, int, float, int]]:
    if seed not in SEEDS:
        raise ValueError("Unregistered seed")
    rng = Random(seed ^ 0x484F4D33)
    return [
        (source, target, float(rng.randint(3, 5)), rng.randint(1, 3))
        for i, target in enumerate(TARGETS)
        for source in sorted(
            (TARGETS[(i - 1) % len(TARGETS)], TARGETS[(i + 1) % len(TARGETS)])
        )
    ]


def stimulus(seed: int) -> list[list[int]]:
    if seed not in SEEDS:
        raise ValueError("Unregistered seed")
    rng = Random(seed ^ 0x484F4D31)
    offset = {s: rng.randrange(20) for s in SOURCES}
    return [
        [
            s
            for s in SOURCES
            if tick % PERIODS[tick // PHASE_TICKS]
            == offset[s] % PERIODS[tick // PHASE_TICKS]
        ]
        for tick in range(TOTAL_TICKS)
    ]


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "research_question": "RQ-HOM-001",
        "classification": "PROSPECTIVE_LOCAL_DEVELOPMENT_DATA_NOT_EVID",
        "authority": "No execution authority; source and full regression freeze required before actual run",
        "seeds": list(SEEDS),
        "conditions": list(CONDITIONS),
        "execution_order": ["closed_live", "off_fixed", "open_yoked"],
        "source_ids": list(SOURCES),
        "target_ids": list(TARGETS),
        "neurons": 128,
        "synapses": 576,
        "scaled_afferents": 384,
        "fixed_recurrent_synapses": 192,
        "native_ticks_per_arm": TOTAL_TICKS,
        "arms": len(SEEDS) * len(CONDITIONS),
        "native_ticks_total": len(SEEDS) * len(CONDITIONS) * TOTAL_TICKS,
        "model": "native CPU isolated regular-spiking Izhikevich, dt 1 ms",
        "disabled": [
            "intrinsic threshold adaptation",
            "intrinsic homeostasis",
            "energy dynamics",
            "traces",
            "STDP",
            "reward",
            "growth",
            "pruning",
            "external target drive",
        ],
        "phase_ticks": PHASE_TICKS,
        "input_periods": list(PERIODS),
        "input_current": CURRENT,
        "scaling": asdict(PARAMS),
        "measured_windows": list(MEASURE_WINDOWS),
        "raw_observations": [
            "exact source pulses and spike IDs per tick",
            "post-step native voltage and adaptation arrays (128 each)",
            "all window counts, factors and native edge weight transitions",
            "native delivered recurrence events exactly from pre-step ring slot, recurrent edge weights at each window",
            "process RSS per window (descriptive, not primary)",
        ],
        "schedule": [
            {
                "seed": s,
                "wiring": [list(edge) for edge in wiring(s)],
                "recurrent_wiring": [list(edge) for edge in recurrent_wiring(s)],
                "pulse_train": stimulus(s),
                "donor": paired_donor(s),
            }
            for s in SEEDS
        ],
        "primary": {
            "unit": "seed",
            "endpoint": "mean absolute per-target rate error across three last-300-ms phase windows, equal targets and phases",
            "comparisons": ["closed_live vs off_fixed", "closed_live vs open_yoked"],
            "direction": "lower error",
            "minimum_relative_reduction": 0.2,
            "alpha": 0.05,
            "test": "one-sided exact paired sign-flip, Holm across both comparisons",
            "non_silence": "all closed_live seeds have at least one target spike in each measured phase; no claim if this guard fails",
            "recurrent_delivery_guard": "all closed_live seeds have at least one actually delivered recurrent event in each measured phase; fixed recurrence weights and delays unchanged",
        },
        "controls": {
            "off_fixed": "factors exactly 1",
            "closed_live": "own observed prior 100-ms per-target spike counts",
            "open_yoked": "same-index target factors replay from next seed closed arm, never from recipient output",
        },
        "exclusions": "No seed/arm replacement, no selective exclusion. Missing/invalid raw tick or weight trace invalidates complete campaign. No parameter tuning after data.",
        "stops": {
            "reserve_ram_bytes": 4294967296,
            "reserve_disk_bytes": 8589934592,
            "wall_seconds": 2700,
            "invalid_finite_or_topology": "stop and retain original partials",
        },
        "interpretation_limit": "128-neuron native recurrent excitatory ring with fixed recurrent weights and adaptive source afferents; new seeds, not a recurrent-vs-feedforward causal contrast; not canonical runtime integration, not biology, general stability, recurrent learning or consciousness. Existing threshold/energy regulator and synaptic scaling are distinct.",
    }
