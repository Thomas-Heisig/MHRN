"""One-use operator-issued local freeze for the approved precision study.

This module cannot create an authorization. The owner/operator supplies the
receipt after verified gates and an idle Thomas-PC. A checked-in proposal or
passing code test must never authorize a scientific run.
"""

from __future__ import annotations

import importlib.metadata
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, cast

from src.core.neuron import NeuronConfig, NeuronModel

from .eval003_precision_contract import (
    CELLS,
    GIB,
    PLAN_SHA256,
    PREREG_SHA256,
    PROTOCOL,
    SEEDS,
    STAGES,
    STATES,
    TICKS,
    TIMEOUT_SECONDS,
    digest,
    exact_prereg,
    file_digest,
    json_bytes,
    require,
)

AUTH_SCHEMA = "MHRN_EVAL003_LOCAL_AUTHORIZATION_V1"
ID_PATTERN = re.compile(r"EXP-[A-Za-z0-9][A-Za-z0-9_-]{0,59}")


def config() -> NeuronConfig:
    return NeuronConfig.isolated_reference(
        model=NeuronModel.IZHIKEVICH,
        dt_ms=1.0,
        a=0.02,
        b=0.2,
        c=-65.0,
        d=8.0,
        initial_v=-65.0,
        initial_u=-13.0,
        izhikevich_threshold=30.0,
        refractory_ticks=0,
    )


def source_files(root: Path) -> dict[str, str]:
    paths = sorted((root / "src").rglob("*.py"))
    require(bool(paths), "source checkout missing")
    result: dict[str, str] = {}
    for path in paths:
        require(
            path.is_file()
            and not path.is_symlink()
            and path.resolve().is_relative_to(root.resolve()),
            "untrusted source path",
        )
        result[path.relative_to(root).as_posix()] = file_digest(path)
    return result


def environment() -> dict[str, Any]:
    return {
        "python": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "brian2": importlib.metadata.version("brian2"),
        "numpy": importlib.metadata.version("numpy"),
        "sympy": importlib.metadata.version("sympy"),
        "system": platform.system(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "machine_node": platform.node(),
        "byteorder": sys.byteorder,
        "binary64": {
            "mant_dig": sys.float_info.mant_dig,
            "radix": sys.float_info.radix,
            "max_exp": sys.float_info.max_exp,
        },
        "worker_environment": {
            "CUDA_VISIBLE_DEVICES": "",
            "OMP_NUM_THREADS": "4",
            "OPENBLAS_NUM_THREADS": "4",
            "MKL_NUM_THREADS": "4",
            "NUMEXPR_NUM_THREADS": "4",
            "PYTHONDONTWRITEBYTECODE": "1",
        },
    }


def git_source(root: Path) -> str:
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        capture_output=True,
        check=True,
        text=True,
        timeout=10,
    ).stdout.strip()
    require(re.fullmatch(r"[0-9a-f]{40}", head) is not None, "unverifiable git head")
    dirty = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=normal"],
        capture_output=True,
        check=True,
        text=True,
        timeout=15,
    ).stdout
    require(not dirty.strip(), "source checkout is not clean")
    return head


def authorization_path(root: Path, experiment_id: str) -> Path:
    require(
        ID_PATTERN.fullmatch(experiment_id) is not None, "unsafe experiment identifier"
    )
    path = (
        root / "artifacts" / "eval003-v2" / "authorization" / (experiment_id + ".json")
    )
    require(
        path.resolve().is_relative_to(root.resolve())
        and not any(
            part.is_symlink()
            for part in (path, *path.parents)
            if part.is_relative_to(root)
        ),
        "unsafe authorization location",
    )
    return path


def check_seed_collisions(root: Path) -> None:
    """Reject explicit overlapping seed lists anywhere in existing preregistrations."""
    from .eval003_precision_contract import PREREG

    def scan(value: object) -> set[int]:
        found: set[int] = set()
        if isinstance(value, dict):
            for key, sub in cast(dict[str, object], value).items():
                # Scan while sub is still typed as object; the list narrowing
                # below is only for collecting explicit integer seed values.
                found.update(scan(sub))
                if key.lower() in (
                    "seeds",
                    "explicit_seeds",
                    "seed_list",
                ) and isinstance(sub, list):
                    found.update(x for x in cast(list[object], sub) if type(x) is int)
        elif isinstance(value, list):
            for sub in cast(list[object], value):
                found.update(scan(sub))
        return found

    research = root / "research"
    own = research / PREREG
    for path in (research / "preregistrations").rglob("*.json"):
        if path == own:
            continue
        require(
            not path.is_symlink() and path.resolve().is_relative_to(research.resolve()),
            "unsafe preregistration path",
        )
        value: object = json.loads(path.read_bytes())
        require(not (scan(value) & set(SEEDS)), f"explicit seed collision: {path.name}")


