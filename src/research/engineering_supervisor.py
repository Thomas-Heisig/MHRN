"""Bounded CPU engineering child supervision, with no live-controller access.

Only the isolated orchestration layer may construct commands. This module has
no CLI accepting a caller-supplied executable.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, BinaryIO, Callable, Generator, Mapping, cast

import psutil


def _terminate(
    proc: subprocess.Popen[bytes], descendants: dict[int, psutil.Process]
) -> None:
    """Kill only the owned child process group/tree; never a shared server."""
    if sys.platform != "win32":
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    for child in list(descendants.values())[::-1]:
        try:
            child.kill()
        except psutil.NoSuchProcess:
            pass
    if proc.poll() is None:
        proc.kill()
    proc.wait(timeout=10)
    _, alive = psutil.wait_procs(list(descendants.values()), timeout=10)
    living: list[psutil.Process] = []
    for process in alive:
        try:
            if process.status() != psutil.STATUS_ZOMBIE:
                living.append(process)
        except psutil.NoSuchProcess:
            pass
    if living:
        raise RuntimeError("Owned child descendants could not be stopped")


@contextmanager
def _exclusive_local_worker() -> Generator[BinaryIO]:
    """Cross-process mutex for engineering children of this account."""
    path = Path(tempfile.gettempdir()) / "mhrn-engineering-supervisor.lock"
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise RuntimeError("Unsafe local engineering supervisor lock")
    with path.open("a+b") as lock:
        if path.stat().st_size == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        if sys.platform == "win32":
            import msvcrt

            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield lock
        finally:
            lock.seek(0)
            if sys.platform == "win32":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def supervise_cpu_child(
    command: list[str],
    *,
    cwd: Path,
    log_path: Path,
    environment: Mapping[str, str],
    timeout_seconds: float,
    max_rss_bytes: int,
    min_free_ram_bytes: int,
    min_free_disk_bytes: int,
    cancelled: Callable[[], bool] = lambda: False,
) -> dict[str, object]:
    """Existing engineering worker limits remain unchanged."""
    return _supervise_cpu_child(
        command,
        cwd=cwd,
        log_path=log_path,
        environment=environment,
        timeout_seconds=timeout_seconds,
        max_rss_bytes=max_rss_bytes,
        min_free_ram_bytes=min_free_ram_bytes,
        min_free_disk_bytes=min_free_disk_bytes,
        cancelled=cancelled,
        maximum_timeout_seconds=900,
    )


def supervise_eval003_condition(
    command: list[str], *, cwd: Path, log_path: Path, environment: Mapping[str, str]
) -> dict[str, object]:
    """The approved v2 condition cap is 1800 s; no other caller gets that cap."""
    expected = (cwd / "src/research/eval003_precision_worker.py").resolve()
    if (
        len(command) != 5
        or command[:3] != [sys.executable, "-I", "-B"]
        or Path(command[3]).resolve() != expected
    ):
        raise ValueError("Only the fixed EVAL003-V2 worker command is permitted")
    request = Path(command[4]).resolve()
    if (
        not request.is_relative_to((cwd / "research" / "experiments").resolve())
        or request.name != "request.json"
        or request.parent.parent.name != "execution"
    ):
        raise ValueError("EVAL003-V2 worker requires a reserved condition request")
    return _supervise_cpu_child(
        command,
        cwd=cwd,
        log_path=log_path,
        environment=environment,
        timeout_seconds=1800,
        max_rss_bytes=8 * 1024**3,
        min_free_ram_bytes=4 * 1024**3,
        min_free_disk_bytes=4 * 1024**3,
        maximum_timeout_seconds=1800,
    )


def _supervise_cpu_child(
    command: list[str],
    *,
    cwd: Path,
    log_path: Path,
    environment: Mapping[str, str],
    timeout_seconds: float,
    max_rss_bytes: int,
    min_free_ram_bytes: int,
    min_free_disk_bytes: int,
    cancelled: Callable[[], bool] = lambda: False,
    maximum_timeout_seconds: int = 900,
) -> dict[str, object]:
    """Supervise a disposable CPU-only child, not a general-purpose shell.

    Windows Job Object assigns a suspended child before any user code runs,
    preventing an early spawned child from escaping tree ownership. Linux uses
    an independent session and follows descendant identities via psutil.
    """
    if (
        timeout_seconds <= 0
        or timeout_seconds > maximum_timeout_seconds
        or max_rss_bytes <= 0
    ):
        raise ValueError("Invalid bounded engineering resource configuration")
    if log_path.exists():
        raise ValueError("A new exclusive child log is required")
    if (
        psutil.virtual_memory().available < min_free_ram_bytes
        or psutil.disk_usage(str(cwd)).free < min_free_disk_bytes
    ):
        raise RuntimeError("Insufficient resources for isolated worker")
    env = dict(environment)
    env.update(
        {
            "CUDA_VISIBLE_DEVICES": "",
            "OMP_NUM_THREADS": "4",
            "OPENBLAS_NUM_THREADS": "4",
            "MKL_NUM_THREADS": "4",
            "NUMEXPR_NUM_THREADS": "4",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
    )
    started = time.monotonic()
    descendants: dict[int, psutil.Process] = {}
    job = None
    status, reason = "failed", "Unknown child failure"
    maximum_rss = 0
    with _exclusive_local_worker(), log_path.open("xb") as log:
        proc = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            shell=False,
            start_new_session=sys.platform != "win32",
            creationflags=0x00000004 if sys.platform == "win32" else 0,
        )
        try:
            if sys.platform == "win32":
                job = _attach_windows_job_and_resume(proc, max_rss_bytes)
            root = psutil.Process(proc.pid)
            while proc.poll() is None:
                try:
                    children = root.children(recursive=True)
                    descendants.update({child.pid: child for child in children})
                    processes = [root, *children]
                    rss = 0
                    for process in processes:
                        try:
                            rss += process.memory_info().rss
                        except psutil.NoSuchProcess:
                            pass
                    maximum_rss = max(maximum_rss, rss)
                except psutil.NoSuchProcess:
                    break
                if cancelled():
                    reason = "cancelled"
                    break
                if time.monotonic() - started >= timeout_seconds:
                    reason = "wall_timeout"
                    break
                if (
                    maximum_rss > max_rss_bytes
                    or psutil.virtual_memory().available < min_free_ram_bytes
                ):
                    reason = "memory_limit"
                    break
                if psutil.disk_usage(str(cwd)).free < min_free_disk_bytes:
                    reason = "disk_limit"
                    break
                time.sleep(0.1)
            else:
                status = "completed" if proc.returncode == 0 else "failed"
                reason = "exit_zero" if proc.returncode == 0 else "nonzero_exit"
            if proc.poll() is not None and reason == "Unknown child failure":
                status = "completed" if proc.returncode == 0 else "failed"
                reason = "exit_zero" if proc.returncode == 0 else "nonzero_exit"
        finally:
            # Close the job even on successful exit; surviving children are
            # never left in the background. The process-group equivalent is
            # used on Linux, also on normal return.
            _close_owned_job(job)
            _terminate(proc, descendants)
    return {
        "status": status,
        "reason": reason,
        "returncode": proc.returncode,
        "elapsed_seconds": time.monotonic() - started,
        "peak_sampled_rss": maximum_rss,
        "scientific_evidence": False,
        "cpu_only": True,
    }


def _close_owned_job(job: int | None) -> None:
    if job is not None:
        _close_windows_job(job)


def _attach_windows_job_and_resume(
    proc: subprocess.Popen[bytes], max_bytes: int
) -> int:
    import ctypes
    from ctypes import wintypes

    class BasicLimit(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_longlong),
            ("PerJobUserTimeLimit", ctypes.c_longlong),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class IOCounters(ctypes.Structure):
        _fields_ = [
            (name, ctypes.c_ulonglong)
            for name in (
                "ReadOperationCount",
                "WriteOperationCount",
                "OtherOperationCount",
                "ReadTransferCount",
                "WriteTransferCount",
                "OtherTransferCount",
            )
        ]

    class ExtendedLimit(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", BasicLimit),
            ("IoInfo", IOCounters),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    # Native Windows-only dynamic function boundary; runtime platform checked by caller.
    win_dll = cast(Callable[..., Any], getattr(ctypes, "WinDLL"))
    kernel: Any = win_dll("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    kernel.SetInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    ntdll: Any = win_dll("ntdll")
    ntdll.NtResumeProcess.argtypes = [wintypes.HANDLE]
    ntdll.NtResumeProcess.restype = ctypes.c_long
    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise OSError("Cannot create isolated Windows Job Object")
    try:
        limits = ExtendedLimit()
        limits.BasicLimitInformation.LimitFlags = (
            0x00002000 | 0x00000200
        )  # KILL_ON_JOB_CLOSE | JOB_MEMORY
        limits.JobMemoryLimit = max_bytes
        if not kernel.SetInformationJobObject(
            job, 9, ctypes.byref(limits), ctypes.sizeof(limits)
        ):
            raise OSError("Cannot enforce Windows job process-tree cleanup")
        process_handle = wintypes.HANDLE(int(getattr(proc, "_handle")))
        if not kernel.AssignProcessToJobObject(job, process_handle):
            raise OSError(
                "Cannot assign suspended worker to isolated Windows Job Object"
            )
        target = psutil.Process(proc.pid)
        target.cpu_affinity(target.cpu_affinity()[:4])
        if ntdll.NtResumeProcess(process_handle) != 0:
            raise OSError("Cannot resume verified isolated worker")
        return int(job)
    except BaseException:
        kernel.CloseHandle(job)
        raise


def _close_windows_job(job: int) -> None:
    import ctypes
    from ctypes import wintypes

    # Native Windows-only dynamic function boundary; runtime platform checked by caller.
    win_dll = cast(Callable[..., Any], getattr(ctypes, "WinDLL"))
    kernel: Any = win_dll("kernel32", use_last_error=True)
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    if not kernel.CloseHandle(wintypes.HANDLE(job)):
        raise OSError("Cannot close isolated Windows Job Object")
