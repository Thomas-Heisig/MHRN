"""Actual local dashboard HTTP boundary for the design-only reference."""

from http.client import HTTPConnection
from threading import Thread

from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore
from tests.dashboard_http import request_json


def test_local_dashboard_network_design_and_real_trace() -> None:
    store = DashboardStateStore()
    server = DashboardServer(("127.0.0.1", 0), store, None, None)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        prefix = "/api/network-design/"
        status, cat = request_json(server, "GET", prefix + "catalog")
        assert status == 200 and "signal_gate" in cat["engines"]
        status, benchmark = request_json(server, "GET", prefix + "benchmark/catalog")
        assert status == 200 and not benchmark["launch_allowed"]
        assert any(x["id"] == "brian2_cpu" and x["status"] == "measured_scoped" for x in benchmark["adapters"])
        status, catalog = request_json(server, "GET", prefix + "gate/catalog")
        assert status == 200 and not catalog["engineering_receipts"]["scientific_evidence"]
        for name, count in (("focused-110-example", 110), ("n2-14-example", 14)):
            status, fixture = request_json(server, "GET", prefix + "gate/" + name)
            assert status == 200 and len(fixture["graph"]["gates"]) == count
            status, trace = request_json(server, "POST", prefix + "gate/trace",
                {"graph": fixture["graph"], "frames": [fixture["frame"]]})
            assert status == 200 and not trace["scientific_evidence"]
        status, example = request_json(server, "GET", prefix + "gate/learning-example")
        assert status == 200
        graph, frame = example["graph"], example["frame"]
        status, compiled = request_json(server, "POST", prefix + "gate/compile", graph)
        assert status == 200 and compiled["gate_count"] == 149
        status, trace = request_json(
            server, "POST", prefix + "gate/trace", {"graph": graph, "frames": [frame] * 6}
        )
        assert status == 200 and trace["scientific_evidence"] is False
        assert trace["traces"][-1]["signals"]["S1.weight"] != 4
        status, result = request_json(
            server, "POST", prefix + "validate",
            {"regions": [{"id": "cluster", "engine": "signal_gate", "settings": graph}], "connections": []},
        )
        assert status == 200 and result["execution_allowed"] is False
        assert store.snapshot().experiment_state.active_session is None
        status, _ = request_json(server, "POST", prefix + "gate/trace", {"graph": graph, "frames": [frame] * 33})
        assert status in (400, 413)
        status, _ = request_json(server, "POST", prefix + "launch", {})
        assert status == 404
        host, port = server.server_address
        conn = HTTPConnection(host, port, timeout=5)
        try:
            conn.request("GET", prefix + "catalog", headers={"Origin": "https://example.invalid"})
            assert conn.getresponse().status == 403
        finally:
            conn.close()
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)
