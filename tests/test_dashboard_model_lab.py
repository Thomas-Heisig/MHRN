"""Engineering fixtures for the local-only UI API; not scientific measurements."""

from __future__ import annotations

import json
import socket
import threading
import time
from collections.abc import Iterator
from http.client import HTTPConnection
from pathlib import Path
from typing import Any, cast

import pytest

from src.dashboard import model_lab_api as api
from src.dashboard.models import DashboardSnapshot
from src.dashboard.server import DashboardServer
from src.dashboard.state import DashboardStateStore


@pytest.fixture
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api, "ROOT", tmp_path)
    monkeypatch.setattr(api, "CHECKPOINTS", tmp_path / "practice")
    monkeypatch.setattr(api, "ARTIFACT", tmp_path / "absent-model.json")
    # Resource policy itself is tested separately; fixture never reads actual owner weights.
    monkeypatch.setattr(
        api.psutil,
        "virtual_memory",
        lambda: type("Mem", (), {"available": 8 * 1024**3})(),
    )


def test_local_practice_real_native_receipt_and_frozen_probe(isolated: None) -> None:
    service = api.ModelLabService()
    status = service.status()
    assert status["reference"]["available"] is False
    assert status["scientific_evidence"] is False
    assert status["checkpoints"] == []
    assert not api.CHECKPOINTS.exists()
    created = service.post("practice/new", {})
    key = created["id"]
    assert created["model"]["changed_from_initial_weights"] == 0
    before = created["model"]["weights_sha256"]
    control = service.post(
        "practice/train",
        {
            "id": key,
            "indices": list(range(48)),
            "teacher_class": 0,
            "condition": "off",
            "repeats": 1,
        },
    )
    assert control["training"]["total_reward_weight_updates"] == 0
    trained = service.post(
        "practice/train",
        {
            "id": key,
            "indices": list(range(48)),
            "teacher_class": 0,
            "condition": "on",
            "repeats": 1,
        },
    )
    assert trained["training"]["total_reward_weight_updates"] > 0
    assert trained["model"]["weights_sha256"] != before
    digest = trained["model"]["weights_sha256"]
    probe = service.post("practice/predict", {"id": key, "indices": []})
    assert probe["probe"]["status"] == "silent"
    assert probe["probe"]["weights_sha256"] == digest
    assert "weights" not in probe["model"]
    assert probe["scientific_evidence"] is False
    absent = service.post("reference/predict", {"indices": []})
    assert absent["probe"]["available"] is False
    saved = service.post("practice/save", {"id": key})
    assert saved["checkpoint"] in service.status()["checkpoints"]
    reset = service.post("practice/reset", {"id": key})
    assert reset["model"]["weights_sha256"] == before
    service.post("practice/close", {"id": key})
    loaded = service.post("practice/load", {"checkpoint": saved["checkpoint"]})
    assert loaded["model"]["weights_sha256"] == digest
    assert loaded["scientific_evidence"] is False
    assert loaded["id"] != key
    with pytest.raises(ValueError):
        service.post("practice/load", {"checkpoint": "../../model.json"})
    assert len(list(api.CHECKPOINTS.iterdir())) == 1


def test_validation_limits_and_no_implicit_storage(
    isolated: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = api.ModelLabService()
    model = service.post("practice/new", {})
    key = model["id"]
    for mask in [[-1], [True], [192], [1, 1], "1,2"]:
        with pytest.raises(ValueError):
            service.post("practice/predict", {"id": key, "indices": mask})
    with pytest.raises(ValueError):
        service.post(
            "practice/predict", {"id": key, "indices": [1], "teacher_class": 0}
        )
    with pytest.raises(ValueError):
        service.post(
            "practice/train",
            {
                "id": key,
                "indices": [1],
                "teacher_class": 0,
                "condition": "on",
                "repeats": 25,
            },
        )
    monkeypatch.setattr(api, "MAX_SESSIONS", 1)
    with pytest.raises(ValueError, match="session limit"):
        service.post("practice/new", {})
    monkeypatch.setattr(
        api.psutil, "virtual_memory", lambda: type("Mem", (), {"available": 1024})()
    )
    with pytest.raises(ValueError, match="4 GiB"):
        service.post("practice/predict", {"id": key, "indices": []})
    assert service.post("practice/close", {"id": key})["closed"] is True
    assert not api.CHECKPOINTS.exists()


@pytest.fixture
def server(isolated: None) -> Iterator[DashboardServer]:
    srv = DashboardServer(
        ("127.0.0.1", 0), DashboardStateStore(initial=DashboardSnapshot()), None
    )
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield srv
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=3)


def request(
    server: DashboardServer,
    method: str,
    suffix: str,
    body: object = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    host, port = cast(tuple[str, int], server.server_address)
    connection = HTTPConnection(host, port, timeout=5)
    try:
        metadata = {"Content-Type": "application/json", **(headers or {})}
        payload = json.dumps(body).encode() if body is not None else None
        connection.request(
            method, "/api/model-lab/" + suffix, body=payload, headers=metadata
        )
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def test_routes_local_origin_and_fail_closed(server: DashboardServer) -> None:
    assert request(server, "GET", "status")[0] == 200
    assert (
        request(server, "GET", "status", headers={"Host": "evil.example:80"})[0] == 403
    )
    assert (
        request(server, "POST", "practice/new", {}, {"Origin": "http://evil.example"})[
            0
        ]
        == 403
    )
    assert (
        request(server, "POST", "practice/new", {}, {"Sec-Fetch-Site": "cross-site"})[0]
        == 403
    )
    assert request(server, "POST", "practice/new", {"padding": "x" * 8192})[0] == 413
    assert request(server, "POST", "unknown", {})[0] == 404
    status, payload = request(server, "POST", "practice/new", {})
    assert status == 200 and payload["scientific_evidence"] is False
    assert not api.CHECKPOINTS.exists()
    assert request(server, "POST", "practice/close", {"id": payload["id"]})[0] == 200


def test_rejected_post_with_missing_body_has_absolute_deadline(
    server: DashboardServer,
) -> None:
    host, port = cast(tuple[str, int], server.server_address)
    with socket.create_connection((host, port), timeout=2) as client:
        start = time.monotonic()
        client.sendall(
            (
                f"POST /api/model-lab/practice/new HTTP/1.1\r\nHost: {host}:{port}\r\nOrigin: http://evil.example\r\nContent-Length: 8192\r\nContent-Type: application/json\r\n\r\n"
            ).encode("ascii")
        )
        reply = client.recv(256)
        assert b"403" in reply.split(b"\r\n", 1)[0]
        assert time.monotonic() - start < 2.0
