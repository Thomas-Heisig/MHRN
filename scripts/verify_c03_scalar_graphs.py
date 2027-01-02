"""Physical bounded scalar graph verification; not the historical 110-gate fixture."""

from __future__ import annotations

import argparse
import ctypes
import json
import random
import subprocess
from pathlib import Path

from scripts.verify_c03_scalar_add import bits, sha, write_json
from src.acceleration.cuda.driver import CudaDriver
from src.acceleration.cuda.nvrtc import compile_cuda_source
from src.acceleration.cuda.ptxas import assemble_ptx
from src.playground.signal_gate_cuda import lower_scalar_graph
from src.playground.signal_gate_graph import (
    example_frame,
    example_graph,
    learning_example_frame,
    learning_example_graph,
    run_reference,
    threshold_example_frame,
    threshold_example_graph,
)


def frozen_runs(frame: dict, adaptive: bool, modulated: bool) -> list[list[dict]]:
    rng = random.Random(20270101)
    runs = []
    for i in range(100):
        frames = []
        for tick in range(12):
            f = dict(frame)
            for k in ("b0", "b1", "b2", "b3"):
                f[k] = rng.randrange(2)
            if adaptive:
                f["reward"] = (-1, 0, 1)[(i + tick) % 3]
            if modulated:
                f["na_level"] = (0, 1, 2)[(i + tick) % 3]
            frames.append(f)
        runs.append(frames)
    return runs


