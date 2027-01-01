"""Dashboard-only observation epochs must not join different native sources."""

from __future__ import annotations

import json
from http.client import HTTPConnection
from threading import Thread
from typing import Any, cast

from src.controller.runtime import RuntimeController
from src.core.network import Brain5DConfig, NeuralNetwork
from src.dashboard.models import SystemMetrics
from src.dashboard.observation_identity import (
    invalidate_observation_generation,
    native_observation_generation,
)
from src.dashboard.operator_bridge import OperatorBridge
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore


def _network(tick: int) -> NeuralNetwork:
    network = NeuralNetwork(Brain5DConfig(dimensions=(2, 1, 1, 1, 1)))
    network.add_neuron((0, 0, 0, 0, 0))
    network.current_tick = tick
    return network


def _read(server: DashboardServer, path: str) -> dict[str, Any]:
    host, port = server.server_address[:2]
    conn = HTTPConnection(str(host), int(port), timeout=5)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        assert response.status == 200
        return cast(dict[str, Any], json.loads(response.read()))
    finally:
        conn.close()


def test_observation_identity_replaces_source_and_invalidates_retained_snapshot() -> (
    None
):
    old_network = _network(10)
    controller = RuntimeController(old_network)
    old_token = native_observation_generation(controller, old_network)
    assert old_token is not None
    assert native_observation_generation(controller, old_network) == old_token
    assert (
        native_observation_generation(RuntimeController(old_network), old_network)
        != old_token
    )
    store = DashboardStateStore()
    store.update(
        system=SystemMetrics(tick=10, neurons=1),
        runtime={"observation_generation": old_token},
    )
    server = DashboardServer(("127.0.0.1", 0), store, None, OperatorBridge(controller))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        for path in ("/api/status", "/api/state"):
            runtime = _read(server, path)["runtime"]
            assert runtime["observation_generation"] == old_token
            assert runtime["observation_controller_state"] == "idle"
        assert _read(server, "/api/live/io-flow")["observation_generation"] == old_token

        # Native canonical restore attaches a different network, which can have
        # a higher tick/counter than the previous execution. Never stamp the old
        # retained snapshot with the new network identity.
        restored = _network(100)
        invalidate_observation_generation(controller)
        controller.network = restored
        new_token = native_observation_generation(controller, restored)
        assert new_token is not None and new_token != old_token
        assert native_observation_generation(controller, old_network) is None
        assert _read(server, "/api/status")["runtime"]["observation_generation"] is None
        io_data = _read(server, "/api/live/io-flow")
        assert io_data["current_tick"] == 100
        assert io_data["observation_generation"] == new_token
        assert io_data["observation_controller_state"] == "idle"
        # A real source-bound subsequent publication can resume observation.
        store.update(
            system=SystemMetrics(tick=100, neurons=1),
            runtime={"observation_generation": new_token},
        )
        assert (
            _read(server, "/api/status")["runtime"]["observation_generation"]
            == new_token
        )
        store.update(runtime={})
        assert _read(server, "/api/status")["runtime"]["observation_generation"] is None

        # Even the same object cannot retain its token across an explicit
        # invalidation boundary (e.g. same instance reattachment).
        invalidate_observation_generation(controller)
        assert native_observation_generation(controller, restored) != new_token
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=1)


def test_unknown_or_backend_owned_sources_have_no_native_identity() -> None:
    network = _network(10)

    class BackendOwned:
        backend = object()

        def __init__(self) -> None:
            self.network = network

    assert native_observation_generation(None, network) is None
    assert native_observation_generation(BackendOwned(), network) is None
    assert native_observation_generation(object(), network) is None
