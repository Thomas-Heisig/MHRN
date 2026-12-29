"""Real-process regression for graceful dashboard SIGINT and SIGTERM shutdown."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from http.client import HTTPConnection
from pathlib import Path

import pytest

# A fresh process owns only a disposable loopback listener. On Windows, emulate
# delivery with the Python signal API instead of TerminateProcess (which cannot
# run Python handlers). POSIX exercises actual OS signals.
_CHILD = """
import signal
import sys
import threading
from pathlib import Path
from src.dashboard.server import DashboardServer, _serve_until_interrupt
from src.dashboard.state import DashboardStateStore

signum = int(sys.argv[1])
prior = {sig: signal.getsignal(sig) for sig in (signal.SIGINT, signal.SIGTERM)}
state = DashboardStateStore()
with DashboardServer(("127.0.0.1", 0), state, None) as server:
    if sys.platform == "win32":
        def request_signal():
            sys.stdin.readline()
            signal.raise_signal(signum)
        threading.Thread(target=request_signal, daemon=True).start()
    Path("port.tmp").write_text(str(server.server_address[1]), encoding="utf-8")
    Path("port.tmp").replace("port")
    _serve_until_interrupt(server)
assert all(signal.getsignal(sig) == handler for sig, handler in prior.items())
assert server.socket.fileno() == -1
Path("closed").write_text("normal cleanup", encoding="utf-8")
"""


@pytest.mark.parametrize("signum", [signal.SIGINT, signal.SIGTERM])
def test_signal_closes_dashboard_and_restores_handlers(
    tmp_path: Path, signum: signal.Signals
) -> None:
    root = Path(__file__).resolve().parents[1]
    environment = {**os.environ, "PYTHONPATH": str(root)}
    with subprocess.Popen(
        [sys.executable, "-c", _CHILD, str(int(signum))],
        cwd=tmp_path,
        env=environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ) as process:
        try:
            marker = tmp_path / "port"
            deadline = time.monotonic() + 10
            while not marker.is_file() and time.monotonic() < deadline:
                assert process.poll() is None, "dashboard exited before binding"
                time.sleep(0.02)
            port = int(marker.read_text(encoding="utf-8"))
            connection = HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                connection.request("GET", "/api/status")
                response = connection.getresponse()
                assert response.status == 200
                assert response.read()
            finally:
                connection.close()
            if sys.platform == "win32":
                assert process.stdin is not None
                process.stdin.write("signal\\n")
                process.stdin.flush()
            else:
                process.send_signal(signum)
            output, error = process.communicate(timeout=5)
            assert process.returncode == 0, (output, error)
            assert "Dashboard stopped" in output
            assert (tmp_path / "closed").read_text(encoding="utf-8") == "normal cleanup"
        finally:
            # Never leave a hung *test subprocess* behind on a regression.
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=5)
