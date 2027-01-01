"""Narrow, typed binary64 CUDA lowering for a single G_ADD signal graph.

This is an isolated engineering reference, not a general graph executor.
Unsupported graphs fail closed and no DATA or EVID is produced.
"""
from __future__ import annotations

import math
from typing import Any

from .signal_gate_graph import compile_graph


def add_graph() -> dict[str, Any]:
    return {
        "inputs": ["a", "b"],
        "gates": [{"id": "out", "op": "G_ADD", "phase": "evaluation",
                   "group": "C03", "inputs": ["a", "b"], "params": {}}],
        "outputs": ["out"],
    }


def lower_add_graph(graph: dict[str, Any]) -> str:
    """Emit one scalar add.rn.f64 for the exact typed single-gate fixture."""
    compile_graph(graph)
    if graph != add_graph():
        raise ValueError("CUDA lowering unavailable for this graph")
    return """// C03 engineering-only exact scalar G_ADD, IEEE binary64 RN.
.version 7.1
.target sm_86
.address_size 64
.visible .entry mhrn_c03_add(
    .param .f64 a,
    .param .f64 b,
    .param .u64 out
) {
    .reg .b64 %ptr;
    .reg .f64 %f<4>;
    ld.param.f64 %f1, [a];
    ld.param.f64 %f2, [b];
    ld.param.u64 %ptr, [out];
    add.rn.f64 %f3, %f1, %f2;
    st.global.f64 [%ptr], %f3;
    ret;
}
"""


def validate_frame(a: float, b: float) -> None:
    """The CPU reference itself bounds inputs and outputs to finite 1e12."""
    if type(a) is not float or type(b) is not float:
        raise ValueError("binary64 float operands required")
    if any(not math.isfinite(x) or abs(x) > 1e12 for x in (a, b, a + b)):
        raise ValueError("operand or output outside finite CPU-reference bound")
