"""Optional experiment resource observations, outside scientific metrics.

A single bounded sampler per server measures host and dashboard-process-tree
resources. Host/device load is not exclusive experiment attribution. No sampler
is started by HTTP polling, and no scientific DATA, state, RNG or gate is read or
modified. Peak values are maxima of captured samples, not OS peak counters.
"""

from __future__ import annotations

import csv
import io
import math
import shutil
import subprocess
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Callable, Generator, Mapping, Sequence, cast

import psutil

_SAMPLE_SECONDS = 1.0
_GPU_SECONDS = 10.0
_MAX_DEVICES = 16
_RESOURCE_FIELDS = (
    "host_cpu_percent",
    "host_ram_used_bytes",
    "host_ram_total_bytes",
    "host_ram_available_bytes",
    "dashboard_tree_rss_bytes",
    "dashboard_process_cpu_percent",
)


def _numeric(value: object, maximum: float | None = None) -> float | None:
    if type(value) not in (int, float):
        return None
    n = float(cast(int | float, value))
    return (
        n if math.isfinite(n) and n >= 0 and (maximum is None or n <= maximum) else None
    )


def _gpu_samples() -> list[dict[str, Any]] | None:
    """Optional host-wide NVIDIA device observation, never process attribution."""
    executable = shutil.which("nvidia-smi")
    if executable is None:
        return None
    try:
        proc = subprocess.run(
            [
                executable,
                "--query-gpu=index,name,utilization.gpu,memory.used,memory.total",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=1.5,
            check=False,
        )
        if proc.returncode != 0 or len(proc.stdout) > 16384:
            return None
        rows = list(csv.reader(io.StringIO(proc.stdout), skipinitialspace=True))[
            :_MAX_DEVICES
        ]
        results: list[dict[str, Any]] = []
        for row in rows:
            if len(row) != 5:
                continue

            def parse(cell: str, cap: float | None = None) -> float | None:
                try:
                    return _numeric(float(cell), cap)
                except ValueError:
                    return None

            utilization = parse(row[2], 100)
            used, total = parse(row[3]), parse(row[4])
            if total is not None and used is not None and used > total:
                used = None
            results.append(
                {
                    "physical_index": row[0][:32],
                    "name": row[1][:128],
                    "utilization_percent": utilization,
                    "vram_used_bytes": (
                        int(used * 1024**2) if used is not None else None
                    ),
                    "vram_total_bytes": (
                        int(total * 1024**2) if total is not None else None
                    ),
                }
            )
        return results or None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _host_sample(cpu_ready: bool) -> dict[str, Any]:
    result: dict[str, Any] = dict.fromkeys(_RESOURCE_FIELDS)
    try:
        cpu = psutil.cpu_percent(interval=None)
        if cpu_ready:
            result["host_cpu_percent"] = _numeric(cpu, 100)
    except (OSError, psutil.Error):
        pass
    try:
        memory = psutil.virtual_memory()
        result.update(
            host_ram_used_bytes=int(memory.total - memory.available),
            host_ram_total_bytes=int(memory.total),
            host_ram_available_bytes=int(memory.available),
        )
    except (OSError, psutil.Error):
        pass
    try:
        process = psutil.Process()
        cpu_times = process.cpu_times()
        result["process_cpu_seconds"] = cpu_times.user + cpu_times.system
        members = [process, *process.children(recursive=True)]
        rss = 0
        for member in members:
            rss += member.memory_info().rss
        result["dashboard_tree_rss_bytes"] = rss
    except (OSError, psutil.Error):
        # An absent process sample is not zero or a complete process-tree sum.
        pass
    return result


def workload_observation(
    metrics: Sequence[Mapping[str, object]], elapsed_seconds: float
) -> dict[str, Any]:
    """Aggregate only explicit observed counter fields in *all* rows.

    Never derive synapse operations from topology size or infer work from a
    requested step count. Reported tick observations need not be native SNN
    ticks; rates use whole measured runner wall time, not simulation dt.
    """
    output: dict[str, Any] = {
        "metric_source": "runner_observed_metrics",
        "measurement_scope": "all_rows_required",
        "row_count": len(metrics),
        "observed_ticks": None,
        "observed_ticks_per_wall_second": None,
        "neuron_tick_updates": None,
        "synapse_operations": None,
    }
    for key, destination in (
        ("ticks_executed", "observed_ticks"),
        ("neuron_tick_updates", "neuron_tick_updates"),
        ("synapse_operations", "synapse_operations"),
    ):
        values = [row.get(key) for row in metrics]
        if values and all(type(value) is int and value >= 0 for value in values):
            output[destination] = sum(cast(int, value) for value in values)
    if (
        output["observed_ticks"] is not None
        and math.isfinite(elapsed_seconds)
        and elapsed_seconds > 0
    ):
        output["observed_ticks_per_wall_second"] = (
            output["observed_ticks"] / elapsed_seconds
        )
    return output


class ResourceSession:
    def __init__(
        self,
        experiment_id: str,
        host: Callable[[bool], dict[str, Any]],
        gpu: Callable[[], list[dict[str, Any]] | None],
    ) -> None:
        self.experiment_id = experiment_id
        self._host, self._gpu = host, gpu
        self._started = time.monotonic()
        self._started_at = datetime.now(timezone.utc).isoformat()
        self._finished_at: str | None = None
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._latest: dict[str, Any] | None = None
        self._peak: dict[str, float] = {}
        self._gpu_latest: list[dict[str, Any]] | None = None
        self._gpu_at: str | None = None
        self._gpu_peaks: dict[str, int] = {}
        self._samples = 0
        self._ending: float | None = None
        self._worker = threading.Thread(
            target=self._sample_loop, name="mhrn-resource-observer", daemon=True
        )
        self._worker.start()

    def _finished_locked(self) -> bool:
        # Call under _lock: another thread may finish between host and GPU probes.
        return self._ending is not None

    def _sample_loop(self) -> None:
        gpu_due = self._started + _SAMPLE_SECONDS
        previous_cpu: tuple[float, float] | None = None
        while not self._stop.is_set():
            sample: dict[str, Any]
            try:
                sample = self._host(self._samples > 0)
            except Exception:
                sample = dict.fromkeys(_RESOURCE_FIELDS)
            sampled_at = time.monotonic()
            cpu_seconds = _numeric(sample.get("process_cpu_seconds"))
            if cpu_seconds is not None:
                if (
                    previous_cpu is not None
                    and sampled_at > previous_cpu[0]
                    and cpu_seconds >= previous_cpu[1]
                ):
                    sample["dashboard_process_cpu_percent"] = (
                        100
                        * (cpu_seconds - previous_cpu[1])
                        / (sampled_at - previous_cpu[0])
                    )
                previous_cpu = (sampled_at, cpu_seconds)
            else:
                previous_cpu = None
            now = datetime.now(timezone.utc).isoformat()
            with self._lock:
                if self._finished_locked():
                    return
                self._samples += 1
                self._latest = {
                    **{field: sample.get(field) for field in _RESOURCE_FIELDS},
                    "captured_at": now,
                }
                for field in (
                    "host_cpu_percent",
                    "dashboard_process_cpu_percent",
                    "host_ram_used_bytes",
                    "dashboard_tree_rss_bytes",
                ):
                    value = _numeric(
                        sample.get(field), 100 if field == "host_cpu_percent" else None
                    )
                    if value is not None:
                        self._peak[field] = max(value, self._peak.get(field, value))
            if time.monotonic() >= gpu_due and not self._stop.is_set():
                try:
                    devices = self._gpu()
                except Exception:
                    devices = None
                with self._lock:
                    if self._finished_locked():
                        return
                    self._gpu_latest = devices
                    self._gpu_at = datetime.now(timezone.utc).isoformat()
                    for device in devices or []:
                        value = device.get("vram_used_bytes")
                        index = device.get("physical_index")
                        if isinstance(index, str) and type(value) is int and value >= 0:
                            self._gpu_peaks[index] = max(
                                value, self._gpu_peaks.get(index, value)
                            )
                gpu_due = time.monotonic() + _GPU_SECONDS
            self._stop.wait(_SAMPLE_SECONDS)

    def finish(self) -> dict[str, Any]:
        # Do not delay the scientific runner for a slow or unsupported provider.
        self._stop.set()
        with self._lock:
            if self._ending is None:
                self._ending = time.monotonic()
                self._finished_at = datetime.now(timezone.utc).isoformat()
        return self.snapshot()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "schema_version": 1,
                "experiment_id": self.experiment_id,
                "status": (
                    "completed_sampling" if self._ending is not None else "sampling"
                ),
                "elapsed_seconds": (self._ending or time.monotonic()) - self._started,
                "sample_count": self._samples,
                "started_at": self._started_at,
                "finished_at": self._finished_at,
                "sample_interval_target_seconds": _SAMPLE_SECONDS,
                "gpu_interval_target_seconds": _GPU_SECONDS,
                "source": "psutil + optional nvidia-smi",
                "attribution": "host_and_dashboard_process_tree_not_experiment_exclusive",
                "rss_caveat": "process-tree RSS sum may count shared pages multiple times",
                "peak_definition": "maximum_observed_sample_not_absolute_peak",
                "latest": dict(self._latest) if self._latest is not None else None,
                "peak": dict(self._peak),
                "gpu": {
                    "provider": "nvidia-smi",
                    "scope": "physical_devices_host_wide_not_cuda_usage_proof",
                    "captured_at": self._gpu_at,
                    "status": (
                        "available"
                        if self._gpu_latest is not None
                        else (
                            "unavailable" if self._gpu_at is not None else "not_sampled"
                        )
                    ),
                    "devices": (
                        [dict(device) for device in self._gpu_latest]
                        if self._gpu_latest is not None
                        else None
                    ),
                    "sampled_vram_peak_bytes": dict(self._gpu_peaks),
                },
                "scientific_evidence": False,
            }


