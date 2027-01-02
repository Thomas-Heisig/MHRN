"""Engineering regressions for truthful dashboard data bindings (no research run)."""

from __future__ import annotations

import json
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
from typing import Any, cast

from src.controller.runtime import RuntimeController
from src.core.network import Brain5DConfig, NeuralNetwork
from src.core.spatial_index import pack_coords
from src.dashboard.models import DashboardSnapshot, SystemMetrics
from src.dashboard.operator_bridge import OperatorBridge
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore
from src.embodiment import (
    ConnectionDescriptor,
    ConnectionKind,
    ConnectionStatus,
    ControlledEmbodimentAgent,
    DeterministicTargetEnvironment,
    RelationshipClass,
    SystemSensorAdapter,
)
from src.experience.composition import DeterministicActuator
from src.experience.engine import ExperienceEngine
from src.memory import MemoryStore, MemoryWorldModel, TransitionWorldModel
from src.self_organization.composition import compose_structural_subsystem
from src.storage.structural_journal import StructuralChangeKind, StructuralChangeRecord


def _get(server: DashboardServer, path: str) -> dict[str, Any]:
    host, port = server.server_address[:2]
    assert isinstance(host, str) and isinstance(port, int)
    connection = HTTPConnection(host, port, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        assert response.status == 200
        return cast(dict[str, Any], json.loads(response.read()))
    finally:
        connection.close()


def _network() -> NeuralNetwork:
    import random

    return NeuralNetwork(Brain5DConfig(dimensions=(3, 5, 2, 2, 2)), random.Random(42))


def test_canonical_structural_bridge_uses_real_rectangular_journal_grid(
    tmp_path: Path,
) -> None:
    network = _network()
    composed = compose_structural_subsystem(
        network, tmp_path / "structural.journal", create_bridge=True
    )
    bridge = composed["bridge"]
    empty = bridge.structural_heatmap("total_structural_activity")
    assert empty["available"] is True
    assert empty["status"] == "no_projected_events"
    assert empty["tick_from"] is None
    assert len(empty["values"]) == 3 and len(empty["values"][0]) == 5
    journal = composed["journal"]
    journal.append_and_commit(
        StructuralChangeRecord(
            1,
            4,
            StructuralChangeKind.NEURON_REMOVE,
            neuron_id=pack_coords(1, 4, 0, 0, 0),
        )
    )
    journal.append_and_commit(
        StructuralChangeRecord(
            2,
            5,
            StructuralChangeKind.SYNAPSE_ADD,
            source_id=pack_coords(2, 3, 0, 0, 0),
            target_id=0,
        )
    )
    journal.append_and_commit(
        StructuralChangeRecord(
            3, 6, StructuralChangeKind.NEURON_ADD, coord=(1, 4, 8, 0, 0)
        )
    )
    before = (tmp_path / "structural.journal").read_bytes()
    data = bridge.structural_heatmap("total_structural_activity")
    assert data["source"] == "structural_journal"
    assert data["values"][1][4] == 1 and data["values"][2][3] == 1
    assert data["matching_count"] == 3 and data["projected_count"] == 2
    assert data["unlocated_count"] == 1
    assert (data["tick_from"], data["tick_to"]) == (4, 6)
    assert bridge.structural_heatmap("synapse_additions")["projected_count"] == 1
    assert (tmp_path / "structural.journal").read_bytes() == before
    assert network.current_tick == 0


def test_unconfigured_structural_and_experience_routes_report_the_reason(
    tmp_path: Path,
) -> None:
    bridge = OperatorBridge(RuntimeController(_network()))
    bridge.config_dict = {"experience": {"enabled": False}}  # type: ignore[attr-defined]
    server = DashboardServer(
        ("127.0.0.1", 0),
        DashboardStateStore(),
        None,
        bridge,
        profiles_root=tmp_path / "profiles",
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        heatmap = _get(server, "/api/structural/heatmap")
        assert (
            heatmap["available"] is False
            and heatmap["reason"] == "structural_subsystem_not_attached"
        )
        embodiment = _get(server, "/api/embodiment/state")
        assert embodiment["available"] is False
        assert embodiment["reason"] == "experience_disabled_by_config"
        assert embodiment["configuration"]["experience_config_enabled"] is False
        for suffix in (
            "state",
            "status",
            "memory",
            "world-model",
            "predictions",
            "memory/episodes",
        ):
            data = _get(server, f"/api/cognition/{suffix}")
            assert data["available"] is False
            assert data["reason"] == "experience_disabled_by_config"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_attached_experience_dashboard_metrics_do_not_sample_or_enable_hardware(
    tmp_path: Path,
) -> None:
    sampling: list[int] = []

    def provider(tick: int) -> dict[str, int]:
        sampling.append(tick)
        return {"tick": tick}

    sensor = SystemSensorAdapter(provider)
    descriptor = ConnectionDescriptor(
        connection_id="target-actuator",
        name="Controlled target",
        kind=ConnectionKind.ACTUATOR,
        relationship=RelationshipClass.CONTROLLABLE,
        status=ConnectionStatus.CONNECTED,
        capabilities=("right",),
        available=True,
        authorized=True,
        active=True,
    )
    agent = ControlledEmbodimentAgent(
        DeterministicTargetEnvironment(), DeterministicActuator(), descriptor
    )
    agent.reset(seed=42)
    memory = MemoryWorldModel(
        MemoryStore(run_id="audit-fixture"), TransitionWorldModel(), "audit-fixture"
    )
    network = _network()
    experience = ExperienceEngine(
        sensor,
        network,
        lambda frame: {},
        lambda result, frame: None,
        agent,
        memory=memory,
    )
    snapshot = DashboardSnapshot(
        system=SystemMetrics(tick=network.current_tick),
        embodiment=experience.dashboard_metrics(),
    )
    assert snapshot.embodiment.active_sensors == 1
    assert snapshot.embodiment.active_actuators == 1
    assert snapshot.embodiment.last_observation_state is not None
    agent.emergency_stop()
    assert experience.dashboard_metrics().active_actuators == 0
    server = DashboardServer(
        ("127.0.0.1", 0),
        DashboardStateStore(snapshot),
        None,
        experience=experience,
        profiles_root=tmp_path / "profiles",
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        state = _get(server, "/api/embodiment/state")
        assert state["available"] is True
        assert state["latest_completed_cycle_tick"] is None
        assert state["loop_status"] == "configured_awaiting_cycle"
        assert state["configuration"]["experience_attached"] is True
        assert (
            next(item for item in state["loop"] if item["id"] == "encoder")["status"]
            == "configured_awaiting_cycle"
        )
        data = _get(server, "/api/cognition/memory")
        assert data["available"] is True and data["episode_count"] == 0
        assert data["source"] == "ExperienceEngine.MemoryStore"
        assert data["run_id"] == "audit-fixture"
        assert data["last_write_tick"] is None
        assert sampling == [] and network.current_tick == 0
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
