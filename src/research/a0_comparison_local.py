"""Private, bounded single-use A0 CPU runner. No dashboard or registry activation."""

from __future__ import annotations

import math
import os
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator, Iterable

import psutil

_ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(_ROOT))

from src.research import a0_comparison as a0  # noqa: E402
from src.research import a0_comparison_authority as authority  # noqa: E402
from src.research.engineering_supervisor import supervise_cpu_child  # noqa: E402

SCHEMA = "MHRN_A0_CPU_CAMPAIGN_V1"
REQUEST = "MHRN_A0_CPU_SEED_REQUEST_V1"
RAW = "observations.jsonl"


def _root(root: Path) -> Path:
    actual = root.resolve(strict=True)
    a0.require(actual == _ROOT, "A0 must use its exact own source checkout")
    return actual


def _run_path(root: Path, identifier: str) -> Path:
    authority.authorization_path(root, identifier)
    return authority.safe(root, root / "artifacts/a0-cpu-v1/runs" / identifier)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _idle(root: Path, identifier: str) -> None:
    for marker in (
        root / "artifacts/gen001-v2/runs/.campaign-active.json",
        root / "artifacts/a0-cpu-v1/runs/.active.json",
    ):
        a0.require(
            not marker.exists(),
            "another isolated local campaign is active or needs review",
        )
    for path in (root / "research/experiments").glob("*/manifest.json"):
        row = authority.read_object(authority.safe(root, path), 4 * 1024**2)
        a0.require(
            row.get("experiment_id") != identifier, "experiment ID already recorded"
        )
        a0.require(
            row.get("experiment_status") != "running",
            "another scientific manifest is running",
        )
    archive = root / "research/archive/experiment_index.json"
    if archive.exists():
        a0.require(
            identifier
            not in authority.read_object(archive, 16 * 1024**2).get("experiments", {}),
            "ID belongs to archived experiment",
        )


@contextmanager
def _exclusive(root: Path, identifier: str) -> Generator[None, None, None]:
    marker = authority.safe(root, root / "artifacts/a0-cpu-v1/runs/.active.json")
    marker.parent.mkdir(parents=True, exist_ok=True)
    authority.write_exclusive(
        marker, {"experiment_id": identifier, "pid": os.getpid(), "started_at": _now()}
    )
    identity = a0.file_digest(marker)
    try:
        yield
    finally:
        a0.require(a0.file_digest(marker) == identity, "campaign lock changed")
        marker.unlink()


class RawWriter:
    """Exclusive bounded raw stream. Each complete prefix is retained on failure."""

    def __init__(self, path: Path, budget: int) -> None:
        self.path = path
        self.budget = min(a0.MAX_ARM_RAW, budget)
        a0.require(0 < self.budget <= a0.MAX_ARM_RAW, "raw stage budget exhausted")
        self.count = 0
        self.size = 0

    def append(self, row: dict[str, Any]) -> None:
        data = a0.json_bytes(row) + b"\n"
        a0.require(self.size + len(data) <= self.budget, "raw byte budget exhausted")
        a0.require(self.count <= a0.TICKS + 1, "raw record budget exhausted")
        # No same-arm retry, no substitution, no overwrite of a prior trace.
        with self.path.open("xb" if self.count == 0 else "ab") as stream:
            a0.require(stream.tell() == self.size, "raw observation stream changed")
            stream.write(data)
            stream.flush()
        self.size += len(data)
        self.count += 1

    def sync(self) -> None:
        if self.path.is_file():
            with self.path.open("ab") as stream:
                os.fsync(stream.fileno())


def _read_raw(path: Path, size: int, sha: str) -> list[dict[str, Any]]:
    a0.require(
        type(size) is int
        and 0 < size <= a0.MAX_ARM_RAW
        and path.is_file()
        and not path.is_symlink()
        and path.stat().st_size == size
        and a0.file_digest(path) == sha,
        "raw hash or size mismatch",
    )
    rows: list[dict[str, Any]] = []
    with path.open("rb") as stream:
        remaining = size
        while remaining:
            line = stream.readline(min(remaining, 1024**2) + 1)
            a0.require(
                bool(line)
                and line.endswith(b"\n")
                and len(line) <= min(remaining, 1024**2),
                "incomplete raw row",
            )
            remaining -= len(line)
            rows.append(a0.decode(line))
            a0.require(len(rows) <= a0.TICKS + 2, "too many raw records")
        a0.require(not stream.read(1), "unexpected raw bytes")
    a0.require(a0.file_digest(path) == sha, "raw data changed during readback")
    return rows


