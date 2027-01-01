"""C03 N2 active 14-gate fixture taken from the actual 181-gate graph.

The unused legacy binary N2.index is not part of the continuous signal path.
Boundary signals are read from the independently evaluated full CPU graph.
Engineering only; numeric and integer type parity against the physical GPU.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from scripts.verify_c03_scalar_add import bits, write_json
from scripts.verify_c03_scalar_graphs import frozen_runs, run_graph
from src.playground.signal_gate_graph import (
    compile_graph,
    run_reference,
    threshold_example_frame,
    threshold_example_graph,
)


def n2_slice() -> tuple[dict, list[list[dict]], dict]:
    full = threshold_example_graph()
    gates = [g for g in full["gates"] if g["group"] == "N2" and g["id"] != "N2.index"]
    selected = {g["id"] for g in gates}
    assert len(gates) == 14
    boundary = sorted(
        {ref for g in gates for ref in g["inputs"] if ref not in selected}
    )
    graph = {"inputs": boundary, "gates": gates, "outputs": sorted(selected)}
    receipt = compile_graph(graph)
    source_runs = frozen_runs(threshold_example_frame(), True, True)
    slice_runs = []
    matched = 0
    for full_frames in source_runs:
        full_trace = run_reference(full, full_frames)["traces"]
        frames = []
        for f, trace in zip(full_frames, full_trace):
            all_values = {**f, **trace["signals"]}
            frames.append({k: all_values[k] for k in boundary})
        result = run_reference(graph, frames)["traces"]
        for a, b in zip(full_trace, result):
            for k in selected:
                x, y = a["signals"][k], b["signals"][k]
                assert bits(x) == bits(y) and type(x) is type(y), k
                matched += 1
        slice_runs.append(frames)
    return (
        graph,
        slice_runs,
        {
            "source_graph_sha256": compile_graph(full)["sha256"],
            "source_fixture": "threshold-181, fixed seeds",
            "source_full_frames": source_runs,
            "slice_graph_sha256": receipt["sha256"],
            "excluded": "N2.index (legacy discrete index, not consumed by any N2 gate)",
            "cpu_projection_matches": matched,
        },
    )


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
    graph, runs, details = n2_slice()
    write_json(out / "projection.json", details)
    r = run_graph(out / "n2-active-14", "n2-active-14", graph, runs)
    write_json(
        out / "manifest.json",
        {
            "source_commit": commit,
            "gate_count": r["gates"],
            "runs": r["runs"],
            "matching_runs": r["matching_runs"],
            "mismatches": r["mismatches"],
            "status": r["status"],
            "classification": "Engineering Verification",
            "DATA": False,
            "EVID": False,
            "scope": "Actual 14-gate active N2 sequence from current threshold-181 fixture, not a reconstruction of an unavailable historical specification.",
            "cpu_projection_matches": details["cpu_projection_matches"],
        },
    )
    print({k: r[k] for k in ("gates", "runs", "matching_runs", "mismatches", "status")})
    return 0 if r["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
