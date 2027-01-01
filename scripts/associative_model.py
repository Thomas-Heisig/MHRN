"""Local opt-in model commands: python -m scripts.associative_model --help."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Sequence, cast

from src.research.associative_model import (
    TRAIN_CONDITIONS,
    NativeAssociativeModel,
    TrainingCondition,
)


def _indices(value: str) -> tuple[int, ...]:
    if not value:
        return ()
    try:
        return tuple(int(item.strip()) for item in value.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use comma-separated input indices") from exc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    new = commands.add_parser(
        "new", help="Create initial weights, never a learned claim"
    )
    new.add_argument("--seed", type=int, default=840001)
    new.add_argument("--class-to-output", type=_indices, default=(0, 1, 2, 3))
    new.add_argument("--output", type=Path, required=True)

    imp = commands.add_parser("import-v84", help="Import a byte-verified model export")
    imp.add_argument("--artifact", type=Path, required=True)
    imp.add_argument("--artifact-sha256", required=True)
    imp.add_argument("--source-lock", type=Path, required=True)
    imp.add_argument("--output", type=Path, required=True)

    train = commands.add_parser(
        "train", help="Run one native, labelled teaching episode"
    )
    train.add_argument("--model", type=Path, required=True)
    train.add_argument("--input-indices", type=_indices, required=True)
    train.add_argument("--teacher-class", type=int, required=True)
    train.add_argument("--condition", choices=TRAIN_CONDITIONS, default="on")
    train.add_argument("--output", type=Path, required=True)

    predict = commands.add_parser("predict", help="Probe without teaching or reward")
    predict.add_argument("--model", type=Path, required=True)
    predict.add_argument("--input-indices", type=_indices, required=True)

    inspect = commands.add_parser("inspect", help="Inspect actual model state")
    inspect.add_argument("--model", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "new":
            model = NativeAssociativeModel(
                seed=args.seed, class_to_output=args.class_to_output
            )
            result = {
                "artifact_sha256": model.save(args.output),
                "model": model.inspect(),
            }
        elif args.command == "import-v84":
            model = NativeAssociativeModel.import_v84(
                args.artifact, args.source_lock, artifact_sha256=args.artifact_sha256
            )
            result = {
                "artifact_sha256": model.save(args.output),
                "model": model.inspect(),
            }
        elif args.command == "train":
            model = NativeAssociativeModel.load(args.model)
            receipt = model.train(
                args.input_indices,
                args.teacher_class,
                condition=cast(TrainingCondition, args.condition),
            )
            result = {
                "artifact_sha256": model.save(args.output),
                "training_receipt": asdict(receipt),
                "model": model.inspect(),
            }
        elif args.command == "predict":
            model = NativeAssociativeModel.load(args.model)
            result = asdict(model.predict(args.input_indices))
        else:
            model = NativeAssociativeModel.load(args.model)
            result = model.inspect()
    except (ValueError, RuntimeError, OSError, NotImplementedError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