class ExperimentResourceMonitor:
    """One active optional observation; overlapping experiments are not conflated."""

    def __init__(
        self,
        host: Callable[[bool], dict[str, Any]] = _host_sample,
        gpu: Callable[[], list[dict[str, Any]] | None] = _gpu_samples,
    ) -> None:
        self._host, self._gpu = host, gpu
        self._gpu_lock = threading.Lock()
        self._gpu_due = 0.0
        self._lock = threading.Lock()
        self._active: ResourceSession | None = None
        self._last: dict[str, Any] | None = None

    def _bounded_gpu(self) -> list[dict[str, Any]] | None:
        if not self._gpu_lock.acquire(blocking=False):
            return None
        try:
            if time.monotonic() < self._gpu_due:
                return None
            self._gpu_due = time.monotonic() + _GPU_SECONDS
            return self._gpu()
        finally:
            self._gpu_lock.release()

    def publish_workload(self, experiment_id: str, workload: dict[str, Any]) -> None:
        with self._lock:
            if self._last is not None and self._last["experiment_id"] == experiment_id:
                self._last = {**self._last, "workload": workload}

    @contextmanager
    def observe(
        self, experiment_id: str
    ) -> Generator[ResourceSession | None, None, None]:
        with self._lock:
            session = None
            if self._active is None:
                try:
                    session = ResourceSession(
                        experiment_id, self._host, self._bounded_gpu
                    )
                    self._active = session
                except (RuntimeError, OSError):
                    pass
        try:
            yield session
        finally:
            if session is not None:
                result = session.finish()
                with self._lock:
                    self._last = result
                    self._active = None

    def status(self) -> dict[str, Any]:
        with self._lock:
            active = self._active
            last = self._last
        return {
            "status": "sampling" if active is not None else "idle",
            "active": active.snapshot() if active is not None else None,
            "last": last,
            "scientific_evidence": False,
        }
