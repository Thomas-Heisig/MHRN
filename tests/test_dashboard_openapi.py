"""HTTP and coverage regressions for the initial observation contract."""

from threading import Thread

from src.dashboard.openapi_contract import OBSERVATIONS, build_openapi_contract
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore
from tests.dashboard_http import request_json


def test_openapi_contract_is_unique_and_read_only() -> None:
    schema = build_openapi_contract()
    assert schema["openapi"] == "3.1.0"
    assert schema["x-mhrn-coverage"] == "curated-read-only-subset"
    paths = schema["paths"]
    assert isinstance(paths, dict)
    assert len(paths) == len(OBSERVATIONS)
    assert len({operation for _, operation, _, _ in OBSERVATIONS}) == len(paths)
    assert all(
        isinstance(methods, dict) and set(methods) == {"get"}
        for methods in paths.values()
    )
    assert "/api/control" not in paths
    assert "/api/model-lab/status" not in paths


def test_openapi_is_json_from_real_http_server() -> None:
    server = DashboardServer(("127.0.0.1", 0), DashboardStateStore(), None, None)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        for path in ("/openapi.json", "/api/openapi.json"):
            status, response = request_json(server, "GET", path)
            assert status == 200
            assert response == build_openapi_contract()
        status, response = request_json(server, "GET", "/healthz")
        assert status == 200 and response["status"] == "ok"
        status, response = request_json(server, "GET", "/api/nonexistent-contract")
        assert status == 404 and "error" in response
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)
