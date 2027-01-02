"""New focused 110-gate five-neuron engineering configuration.

Derived explicitly from the real 149-gate analog/STDP graph. Two sensory
synapses train, all output synapses fixed, plus a sensory-weight monitor.
This is not a reconstruction of any unavailable earlier 110-gate design.
"""

from __future__ import annotations

import argparse
import subprocess
from copy import deepcopy
from pathlib import Path

from scripts.verify_c03_scalar_add import write_json
from scripts.verify_c03_scalar_graphs import frozen_runs, run_graph
from src.playground.signal_gate_graph import (
    compile_graph,
    learning_example_frame,
    learning_example_graph,
    run_reference,
)


def focused_cluster() -> tuple[dict, dict]:
    source = learning_example_graph()
    graph = deepcopy(source)
    fixed = {"S5", "S6"}
    preserved = {f"{s}.{name}" for s in fixed for name in ("delay", "weighted", "bit")}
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
    # The legacy bits/indexes are explicit diagnostic outputs, not hidden
    # dead placeholders; measured alongside the functional signal and weights.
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
    receipt = compile_graph(graph)
    assert receipt["gate_count"] == 110
    groups = {g["group"] for g in graph["gates"]}
    assert {f"N{i}" for i in range(1, 6)} <= groups
    assert {f"S{i}" for i in range(1, 10)} <= groups
    t = run_reference(graph, [frame] * 12)
    assert any(
        r["outputs"]["S1.weight"] != 4 or r["outputs"]["S2.weight"] != 4
        for r in t["traces"]
    )
    return graph, frame


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    opt = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    if subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=root, text=True
    ).strip():
        raise RuntimeError("source tree not clean")
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    out = opt.out.resolve()
    out.mkdir(exist_ok=False, parents=True)
    graph, frame = focused_cluster()
    result = run_graph(
        out / "focused-cluster-110",
        "focused-cluster-110",
        graph,
        frozen_runs(frame, True, False),
    )
    write_json(
        out / "manifest.json",
        {
            "source_commit": commit,
            "gate_count": result["gates"],
            "runs": result["runs"],
            "matching_runs": result["matching_runs"],
            "mismatches": result["mismatches"],
            "status": result["status"],
            "classification": "Engineering Verification",
            "DATA": False,
            "EVID": False,
            "scope": "New actual 110-gate, five-neuron/nine-synapse focused engineering configuration. S1/S2 train, S5/S6 fixed, analog signal path and explicit diagnostic outputs. Historical 110-gate specification not reconstructed.",
        },
    )
    print(
        {
            k: result[k]
            for k in ("gates", "runs", "matching_runs", "mismatches", "status")
        }
    )
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
