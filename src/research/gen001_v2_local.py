"""Fixed local GEN001-V2 campaign orchestration, not a registry or dashboard entry.

Only the approved Windows host and a consumed source/plan-bound owner receipt
can launch the reviewed 20-seed protocol. A failed stage is never retried,
replaced, or treated as a measured negative outcome.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator, cast

import psutil

_ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(_ROOT))

from src.research import gen001_v2_authority as authority  # noqa: E402
from src.research import gen001_v2_execution as execution  # noqa: E402
from src.research import gen001_v2_plan as plan  # noqa: E402
from src.research.engineering_supervisor import supervise_cpu_child  # noqa: E402

SCHEMA = "MHRN_GEN001_V2_LOCAL_CAMPAIGN_V1"
REQUEST_SCHEMA = "MHRN_GEN001_V2_LOCAL_SEED_REQUEST_V1"
RECEIPT_SCHEMA = "MHRN_GEN001_V2_LOCAL_SEED_RECEIPT_V1"
ID_PATTERN = re.compile(r"EXP-[A-Za-z0-9][A-Za-z0-9_-]{0,59}")
MAX_JSON_BYTES = 16 * 1024**2
RAW = "observations.jsonl"
SEED_EPISODES = plan.MAX_EPISODES // len(plan.SEEDS)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _hash(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024**2), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe(root: Path, path: Path) -> Path:
    root = root.resolve(strict=True)
    _require(path.resolve().is_relative_to(root), "unsafe local campaign path")
    _require(
        not any(
            p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)
        ),
        "symlink in local campaign path",
    )
    return path


def _run_path(root: Path, experiment_id: str) -> Path:
    _require(
        root.resolve(strict=True) == _ROOT,
        "local campaign must use its own exact source checkout",
    )
    _require(ID_PATTERN.fullmatch(experiment_id) is not None, "unsafe experiment ID")
    return _safe(root, root / "artifacts" / "gen001-v2" / "runs" / experiment_id)


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        _require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def _decode(raw: bytes) -> dict[str, Any]:
    val: object = json.loads(raw, object_pairs_hook=_pairs)
    _require(isinstance(val, dict), "observation or receipt not an object")
    _json_bytes(val)  # Reject JSON NaN/Inf accepted by the decoder.
    return cast(dict[str, Any], val)


def _read(path: Path, limit: int = MAX_JSON_BYTES) -> dict[str, Any]:
    _require(path.is_file() and not path.is_symlink(), "missing or unsafe receipt")
    _require(path.stat().st_size <= limit, "receipt exceeds bounded size")
    return _decode(path.read_bytes())


def _write(path: Path, value: object) -> None:
    payload = _json_bytes(value) + b"\n"
    _require(len(payload) <= MAX_JSON_BYTES, "receipt exceeds bounded size")
    with path.open("xb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())


def _raw_size(path: Path) -> int:
    if not path.exists():
        return 0
    _require(path.is_file() and not path.is_symlink(), "unsafe raw observation path")
    return path.stat().st_size


class RawEvents:
    """Exclusive append-only raw file, exact bytes and global remaining budget."""

    def __init__(self, path: Path, budget: int) -> None:
        _require(
            type(budget) is int and 0 < budget <= plan.MAX_RAW_BYTES, "bad raw budget"
        )
        self.path = path
        self.budget = budget
        self.count = 0
        self.size = 0

    def append(self, event: dict[str, Any]) -> None:
        emitted = _json_bytes(event) + b"\n"
        _require(len(emitted) <= MAX_JSON_BYTES, "raw observation exceeds line budget")
        _require(self.size + len(emitted) <= self.budget, "campaign raw-byte limit")
        _require(self.count < SEED_EPISODES, "seed observation limit")
        with self.path.open("xb" if self.count == 0 else "ab") as stream:
            _require(stream.tell() == self.size, "raw observation file changed")
            stream.write(emitted)
            stream.flush()
            os.fsync(stream.fileno())
        self.size += len(emitted)
        self.count += 1


def _raw_events(
    path: Path, declared_size: int, declared_sha: str
) -> list[dict[str, Any]]:
    _require(
        type(declared_size) is int
        and 0 < declared_size <= plan.MAX_RAW_BYTES
        and _raw_size(path) == declared_size
        and _hash(path) == declared_sha,
        "raw observation size/hash mismatch",
    )
    rows: list[dict[str, Any]] = []
    remaining = declared_size
    with path.open("rb") as stream:
        while remaining:
            line = stream.readline(min(MAX_JSON_BYTES, remaining) + 1)
            _require(
                bool(line)
                and line.endswith(b"\n")
                and len(line) <= min(MAX_JSON_BYTES, remaining),
                "incomplete raw observation",
            )
            remaining -= len(line)
            rows.append(_decode(line))
            _require(len(rows) <= SEED_EPISODES, "raw observation count exceeds plan")
        _require(not stream.read(1), "unexpected raw bytes")
    _require(_hash(path) == declared_sha, "raw observations changed during readback")
    return rows


def _seed_dir(run: Path, seed: int) -> Path:
    _require(type(seed) is int and seed in plan.SEEDS, "unregistered seed")
    return run / f"seed-{seed}"


def _prior_size(run: Path, seed: int) -> int:
    """Verify all previous exact seeds completed; no arbitrary seed dispatch."""
    total = 0
    for previous in plan.SEEDS:
        if previous == seed:
            break
        folder = _seed_dir(run, previous)
        receipt = _read(folder / "seed-receipt.json")
        raw = folder / RAW
        size = _raw_size(raw)
        _require(
            receipt.get("schema") == RECEIPT_SCHEMA
            and receipt.get("status") == "completed_observations"
            and receipt.get("seed") == previous
            and receipt.get("experiment_id") == run.name
            and receipt.get("request_sha256") == _hash(folder / "request.json")
            and receipt.get("seed_report_sha256") == _hash(folder / "seed-report.json")
            and receipt.get("raw_bytes") == size
            and receipt.get("raw_sha256") == _hash(raw)
            and _read(folder / "supervisor.json").get("status") == "completed"
            and _read(folder / "supervisor.json").get("returncode") == 0,
            "previous declared seed not verified",
        )
        total += size
    _require(total < plan.MAX_RAW_BYTES, "raw budget already exhausted")
    return total


def _parent_is_supervisor(
    root: Path, experiment_id: str, seed: int, owner_pid: int
) -> None:
    # Windows CPython venv launches an exact redirector before the base
    # interpreter. Permit only that one intermediary, never ancestor search.
    # Its actual worker argv/cwd must match our process, and the actual
    # supervisor must own the exclusive campaign marker.
    root = root.resolve(strict=True)
    script = (root / "src/research/gen001_v2_local.py").resolve()
    launcher = Path(sys.executable).resolve()
    worker = psutil.Process()
    worker_cmd = worker.cmdline()
    worker_exe = Path(worker.exe()).resolve()

    def command_is(process: psutil.Process, tail: list[str]) -> bool:
        cmd = process.cmdline()
        cwd = Path(process.cwd()).resolve()
        return (
            len(cmd) == 4 + len(tail)
            and cwd == root
            and (cwd / cmd[0]).resolve() == launcher
            and cmd[1:3] == ["-I", "-B"]
            and (cwd / cmd[3]).resolve() == script
            and cmd[4:] == tail
        )

    worker_tail = ["_worker", experiment_id, str(seed)]
    supervisor_tail = ["run", experiment_id]
    _require(
        command_is(worker, worker_tail),
        "worker argv/cwd does not match fixed local command",
    )
    parent = worker.parent()
    _require(parent is not None, "worker has no local campaign parent")
    assert parent is not None
    if not command_is(parent, supervisor_tail):
        _require(
            sys.platform == "win32"
            and Path(parent.exe()).resolve() == launcher
            and worker_exe != launcher
            and parent.cmdline() == worker_cmd
            and command_is(parent, worker_tail),
            "worker lacks exact Windows venv redirector or direct supervisor",
        )
        parent = parent.parent()
    _require(
        parent is not None
        and type(owner_pid) is int
        and owner_pid > 0
        and parent.pid == owner_pid
        and Path(parent.exe()).resolve() == worker_exe
        and command_is(parent, supervisor_tail),
        "worker lacks fixed local campaign supervisor parent or marker owner",
    )


def _worker(root: Path, experiment_id: str, seed: int) -> None:
    run = _run_path(root, experiment_id)
    _require(run.is_dir(), "campaign not reserved")
    marker = _read(run.parent / ".campaign-active.json")
    owner_pid = marker.get("owner_pid")
    _require(
        marker.get("experiment_id") == experiment_id and type(owner_pid) is int,
        "campaign reservation missing",
    )
    _parent_is_supervisor(root, experiment_id, seed, cast(int, owner_pid))
    folder = _safe(root, _seed_dir(run, seed))
    initial = _read(run / "campaign-start.json")
    request_path = folder / "request.json"
    request = _read(request_path)
    auth = _read(authority.authorization_path(root, experiment_id), 262144)
    # No learning or numerical entry invoked until exact one-use receipt verifies.
    authority.verify_consumed_authorization(root, experiment_id, auth)
    _require(
        initial.get("schema") == SCHEMA
        and initial.get("experiment_id") == experiment_id
        and initial.get("protocol") == plan.PROTOCOL
        and initial.get("seeds") == list(plan.SEEDS)
        and initial.get("authorization_sha256")
        == _hash(authority.authorization_path(root, experiment_id)),
        "campaign does not match local authorization",
    )
    expected = {
        "schema": REQUEST_SCHEMA,
        "experiment_id": experiment_id,
        "seed": seed,
        "authorization_sha256": initial["authorization_sha256"],
        "raw_remaining_bytes": plan.MAX_RAW_BYTES - _prior_size(run, seed),
    }
    _require(request == expected, "seed request does not match fixed campaign")
    _require(not (folder / RAW).exists(), "raw observations already exist; no retry")
    _write(
        folder / "seed-start.json",
        {"request_sha256": _hash(request_path), "started_at": _now()},
    )
    writer = RawEvents(folder / RAW, int(expected["raw_remaining_bytes"]))
    try:
        # The evaluator itself independently verifies the same consumed authority.
        observed = execution.evaluate_authorized_seed(
            root, experiment_id, auth, seed, writer.append
        )
        _require(writer.count == SEED_EPISODES, "incomplete seed observation count")
        raw_hash = _hash(writer.path)
        raw_rows = _raw_events(writer.path, writer.size, raw_hash)
        independently_reduced = execution.reduce_seed_events(seed, raw_rows)
        _require(
            observed == independently_reduced,
            "emitted raw observations do not reproduce seed report",
        )
        authority.verify_consumed_authorization(root, experiment_id, auth)
        _write(folder / "seed-report.json", independently_reduced)
        _write(
            folder / "seed-receipt.json",
            {
                "schema": RECEIPT_SCHEMA,
                "status": "completed_observations",
                "seed": seed,
                "experiment_id": experiment_id,
                "request_sha256": _hash(request_path),
                "raw_events": writer.count,
                "raw_bytes": writer.size,
                "raw_sha256": raw_hash,
                "seed_report_sha256": _hash(folder / "seed-report.json"),
                "finished_at": _now(),
                "scientific_evidence": False,
            },
        )
    except BaseException as exc:
        _write(
            folder / "failure.json",
            {
                "status": "invalid_execution",
                "seed": seed,
                "exception_type": type(exc).__name__,
                "reason": str(exc)[:4000],
                "emitted_raw_bytes": _raw_size(writer.path),
                "emitted_raw_sha256": (
                    _hash(writer.path) if writer.path.is_file() else None
                ),
                "scientific_evidence": False,
            },
        )
        raise


def _verified_seed(
    run: Path, seed: int, experiment_id: str
) -> tuple[dict[str, Any], int]:
    folder = _seed_dir(run, seed)
    receipt = _read(folder / "seed-receipt.json")
    _require(
        receipt.get("schema") == RECEIPT_SCHEMA
        and receipt.get("status") == "completed_observations"
        and receipt.get("seed") == seed
        and receipt.get("experiment_id") == experiment_id
        and receipt.get("scientific_evidence") is False
        and receipt.get("request_sha256") == _hash(folder / "request.json")
        and receipt.get("seed_report_sha256") == _hash(folder / "seed-report.json"),
        "incomplete or inconsistent seed receipt",
    )
    size = receipt.get("raw_bytes")
    sha = receipt.get("raw_sha256")
    _require(type(size) is int and isinstance(sha, str), "raw metadata missing")
    rows = _raw_events(folder / RAW, cast(int, size), cast(str, sha))
    _require(
        len(rows) == receipt.get("raw_events") == SEED_EPISODES,
        "raw event count mismatch",
    )
    report = execution.reduce_seed_events(seed, rows)
    _require(
        report == _read(folder / "seed-report.json"),
        "seed report does not match actual raw observations",
    )
    return report, cast(int, size)


def _check_idle(root: Path, experiment_id: str) -> None:
    # A local operator's idle flag is required in addition to this direct check
    # of the isolated checkout. No active runtime is stopped automatically.
    research = root / "research"
    index = research / "archive" / "experiment_index.json"
    if index.exists():
        _require(
            experiment_id not in _read(index).get("experiments", {}),
            "experiment ID belongs to historical archive",
        )
    for path in (research / "experiments").glob("*/manifest.json"):
        value = _read(_safe(root, path))
        _require(
            value.get("experiment_id") != experiment_id,
            "experiment ID already recorded",
        )
        _require(
            value.get("experiment_status") != "running",
            "another scientific manifest is running",
        )


@contextmanager
def _exclusive_campaign(root: Path, experiment_id: str) -> Generator[None, None, None]:
    path = _safe(
        root, root / "artifacts" / "gen001-v2" / "runs" / ".campaign-active.json"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    _write(
        path,
        {
            "experiment_id": experiment_id,
            "owner_pid": os.getpid(),
            "started_at": _now(),
        },
    )
    identity = _hash(path)
    try:
        yield
    finally:
        # Only remove the marker this parent created. A crash leaves the
        # marker for manual operator inspection; it is never auto-recovered.
        _require(_hash(path) == identity, "campaign reservation changed")
        path.unlink()


def inspect(root: Path, experiment_id: str) -> dict[str, Any]:
    """Read-only preflight; never signs an authorization or creates output."""
    _require(
        not _run_path(root, experiment_id).exists(), "campaign ID already reserved"
    )
    _check_idle(root, experiment_id)
    return authority.expected_freeze(root, experiment_id)


def run_campaign(root: Path, experiment_id: str) -> dict[str, Any]:
    """Consume one owner receipt, execute only the fixed sequence, stop on invalidity."""
    root = root.resolve(strict=True)
    run = _run_path(root, experiment_id)
    _require(not run.exists(), "campaign ID already reserved; no retry")
    _check_idle(root, experiment_id)
    auth = authority.validate_authorization(root, experiment_id)
    # Exclusive local lock before receipt consumption prevents simultaneous
    # independent campaign IDs. No worker runs before receipt consumption.
    with _exclusive_campaign(root, experiment_id):
        _check_idle(root, experiment_id)
        consumed = authority.consume_authorization(root, experiment_id, auth)
        return _run_consumed(root, experiment_id, auth, consumed)


def _run_consumed(
    root: Path, experiment_id: str, auth: dict[str, Any], consumed: Path
) -> dict[str, Any]:
    run = _run_path(root, experiment_id)
    start_monotonic = time.monotonic()
    _safe(root, run)
    run.mkdir(exist_ok=False)
    initial = {
        "schema": SCHEMA,
        "protocol": plan.PROTOCOL,
        "experiment_id": experiment_id,
        "started_at": _now(),
        "seeds": list(plan.SEEDS),
        "authorization_sha256": _hash(
            authority.authorization_path(root, experiment_id)
        ),
        "consumption_sha256": _hash(consumed),
        "source_commit": auth["source_commit"],
        "source_sha256": auth["source_sha256"],
        "plan": auth["plan"],
        "environment": auth["environment"],
        "limits": auth["limits"],
        "scientific_evidence": False,
    }
    _write(run / "campaign-start.json", initial)
    reports: dict[int, dict[str, Any]] = {}
    invalid: dict[int, str] = {}
    raw_total = 0
    for seed in plan.SEEDS:
        folder = _seed_dir(run, seed)
        try:
            _require(raw_total < plan.MAX_RAW_BYTES, "raw campaign budget exhausted")
            _check_idle(root, experiment_id)
            remaining = plan.TIMEOUT_SECONDS - (time.monotonic() - start_monotonic)
            _require(remaining > 0, "raw campaign wall timeout")
            _safe(root, folder)
            folder.mkdir(exist_ok=False)
            request = {
                "schema": REQUEST_SCHEMA,
                "experiment_id": experiment_id,
                "seed": seed,
                "authorization_sha256": initial["authorization_sha256"],
                "raw_remaining_bytes": plan.MAX_RAW_BYTES - raw_total,
            }
            _write(folder / "request.json", request)
            result = supervise_cpu_child(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(root / "src/research/gen001_v2_local.py"),
                    "_worker",
                    experiment_id,
                    str(seed),
                ],
                cwd=root,
                log_path=folder / "worker.log",
                environment=os.environ,
                timeout_seconds=min(float(plan.TIMEOUT_SECONDS), remaining),
                max_rss_bytes=8 * plan.GIB,
                min_free_ram_bytes=4 * plan.GIB,
                min_free_disk_bytes=4 * plan.GIB,
            )
            _write(folder / "supervisor.json", result)
            _require(
                result.get("status") == "completed" and result.get("returncode") == 0,
                f"isolated seed failed: {result.get('reason')}",
            )
            report, size = _verified_seed(run, seed, experiment_id)
            _require(
                time.monotonic() - start_monotonic <= plan.TIMEOUT_SECONDS,
                "campaign wall timeout",
            )
            _require(
                raw_total + size <= plan.MAX_RAW_BYTES, "raw campaign limit exceeded"
            )
            raw_total += size
            reports[seed] = report
        except BaseException as exc:
            invalid[seed] = f"{type(exc).__name__}: {str(exc)[:4000]}"
            break  # No retries, substitutions or implicit continuation.
    not_run = [
        seed for seed in plan.SEEDS if seed not in reports and seed not in invalid
    ]
    # The independent reducer must explicitly indicate incomplete cohorts, not
    # interpret missing observations as silent output or measured failure.
    aggregation_error: str | None = None
    verified_files: dict[str, dict[str, object]] = {}
    try:
        expected = authority.expected_freeze(root, experiment_id)
        _require(
            all(auth.get(k) == v for k, v in expected.items()),
            "campaign source or gates changed",
        )
        # Final independent byte/readback check protects against drift after a
        # seed's immediate receipt verification, without repeating any science.
        rechecked_total = 0
        for seed, report in reports.items():
            rechecked, size = _verified_seed(run, seed, experiment_id)
            _require(rechecked == report, "previous verified seed changed")
            rechecked_total += size
            directory = _seed_dir(run, seed)
            verified_files[str(seed)] = {
                name: _hash(directory / name)
                for name in (
                    RAW,
                    "seed-receipt.json",
                    "seed-report.json",
                    "supervisor.json",
                    "request.json",
                )
            }
        _require(rechecked_total == raw_total, "raw cohort size changed")
        aggregate = execution.aggregate_seed_reports(reports, invalid)
    except Exception as exc:
        aggregation_error = f"{type(exc).__name__}: {str(exc)[:4000]}"
        aggregate = {
            "status": "invalid_aggregation",
            "scientific_evidence": False,
            "benchmark": None,
            "reason": aggregation_error,
        }
    complete = (
        aggregation_error is None
        and len(reports) == len(plan.SEEDS)
        and not invalid
        and not not_run
    )
    _write(run / "aggregate.json", aggregate)
    partial_raw = {}
    for seed in invalid:
        path = _seed_dir(run, seed) / RAW
        if path.is_file() and not path.is_symlink():
            partial_raw[str(seed)] = {"bytes": _raw_size(path), "sha256": _hash(path)}
    final = {
        "schema": SCHEMA,
        "status": (
            "completed_observations" if complete else "incomplete_invalid_execution"
        ),
        "experiment_id": experiment_id,
        "completed_seeds": list(reports),
        "invalid_seeds": {str(k): v for k, v in invalid.items()},
        "not_run_seeds": not_run,
        "verified_raw_bytes": raw_total,
        "invalid_partial_raw_files": partial_raw,
        "verified_seed_file_hashes": verified_files,
        "review_status": (
            "pending_human_review"
            if complete
            else "not_review_ready_incomplete_execution"
        ),
        "verified_episode_count": len(reports) * SEED_EPISODES,
        "scientific_execution_elapsed_seconds": time.monotonic() - start_monotonic,
        "aggregation_error": aggregation_error,
        "raw_budget_bytes": plan.MAX_RAW_BYTES,
        "aggregate_sha256": _hash(run / "aggregate.json"),
        "finished_at": _now(),
        "scientific_evidence": False,
        "independent_authorship_replication": False,
    }
    _write(run / "campaign-final.json", final)
    return final


def main(args: list[str] | None = None) -> int:
    argv = sys.argv[1:] if args is None else args
    _require(
        sys.flags.isolated == 1 and sys.dont_write_bytecode,
        "isolated invocation requires python -I -B",
    )
    if len(argv) == 2 and argv[0] in ("inspect", "run"):
        result = (
            inspect(_ROOT, argv[1])
            if argv[0] == "inspect"
            else run_campaign(_ROOT, argv[1])
        )
        print(_json_bytes(result).decode("utf-8"))
        return (
            0
            if argv[0] == "inspect" or result["status"] == "completed_observations"
            else 1
        )
    if len(argv) == 3 and argv[0] == "_worker" and argv[2].isdigit():
        _worker(_ROOT, argv[1], int(argv[2]))
        return 0
    raise ValueError(
        "Usage: python -I -B src/research/gen001_v2_local.py inspect|run EXP-ID"
    )


if __name__ == "__main__":
    raise SystemExit(main())
