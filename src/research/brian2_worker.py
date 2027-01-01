"""One fixed, source-bound main-thread subprocess for the Brian2 comparator.

Brian2 configures an interrupt signal handler on import. The dashboard runs its
science workflow on a background thread, where that import can fail. The
worker uses the existing comparator unchanged and returns complete finite JSON
observations. It does not patch signals, run arbitrary commands, or grant EVID.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from src.research.experiment_suite import ScientificRun

SCHEMA = "MHRN_BRIAN2_WORKER_V1"
TIMEOUT_SECONDS = 1200
MAX_RESPONSE_BYTES = 64 * 1024 * 1024
REQUEST_NAME = "brian2_request.json"
RESPONSE_NAME = "brian2_response.json.gz"
RECEIPT_NAME = "brian2_receipt.json"


def _package_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _encode(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _object(payload: bytes) -> dict[str, Any]:
    value: object = json.loads(payload)
    if not isinstance(value, dict):
        raise ValueError("Brian2 worker JSON must be an object.")
    return cast(dict[str, Any], value)


def _source_files(root: Path) -> dict[str, str]:
    """Use exact package bytes (also works in a non-Git installed checkout)."""
    return {
        path.relative_to(root).as_posix(): _digest(path)
        for path in sorted((root / "src").rglob("*.py"))
        if path.is_file() and path.resolve().is_relative_to(root)
    }


def _source_digest(files: dict[str, str]) -> str:
    return hashlib.sha256(_encode(files)).hexdigest()


def _read_response(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rb") as handle:
        raw = handle.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError("Brian2 worker response exceeded the transport byte budget.")
    value = _object(raw)
    # Reject JSON NaN/Inf accepted by Python's decoder as invalid observations.
    _encode(value)
    return value


def _validated_runs(
    response: dict[str, Any],
    *,
    request_sha256: str,
    source_sha256: str,
    config_sha256: str,
    seeds: tuple[int, ...],
) -> list[ScientificRun]:
    from src.research.experiment_suite import ScientificRun

    if (
        response.get("schema") != SCHEMA
        or response.get("request_sha256") != request_sha256
        or response.get("source_sha256_before") != source_sha256
        or response.get("source_sha256_after") != source_sha256
        or response.get("config_sha256") != config_sha256
        or response.get("seeds") != list(seeds)
    ):
        raise ValueError("Brian2 worker source/config/request receipt mismatch.")
    raw_callables: object = response.get("callables")
    if not isinstance(raw_callables, dict):
        raise ValueError(
            "Brian2 worker has no matching loaded-source callable receipt."
        )
    callables = cast(dict[str, object], raw_callables)
    if set(callables) != {"run_eval_brian2", "run_brian2_conformance", "Neuron.step"}:
        raise ValueError(
            "Brian2 worker has no matching loaded-source callable receipt."
        )
    for raw_pair in callables.values():
        if not isinstance(raw_pair, list):
            raise ValueError(
                "Brian2 worker has no matching loaded-source callable receipt."
            )
        pair = cast(list[object], raw_pair)
        if (
            len(pair) != 2
            or not isinstance(pair[0], str)
            or len(pair[0]) != 64
            or pair[0] != pair[1]
        ):
            raise ValueError(
                "Brian2 worker has no matching loaded-source callable receipt."
            )
    raw_rows: object = response.get("runs")
    if not isinstance(raw_rows, list):
        raise ValueError("Brian2 worker did not return one observation per seed.")
    rows = cast(list[object], raw_rows)
    if len(rows) != len(seeds):
        raise ValueError("Brian2 worker did not return one observation per seed.")
    runs: list[ScientificRun] = []
    for seed, raw_row in zip(seeds, rows):
        if not isinstance(raw_row, dict):
            raise ValueError("Brian2 worker returned an unexpected seed or condition.")
        row = cast(dict[str, Any], raw_row)
        if (
            row.get("seed") != seed
            or row.get("condition") != "matched_split_euler"
            or not isinstance(row.get("metrics"), dict)
        ):
            raise ValueError("Brian2 worker returned an unexpected seed or condition.")
        run = ScientificRun(**row)
        if not run.runtime_error:
            metrics = run.metrics
            if (
                metrics.get("ticks_executed") != 1000
                or metrics.get("cells") != 5
                or metrics.get("dt_ms") != 1.0
                or metrics.get("backend") != "numpy"
                or metrics.get("brian2_version") != "2.10.1"
            ):
                raise ValueError(
                    "Brian2 worker returned an incomplete observation window."
                )
            for field in (
                "native_voltages",
                "brian2_voltages",
                "native_recovery",
                "brian2_recovery",
                "input_currents",
            ):
                raw_trace: object = metrics.get(field)
                if not isinstance(raw_trace, list):
                    raise ValueError(f"Brian2 worker trace {field} is incomplete.")
                trace = cast(list[object], raw_trace)
                if len(trace) != 1000:
                    raise ValueError(f"Brian2 worker trace {field} is incomplete.")
                for sample in trace:
                    if (
                        not isinstance(sample, list)
                        or len(cast(list[object], sample)) != 5
                    ):
                        raise ValueError(f"Brian2 worker trace {field} is incomplete.")
            for field in ("native_spikes", "brian2_spikes"):
                if not isinstance(metrics.get(field), list):
                    raise ValueError(f"Brian2 worker trace {field} is missing.")
        runs.append(run)
    return runs


def run_brian2_child(
    experiment_dir: Path,
    config_path: Path,
    config_sha256: str,
    seeds: tuple[int, ...],
) -> tuple[list[ScientificRun], dict[str, Any]]:
    """Run the fixed registered adapter in a clean Python main thread.

    Keep request, response and success/failure receipt under the new experiment's
    execution directory. A response remains diagnostic-only if any binding or
    completeness check fails; the caller's existing manifest failure path is
    authoritative. No existing experiment directory is reused or overwritten.
    """
    root = _package_root()
    execution = experiment_dir / "execution"
    execution.mkdir(exist_ok=False)
    request_path = execution / REQUEST_NAME
    response_path = execution / RESPONSE_NAME
    receipt_path = execution / RECEIPT_NAME
    receipt: dict[str, Any] = {
        "schema": SCHEMA,
        "transport": "isolated_main_thread_process",
        "status": "failed",
        "seeds": list(seeds),
        "config_sha256": config_sha256,
        "timeout_seconds": TIMEOUT_SECONDS,
    }
    started = perf_counter()
    try:
        if not seeds or len(set(seeds)) != len(seeds) or len(seeds) > 64:
            raise ValueError("Brian2 worker requires 1..64 distinct seeds.")
        config_path = config_path.resolve()
        if _digest(config_path) != config_sha256:
            raise ValueError("Brian2 worker configuration changed before execution.")
        sources = _source_files(root)
        source_sha256 = _source_digest(sources)
        receipt["source_sha256"] = source_sha256
        request = {
            "schema": SCHEMA,
            "seeds": list(seeds),
            "config_path": str(config_path),
            "config_sha256": config_sha256,
            "sources": sources,
        }
        with request_path.open("xb") as handle:
            handle.write(_encode(request))
        request_sha256 = _digest(request_path)
        receipt["request_sha256"] = request_sha256
        # -I disables environment/PYTHONPATH injection; the fixed script itself
        # adds its own checkout root explicitly before importing the runner.
        proc = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                str(root / "src/research/brian2_worker.py"),
                str(request_path.resolve()),
                str(response_path.resolve()),
            ],
            cwd=root,
            check=False,
            capture_output=True,
            timeout=TIMEOUT_SECONDS,
        )
        receipt["returncode"] = proc.returncode
        if proc.returncode != 0:
            detail = proc.stderr.decode("utf-8", errors="replace")[-4096:]
            raise RuntimeError(
                f"Brian2 main-thread worker failed ({proc.returncode}): {detail}"
            )
        if _source_files(root) != sources or _digest(config_path) != config_sha256:
            raise ValueError(
                "Brian2 worker source/configuration changed during execution."
            )
        if _digest(request_path) != request_sha256:
            raise ValueError("Brian2 worker request changed during execution.")
        response = _read_response(response_path)
        runs = _validated_runs(
            response,
            request_sha256=request_sha256,
            source_sha256=source_sha256,
            config_sha256=config_sha256,
            seeds=seeds,
        )
        receipt["callables"] = response["callables"]
        receipt["run_count"] = len(runs)
        receipt["status"] = "completed"
        return runs, receipt
    except Exception as exc:
        receipt["error"] = {"type": type(exc).__name__, "message": str(exc)}
        raise
    finally:
        if response_path.is_file():
            receipt["response_sha256"] = _digest(response_path)
        receipt["duration_seconds"] = perf_counter() - started
        with receipt_path.open("xb") as handle:
            handle.write(_encode(receipt) + b"\n")


def _execute_request(request_path: Path, response_path: Path) -> None:
    """Child entry point. The registered scientific implementation is unchanged."""
    from dataclasses import asdict
    from threading import current_thread, main_thread

    import yaml

    from src.core.neuron import Neuron
    from src.dashboard.experiment_workflow import (
        _assert_loaded_callable_matches_source,  # pyright: ignore[reportPrivateUsage]
    )
    from src.research.empirical_evaluation import run_brian2_conformance
    from src.research.followup_experiments import run_eval_brian2

    if current_thread() is not main_thread():
        raise RuntimeError("Brian2 comparator must run in a main thread.")
    root = _package_root()
    request_sha256 = _digest(request_path)
    request = _object(request_path.read_bytes())
    if request.get("schema") != SCHEMA or request.get("sources") != _source_files(root):
        raise ValueError("Brian2 child request source mismatch.")
    sources = cast(dict[str, str], request["sources"])
    source_sha256 = _source_digest(sources)
    config_path = Path(request["config_path"])
    config_sha256 = request["config_sha256"]
    config_bytes = config_path.read_bytes()
    if hashlib.sha256(config_bytes).hexdigest() != config_sha256:
        raise ValueError("Brian2 child request configuration mismatch.")
    raw_config: object = yaml.safe_load(config_bytes)
    if not isinstance(raw_config, dict):
        raise ValueError("Brian2 child configuration must be a mapping.")
    config = cast(dict[str, Any], raw_config)
    seeds = tuple(request["seeds"])
    if (
        not seeds
        or len(seeds) > 64
        or len(set(seeds)) != len(seeds)
        or any(
            isinstance(seed, bool) or not isinstance(seed, int) or seed < 0
            for seed in seeds
        )
    ):
        raise ValueError("Invalid Brian2 child seed budget.")
    callables: dict[str, tuple[str, str]] = {}
    for label, fn, relative_path, name in (
        (
            "run_eval_brian2",
            run_eval_brian2,
            "src/research/followup_experiments.py",
            "run_eval_brian2",
        ),
        (
            "run_brian2_conformance",
            run_brian2_conformance,
            "src/research/empirical_evaluation.py",
            "run_brian2_conformance",
        ),
        ("Neuron.step", Neuron.step, "src/core/neuron.py", "step"),
    ):
        source_path = root / relative_path
        if Path(fn.__code__.co_filename).resolve() != source_path.resolve():
            raise ValueError(
                f"Brian2 child imported {label} outside the source checkout."
            )
        callables[label] = _assert_loaded_callable_matches_source(fn, source_path, name)
    rows = [asdict(run) for run in run_eval_brian2(config, seeds=seeds)]
    if _source_files(root) != sources or _digest(config_path) != config_sha256:
        raise ValueError("Brian2 child source/configuration changed during execution.")
    if _digest(request_path) != request_sha256:
        raise ValueError("Brian2 child request changed during execution.")
    payload = _encode(
        {
            "schema": SCHEMA,
            "request_sha256": request_sha256,
            "source_sha256_before": source_sha256,
            "source_sha256_after": source_sha256,
            "config_sha256": config_sha256,
            "seeds": list(seeds),
            "callables": callables,
            "runs": rows,
        }
    )
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ValueError("Brian2 worker response exceeded the transport byte budget.")
    with response_path.open("xb") as handle:
        with gzip.GzipFile(fileobj=handle, mode="wb", mtime=0) as compressed:
            compressed.write(payload)


if __name__ == "__main__":
    # Isolated Python deliberately does not inherit the caller's import paths.
    sys.path.insert(0, str(_package_root()))
    _execute_request(Path(sys.argv[1]), Path(sys.argv[2]))