def run_graph(out: Path, name: str, graph: dict, runs: list[list[dict]]) -> dict:
    out.mkdir(exist_ok=False)
    lowering = lower_scalar_graph(graph)
    write_json(out / "graph.json", graph)
    write_json(out / "inputs.json", runs)
    source = lowering["source"]
    (out / "graph.cu").write_text(source, encoding="utf-8")
    ptx = compile_cuda_source(source, target_sm="sm_86")
    report = assemble_ptx(ptx, target_sm="sm_86", output_dir=out)
    driver = CudaDriver()
    loaded = driver.load_cubin(report.cubin_path, kernel_name="mhrn_scalar_tick")
    allocated = []
    try:
        n, g = len(lowering["inputs"]), len(lowering["order"])
        initial = lowering["initial_delay"]
        inp = (ctypes.c_double * n)()
        ink = (ctypes.c_uint8 * n)()
        state = (ctypes.c_double * max(1, len(initial)))()
        sk = (ctypes.c_uint8 * max(1, len(initial)))()
        trace = (ctypes.c_double * g)()
        tk = (ctypes.c_uint8 * g)()
        err = (ctypes.c_uint32 * 1)()
        for host in (inp, ink, state, sk, trace, tk, err):
            allocated.append(driver.alloc_device(ctypes.sizeof(host)))
        ai, aik, ast, ask, at, atk, ae = allocated
        cpu_results, gpu_results, mismatches = [], [], []
        cpu_kinds, gpu_kinds = [], []
        pass_runs = 0
        for ri, frames in enumerate(runs):
            ref = run_reference(graph, frames)
            cpu_trace = []
            cuda_trace = []
            cpu_kind_trace, gpu_kind_trace = [], []
            state[:] = initial or [0.0]
            sk[:] = lowering["initial_delay_kind"] or [0]
            driver.copy_host_to_device(ast, state)
            driver.copy_host_to_device(ask, sk)
            failed = False
            for tick, (frame, row) in enumerate(zip(frames, ref["traces"])):
                inp[:] = [float(frame[k]) for k in lowering["inputs"]]
                ink[:] = [int(type(frame[k]) is int) for k in lowering["inputs"]]
                driver.copy_host_to_device(ai, inp)
                driver.copy_host_to_device(aik, ink)
                driver.launch_kernel(
                    loaded,
                    grid=(1, 1, 1),
                    block=(1, 1, 1),
                    arguments=[
                        ctypes.c_uint64(ai.ptr),
                        ctypes.c_uint64(aik.ptr),
                        ctypes.c_uint64(ast.ptr),
                        ctypes.c_uint64(ask.ptr),
                        ctypes.c_uint64(at.ptr),
                        ctypes.c_uint64(atk.ptr),
                        ctypes.c_uint32(tick),
                        ctypes.c_uint64(ae.ptr),
                    ],
                )
                driver.synchronize()
                driver.copy_device_to_host(err, ae)
                if err[0]:
                    raise RuntimeError(
                        f"device invalid: {name}, run {ri}, tick {tick}, gate {err[0]}"
                    )
                driver.copy_device_to_host(trace, at)
                driver.copy_device_to_host(tk, atk)
                expected = [bits(float(row["signals"][k])) for k in lowering["order"]]
                observed = [bits(float(z)) for z in trace]
                cpu_trace.append(expected)
                cuda_trace.append(observed)
                expected_kind = [
                    int(type(row["signals"][k]) is int) for k in lowering["order"]
                ]
                observed_kind = list(tk)
                cpu_kind_trace.append(expected_kind)
                gpu_kind_trace.append(observed_kind)
                for gi, (a, b, ka, kb) in enumerate(
                    zip(expected, observed, expected_kind, observed_kind)
                ):
                    if a != b or ka != kb:
                        mismatches.append(
                            {
                                "run": ri,
                                "tick": tick,
                                "gate": lowering["order"][gi],
                                "cpu": a,
                                "gpu": b,
                                "cpu_int": ka,
                                "gpu_int": kb,
                            }
                        )
                        failed = True
            cpu_results.append(cpu_trace)
            gpu_results.append(cuda_trace)
            cpu_kinds.append(cpu_kind_trace)
            gpu_kinds.append(gpu_kind_trace)
            pass_runs += not failed
        write_json(out / "cpu_trace_bits.json", cpu_results)
        write_json(out / "gpu_trace_bits.json", gpu_results)
        write_json(out / "mismatches.json", mismatches)
        write_json(out / "cpu_trace_types.json", cpu_kinds)
        write_json(out / "gpu_trace_types.json", gpu_kinds)
        summary = {
            "graph": name,
            "gates": g,
            "runs": len(runs),
            "ticks_per_run": len(runs[0]),
            "matching_runs": pass_runs,
            "mismatches": len(mismatches),
            "classification": "Engineering Verification",
            "DATA": False,
            "EVID": False,
            "contract": "typed binary64 numeric signal projection, exact bounded integer tag and signed zero",
            "status": "PASS" if pass_runs == len(runs) else "FAIL",
            "graph_sha256": lowering["config_sha256"],
            "signals_order": lowering["order"],
            "artifact_sha256": {
                p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()
            },
            "ptxas": report.to_mapping(),
        }
        write_json(out / "manifest.json", summary)
        return summary
    finally:
        for a in reversed(allocated):
            driver.free_device(a)
        driver.unload(loaded)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    if subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=root, text=True
    ).strip():
        raise RuntimeError("source tree not clean")
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    out = args.out.resolve()
    out.mkdir(exist_ok=False, parents=True)
    rows = []
    for name, g, f, a, m in (
        ("base-44", example_graph(), example_frame(), False, False),
        (
            "learning-149",
            learning_example_graph(),
            learning_example_frame(),
            True,
            False,
        ),
        (
            "threshold-181",
            threshold_example_graph(),
            threshold_example_frame(),
            True,
            True,
        ),
    ):
        result = run_graph(out / name, name, g, frozen_runs(f, a, m))
        rows.append(result)
        print(
            json.dumps(
                {
                    k: result[k]
                    for k in (
                        "graph",
                        "gates",
                        "runs",
                        "matching_runs",
                        "mismatches",
                        "status",
                    )
                }
            ),
            flush=True,
        )
    write_json(
        out / "manifest.json",
        {
            "source_commit": commit,
            "classification": "Engineering Verification",
            "DATA": False,
            "EVID": False,
            "scope": "Actual 44/149/181 graph fixtures; not the requested historical 14-gate N2 or 110-gate cluster.",
            "results": [
                {
                    k: r[k]
                    for k in (
                        "graph",
                        "gates",
                        "runs",
                        "matching_runs",
                        "mismatches",
                        "status",
                    )
                }
                for r in rows
            ],
        },
    )
    return 0 if all(x["status"] == "PASS" for x in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
