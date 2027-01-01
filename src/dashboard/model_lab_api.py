"""Bounded, local-only model practice API; separate from formal experiments."""

from __future__ import annotations

import json
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, cast

import psutil

from src.research.associative_model import NativeAssociativeModel, encode_mask

ROOT = Path(__file__).resolve().parents[2]
REFERENCE_WORKER = Path(__file__).with_name("model_lab_reference_worker.py")
ARTIFACT = ROOT / "artifacts/local-models-20270101/mhrn-associative-v0/model.json"
TTL_SECONDS = 1800
MAX_SESSIONS = 4
MAX_EPISODES = 128
CHECKPOINTS = ROOT / "artifacts/local-model-lab-practice"
MAX_CHECKPOINTS = 16


@dataclass(slots=True)
class _Practice:
    model: NativeAssociativeModel
    touched: float


def _mask(value: object) -> list[int]:
    if not isinstance(value, list):
        raise ValueError("Input indices must be a list")
    items = cast(list[object], value)
    if len(items) > 192:
        raise ValueError("At most 192 input indices")
    return list(encode_mask(cast(list[int], items)))


def _exact(body: dict[str, Any], *fields: str) -> None:
    if set(body) != set(fields):
        raise ValueError("Unexpected or missing model-lab fields")


class ModelLabService:
    """One service per dashboard. Practice is bounded memory only, not saved."""

    def __init__(self) -> None:
        self._sessions: dict[str, _Practice] = {}
        self._lock = threading.Lock()

    def _reference(
        self, operation: str, mask: list[int] | None = None
    ) -> dict[str, Any]:
        if not ARTIFACT.is_file():
            return {
                "available": False,
                "error": "No pinned local V84 reference installed",
            }
        # Avoid stale/unchecked pyc; all imports use the verified frozen tree.
        try:
            with tempfile.TemporaryDirectory(prefix="mhrn-model-lab-") as cache:
                completed = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-B",
                        "-X",
                        f"pycache_prefix={cache}",
                        str(REFERENCE_WORKER),
                        operation,
                    ],
                    input=json.dumps(mask) if mask is not None else "",
                    capture_output=True,
                    text=True,
                    timeout=30,
                    cwd=ROOT,
                    check=False,
                )
            if completed.returncode != 0:
                return {
                    "available": False,
                    "error": "Pinned V84 source/artifact failed verification",
                }
            value: object = json.loads(completed.stdout)
            if not isinstance(value, dict):
                raise ValueError("Unexpected native worker response")
            return cast(dict[str, Any], value)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return {
                "available": False,
                "error": "Pinned V84 reference worker unavailable",
            }

    def status(self) -> dict[str, Any]:
        if not self._lock.acquire(blocking=False):
            return {
                "practice": {"available": True, "busy": True},
                "reference": {
                    "available": False,
                    "error": "Model lab is busy; refresh",
                },
                "scientific_evidence": False,
            }
        try:
            return {
                "practice": {
                    "available": True,
                    "max_episodes": MAX_EPISODES,
                    "ttl_seconds": TTL_SECONDS,
                    "backend": "native CPU, current source",
                },
                "reference": self._reference("status"),
                "scientific_evidence": False,
                "persistence": "explicit local practice checkpoints only",
                "checkpoints": [p.stem for p in self._checkpoint_files()],
            }
        finally:
            self._lock.release()

    @staticmethod
    def _checkpoint_files() -> list[Path]:
        if not CHECKPOINTS.resolve().is_relative_to(ROOT):
            raise ValueError("Invalid practice checkpoint directory")
        if not CHECKPOINTS.exists():
            return []
        return sorted(
            p
            for p in CHECKPOINTS.glob("*.json")
            if not p.is_symlink()
            and re.fullmatch(r"practice-[0-9a-f]{24}\.json", p.name)
            and p.is_file()
        )

    def _cleanup(self) -> None:
        now = time.monotonic()
        for key in list(self._sessions):
            if now - self._sessions[key].touched > TTL_SECONDS:
                del self._sessions[key]

    def post(self, operation: str, body: dict[str, Any]) -> dict[str, Any]:
        if not self._lock.acquire(blocking=False):
            raise ValueError("Model lab is busy; retry manually")
        try:
            self._cleanup()
            if (
                operation != "practice/close"
                and psutil.virtual_memory().available < 4 * 1024**3
            ):
                raise ValueError("Model lab requires at least 4 GiB available memory")
            if operation in {"practice/new", "practice/load"}:
                if operation == "practice/new":
                    _exact(body)
                    model = NativeAssociativeModel()
                else:
                    _exact(body, "checkpoint")
                    checkpoint = body["checkpoint"]
                    files = {path.stem: path for path in self._checkpoint_files()}
                    if not isinstance(checkpoint, str) or checkpoint not in files:
                        raise ValueError("Unknown local practice checkpoint")
                    model = NativeAssociativeModel.load(files[checkpoint])
                if len(self._sessions) >= MAX_SESSIONS:
                    raise ValueError(
                        "Practice session limit reached; close an existing session"
                    )
                created_key = secrets.token_urlsafe(24)
                self._sessions[created_key] = _Practice(model, time.monotonic())
                return {
                    "id": created_key,
                    "model": model.inspect(),
                    "scientific_evidence": False,
                }
            if operation == "reference/predict":
                _exact(body, "indices")
                return {
                    "probe": self._reference("predict", _mask(body["indices"])),
                    "scientific_evidence": False,
                    "reference": True,
                }
            if operation not in {
                "practice/train",
                "practice/predict",
                "practice/close",
                "practice/save",
                "practice/reset",
            }:
                raise ValueError("Unknown model-lab operation")
            key = body.get("id")
            if not isinstance(key, str) or key not in self._sessions:
                raise ValueError("Practice session absent or expired")
            session = self._sessions[key]
            if operation == "practice/close":
                _exact(body, "id")
                del self._sessions[key]
                return {"closed": True, "scientific_evidence": False}
            if operation == "practice/save":
                _exact(body, "id")
                if len(self._checkpoint_files()) >= MAX_CHECKPOINTS:
                    raise ValueError(
                        "Local practice checkpoint limit reached; preserve earlier checkpoints"
                    )
                CHECKPOINTS.mkdir(mode=0o700, parents=True, exist_ok=True)
                if not CHECKPOINTS.resolve().is_relative_to(ROOT):
                    raise ValueError("Invalid practice checkpoint directory")
                checkpoint = f"practice-{secrets.token_hex(12)}"
                path = CHECKPOINTS / f"{checkpoint}.json"
                checksum = session.model.save(path)
                if sys.platform != "win32":
                    path.chmod(0o600)
                session.touched = time.monotonic()
                return {
                    "checkpoint": checkpoint,
                    "sha256": checksum,
                    "scientific_evidence": False,
                }
            if operation == "practice/reset":
                _exact(body, "id")
                session.model = NativeAssociativeModel()
                session.touched = time.monotonic()
                return {"model": session.model.inspect(), "scientific_evidence": False}
            if operation == "practice/predict":
                _exact(body, "id", "indices")
                response = {
                    "probe": asdict(session.model.predict(_mask(body["indices"]))),
                    "model": session.model.inspect(),
                    "scientific_evidence": False,
                }
            else:
                _exact(body, "id", "indices", "teacher_class", "condition", "repeats")
                if session.model.state.training_episodes_since_creation >= MAX_EPISODES:
                    raise ValueError("Practice episode limit reached")
                teacher = body["teacher_class"]
                condition = body["condition"]
                if (
                    type(teacher) is not int
                    or teacher not in range(4)
                    or condition not in ("on", "off", "sham")
                ):
                    raise ValueError("Invalid teacher or learning control")
                repeats = body["repeats"]
                if (
                    type(repeats) is not int
                    or not 1 <= repeats <= 24
                    or session.model.state.training_episodes_since_creation + repeats
                    > MAX_EPISODES
                ):
                    raise ValueError(
                        "Practice: 1–24 presentations, maximum 128 episodes"
                    )
                mask = _mask(body["indices"])
                receipts = [
                    session.model.train(mask, teacher, condition=condition)
                    for _ in range(repeats)
                ]
                receipt = receipts[-1]
                response = {
                    "training": {
                        **asdict(receipt),
                        "presentations": repeats,
                        "total_reward_weight_updates": sum(
                            r.reward_weight_updates for r in receipts
                        ),
                    },
                    "model": session.model.inspect(),
                    "scientific_evidence": False,
                }
            session.touched = time.monotonic()
            return response
        finally:
            self._lock.release()