def _arm_path(run: Path, arm: a0.Arm) -> Path:
    return run / f"seed-{arm.seed}" / arm.arm_id


def _parent(root: Path, identifier: str, seed: int) -> None:
    """Verify the marker owner, allowing only CPython's exact Windows venv hop."""
    run = _run_path(root, identifier)
    marker = authority.read_object(run.parent / ".active.json")
    owner_pid = marker.get("pid")
    a0.require(
        marker.get("experiment_id") == identifier
        and type(owner_pid) is int
        and owner_pid > 0,
        "local campaign reservation missing or invalid",
    )
    root = root.resolve(strict=True)
    script = (root / "src/research/a0_comparison_local.py").resolve()
    launcher = Path(sys.executable).resolve()
    worker = psutil.Process()
    worker_cmd = worker.cmdline()
    # Windows Store CPython reports a filesystem alias in _base_executable;
    # compare the actual OS process executable of worker and supervisor.
    worker_exe = Path(worker.exe()).resolve()

    def command_is(process: psutil.Process, action: list[str]) -> bool:
        cmd = process.cmdline()
        cwd = Path(process.cwd()).resolve()
        return (
            len(cmd) == 4 + len(action)
            and cwd == root
            and (cwd / cmd[0]).resolve() == launcher
            and cmd[1:3] == ["-I", "-B"]
            and (cwd / cmd[3]).resolve() == script
            and cmd[4:] == action
        )

    worker_action = ["_worker", identifier, str(seed)]
    supervisor_action = ["run", identifier]
    a0.require(command_is(worker, worker_action), "worker argv/cwd mismatch")
    parent = worker.parent()
    a0.require(parent is not None, "worker parent missing")
    if parent is None:
        raise ValueError("worker parent missing")
    if not command_is(parent, supervisor_action):
        # Exactly one Windows CPython venv redirector, with identical argv.
        a0.require(
            sys.platform == "win32"
            and Path(parent.exe()).resolve() == launcher
            and worker_exe != launcher
            and parent.cmdline() == worker_cmd
            and command_is(parent, worker_action),
            "worker lacks exact local supervisor or Windows redirector",
        )
        parent = parent.parent()
    a0.require(
        parent is not None
        and parent.pid == owner_pid
        and Path(parent.exe()).resolve() == worker_exe
        and command_is(parent, supervisor_action),
        "worker lacks exact local supervisor and marker owner",
    )


def _expected_profile(auth: dict[str, Any], arm: a0.Arm) -> dict[str, Any]:
    return a0.object_value(auth["profiles"][f"{arm.path}/{arm.profile}"])


MONITOR_START = "monitor-start-"
MONITOR_DONE = "monitor-completed"


def _monitor_start(arm_dir: Path, started: float) -> None:
    # The directory name publishes the complete timestamp in one mkdir operation.
    # No worker/supervisor ever opens or replaces a shared mutable status file.
    a0.require(math.isfinite(started) and started >= 0, "invalid monitor clock")
    (arm_dir / (MONITOR_START + started.hex())).mkdir(exist_ok=False)


def _monitor_done(arm_dir: Path) -> None:
    (arm_dir / MONITOR_DONE).mkdir(exist_ok=False)


def _marker_dir(path: Path) -> None:
    a0.require(
        path.is_dir() and not path.is_symlink() and not path.is_junction(),
        "invalid immutable monitor marker",
    )