def expected_freeze(root: Path, experiment_id: str) -> dict[str, Any]:
    """Read-only inspector: prepare exact fields for owner authorization, never sign/launch."""
    require(
        platform.system() == "Windows",
        "EVAL003 V2 is restricted to the approved Thomas-PC Windows environment",
    )
    exact_prereg(root / "research")
    check_seed_collisions(root)
    env = environment()
    require(
        env["brian2"] == "2.10.1"
        and env["binary64"] == {"mant_dig": 53, "radix": 2, "max_exp": 1024},
        "reference version or binary64 mismatch",
    )
    sources = source_files(root)
    return {
        "schema": AUTH_SCHEMA,
        "protocol": PROTOCOL,
        "experiment_id": experiment_id,
        "approved_report_sha256": PLAN_SHA256,
        "preregistration_sha256": PREREG_SHA256,
        "source_commit": git_source(root),
        "source_sha256": digest(json_bytes(sources)),
        "neuron_config_sha256": digest(json_bytes(config().to_dict())),
        "environment": env,
        "seeds": list(SEEDS),
        "ticks": TICKS,
        "cells": CELLS,
        "states_per_seed": STATES,
        "conditions": list(STAGES),
        "limits": {
            "condition_timeout_seconds": TIMEOUT_SECONDS,
            "worker_max_rss_bytes": 8 * GIB,
            "minimum_host_available_bytes": 4 * GIB,
            "minimum_free_disk_bytes": 4 * GIB,
        },
    }


def _object(path: Path) -> dict[str, Any]:
    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 262144,
        "local authorization missing, unsafe or too large",
    )
    value: object = json.loads(path.read_bytes())
    require(isinstance(value, dict), "invalid authorization object")
    return cast(dict[str, Any], value)


def _date(value: object) -> datetime:
    require(isinstance(value, str), "authorization timestamp missing")
    dt = datetime.fromisoformat(cast(str, value))
    require(dt.tzinfo is not None, "authorization timestamp lacks timezone")
    return dt.astimezone(timezone.utc)


def validate_authorization(root: Path, experiment_id: str) -> dict[str, Any]:
    path = authorization_path(root, experiment_id)
    # Fail before any environment setup, source scan, file creation or runner import.
    raw = _object(path)
    require(
        not path.with_suffix(".consumed.json").exists(),
        "one-use local authorization already consumed",
    )
    expected = expected_freeze(root, experiment_id)
    require(
        all(raw.get(k) == v for k, v in expected.items()),
        "authorization does not match exact source/plan/environment/budget",
    )
    require(
        raw.get("host_scope") == "THOMAS-PC"
        and raw.get("gates_verified") is True
        and raw.get("idle_verified") is True
        and raw.get("explicit_local_launch_approved") is True,
        "local operator approval / gate / idle receipt missing",
    )
    now = datetime.now(timezone.utc)
    issued = _date(raw.get("issued_at"))
    expires = _date(raw.get("expires_at"))
    require(
        issued <= now < expires and 0 < (expires - issued).total_seconds() <= 1800,
        "local authorization expired or too broad",
    )
    return raw


def consume_authorization(
    root: Path, experiment_id: str, expected: dict[str, Any]
) -> Path:
    path = authorization_path(root, experiment_id)
    reread = _object(path)
    require(reread == expected, "authorization changed before consumption")
    used_path = path.with_suffix(".consumed.json")
    # Exclusive durable reservation. No reissue or overwrite from this code.
    with used_path.open("xb") as stream:
        stream.write(
            json_bytes(
                {
                    "authorization_sha256": file_digest(path),
                    "experiment_id": experiment_id,
                    "source_commit": expected["source_commit"],
                    "consumed_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            + b"\n"
        )
    return used_path


def verify_consumed_authorization(
    root: Path, experiment_id: str, expected: dict[str, Any]
) -> None:
    require(
        platform.system() == "Windows", "worker not on permitted Windows environment"
    )
    path = authorization_path(root, experiment_id)
    actual = _object(path)
    used = _object(path.with_suffix(".consumed.json"))
    require(
        actual == expected
        and used.get("authorization_sha256") == file_digest(path)
        and used.get("experiment_id") == experiment_id
        and used.get("source_commit") == expected.get("source_commit"),
        "worker lacks consumed local authorization",
    )
    # A legitimate run can exceed the authorization issuance window; the one-use
    # marker time (not completion wall time) must be within that window.
    require(
        _date(actual.get("issued_at"))
        <= _date(used.get("consumed_at"))
        < _date(actual.get("expires_at")),
        "worker authorization was not consumed in its validity window",
    )
    current = environment()
    require(
        current == expected.get("environment"), "worker runtime environment mismatch"
    )
    for key, value in current["worker_environment"].items():
        require(os.environ.get(key) == value, "worker resource environment mismatch")
