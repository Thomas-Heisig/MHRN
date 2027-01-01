"""Loopback-only network configurator draft preview (no execution or deployment)."""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from src.dashboard.network_design_api import get_design, post_design
from src.playground.network_configurator import (
    configuration_catalog,
    validate_network_plan,
)
from src.playground.signal_gate_graph import (
    active_n2_example,
    compile_graph,
    example_frame,
    example_graph,
    focused_cluster_example,
    learning_example_frame,
    learning_example_graph,
    threshold_example_frame,
    threshold_example_graph,
)
from src.playground.signal_gate_graph import catalog as gate_catalog
from src.research.benchmark_exchange import capability_catalog

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "src/dashboard/static/network-configurator-preview.html"
MAX_BODY = 2 * 1024 * 1024


class PreviewHandler(BaseHTTPRequestHandler):
    def _local(self) -> bool:
        port = self.server.server_address[1]
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        return host in (f"127.0.0.1:{port}", f"localhost:{port}") and (
            origin is None or origin == f"http://{host}"
        )

    def _respond(self, code: int, data: bytes, mime: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code: int, data: object) -> None:
        self._respond(
            code,
            json.dumps(data, ensure_ascii=False, default=str).encode(),
            "application/json",
        )

    def do_GET(self) -> None:
        if not self._local():
            return self._json(403, {"error": "loopback only"})
        if self.path in ("/", "/network-configurator-preview.html"):
            return self._respond(200, HTML.read_bytes(), "text/html; charset=utf-8")
        if self.path in ("/gates", "/signal-gate-room.html"):
            return self._respond(
                200,
                (HTML.parent / "signal-gate-room.html").read_bytes(),
                "text/html; charset=utf-8",
            )
        if self.path == "/api/network-design/gate/catalog":
            return self._json(200, gate_catalog())
        if self.path == "/api/network-design/gate/learning-example":
            return self._json(
                200,
                {"graph": learning_example_graph(), "frame": learning_example_frame()},
            )
        if self.path == "/api/network-design/gate/threshold-example":
            return self._json(
                200,
                {
                    "graph": threshold_example_graph(),
                    "frame": threshold_example_frame(),
                },
            )
        if self.path in (
            "/api/network-design/gate/focused-110-example",
            "/api/network-design/gate/n2-14-example",
        ):
            graph, frame = (
                focused_cluster_example()
                if "focused-110" in self.path
                else active_n2_example()
            )
            return self._json(200, {"graph": graph, "frame": frame})
        if self.path == "/api/network-design/gate/example":
            return self._json(200, {"graph": example_graph(), "frame": example_frame()})
        if self.path == "/api/network-design/benchmark/catalog":
            return self._json(200, capability_catalog())
        if self.path == "/api/network-design/d01/progress":
            return self._json(200, get_design("d01/progress"))
        if self.path == "/api/network-design/catalog":
            return self._json(200, configuration_catalog())
        return self._json(404, {"error": "unknown endpoint"})

    def do_POST(self) -> None:
        if not self._local():
            return self._json(403, {"error": "loopback only"})
        if self.path not in (
            "/api/network-design/validate",
            "/api/network-design/gate/compile",
            "/api/network-design/gate/trace",
            "/api/network-design/recurrent/trace",
            "/api/network-design/native-hidden/trace",
        ):
            return self._json(404, {"error": "no execution endpoint"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise ValueError("invalid request size")
            plan = json.loads(self.rfile.read(length))
            if self.path == "/api/network-design/gate/compile":
                receipt = compile_graph(plan)
            elif self.path in (
                "/api/network-design/gate/trace",
                "/api/network-design/recurrent/trace",
                "/api/network-design/native-hidden/trace",
            ):
                receipt = post_design(
                    self.path.removeprefix("/api/network-design/"), plan
                )
            else:
                receipt = validate_network_plan(plan)
        except (ValueError, KeyError, TypeError, OverflowError) as exc:
            return self._json(400, {"error": str(exc), "execution_allowed": False})
        return self._json(200, receipt)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=52444)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), PreviewHandler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
