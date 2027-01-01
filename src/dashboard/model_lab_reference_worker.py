"""One-shot, read-only inference on the pinned local V84 source/artifact.

This executable is invoked in an isolated interpreter by model_lab_api. It
never imports the live dashboard controller or writes artifacts. Paths and
hashes are fixed; the HTTP caller supplies only sparse input indices.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = ROOT / "artifacts/local-models-20270101/mhrn-associative-v0/model.json"
LOCK = ARTIFACT.with_name("source-lock.json")
FROZEN = ROOT / "artifacts/local-replications-20270101/archive-resume"
ARTIFACT_SHA256 = "e6c20753fae5f3f14f43d8c6ce5516f79b246faedaf8badd7914a7e3585b79bb"
LOCK_SHA256 = "cb5814f9b5073660f3f2334fd94101b32f35b0613d8b3d774f51f75b412493b9"
SOURCE_COMMIT = "cd2f242636b85256c2de35467c7a684fa70f7309"
WEIGHTS_SHA256 = "cbd320327c7c9fc8aabc95d041445f96e0e6112aff0b19093cd5c3a046d8dcfc"
CONFIG = "configs/learning_experiment.yaml"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")


def checked_object(path: Path, expected: str) -> dict[str, Any]:
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError("Pinned reference path leaves workspace")
    with path.open("rb") as handle:
        raw = handle.read(3_000_001)
    if len(raw) > 3_000_000 or digest(raw) != expected:
        raise ValueError("Pinned artifact or lock checksum mismatch")
    decoded: object = json.loads(raw)
    if not isinstance(decoded, dict):
        raise ValueError("Invalid pinned JSON object")
    return cast(dict[str, Any], decoded)


def verify() -> dict[str, Any]:
    model = checked_object(ARTIFACT, ARTIFACT_SHA256)
    lock = checked_object(LOCK, LOCK_SHA256)
    if (
        model.get("source_commit") != SOURCE_COMMIT
        or model.get("source_lock_sha256") != digest(canonical(lock))
        or len(lock) != 861
        or model.get("weights_sha256") != WEIGHTS_SHA256
        or digest(canonical(model.get("weights"))) != WEIGHTS_SHA256
        or model.get("dimensions") != [2, 4, 48, 1, 1]
        or model.get("input_count") != 192
        or model.get("output_count") != 4
        or model.get("probe_ticks") != 6
        or model.get("input_pulse_current") != 100
        or model.get("delay_ticks") != 1
    ):
        raise ValueError("Pinned reference metadata mismatch")
    if not FROZEN.resolve().is_relative_to(ROOT):
        raise ValueError("Frozen source path leaves workspace")
    for relative, expected in lock.items():
        path = FROZEN / relative
        if (
            not relative
            or "\\" in relative
            or Path(relative).is_absolute()
            or ".." in Path(relative).parts
            or Path(relative).as_posix() != relative
            or not path.resolve().is_relative_to(FROZEN.resolve())
            or not path.is_file()
            or digest(path.read_bytes()) != expected
        ):
            raise ValueError("Frozen source file checksum mismatch")
    # Reject unexpected Python source that might shadow a verified module.
    python_files = {
        p.relative_to(FROZEN).as_posix() for p in (FROZEN / "src").rglob("*.py")
    }
    if (
        "src/__init__.py" not in python_files
        or not python_files.issubset(lock)
        or CONFIG not in lock
    ):
        raise ValueError("Frozen source lock coverage mismatch")
    if model.get("config_sha256") != lock[CONFIG]:
        raise ValueError("Frozen configuration checksum mismatch")
    return model


def probe(model: dict[str, Any], mask: list[int]) -> dict[str, Any]:
    # The caller runs this script using -I -B and an isolated pycache prefix.
    # Only the byte-verified frozen source becomes importable here.
    import yaml

    source_package = FROZEN / "src"
    spec = importlib.util.spec_from_file_location(
        "src",
        source_package / "__init__.py",
        submodule_search_locations=[str(source_package)],
    )
    if spec is None or spec.loader is None or "src" in sys.modules:
        raise RuntimeError("Cannot isolate frozen source package")
    module = importlib.util.module_from_spec(spec)
    sys.modules["src"] = module
    spec.loader.exec_module(module)
    from src.core import NeuralNetwork

    config = cast(dict[str, Any], yaml.safe_load((FROZEN / CONFIG).read_bytes()))
    config.update(dimensions=[2, 4, 48, 1, 1], initial_neurons=0)
    config["network"]["weight_max"] = 1.0
    network = NeuralNetwork(config, random.Random(int(model["training_seed"])))
    inputs = [
        network.add_neuron((0, group, index, 0, 0))
        for group in range(4)
        for index in range(48)
    ]
    outputs = [network.add_neuron((1, index, 0, 0, 0)) for index in range(4)]
    weights = cast(list[float], model["weights"])
    for input_index, source in enumerate(inputs):
        for output_index, target in enumerate(outputs):
            weight = weights[input_index * 4 + output_index]
            if (
                not network.connect(source, target, weight, 1)
                or network.synapses[source][-1].weight != weight
            ):
                raise RuntimeError("Frozen native edge mismatch")
    network.input_cells = set(inputs)
    network.output_cells = set(outputs)
    active = {inputs[index] for index in mask}
    network.inject_current_batch({cell: 100.0 for cell in active})
    rows: list[list[int]] = []
    for tick in range(6):
        result = network.step()
        spikes = set(result.spike_ids)
        if result.tick != tick or (tick == 0 and not active.issubset(spikes)):
            raise RuntimeError("Frozen probe input/tick mismatch")
        rows.append([index for index, cell in enumerate(outputs) if cell in spikes])
    observed = [
        network.synapses[source][index].weight
        for source in inputs
        for index in range(4)
    ]
    if digest(canonical(observed)) != WEIGHTS_SHA256:
        raise RuntimeError("Frozen inference changed weights")
    indices = sorted({index for row in rows for index in row})
    chosen = indices[0] if len(indices) == 1 else None
    mapping = cast(list[int], model["class_to_output"])
    return {
        "status": (
            "unique" if chosen is not None else ("multiple" if indices else "silent")
        ),
        "predicted_class": mapping.index(chosen) if chosen is not None else None,
        "predicted_output": chosen,
        "output_indices": indices,
        "output_spikes_by_tick": rows,
        "steps": len(rows),
        "weights_sha256": WEIGHTS_SHA256,
    }


def main() -> int:
    try:
        model = verify()
        # Do not expose the weights, training patterns, file paths or raw model.
        if sys.argv[1:] == ["status"]:
            result: dict[str, Any] = {
                "available": True,
                "source_commit": SOURCE_COMMIT,
                "weights_sha256": WEIGHTS_SHA256,
                "training_seed": model["training_seed"],
                "input_count": 192,
                "output_count": 4,
                "shared_active_inputs": model["shared_active_inputs"],
                "training_patterns": model["training_patterns"],
                "immutable": True,
                "scientific_evidence": False,
            }
        elif sys.argv[1:] == ["predict"]:
            value: object = json.loads(sys.stdin.read(8193))
            if not isinstance(value, list):
                raise ValueError("Invalid input mask")
            items = cast(list[object], value)
            if len(items) > 192 or any(
                type(i) is not int or not 0 <= i < 192 for i in items
            ):
                raise ValueError("Invalid input mask")
            mask = cast(list[int], items)
            if len(mask) != len(set(mask)):
                raise ValueError("Duplicate input index")
            result = probe(model, mask)
        else:
            raise ValueError("Unsupported reference operation")
        print(json.dumps(result, allow_nan=False, separators=(",", ":")))
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, ImportError):
        # No local path, model contents, traceback or secret enters the HTTP response.
        print(
            json.dumps(
                {
                    "available": False,
                    "error": "Pinned local V84 reference or source verification unavailable",
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
