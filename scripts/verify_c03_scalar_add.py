"""C03 stage 1: exactly 1000 hardware launches, engineering verification only.

Run only on the physical local GPU. No experiment or evidence registration.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import random
import struct
import subprocess
from pathlib import Path

from src.acceleration.cuda.driver import CudaDriver
from src.acceleration.cuda.ptxas import assemble_ptx
from src.playground.signal_gate_cuda import add_graph, lower_add_graph, validate_frame
from src.playground.signal_gate_graph import run_reference


def bits(x: float) -> str:
    return struct.pack(">d", x).hex()


def frozen_frames() -> list[tuple[float, float]]:
    """Ten explicit edge cases and 990 seeded heterogeneous finite pairs."""
    rng = random.Random(20270101)
    pairs = [
        (0.0, -0.0),
        (-0.0, -0.0),
        (1.0, -1.0),
        (1.0, 2.0**-53),
        (1.0, 2.0**-52),
        (1e-300, -1e-300),
        (5e-324, 5e-324),
        (1e10, 0.125),
        (-1e10, -0.125),
        (2.0**-500, -(2.0**-501)),
    ]
    for _ in range(990):
        a = rng.uniform(-5e10, 5e10)
        b = rng.uniform(-5e10, 5e10)
        pairs.append((a, b))
    return pairs


def write_json(path: Path, data: object) -> None:
    path.write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    status = subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=root, text=True
    )
    if status.strip():
        raise RuntimeError("source tree must be clean before engineering run")
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    graph = add_graph()
    pairs = frozen_frames()
    assert len(pairs) == 1000
    ptx = lower_add_graph(graph)
    (out / "gate.ptx").write_text(ptx, encoding="utf-8")
    write_json(
        out / "inputs.json",
        [{"a": a, "b": b, "a_bits": bits(a), "b_bits": bits(b)} for a, b in pairs],
    )
    write_json(out / "graph.json", graph)
    cpu = []
    for a, b in pairs:
        validate_frame(a, b)
        result = run_reference(graph, [{"a": a, "b": b}])["traces"][0]["outputs"]["out"]
        cpu.append(float(result))
    write_json(out / "cpu_reference.json", [{"value": x, "bits": bits(x)} for x in cpu])
    report = assemble_ptx(ptx, target_sm="sm_86", output_dir=out)
    driver = CudaDriver()
    loaded = driver.load_cubin(report.cubin_path, kernel_name="mhrn_c03_add")
    results = []
    allocation = None
    try:
        allocation = driver.alloc_device(8)
        host = (ctypes.c_double * 1)()
        for i, (a, b) in enumerate(pairs):
            driver.launch_kernel(
                loaded,
                grid=(1, 1, 1),
                block=(1, 1, 1),
                arguments=[
                    ctypes.c_double(a),
                    ctypes.c_double(b),
                    ctypes.c_uint64(allocation.ptr),
                ],
            )
            driver.synchronize()
            driver.copy_device_to_host(host, allocation)
            actual = float(host[0])
            results.append(
                {
                    "case": i,
                    "gpu": actual,
                    "gpu_bits": bits(actual),
                    "cpu_bits": bits(cpu[i]),
                    "equal": bits(actual) == bits(cpu[i]),
                }
            )
    finally:
        if allocation is not None:
            driver.free_device(allocation)
        driver.unload(loaded)
    write_json(out / "gpu_outputs.json", results)
    matches = sum(x["equal"] for x in results)
    manifest = {
        "classification": "Engineering Verification",
        "DATA": False,
        "EVID": False,
        "claim": "isolated scalar G_ADD binary64, not full signal graph CUDA",
        "source_commit": commit,
        "seed": 20270101,
        "target": "sm_86",
        "launches": len(results),
        "matches": matches,
        "mismatches": len(results) - matches,
        "status": "PASS" if matches == len(pairs) else "FAIL",
        "scope": "exact independently launched scalar operations",
        "files": {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()},
        "ptxas": report.to_mapping(),
    }
    write_json(out / "manifest.json", manifest)
    print(
        json.dumps(
            {
                k: manifest[k]
                for k in (
                    "status",
                    "launches",
                    "matches",
                    "mismatches",
                    "source_commit",
                )
            }
        )
    )
    return 0 if matches == len(pairs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
