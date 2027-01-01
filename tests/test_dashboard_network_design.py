"""Actual local dashboard HTTP boundary for the design-only reference."""

from http.client import HTTPConnection
from threading import Thread

from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore
from src.playground.recurrent_preview import example_settings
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
        assert any(
            x["id"] == "brian2_cpu" and x["status"] == "measured_scoped"
            for x in benchmark["adapters"]
        )
        status, catalog = request_json(server, "GET", prefix + "gate/catalog")
        assert (
            status == 200 and not catalog["engineering_receipts"]["scientific_evidence"]
        )
        for name, count in (("focused-110-example", 110), ("n2-14-example", 14)):
            status, fixture = request_json(server, "GET", prefix + "gate/" + name)
            assert status == 200 and len(fixture["graph"]["gates"]) == count
            status, trace = request_json(
                server,
                "POST",
                prefix + "gate/trace",
                {"graph": fixture["graph"], "frames": [fixture["frame"]]},
            )
            assert status == 200 and not trace["scientific_evidence"]
        status, example = request_json(server, "GET", prefix + "gate/learning-example")
        assert status == 200
        graph, frame = example["graph"], example["frame"]
        status, compiled = request_json(server, "POST", prefix + "gate/compile", graph)
        assert status == 200 and compiled["gate_count"] == 149
        status, trace = request_json(
            server,
            "POST",
            prefix + "gate/trace",
            {"graph": graph, "frames": [frame] * 6},
        )
        assert status == 200 and trace["scientific_evidence"] is False
        assert trace["traces"][-1]["signals"]["S1.weight"] != 4
        status, result = request_json(
            server,
            "POST",
            prefix + "validate",
            {
                "regions": [
                    {"id": "cluster", "engine": "signal_gate", "settings": graph}
                ],
                "connections": [],
            },
        )
        assert status == 200 and result["execution_allowed"] is False
        assert store.snapshot().experiment_state.active_session is None
        status, _ = request_json(
            server,
            "POST",
            prefix + "gate/trace",
            {"graph": graph, "frames": [frame] * 33},
        )
        assert status in (400, 413)
        status, _ = request_json(server, "POST", prefix + "launch", {})
        assert status == 404
        host, port = server.server_address
        conn = HTTPConnection(host, port, timeout=5)
        try:
            conn.request(
                "GET", prefix + "catalog", headers={"Origin": "https://example.invalid"}
            )
            assert conn.getresponse().status == 403
        finally:
            conn.close()
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


def test_recurrent_design_http_contract_and_active_session_guard():
    store = DashboardStateStore()
    server = DashboardServer(("127.0.0.1", 0), store, None, None)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        prefix = "/api/network-design/"
        status, cat = request_json(server, "GET", prefix + "catalog")
        assert status == 200 and "native_recurrent" in cat["engines"]
        plan = {
            "regions": [
                {
                    "id": "test",
                    "engine": "native_recurrent",
                    "settings": example_settings(),
                }
            ],
            "connections": [],
        }
        status, receipt = request_json(server, "POST", prefix + "validate", plan)
        assert status == 200 and receipt["local_preview_allowed"]
        body = {"plan": plan, "plan_sha256": receipt["plan_sha256"]}
        status, result = request_json(server, "POST", prefix + "recurrent/trace", body)
        assert status == 200 and result["spike_count"] == 2
        assert result["plan_sha256"] == body["plan_sha256"]
        assert not result["scientific_evidence"]
        assert store.snapshot().experiment_state.active_session is None
        status, result = request_json(
            server,
            "POST",
            prefix + "recurrent/trace",
            {**body, "plan_sha256": "0" * 64},
        )
        assert status == 400
        status, result = request_json(
            server,
            "POST",
            "/api/experiment/session/start",
            {"session_id": "test-only", "mode": "experiment"},
        )
        assert status == 200
        status, _ = request_json(server, "POST", prefix + "recurrent/trace", body)
        assert status == 409
        assert (
            store.snapshot().experiment_state.active_session.session_id == "test-only"
        )
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


def test_native_hidden_core_http_contract_isolated_and_hash_bound():
    from src.playground.native_hidden_preview import example_settings as hidden_settings

    store = DashboardStateStore()
    server = DashboardServer(("127.0.0.1", 0), store, None, None)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        prefix = "/api/network-design/"
        status, cat = request_json(server, "GET", prefix + "catalog")
        assert (
            status == 200
            and cat["engines"]["native_hidden"]["scientific_evidence"] is False
        )
        plan = {
            "regions": [
                {"id": "test", "engine": "native_hidden", "settings": hidden_settings()}
            ],
            "connections": [],
        }
        status, receipt = request_json(server, "POST", prefix + "validate", plan)
        assert status == 200 and receipt["local_preview_allowed"]
        assert receipt["local_preview_kind"] == "native_hidden"
        assert receipt["execution_allowed"] is False
        body = {"plan": plan, "plan_sha256": receipt["plan_sha256"]}
        status, result = request_json(
            server, "POST", prefix + "native-hidden/trace", body
        )
        assert (
            status == 200
            and len(result["neurons"]) == 38
            and len(result["edges"]) == 224
        )
        assert result["plan_sha256"] == body["plan_sha256"]
        assert result["hidden_counts"] == [0, 4, 0, 0]
        assert result["scientific_evidence"] is False and not result["persisted"]
        assert store.snapshot().experiment_state.active_session is None
        status, _ = request_json(server, "POST", prefix + "recurrent/trace", body)
        assert status == 400
        status, _ = request_json(
            server,
            "POST",
            prefix + "native-hidden/trace",
            {**body, "plan_sha256": "0" * 64},
        )
        assert status == 400
        mixed = {
            "regions": plan["regions"]
            + [
                {
                    "id": "other",
                    "engine": "native_recurrent",
                    "settings": example_settings(),
                }
            ],
            "connections": [],
        }
        status, draft = request_json(server, "POST", prefix + "validate", mixed)
        assert status == 200 and not draft["local_preview_allowed"]
        status, _ = request_json(
            server,
            "POST",
            prefix + "native-hidden/trace",
            {"plan": mixed, "plan_sha256": draft["plan_sha256"]},
        )
        assert status == 400
        status, _ = request_json(
            server,
            "POST",
            "/api/experiment/session/start",
            {"session_id": "guard", "mode": "experiment"},
        )
        assert status == 200
        status, _ = request_json(server, "POST", prefix + "native-hidden/trace", body)
        assert status == 409
        assert store.snapshot().experiment_state.active_session.session_id == "guard"
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


def test_d01_progress_http_is_loopback_read_only(monkeypatch):
    monkeypatch.delenv("MHRN_D01_LIVE_PATH", raising=False)
    store = DashboardStateStore()
    server = DashboardServer(("127.0.0.1", 0), store, None, None)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        status, payload = request_json(
            server, "GET", "/api/network-design/d01/progress"
        )
        assert (
            status == 200
            and payload["status"] == "NOT_CONFIGURED"
            and payload["launch_allowed"] is False
        )
        status, _ = request_json(server, "POST", "/api/network-design/d01/progress", {})
        assert status == 404
        assert store.snapshot().experiment_state.active_session is None
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)
