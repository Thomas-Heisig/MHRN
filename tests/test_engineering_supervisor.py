import os
import sys
import time
from pathlib import Path

import psutil

from src.research.engineering_supervisor import supervise_cpu_child


def test_supervised_timeout_kills_owned_child_and_grandchild(tmp_path: Path) -> None:
    pid_path = tmp_path / "pid"
    code = "import os,subprocess,sys,time; from pathlib import Path; c=subprocess.Popen([sys.executable,'-c','import time; time.sleep(120)']); Path(sys.argv[1]).write_text(str(c.pid)); time.sleep(120)"
    result = supervise_cpu_child(
        [sys.executable, "-c", code, str(pid_path)],
        cwd=tmp_path,
        log_path=tmp_path / "child.log",
        environment=os.environ,
        timeout_seconds=2,
        max_rss_bytes=512 * 1024**2,
        min_free_ram_bytes=0,
        min_free_disk_bytes=0,
    )
    assert result["status"] == "failed"
    assert result["reason"] == "wall_timeout"
    pid = int(pid_path.read_text())
    for _ in range(20):
        if not psutil.pid_exists(pid):
            break
        try:
            if psutil.Process(pid).status() == psutil.STATUS_ZOMBIE:
                break
        except psutil.NoSuchProcess:
            break
        time.sleep(0.1)
    else:
        raise AssertionError("Owned grandchild survived process supervision")


def test_supervised_cancellation_is_not_success(tmp_path: Path) -> None:
    result = supervise_cpu_child(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        cwd=tmp_path,
        log_path=tmp_path / "cancel.log",
        environment=os.environ,
        timeout_seconds=5,
        max_rss_bytes=512 * 1024**2,
        min_free_ram_bytes=0,
        min_free_disk_bytes=0,
        cancelled=lambda: True,
    )
    assert result["status"] == "failed"
    assert result["reason"] == "cancelled"