def _monitor_stop_reason(
    run: Path, selected: Iterable[a0.Arm], now: float
) -> str | None:
    """Observe sequential immutable marker names only, never raw or receipt bytes."""
    for arm in selected:
        folder = _arm_path(run, arm)
        try:
            folder.stat()
        except FileNotFoundError:
            # Worker has not created this arm yet. The stage budget still applies.
            return None
        _marker_dir(folder)
        done = folder / MONITOR_DONE
        completed_before = done.exists()
        if completed_before:
            _marker_dir(done)
        # If completion is seen before enumeration, its start necessarily existed
        # already. If creation happens during enumeration, the next poll sees it.
        starts = [p for p in folder.iterdir() if p.name.startswith(MONITOR_START)]
        a0.require(len(starts) <= 1, "duplicate immutable start markers")
        if not starts:
            a0.require(not completed_before, "completion without start marker")
            return None
        marker = starts[0]
        _marker_dir(marker)
        started = float.fromhex(marker.name[len(MONITOR_START) :])
        a0.require(
            math.isfinite(started) and 0 <= started <= time.monotonic(),
            "invalid monitor clock",
        )
        # A newly published marker can be newer than the caller's sampled time.
        if completed_before:
            continue
        if now - started >= a0.ARM_TIMEOUT:
            # Completion may have been published while the start was inspected.
            if done.exists():
                _marker_dir(done)
                continue
            return "arm_wall_timeout"
        return None
    return None


def _receipt(
    run: Path, arm: a0.Arm, auth: dict[str, Any]
) -> tuple[dict[str, Any], int, dict[str, str]]:
    folder = _arm_path(run, arm)
    receipt = authority.read_object(folder / "receipt.json")
    a0.require(
        receipt.get("arm") == arm.identity()
        and receipt.get("status") == "completed_observations"
        and receipt.get("report_sha256") == a0.file_digest(folder / "report.json"),
        "invalid arm receipt",
    )
    size = receipt["raw_bytes"]
    sha = receipt["raw_sha256"]
    a0.require(
        type(size) is int and isinstance(sha, str), "raw receipt metadata invalid"
    )
    rows = _read_raw(folder / RAW, size, sha)
    report = a0.reduce_arm(arm, rows, _expected_profile(auth, arm))
    a0.require(
        report == authority.read_object(folder / "report.json"),
        "independent arm reduction mismatch",
    )
    return (
        report,
        size,
        {
            "raw": sha,
            "receipt": a0.file_digest(folder / "receipt.json"),
            "report": receipt["report_sha256"],
        },
    )


