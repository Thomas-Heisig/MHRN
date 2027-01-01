"""Validate / hash a declarative model and optional unit-bound configuration."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

import yaml

from src.config.model_description import (
    load_json_contract,
    load_unit_checked_config,
    validate_model_description,
)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--units", type=Path)
    args = parser.parse_args(argv)
    if (args.config is None) != (args.units is None):
        parser.error("--config and --units must be supplied together")
    try:
        receipt = validate_model_description(load_json_contract(args.model))
        payload = {"model": asdict(receipt), "configuration": None}
        if args.config is not None:
            _, config_receipt = load_unit_checked_config(args.config, args.units)
            payload["configuration"] = asdict(config_receipt)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"Validation failed: {exc}\n")
    print(json.dumps(payload, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
