"""Fixed authorized Windows worker entry point, one declared condition per process.

No CLI option can alter a seed, parameter, budget, algorithm or outcome. The
worker verifies the consumed local authorization and exact source/config before
importing the scientific runner. Existing records are never overwritten.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable, cast

# Isolated invocation `python -I -B <exact checkout>/src/research/...py ...`.
_ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(_ROOT))

from src.research.eval003_precision_authority import (  # noqa: E402
    config,
    environment,
    source_files,
    verify_consumed_authorization,
)
from src.research.eval003_precision_contract import (  # noqa: E402
    CELLS,
    ENVELOPES,
    PLAN_SHA256,
    PREREG_SHA256,
    PROTOCOL,
    STAGES,
    common_predecessors,
    currents,
    digest,
    exact_prereg,
    failure_observation,
    file_digest,
    json_bytes,
    keys_for_stage,
    local_states,
    raw_name,
    read_raw,
    require,
    validate_budget,
    write_json,
    write_raw,
)


def _read_request(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size <= 4 * 1024 * 1024,
        "unsafe stage request",
    )
    value: object = json.loads(path.read_bytes())
    require(isinstance(value, dict), "bad worker request")
    return cast(dict[str, Any], value)


def _callable_receipts() -> dict[str, Any]:
    from src.core.neuron import Neuron
    from src.core.neuron_models import (
        apply_spike_reset,
        integrate_membrane,
        spike_threshold,
    )
    from src.dashboard.experiment_workflow import (
        _assert_loaded_callable_matches_source,  # pyright: ignore[reportPrivateUsage]
    )  # pyright: ignore[reportPrivateUsage]
    from src.research.eval003_precision_contract import (
        common_predecessors,
        compare,
        currents,
        local_states,
        validated_trace,
    )
    from src.research.eval003_precision_runner import (
        brian_run,
        native_run,
        ordered_scalar_run,
        threshold_edge_fixture,
    )

    callables: dict[str, Callable[..., object]] = {
        "Neuron.step": Neuron.step,
        "integrate_membrane": integrate_membrane,
        "apply_spike_reset": apply_spike_reset,
        "spike_threshold": spike_threshold,
        "brian_run": brian_run,
        "native_run": native_run,
        "ordered_scalar_run": ordered_scalar_run,
        "threshold_edge_fixture": threshold_edge_fixture,
        "common_predecessors": common_predecessors,
        "currents": currents,
        "local_states": local_states,
        "validated_trace": validated_trace,
        "compare": compare,
    }
    output: dict[str, Any] = {}
    for key, fn in callables.items():
        path = Path(fn.__code__.co_filename).resolve()
        require(path.is_relative_to(_ROOT), "loaded callable outside frozen checkout")
        matching = _assert_loaded_callable_matches_source(fn, path, fn.__code__.co_name)
        output[key] = {
            "path": path.relative_to(_ROOT).as_posix(),
            "bytecode_sha256": matching[0],
            "source_callable_sha256": matching[1],
        }
    return output


def _prior(
    output: Path, envelope: str, seed: int, request: dict[str, Any]
) -> dict[str, Any]:
    name = raw_name(envelope, envelope, seed)
    key = f"{envelope}/{name}"
    previous = cast(dict[str, str], request["prior_files"])
    require(key in previous, "required predecessor receipt missing")
    return read_raw(output.parent / key, previous[key])


def _stage_row(
    stage: str, envelope: str, seed: int, directory: Path, request: dict[str, Any]
) -> dict[str, Any]:
    from src.research.eval003_precision_runner import (
        brian_run,
        native_run,
        ordered_scalar_run,
        threshold_edge_fixture,
    )

    row: dict[str, Any] = {
        "schema_version": 1,
        "experiment_id": request["experiment_id"],
        "stage": stage,
        "envelope": envelope,
        "seed": seed,
        "scientific_evidence": False,
    }
    failure_base = directory / f"failure__{envelope}__{seed}"

    def paired(initial: list[list[float]], inputs: list[list[float]]) -> None:
        row.update(initial=initial, inputs=inputs)
        try:
            row["brian"] = brian_run(
                initial,
                inputs,
                directory / f"code__{envelope}__{seed}.json",
                failure_base.with_suffix(".brian.json.gz"),
            )
            row["native"] = native_run(
                initial, inputs, failure_base.with_suffix(".native.json.gz")
            )
        except BaseException:
            failure_observation(failure_base.with_suffix(".partial.json.gz"), row)
            raise

    if stage == "local_common_state":
        states = local_states(seed)
        initial = [row[:2] for row in states]
        inputs = [[row[2] for row in states]]
        row["fixed_control_count"] = 6
        paired(initial, inputs)
        row["threshold_edge_control"] = threshold_edge_fixture()
    elif stage in ENVELOPES:
        initial = [[-65.0, -13.0] for _ in range(CELLS)]
        inputs = currents(seed, envelope)
        paired(initial, inputs)
    else:
        previous = _prior(directory, envelope, seed, request)
        require(
            previous.get("experiment_id") == request["experiment_id"]
            and previous.get("stage") == envelope
            and previous.get("seed") == seed,
            "wrong predecessor identity",
        )
        row["prior_raw_sha256"] = request["prior_files"][
            f"{envelope}/{raw_name(envelope,envelope,seed)}"
        ]
        initial = previous["initial"]
        inputs = previous["inputs"]
        if stage == "common_predecessor_replay":
            starts, stim = common_predecessors(initial, inputs, previous["native"])
            row["predecessor_source"] = (
                "recorded native predecessor for every tick/cell; reset each independent state"
            )
            paired(starts, stim)
        elif stage == "native_self_repeat":
            row.update(
                initial=initial,
                inputs=inputs,
                native=native_run(
                    initial, inputs, failure_base.with_suffix(".native.json.gz")
                ),
            )
        elif stage == "ordered_scalar_control":
            row.update(
                initial=initial,
                inputs=inputs,
                scalar=ordered_scalar_run(
                    initial, inputs, failure_base.with_suffix(".scalar.json.gz")
                ),
            )
        elif stage == "phase_shift_negative_control":
            # Stored trace only: shift +1 recorded interval, align 999 overlapping
            # positions. The reducer independently verifies the mismatch.
            n = previous["native"]
            row.update(
                reference_interval_indices=n["interval_indices"][:-1],
                shifted_interval_indices=n["interval_indices"][1:],
                shifted_post_v=n["post_v"][1:],
                shifted_post_u=n["post_u"][1:],
                shift_ticks=1,
            )
        else:
            raise ValueError("unknown condition")
    return row


def run_request(request_path: Path) -> None:
    request = _read_request(request_path)
    require(
        request.get("schema") == "MHRN_EVAL003_CONDITION_REQUEST_V1"
        and request.get("protocol") == PROTOCOL
        and request.get("plan_sha256") == PLAN_SHA256
        and request.get("preregistration_sha256") == PREREG_SHA256,
        "wrong protocol request",
    )
    exact_prereg(_ROOT / "research")
    validate_budget(request["seeds"], request["ticks"])
    stage = request.get("stage")
    require(isinstance(stage, str) and stage in STAGES, "unknown stage")
    stage = cast(str, stage)
    expected = cast(dict[str, Any], request["authorization"])
    experiment_id = str(request["experiment_id"])
    verify_consumed_authorization(_ROOT, experiment_id, expected)
    directory = request_path.parent
    require(
        directory.resolve()
        == (
            _ROOT / "research" / "experiments" / experiment_id / "execution" / stage
        ).resolve(),
        "worker output path is not exact reserved experiment directory",
    )
    require(
        not directory.is_symlink() and directory.is_dir(), "unsafe output directory"
    )
    require(
        expected.get("source_sha256") == digest(json_bytes(source_files(_ROOT)))
        and expected.get("neuron_config_sha256")
        == digest(json_bytes(config().to_dict())),
        "worker source/config freeze mismatch",
    )
    request_sha256 = file_digest(request_path)
    # Claim this exact stage before any runner import or observation so manual
    # re-invocation cannot repeat a failed or partial condition.
    write_json(
        directory / "stage-started.json",
        {
            "stage": stage,
            "request_sha256": request_sha256,
            "experiment_id": experiment_id,
            "scientific_evidence": False,
        },
    )
    rows: dict[str, str] = {}
    code: dict[str, str] = {}
    receipts: dict[str, Any] = {}
    try:
        import importlib

        reference = importlib.import_module("brian2")
        numpy = importlib.import_module("numpy")
        require(
            reference.__version__ == "2.10.1"
            and str(numpy.dtype(numpy.float64)) == "float64",
            "actual reference import/dtype unavailable",
        )
        receipts = _callable_receipts()
        write_json(directory / "callables.json", receipts)
        for envelope, seed in keys_for_stage(stage):
            row = _stage_row(stage, envelope, seed, directory, request)
            name = raw_name(stage, envelope, seed)
            try:
                rows[name] = write_raw(directory / name, row)
            except (ValueError, TypeError):
                failure_observation(
                    directory / f"failure__{envelope}__{seed}.raw.json.gz", row
                )
                raise
            candidate = directory / f"code__{envelope}__{seed}.json"
            if candidate.exists():
                code[candidate.name] = file_digest(candidate)
        require(
            expected.get("source_sha256") == digest(json_bytes(source_files(_ROOT)))
            and file_digest(request_path) == request_sha256,
            "source or request changed during condition",
        )
        write_json(
            directory / "stage-receipt.json",
            {
                "schema": "MHRN_EVAL003_STAGE_RECEIPT_V1",
                "status": "completed_observations",
                "experiment_id": experiment_id,
                "stage": stage,
                "request_sha256": request_sha256,
                "source_sha256": expected["source_sha256"],
                "preregistration_sha256": PREREG_SHA256,
                "config_sha256": expected["neuron_config_sha256"],
                "environment": environment(),
                "callables_sha256": file_digest(directory / "callables.json"),
                "raw_files": rows,
                "generated_code_files": code,
                "scientific_evidence": False,
            },
        )
    except BaseException as exc:
        # Preserve whatever has already been written, code captures included.
        write_json(
            directory / "stage-failure.json",
            {
                "stage": stage,
                "experiment_id": experiment_id,
                "request_sha256": request_sha256,
                "error": {"type": type(exc).__name__, "message": str(exc)},
                "raw_files": rows,
                "scientific_evidence": False,
            },
        )
        raise


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="One restricted local EVAL003-V2 condition; no generic command runner"
    )
    p.add_argument("request", type=Path)
    args = p.parse_args()
    run_request(args.request.resolve())