def _worker(root: Path, identifier: str, seed: int) -> None:
    _root(root)
    _parent(root, identifier, seed)
    run = _run_path(root, identifier)
    auth_path = authority.authorization_path(root, identifier)
    auth = authority.read_object(auth_path)
    authority.verify_consumed(root, identifier, auth)
    arms = a0.reviewed_arms(root)
    seed_arms = tuple(arm for arm in arms if arm.seed == seed)
    a0.require(seed in a0.SEEDS and len(seed_arms) == 92, "unreviewed seed")
    folder = authority.safe(root, run / f"seed-{seed}")
    request = authority.read_object(folder / "request.json")
    preceding = [arm for arm in arms if arm.seed < seed]
    prior_total = 0
    for arm in preceding:
        previous = _arm_path(run, arm)
        receipt = authority.read_object(previous / "receipt.json")
        raw = previous / RAW
        size = receipt.get("raw_bytes")
        a0.require(
            receipt.get("arm") == arm.identity()
            and receipt.get("status") == "completed_observations"
            and type(size) is int
            and 0 < size <= a0.MAX_ARM_RAW
            and raw.is_file()
            and raw.stat().st_size == size
            and a0.file_digest(raw) == receipt.get("raw_sha256"),
            "preceding arm bytes changed",
        )
        if type(size) is not int:
            raise ValueError("invalid prior raw size")
        prior_total += size
    remaining = a0.MAX_STAGE_RAW - prior_total
    expected = {
        "schema": REQUEST,
        "experiment_id": identifier,
        "seed": seed,
        "authorization_sha256": a0.file_digest(auth_path),
        "arm_ids": [arm.arm_id for arm in seed_arms],
        "remaining_raw_bytes": remaining,
    }
    a0.require(request == expected, "seed request or preceding raw budget differs")
    authority.write_exclusive(
        folder / "seed-start.json",
        {
            "request_sha256": a0.file_digest(folder / "request.json"),
            "started_at": _now(),
        },
    )
    completed: list[str] = []
    for arm in seed_arms:
        authority.check_resources(root)
        a0.require(
            not (root / "artifacts/gen001-v2/runs/.campaign-active.json").exists(),
            "GEN001 campaign became active",
        )
        arm_dir = authority.safe(root, _arm_path(run, arm))
        arm_dir.mkdir(exist_ok=False)
        start = time.monotonic()
        authority.write_exclusive(
            arm_dir / "start.json", {"arm": arm.identity(), "started_at": _now()}
        )
        _monitor_start(arm_dir, start)
        writer = RawWriter(arm_dir / RAW, remaining)
        try:
            a0._observe(arm, writer.append)  # pyright: ignore[reportPrivateUsage]
            writer.sync()
            raw_hash = a0.file_digest(writer.path)
            report = a0.reduce_arm(
                arm,
                _read_raw(writer.path, writer.size, raw_hash),
                _expected_profile(auth, arm),
            )
            a0.require(
                time.monotonic() - start <= a0.ARM_TIMEOUT, "arm wall time exceeded"
            )
            authority.write_exclusive(arm_dir / "report.json", report)
            authority.write_exclusive(
                arm_dir / "receipt.json",
                {
                    "status": "completed_observations",
                    "arm": arm.identity(),
                    "raw_bytes": writer.size,
                    "raw_sha256": raw_hash,
                    "report_sha256": a0.file_digest(arm_dir / "report.json"),
                    "wall_seconds": time.monotonic() - start,
                    "finished_at": _now(),
                    "scientific_evidence": False,
                },
            )
            remaining -= writer.size
            completed.append(arm.arm_id)
            _monitor_done(arm_dir)
        except BaseException as exc:
            writer.sync()
            authority.write_exclusive(
                arm_dir / "failure.json",
                {
                    "status": "invalid_execution",
                    "arm": arm.identity(),
                    "error_type": type(exc).__name__,
                    "reason": str(exc)[:4000],
                    "raw_bytes": (
                        writer.path.stat().st_size if writer.path.is_file() else 0
                    ),
                    "raw_sha256": (
                        a0.file_digest(writer.path) if writer.path.is_file() else None
                    ),
                    "scientific_evidence": False,
                },
            )
            raise
    authority.verify_consumed(root, identifier, auth)
    authority.write_exclusive(
        folder / "seed-complete.json",
        {
            "seed": seed,
            "arms": completed,
            "remaining_raw_bytes": remaining,
            "scientific_evidence": False,
        },
    )


