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
        "gates": [
            {
                "id": "out",
                "op": "G_ADD",
                "phase": "evaluation",
                "group": "C03",
                "inputs": ["a", "b"],
                "params": {},
            }
        ],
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


# The following lowerer is a bounded engineering subset. It does not expose
# arbitrary user code, transcendental approximation, vector gates, or atomics.
SCALAR_OPS = frozenset(
    {
        "G_ADD",
        "G_MUL",
        "G_FMA",
        "G_CMP",
        "G_SEL",
        "G_AND",
        "G_OR",
        "G_XOR",
        "G_NOT",
        "G_INDEX",
        "G_GATHER",
        "G_OUT",
        "G_DELAY",
        "G_TIMER",
        "G_BAR",
    }
)


def lower_scalar_graph(graph: dict[str, Any]) -> dict[str, Any]:
    """Lower a validated DAG to a single-thread CUDA C++ logical tick.

    All data slots use IEEE binary64; integer signals must be exactly
    representable. Integer and Boolean type checks remain in the CPU reference
    for this engineering oracle. Invalid GPU LUT/digit/arithmetic values raise a
    device error flag, not a silently clipped output. No performance claim.
    """
    compiled = compile_graph(graph)
    nodes = {g["id"]: g for g in graph["gates"]}
    slots = {
        name: f"v{i}" for i, name in enumerate(graph["inputs"] + compiled["order"])
    }
    kinds = {
        name: f"k{i}" for i, name in enumerate(graph["inputs"] + compiled["order"])
    }
    delays = [key for key in compiled["order"] if nodes[key]["op"] == "G_DELAY"]
    if len(nodes) > 512:
        raise ValueError("engineering scalar graph limit is 512 gates")
    body = [
        'extern "C" __global__ void mhrn_scalar_tick(const double* in, const unsigned char* in_kind, double* state, unsigned char* state_kind, double* trace, unsigned char* trace_kind, unsigned int tick, unsigned int* err) {',
        "if (threadIdx.x || blockIdx.x) return;",
        "*err = 0;",
    ]
    for i, name in enumerate(graph["inputs"]):
        body.append(f"double {slots[name]} = in[{i}];")
        body.append(f"bool {kinds[name]} = in_kind[{i}] != 0;")
    delay_slots = {name: i for i, name in enumerate(delays)}
    for index, key in enumerate(compiled["order"]):
        gate = nodes[key]
        op = gate["op"]
        if op not in SCALAR_OPS:
            raise ValueError(f"CUDA scalar lowering unavailable for {op}")
        a = [slots[n] for n in gate["inputs"]]
        p = gate["params"]
        v = slots[key]
        k = kinds[key]
        ak = [kinds[n] for n in gate["inputs"]]
        kind_expr = "false"
        if op == "G_ADD":
            expr = f"__dadd_rn({a[0]}, {a[1]})"
            kind_expr = f"{ak[0]} && {ak[1]}"
        elif op == "G_MUL":
            expr = f"__dmul_rn({a[0]}, {a[1]})"
            kind_expr = f"{ak[0]} && {ak[1]}"
        elif op == "G_FMA":
            # CPU reference explicitly computes a*b+c, without fused rounding.
            expr = f"__dadd_rn(__dmul_rn({a[0]}, {a[1]}), {a[2]})"
            kind_expr = " && ".join(ak)
        elif op == "G_CMP":
            rel = {
                "gt": ">",
                "ge": ">=",
                "lt": "<",
                "le": "<=",
                "eq": "==",
                "ne": "!=",
            }[p.get("relation", "gt")]
            expr = f"(({a[0]} {rel} {a[1]}) ? 1.0 : 0.0)"
            kind_expr = "true"
        elif op == "G_SEL":
            expr = f"({a[0]} != 0.0 ? {a[1]} : {a[2]})"
            kind_expr = f"({a[0]} != 0.0 ? {ak[1]} : {ak[2]})"
        elif op in {"G_AND", "G_OR", "G_XOR", "G_NOT"}:
            kind_expr = "true"
            for x, xk in zip(a, ak):
                body.append(
                    f"if (!{xk} || ({x} != 0.0 && {x} != 1.0)) {{ *err={index+1}; return; }}"
                )
            if op == "G_NOT":
                expr = f"(1.0 - {a[0]})"
            else:
                symbol = {"G_AND": "&&", "G_OR": "||", "G_XOR": "!="}[op]
                expr = f"((({a[0]} != 0.0) {symbol} ({a[1]} != 0.0)) ? 1.0 : 0.0)"
        elif op == "G_INDEX":
            radix = int(p.get("radix", 2))
            if radix ** len(a) - 1 > 10**12:
                raise ValueError("radix exceeds finite exact reference domain")
            kind_expr = "true"
            for x, xk in zip(a, ak):
                body.append(
                    f"if (!{xk} || {x}<0.0 || {x}>={float(radix)} || floor({x})!={x}) {{ *err={index+1}; return; }}"
                )
            terms = [f"({x} * {float(radix**i)})" for i, x in enumerate(a)]
            expr = " + ".join(terms)
        elif op == "G_GATHER":
            table = p["table"]
            vals = ", ".join(float(t).hex() for t in table)
            body.append(f"const double lut{index}[] = {{{vals}}};")
            tags = ", ".join("true" if type(t) is int else "false" for t in table)
            body.append(f"const bool lut_kind{index}[] = {{{tags}}};")
            x = a[0]
            body.append(
                f"if ({x}<0.0 || {x}>{float(len(table)-1)}) {{ *err={index+1}; return; }}"
            )
            body.append(f"int low{index} = (int)floor({x});")
            if not p.get("interpolate", False):
                body.append(
                    f"if ({x} != (double)low{index}) {{ *err={index+1}; return; }}"
                )
                expr = f"lut{index}[low{index}]"
                kind_expr = f"lut_kind{index}[low{index}]"
            else:
                lo = f"lut{index}[low{index}]"
                hi = f"lut{index}[low{index}+1]"
                expr = f"({x} == (double)low{index} ? {lo} : __dadd_rn({lo}, __dmul_rn(__dadd_rn({hi}, -{lo}), __dadd_rn({x}, -(double)low{index}))))"
                kind_expr = (
                    f"({x} == (double)low{index} && lut_kind{index}[low{index}])"
                )
        elif op == "G_DELAY":
            expr = f"state[{delay_slots[key]}]"
            kind_expr = f"state_kind[{delay_slots[key]}] != 0"
        elif op in {"G_TIMER", "G_BAR"}:
            expr = "(double)tick"
            kind_expr = "true"
        else:  # G_OUT
            expr = a[0]
            kind_expr = ak[0]
        body.append(f"double {v} = {expr};")
        body.append(f"bool {k} = {kind_expr};")
        body.append(f"if ({k} && {v} == 0.0) {v} = 0.0;")
        body.append(
            f"if (!isfinite({v}) || fabs({v})>1e12) {{ *err={index+1}; return; }}"
        )
        body.append(f"trace[{index}] = {v};")
        body.append(f"trace_kind[{index}] = {k};")
    # Delay writes follow every evaluation, preserving previous-tick feedback.
    for key in delays:
        body.append(f"state[{delay_slots[key]}] = {slots[nodes[key]['inputs'][0]]};")
        body.append(
            f"state_kind[{delay_slots[key]}] = {kinds[nodes[key]['inputs'][0]]};"
        )
    body.append("}")
    return {
        "source": "\n".join(body) + "\n",
        "order": compiled["order"],
        "inputs": graph["inputs"],
        "delays": delays,
        "initial_delay": [float(nodes[k]["params"].get("initial", 0)) for k in delays],
        "initial_delay_kind": [
            int(type(nodes[k]["params"].get("initial", 0)) is int) for k in delays
        ],
        "config_sha256": compiled["sha256"],
        "gate_count": len(nodes),
        "classification": "Engineering Verification candidate",
    }
