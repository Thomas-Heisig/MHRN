"""Typed, executable CPU signal-gate reference; not canonical CUDA or evidence."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from copy import deepcopy
from typing import Any

from .cuda.pan_compiler import GateType

OPS = {
    "G_AND": (2, 2),
    "G_OR": (2, 2),
    "G_XOR": (2, 2),
    "G_NOT": (1, 1),
    "G_ADD": (2, 2),
    "G_MUL": (2, 2),
    "G_FMA": (3, 3),
    "G_CMP": (2, 2),
    "G_SEL": (3, 3),
    "G_EXP": (1, 1),
    "G_TANH": (1, 1),
    "G_INDEX": (1, 8),
    "G_GATHER": (1, 1),
    "G_OUT": (1, 1),
    "G_TIMER": (0, 0),
    "G_DELAY": (1, 1),
    "G_BAR": (0, 0),
    "G_DOT": (2, 2),
    "G_ARGMAX": (1, 1),
}
# G_SYNC, G_ATOM, G_HASH, G_SHUFFLE need an explicit backend contract.
PARAMS = {
    "G_CMP": ("relation",),
    "G_GATHER": ("table", "interpolate"),
    "G_DELAY": ("initial",),
    "G_INDEX": ("radix",),
}
PHASES = ("input", "transfer", "evaluation", "plasticity", "synchronization")
MAX_GATES = 4096


def _digest(obj: object) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def catalog() -> dict[str, Any]:
    # Physical receipts verify selected operations as parts of the bounded
    # engineering fixtures, never arbitrary user graphs or scientific evidence.
    physical = {
        "G_ADD",
        "G_BAR",
        "G_CMP",
        "G_DELAY",
        "G_FMA",
        "G_GATHER",
        "G_INDEX",
        "G_MUL",
        "G_OUT",
        "G_SEL",
    }
    lowered = physical | {"G_AND", "G_OR", "G_XOR", "G_NOT", "G_TIMER"}

    def cuda_status(op: str) -> str:
        if op in physical:
            return "scoped physical engineering reference; arbitrary graph unverified"
        if op in lowered:
            return "bounded scalar lowering implemented; no physical fixture result"
        return "no verified CUDA lowering for this operation"

    return {
        "phases": PHASES,
        "operations": [
            {
                "id": op.value,
                "cpu_reference": op.value in OPS,
                "arity": OPS.get(op.value),
                "parameters": PARAMS.get(op.value, ()),
                "cuda_status": cuda_status(op.value),
                "cuda_scalar_lowering": op.value in lowered,
            }
            for op in GateType
        ],
        "max_gates": MAX_GATES,
        "engineering_receipts": {
            "classification": "Engineering Verification",
            "scientific_evidence": False,
            "arbitrary_graph_cuda_verified": False,
            "scalar_add": {
                "runs": 1000,
                "matches": 1000,
                "source": "516d2a58d9092a7125e52cd35e386fce9a865aaa",
            },
            "extended_graphs": {
                "gate_counts": [44, 149, 181],
                "runs_each": 100,
                "matches_each": 100,
                "source": "0760de881eaf08bf30352552c7c367da4b10f6ad",
            },
            "n2_active": {
                "gate_count": 14,
                "runs": 100,
                "matches": 100,
                "source": "3e0edff87776524e035d8085d3431954b5ed1159",
            },
            "focused_cluster": {
                "gate_count": 110,
                "runs": 100,
                "matches": 100,
                "source": "1ceba4d72c957bce23caddc1c76c31a83c53fb6d",
            },
            "scope": "Physical RTX3060 typed scalar references; this dashboard displays CPU traces; native CUDA runtime is not generalized.",
        },
    }


def compile_graph(config: dict[str, Any]) -> dict[str, Any]:
    """Validate graph, compile within-tick DAG, keep delayed edges separate."""
    _digest(config)
    if not isinstance(config, dict) or set(config) != {"inputs", "gates", "outputs"}:
        raise ValueError("graph needs inputs, gates, outputs")
    names = config["inputs"]
    gates = config["gates"]
    outputs = config["outputs"]
    if (
        not isinstance(names, list)
        or not names
        or len(names) > 1024
        or not all(isinstance(n, str) and n for n in names)
        or len(set(names)) != len(names)
        or not isinstance(gates, list)
        or not 1 <= len(gates) <= MAX_GATES
        or not isinstance(outputs, list)
        or not outputs
    ):
        raise ValueError("invalid graph input/gate/output list")
    by_id: dict[str, dict[str, Any]] = {}
    for g in gates:
        if not isinstance(g, dict) or set(g) != {
            "id",
            "op",
            "phase",
            "inputs",
            "params",
            "group",
        }:
            raise ValueError("invalid gate shape")
        key = g["id"]
        if not isinstance(key, str) or not key or key in by_id or key in names:
            raise ValueError("duplicate or invalid gate id")
        op = g["op"]
        if op not in OPS or g["phase"] not in PHASES or not isinstance(g["group"], str):
            raise ValueError("operation unavailable or invalid phase")
        refs, params = g["inputs"], g["params"]
        if not isinstance(refs, list) or not OPS[op][0] <= len(refs) <= OPS[op][1]:
            raise ValueError("gate arity mismatch: " + key)
        if not isinstance(params, dict) or set(params) - set(PARAMS.get(op, ())):
            raise ValueError("unrecognized gate parameters: " + key)
        if op == "G_CMP" and params.get("relation", "gt") not in (
            "gt",
            "ge",
            "lt",
            "le",
            "eq",
            "ne",
        ):
            raise ValueError("invalid comparison")
        if op == "G_GATHER":
            table = params.get("table")
            if (
                not isinstance(table, list)
                or not 1 <= len(table) <= 65536
                or any(type(v) not in (int, float) or not 0 <= v <= 255 for v in table)
                or type(params.get("interpolate", False)) is not bool
            ):
                raise ValueError("invalid LUT")
        if op == "G_INDEX" and (
            type(params.get("radix", 2)) is not int
            or not 2 <= params.get("radix", 2) <= 256
        ):
            raise ValueError("invalid radix")
        if op == "G_DELAY" and type(params.get("initial", 0)) not in (int, float):
            raise ValueError("delay initial must be numeric")
        by_id[key] = g
    known = set(names) | set(by_id)
    for g in gates:
        if any(not isinstance(ref, str) or ref not in known for ref in g["inputs"]):
            raise ValueError("unknown signal: " + g["id"])
    if any(not isinstance(ref, str) or ref not in known for ref in outputs):
        raise ValueError("unknown output")
    order: list[str] = []
    ready = set(names)
    remaining = list(gates)
    while remaining:
        next_group = [
            g for g in remaining if g["op"] == "G_DELAY" or set(g["inputs"]) <= ready
        ]
        if not next_group:
            raise ValueError("instantaneous cycle: insert explicit one-tick delay")
        next_group.sort(key=lambda g: (PHASES.index(g["phase"]), g["id"]))
        next_group = [g for g in next_group if g["phase"] == next_group[0]["phase"]]
        order.extend(g["id"] for g in next_group)
        ready.update(g["id"] for g in next_group)
        remaining = [g for g in remaining if g["id"] not in ready]
    for g in gates:
        if g["op"] != "G_DELAY" and any(
            ref in by_id
            and PHASES.index(by_id[ref]["phase"]) > PHASES.index(g["phase"])
            for ref in g["inputs"]
        ):
            raise ValueError(
                "later phase feeds earlier phase without delay: " + g["id"]
            )
    return {
        "config": deepcopy(config),
        "order": order,
        "sha256": _digest(config),
        "gate_count": len(gates),
        "phases": dict(Counter(g["phase"] for g in gates)),
        "dependencies": [
            {"source": ref, "target": g["id"], "delay_ticks": int(g["op"] == "G_DELAY")}
            for g in gates
            for ref in g["inputs"]
        ],
        "status": "CPU_REFERENCE_EXECUTABLE",
        "scientific_evidence": False,
        "cuda_verified": False,
    }


def _evaluate(op: str, a: list[Any], p: dict[str, Any], tick: int) -> Any:
    if op in ("G_AND", "G_OR", "G_XOR", "G_NOT"):
        if any(type(x) not in (int, bool) or x not in (0, 1) for x in a):
            raise ValueError("Boolean gate needs 0/1")
        if op == "G_AND":
            return int(a[0] and a[1])
        if op == "G_OR":
            return int(a[0] or a[1])
        if op == "G_XOR":
            return a[0] ^ a[1]
        return 1 - a[0]
    if op == "G_ADD":
        return a[0] + a[1]
    if op == "G_MUL":
        return a[0] * a[1]
    if op == "G_FMA":
        return a[0] * a[1] + a[2]
    if op == "G_CMP":
        x, y = a
        return int(
            {
                "gt": x > y,
                "ge": x >= y,
                "lt": x < y,
                "le": x <= y,
                "eq": x == y,
                "ne": x != y,
            }[p.get("relation", "gt")]
        )
    if op == "G_SEL":
        return a[1] if a[0] else a[2]
    if op == "G_EXP":
        return math.exp(a[0])
    if op == "G_TANH":
        return math.tanh(a[0])
    if op == "G_INDEX":
        radix = p.get("radix", 2)
        if any(type(v) not in (int, bool) or not 0 <= v < radix for v in a):
            raise ValueError("index digit outside radix")
        return sum(v * radix**i for i, v in enumerate(a))
    if op == "G_GATHER":
        index = a[0]
        table = p["table"]
        if not 0 <= index <= len(table) - 1:
            raise ValueError("LUT index outside table")
        low = math.floor(index)
        if index == low:
            return table[low]
        if not p.get("interpolate", False):
            raise ValueError("noninteger index without interpolation")
        return table[low] + (table[low + 1] - table[low]) * (index - low)
    if op == "G_OUT":
        return a[0]
    if op == "G_TIMER":
        return tick
    if op == "G_BAR":
        return tick  # logical marker, NOT a GPU barrier
    if op == "G_DOT":
        if (
            not isinstance(a[0], list)
            or not isinstance(a[1], list)
            or len(a[0]) != len(a[1])
        ):
            raise ValueError("dot needs equal vectors")
        return sum(x * y for x, y in zip(*a))
    if op == "G_ARGMAX":
        if not isinstance(a[0], list) or not a[0]:
            raise ValueError("argmax needs vector")
        return max(range(len(a[0])), key=a[0].__getitem__)
    raise ValueError("unsupported operation")


def run_reference(
    graph: dict[str, Any], frames: list[dict[str, Any]]
) -> dict[str, Any]:
    """Pure bounded CPU trace. No persistence, implicit training or evidence."""
    receipt = compile_graph(graph)
    if (
        not isinstance(frames, list)
        or not 1 <= len(frames) <= 100
        or len(frames) * len(graph["gates"]) > 100000
    ):
        raise ValueError("reference trace budget exceeded")
    by_id = {g["id"]: g for g in graph["gates"]}
    state = {
        g["id"]: g["params"].get("initial", 0)
        for g in graph["gates"]
        if g["op"] == "G_DELAY"
    }
    traces: list[dict[str, Any]] = []
    for tick, frame in enumerate(frames):
        if not isinstance(frame, dict) or set(frame) != set(graph["inputs"]):
            raise ValueError("one value per input required")

        def valid(v: Any) -> bool:
            return bool(
                type(v) in (int, float)
                and math.isfinite(v)
                and abs(v) <= 1e12
                or isinstance(v, list)
                and len(v) <= 1024
                and all(
                    type(x) in (int, float) and math.isfinite(x) and abs(x) <= 1e12
                    for x in v
                )
            )

        if not all(valid(v) for v in frame.values()):
            raise ValueError("invalid input value")
        values = dict(frame)
        for key in receipt["order"]:
            g = by_id[key]
            if g["op"] == "G_DELAY":
                result = state[key]
            else:
                result = _evaluate(
                    g["op"], [values[x] for x in g["inputs"]], g["params"], tick
                )
            if not valid(result):
                raise ValueError("nonfinite or excessive signal: " + key)
            values[key] = result
        state = {
            g["id"]: values[g["inputs"][0]]
            for g in graph["gates"]
            if g["op"] == "G_DELAY"
        }
        traces.append(
            {
                "tick": tick,
                "signals": {key: values[key] for key in receipt["order"]},
                "outputs": {key: values[key] for key in graph["outputs"]},
            }
        )
    return {
        "config_sha256": receipt["sha256"],
        "traces": traces,
        "status": "CPU_REFERENCE_TRACE",
        "scientific_evidence": False,
        "cuda_verified": False,
    }


def example_graph() -> dict[str, Any]:
    """Five-neuron, nine-synapse scaffold with causal feedback, explicit LUT contents."""
    g: list[dict[str, Any]] = []
    inputs = [
        "b0",
        "b1",
        "b2",
        "b3",
        "bias",
        "zero",
        "threshold",
        "w1",
        "w2",
        "w3",
        "w4",
        "w5",
        "w6",
        "w7",
        "w8",
        "w9",
    ]

    def add(
        id: str, op: str, phase: str, refs: list[str], group: str, **params: Any
    ) -> str:
        g.append(
            dict(id=id, op=op, phase=phase, inputs=refs, group=group, params=params)
        )
        return id

    add("N1.index", "G_INDEX", "input", ["b0", "b1", "b2", "b3"], "N1")
    add("N1.out2", "G_OUT", "input", ["b0"], "N1")
    add("N1.out3", "G_OUT", "input", ["b1"], "N1")
    edges = [
        ("N1.out2", "N2"),
        ("N1.out3", "N3"),
        ("N2.spike", "N4"),
        ("N3.spike", "N4"),
        ("N2.spike", "N5"),
        ("N3.spike", "N5"),
        ("N4.spike", "N5"),
        ("N4.spike", "N2"),
        ("N4.spike", "N3"),
    ]
    incoming: dict[str, list[str]] = {name: [] for name in ("N2", "N3", "N4", "N5")}
    for i, (src, dst) in enumerate(edges, 1):
        key = "S" + str(i)
        delayed = add(key + ".delay", "G_DELAY", "transfer", [src], key, initial=0)
        sig = add(key + ".weighted", "G_MUL", "transfer", [delayed, "w" + str(i)], key)
        # Negative synapses reduce rather than set input bit. Explicit negative
        # channel drives the inhibitory bit; exact magnitude is visible in trace.
        rel = "lt" if i >= 7 else "gt"
        bit = add(key + ".bit", "G_CMP", "transfer", [sig, "zero"], key, relation=rel)
        incoming[dst].append(bit)
    for name in incoming:
        bits = incoming[name] + ["bias"]
        while len(bits) < 4:
            bits.append("zero")
        index = add(name + ".index", "G_INDEX", "evaluation", bits, name)
        n_excit = sum(1 for i, (_, dst) in enumerate(edges, 1) if dst == name and i < 7)
        n_inhib = len(incoming[name]) - n_excit
        table = [
            min(
                255,
                max(
                    0,
                    100 * sum((k >> i) & 1 for i in range(n_excit))
                    - 100
                    * sum((k >> i) & 1 for i in range(n_excit, n_excit + n_inhib)),
                ),
            )
            for k in range(16)
        ]
        val = add(
            name + ".analog",
            "G_GATHER",
            "evaluation",
            [index],
            name,
            table=table,
            interpolate=False,
        )
        add(
            name + ".spike",
            "G_CMP",
            "evaluation",
            [val, "threshold"],
            name,
            relation="gt",
        )
    add("cluster.tick", "G_BAR", "synchronization", [], "Cluster")
    add("cluster.output", "G_OUT", "synchronization", ["N5.analog"], "Cluster")
    return {"inputs": inputs, "gates": g, "outputs": ["cluster.output", "N5.spike"]}


def example_frame() -> dict[str, Any]:
    return dict(
        b0=1,
        b1=1,
        b2=0,
        b3=0,
        bias=1,
        zero=0,
        threshold=99,
        w1=4,
        w2=4,
        w3=2,
        w4=2,
        w5=4,
        w6=4,
        w7=-3,
        w8=-2,
        w9=-2,
    )


def learning_example_graph() -> dict[str, Any]:
    """Candidate gate-level trace STDP + signed eligibility, with analog lookup.

    Hand-authored initial tables. Reward is an explicit input, not a learned
    objective. Each mutable weight has one writer and delayed readback.
    """
    graph = example_graph()
    gates = graph["gates"]
    graph["inputs"] = [
        key for key in graph["inputs"] if key not in {"w1", "w2", "w5", "w6"}
    ]
    graph["inputs"] += [
        "minus_one",
        "a_plus",
        "a_minus",
        "trace_decay",
        "eligibility_decay",
        "reward",
        "reward_gain",
        "w_min",
        "w_max",
        "idx_max",
        "idx_gain",
        "idx_offset",
    ]

    def add(
        id: str, op: str, phase: str, refs: list[str], group: str, **params: Any
    ) -> str:
        gates.append(
            dict(id=id, op=op, phase=phase, inputs=refs, group=group, params=params)
        )
        return id

    def clamp(key: str, value: str, low: str, high: str, phase: str, group: str) -> str:
        a = add(key + ".lower_cmp", "G_CMP", phase, [value, low], group, relation="lt")
        b = add(key + ".lower", "G_SEL", phase, [a, low, value], group)
        c = add(key + ".upper_cmp", "G_CMP", phase, [b, high], group, relation="gt")
        return add(key + ".upper", "G_SEL", phase, [c, high, b], group)

    # Replace binary-index readout with real signed weighted analog input.
    for neuron, ids in {
        "N2": [1, 8],
        "N3": [2, 9],
        "N4": [3, 4],
        "N5": [5, 6, 7],
    }.items():
        values = [f"S{i}.weighted" for i in ids]
        total = values[0]
        for j, value in enumerate(values[1:]):
            total = add(
                f"{neuron}.sum{j}", "G_ADD", "evaluation", [total, value], neuron
            )
        idx = add(
            neuron + ".continuous_idx",
            "G_FMA",
            "evaluation",
            [total, "idx_gain", "idx_offset"],
            neuron,
        )
        idx = clamp(
            neuron + ".index_clamp", idx, "zero", "idx_max", "evaluation", neuron
        )
        target = next(g for g in gates if g["id"] == neuron + ".analog")
        target["inputs"] = [idx]
        target["params"] = {
            "table": [round(i * 255 / 15) for i in range(16)],
            "interpolate": True,
        }
    # Trace-based pair STDP; no target leakage. Both causal and anti-causal
    # updates refer to prior traces; simultaneous events contribute next tick.
    for i, post in ((1, "N2"), (2, "N3"), (5, "N5"), (6, "N5")):
        s = f"S{i}"
        p = "plasticity"
        pre = s + ".delay"
        after = post + ".spike"
        weight = add(
            s + ".weight",
            "G_DELAY",
            "transfer",
            [s + ".weight_clamp.upper"],
            s,
            initial=4,
        )
        next(g for g in gates if g["id"] == s + ".weighted")["inputs"][1] = weight
        pretrace = add(
            s + ".pretrace", "G_DELAY", p, [s + ".pretrace_new"], s, initial=0
        )
        posttrace = add(
            s + ".posttrace", "G_DELAY", p, [s + ".posttrace_new"], s, initial=0
        )
        add(s + ".pretrace_new", "G_FMA", p, [pretrace, "trace_decay", pre], s)
        add(s + ".posttrace_new", "G_FMA", p, [posttrace, "trace_decay", after], s)
        causal = add(s + ".causal", "G_MUL", p, [pretrace, after], s)
        ltp = add(s + ".ltp", "G_MUL", p, [causal, "a_plus"], s)
        anti = add(s + ".anticausal", "G_MUL", p, [posttrace, pre], s)
        ltd = add(s + ".ltd", "G_MUL", p, [anti, "a_minus"], s)
        signed = add(s + ".negative_ltd", "G_MUL", p, [ltd, "minus_one"], s)
        delta = add(s + ".stdp_delta", "G_ADD", p, [ltp, signed], s)
        elig = add(
            s + ".eligibility", "G_DELAY", p, [s + ".eligibility_new"], s, initial=0
        )
        updated = add(
            s + ".eligibility_new", "G_FMA", p, [elig, "eligibility_decay", delta], s
        )
        factor = add(s + ".reward_factor", "G_MUL", p, ["reward", "reward_gain"], s)
        reward_delta = add(s + ".reward_delta", "G_MUL", p, [updated, factor], s)
        proposal = add(s + ".weight_proposal", "G_ADD", p, [weight, reward_delta], s)
        clamp(s + ".weight_clamp", proposal, "w_min", "w_max", p, s)
    return graph


def learning_example_frame() -> dict[str, Any]:
    value = example_frame()
    for key in ("w1", "w2", "w5", "w6"):
        del value[key]
    value.update(
        minus_one=-1,
        a_plus=0.1,
        a_minus=0.12,
        trace_decay=0.9,
        eligibility_decay=0.95,
        reward=1,
        reward_gain=0.1,
        w_min=0,
        w_max=8,
        idx_max=15,
        idx_gain=2,
        idx_offset=0,
    )
    return value


def threshold_example_graph() -> dict[str, Any]:
    """Adaptive LUT plus explicit bounded noradrenaline threshold and membership."""
    graph = learning_example_graph()
    graph["inputs"] += [
        "na_level",
        "na_baseline",
        "na_gain",
        "theta_min",
        "theta_max",
        "half",
        "one",
        "membership_slope",
    ]
    gates = graph["gates"]

    def add(
        id: str, op: str, refs: list[str], group: str = "threshold", **params: Any
    ) -> str:
        gates.append(
            dict(
                id=id,
                op=op,
                phase="evaluation",
                inputs=refs,
                group=group,
                params=params,
            )
        )
        return id

    def clamp(
        key: str, value: str, low: str, high: str, group: str = "threshold"
    ) -> str:
        a = add(key + ".lo_cmp", "G_CMP", [value, low], group, relation="lt")
        b = add(key + ".lo", "G_SEL", [a, low, value], group)
        c = add(key + ".hi_cmp", "G_CMP", [b, high], group, relation="gt")
        return add(key + ".hi", "G_SEL", [c, high, b], group)

    neg = add("NA.neg_level", "G_MUL", ["na_level", "minus_one"])
    delta = add("NA.delta", "G_ADD", ["na_baseline", neg])
    theta = add("NA.theta_raw", "G_FMA", [delta, "na_gain", "threshold"])
    theta = clamp("NA.threshold", theta, "theta_min", "theta_max")
    minus_theta = add("NA.neg_theta", "G_MUL", [theta, "minus_one"])
    for n in ("N2", "N3", "N4", "N5"):
        target = next(g for g in gates if g["id"] == n + ".spike")
        target["inputs"][1] = theta
        margin = add(n + ".margin", "G_ADD", [n + ".analog", minus_theta], n)
        score = add(
            n + ".membership_raw", "G_FMA", [margin, "membership_slope", "half"], n
        )
        clamp(n + ".membership", score, "zero", "one", n)
    graph["outputs"] += ["NA.threshold.hi", "N5.membership.hi"]
    return graph


def threshold_example_frame() -> dict[str, Any]:
    value = learning_example_frame()
    value.update(
        na_level=1,
        na_baseline=1,
        na_gain=5,
        theta_min=0,
        theta_max=255,
        half=0.5,
        one=1,
        membership_slope=0.02,
    )
    return value


def focused_cluster_example() -> tuple[dict[str, Any], dict[str, Any]]:
    """The actual 110-gate engineering fixture tested on RTX3060.

    Two sensory edges learn; output edges are fixed. Legacy diagnostic
    bits/indexes are explicitly exposed. No historical 110-gate reconstruction.
    """
    graph = learning_example_graph()
    fixed = {"S5", "S6"}
    preserved = {
        f"{edge}.{name}" for edge in fixed for name in ("delay", "weighted", "bit")
    }
    graph["gates"] = [
        g for g in graph["gates"] if g["group"] not in fixed or g["id"] in preserved
    ]
    for g in graph["gates"]:
        if g["id"] in ("S5.weighted", "S6.weighted"):
            g["inputs"][1] = "w" + g["id"][1]
    graph["inputs"] += ["w5", "w6"]
    graph["gates"].append(
        {
            "id": "cluster.sensory_total_weight",
            "op": "G_ADD",
            "phase": "synchronization",
            "inputs": ["S1.weight", "S2.weight"],
            "group": "Cluster",
            "params": {},
        }
    )
    diagnostics = [
        g["id"]
        for g in graph["gates"]
        if g["id"].endswith(".bit") or g["id"].endswith(".index")
    ]
    graph["outputs"] += [
        "cluster.sensory_total_weight",
        "S1.weight",
        "S2.weight",
        *diagnostics,
    ]
    frame = learning_example_frame()
    frame.update(w5=4, w6=4)
    return graph, frame


def active_n2_example() -> tuple[dict[str, Any], dict[str, Any]]:
    """Projected active 14-gate N2 path of the actual threshold fixture."""
    full = threshold_example_graph()
    gates = [g for g in full["gates"] if g["group"] == "N2" and g["id"] != "N2.index"]
    selected = {g["id"] for g in gates}
    boundary = sorted(
        {ref for g in gates for ref in g["inputs"] if ref not in selected}
    )
    graph = {"inputs": boundary, "gates": gates, "outputs": sorted(selected)}
    f = threshold_example_frame()
    trace = run_reference(full, [f])["traces"][0]
    values = {**f, **trace["signals"]}
    return graph, {key: values[key] for key in boundary}