def alias_report(
    arms: Iterable[a0.Arm], reports: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    grouped: dict[tuple[int, str, str], dict[str, str]] = {}
    for arm in arms:
        aliases = (
            ("izhikevich_rs", "izhikevich_sensory", "izhikevich_motor")
            if arm.path == "playground_cpu"
            else ("REGULAR_SPIKING", "SENSORY", "MOTOR")
        )
        if arm.profile in aliases and arm.arm_id in reports:
            grouped.setdefault((arm.seed, arm.path, arm.waveform), {})[arm.profile] = (
                reports[arm.arm_id]["observed_trace_sha256"]
            )
    complete = [(key, values) for key, values in grouped.items() if len(values) == 3]
    failed = [
        {"seed": key[0], "path": key[1], "waveform": key[2], "digests": values}
        for key, values in complete
        if len(set(values.values())) != 1
    ]
    return {
        "declared_groups": 48,
        "compared_groups": len(complete),
        "mismatches": failed,
        "status": (
            "passed"
            if len(complete) == 48 and not failed
            else ("mismatch" if failed else "incomplete")
        ),
        "scientific_evidence": False,
    }


def inspect(root: Path, identifier: str) -> dict[str, Any]:
    _root(root)
    a0.require(not _run_path(root, identifier).exists(), "A0 ID already reserved")
    _idle(root, identifier)
    return authority.expected_freeze(root, identifier)


def run_campaign(root: Path, identifier: str) -> dict[str, Any]:
    _root(root)
    run = _run_path(root, identifier)
    a0.require(not run.exists(), "A0 campaign already reserved; no retry")
    _idle(root, identifier)
    auth = authority.validate(root, identifier)
    with _exclusive(root, identifier):
        consumed = authority.consume(root, identifier, auth)
        run.mkdir(exist_ok=False)
        return _run_consumed(root, run, identifier, auth, consumed)


def _run_consumed(
    root: Path, run: Path, identifier: str, auth: dict[str, Any], consumed: Path
) -> dict[str, Any]:
    started = time.monotonic()
    arms = a0.reviewed_arms(root)
    path = authority.authorization_path(root, identifier)
    permit_sha = a0.file_digest(path)
    authority.write_exclusive(
        run / "campaign-start.json",
        {
            "schema": SCHEMA,
            "experiment_id": identifier,
            "package_sha256": a0.PACKAGE_SHA256,
            "authorization_sha256": permit_sha,
            "consumed_sha256": a0.file_digest(consumed),
            "source_commit": auth["source_commit"],
            "profiles_sha256": auth["profiles_sha256"],
            "arms": [arm.identity() for arm in arms],
            "started_at": _now(),
            "scientific_evidence": False,
        },
    )
    reports: dict[str, dict[str, Any]] = {}
    proofs: dict[str, dict[str, str]] = {}
    invalid: dict[str, Any] | None = None
    raw_total = 0
    for seed in a0.SEEDS:
        folder = authority.safe(root, run / f"seed-{seed}")
        selected = tuple(arm for arm in arms if arm.seed == seed)
        timeout_reason: str | None = None
        monitor_error: str | None = None

        def cancelled() -> bool:
            nonlocal timeout_reason, monitor_error
            now = time.monotonic()
            if now - started >= a0.STAGE_TIMEOUT:
                timeout_reason = "campaign_wall_timeout"
                return True
            try:
                timeout_reason = _monitor_stop_reason(run, selected, now)
            except (ValueError, OSError, KeyError, TypeError) as exc:
                timeout_reason = "invalid_arm_monitor"
                monitor_error = f"{type(exc).__name__}: {str(exc)[:1000]}"
            return timeout_reason is not None

        try:
            a0.require(
                time.monotonic() - started < a0.STAGE_TIMEOUT,
                "campaign wall budget exhausted",
            )
            authority.check_resources(root)
            a0.require(
                not (root / "artifacts/gen001-v2/runs/.campaign-active.json").exists(),
                "GEN001 campaign became active",
            )
            folder.mkdir(exist_ok=False)
            authority.write_exclusive(
                folder / "request.json",
                {
                    "schema": REQUEST,
                    "experiment_id": identifier,
                    "seed": seed,
                    "authorization_sha256": permit_sha,
                    "arm_ids": [arm.arm_id for arm in selected],
                    "remaining_raw_bytes": a0.MAX_STAGE_RAW - raw_total,
                },
            )
            result = supervise_cpu_child(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(root / "src/research/a0_comparison_local.py"),
                    "_worker",
                    identifier,
                    str(seed),
                ],
                cwd=root,
                log_path=folder / "worker.log",
                environment=os.environ,
                timeout_seconds=min(
                    900.0, a0.STAGE_TIMEOUT - (time.monotonic() - started)
                ),
                max_rss_bytes=8 * a0.GIB,
                min_free_ram_bytes=4 * a0.GIB,
                min_free_disk_bytes=8 * a0.GIB,
                cancelled=cancelled,
            )
            authority.write_exclusive(
                folder / "supervisor.json",
                {
                    **result,
                    "monitor_stop_reason": timeout_reason,
                    "monitor_error": monitor_error,
                },
            )
            for arm in selected:
                if not (_arm_path(run, arm) / "receipt.json").is_file():
                    break
                report, size, proof = _receipt(run, arm, auth)
                a0.require(
                    raw_total + size <= a0.MAX_STAGE_RAW, "stage raw budget exceeded"
                )
                raw_total += size
                reports[arm.arm_id] = report
                proofs[arm.arm_id] = proof
            a0.require(
                result.get("status") == "completed" and result.get("returncode") == 0,
                "seed worker failed",
            )
            completion = authority.read_object(folder / "seed-complete.json")
            a0.require(
                completion.get("arms") == [arm.arm_id for arm in selected]
                and all(arm.arm_id in reports for arm in selected),
                "incomplete seed receipts",
            )
        except BaseException as exc:
            first = next((arm for arm in selected if arm.arm_id not in reports), None)
            invalid = {
                "seed": seed,
                "arm_id": first.arm_id if first else None,
                "reason": timeout_reason or f"{type(exc).__name__}: {str(exc)[:4000]}",
            }
            break
    recheck_error = None
    try:
        expected = authority.expected_freeze(root, identifier)
        a0.require(
            all(auth.get(k) == v for k, v in expected.items()),
            "source or gate receipts changed",
        )
        total = 0
        for arm in arms:
            if arm.arm_id in reports:
                result, size, proof = _receipt(run, arm, auth)
                a0.require(
                    result == reports[arm.arm_id] and proof == proofs[arm.arm_id],
                    "prior raw receipt changed",
                )
                total += size
        a0.require(total == raw_total, "rechecked raw total differs")
    except Exception as exc:
        recheck_error = f"{type(exc).__name__}: {str(exc)[:4000]}"
    aliases = alias_report(arms, reports)
    full = len(reports) == a0.MAX_ARMS and invalid is None and recheck_error is None
    status = (
        "complete_observations_pending_review"
        if full
        else "incomplete_invalid_execution"
    )
    if full and aliases["status"] != "passed":
        status = "complete_observations_alias_mismatch_pending_review"
    partial: dict[str, Any] = {}
    for arm in arms:
        p = _arm_path(run, arm) / RAW
        if arm.arm_id not in reports and p.is_file() and not p.is_symlink():
            partial[arm.arm_id] = {
                "bytes": p.stat().st_size,
                "sha256": a0.file_digest(p),
            }
    not_run = [
        arm.arm_id
        for arm in arms
        if arm.arm_id not in reports
        and arm.arm_id not in partial
        and arm.arm_id != (invalid or {}).get("arm_id")
    ]
    final = {
        "schema": SCHEMA,
        "experiment_id": identifier,
        "status": status,
        "completed_arms": list(reports),
        "invalid": invalid,
        "partial_raw": partial,
        "not_run": not_run,
        "source_recheck_error": recheck_error,
        "valid_raw_bytes": raw_total,
        "declared_arms": a0.MAX_ARMS,
        "aliases": aliases,
        "gpu_conditional_not_run": 72,
        "calibration_not_run": True,
        "pan_not_run": True,
        "review_status": (
            "pending_human_review" if full else "not_review_ready_incomplete"
        ),
        "scientific_evidence": False,
        "independent_authorship_replication": False,
        "finished_at": _now(),
        "elapsed_seconds": time.monotonic() - started,
    }
    authority.write_exclusive(
        run / "reports.json",
        {"reports": reports, "file_hashes": proofs, "scientific_evidence": False},
    )
    final["reports_sha256"] = a0.file_digest(run / "reports.json")
    authority.write_exclusive(run / "campaign-final.json", final)
    return final


def main(args: list[str] | None = None) -> int:
    argv = sys.argv[1:] if args is None else args
    a0.require(sys.flags.isolated == 1 and sys.dont_write_bytecode, "use python -I -B")
    if len(argv) == 2 and argv[0] in ("inspect", "run"):
        result = (
            inspect(_ROOT, argv[1])
            if argv[0] == "inspect"
            else run_campaign(_ROOT, argv[1])
        )
        print(a0.json_bytes(result).decode("utf-8"))
        return (
            0
            if argv[0] == "inspect"
            or result["status"] == "complete_observations_pending_review"
            else 1
        )
    if len(argv) == 3 and argv[0] == "_worker" and argv[2].isdigit():
        _worker(_ROOT, argv[1], int(argv[2]))
        return 0
    raise ValueError(
        "Usage: python -I -B src/research/a0_comparison_local.py inspect|run EXP-ID"
    )


if __name__ == "__main__":
    raise SystemExit(main())
