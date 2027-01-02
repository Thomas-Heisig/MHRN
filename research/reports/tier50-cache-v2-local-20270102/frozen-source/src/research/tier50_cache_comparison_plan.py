"""Prospective exact parity and finite-window CPU cache comparison."""

from __future__ import annotations

from typing import Any

from src.research import tier50_cpu_latency_plan as base

SEEDS = (42401, 42402, 42403)
SIZES = (5000, 10000)
MODES = ("off", "on")
REPEATS = (0, 1)
CHECKPOINT_TICKS = (0, 32, 96, 160, 224, 288)
SCHEMA = "MHRN_TIER50_DIRTY_ORDERED_ADAPTER_PAIRED_V2"


def order(seed: int, repeat: int) -> tuple[str, str]:
    if seed not in SEEDS or repeat not in REPEATS:
        raise ValueError("Unregistered seed or repeat")
    return MODES if (seed + repeat) % 2 == 0 else ("on", "off")


def protocol() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "classification": "PROSPECTIVE_ENGINEERING_OPTIMIZATION_NOT_EVID",
        "implementation": "OrderedDirtySet adapter; native locked core unchanged, native sorted still allocates, no global monkeypatch. V1 QA rejected before freeze; no V1 measurements.",
        "seeds": list(SEEDS),
        "sizes": list(SIZES),
        "repeats": list(REPEATS),
        "modes": list(MODES),
        "rows": [
            {"seed": s, "neurons": n, "repeat": i, "order": list(order(s, i))}
            for n in SIZES
            for s in SEEDS
            for i in REPEATS
        ],
        "arms": 24,
        "warmup_ticks": base.WARMUP,
        "measured_ticks": base.MEASURED,
        "offsets": list(base.OFFSETS),
        "weight": base.WEIGHT,
        "input": "same base256 builder, same sampled eight sensory sources, injected 100 every16 ticks; debug invariants true",
        "checkpoints": list(CHECKPOINT_TICKS),
        "parity": "untimed two real native networks; equality of all semantic StepResult fields except core_step_ms, canonical full network digest at each fixed checkpoint, no dropped dirty IDs/ticks/events; exact parity required before timing",
        "timing_scope": "fresh network per counterbalanced serial arm in one process (RSS includes allocator); actual wall interval incl native injection + step + observation/RSS/per-tick record, no digest in timed phase; independently recorded spike/queue/event parity against both timed modes",
        "acceptance": "engineering only; all six paired semantic validations pass; at each size three seed means of two repeats; 5000 median relative wall-span improvement >=10%, no total missed-deadline regression; separate per-size 50Hz zero misses all six on arms",
        "limits": "finite 256-tick measurement not sustained guarantee, no CUDA/learning/EVID, extra cache memory measured; no change of debug invariants, logical time, or dirty record semantics",
    }
