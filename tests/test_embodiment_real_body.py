"""Tests for the real-host embodiment self-model contract."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

import src.embodiment.system_sensor as system_sensor
from src.embodiment import ConnectionManager
from src.embodiment.system_sensor import host_system_readings
from tests.dashboard_assets import dashboard_css

STATIC = Path("src/dashboard/static")


def test_real_body_manager_adds_measured_host_snapshot() -> None:
    payload = ConnectionManager(cache_seconds=60).to_json()

    host = payload["host"]
    contract = payload["body_contract"]
    assert isinstance(host, dict)
    assert isinstance(host["cpu_percent"], float)
    assert isinstance(host["memory_total_bytes"], int)
    assert isinstance(host["network_interfaces"], dict)
    assert host["unix_time"] is not None
    assert isinstance(contract, dict)
    assert contract["observed_only"] is True
    assert contract["missing_values_are_unknown"] is True
    assert contract["availability_is_not_authorization"] is True
    assert contract["per_device_identity"] is True


def test_host_snapshot_exposes_real_pc_resources_without_fallback_values() -> None:
    readings = host_system_readings(7)

    assert readings["tick"] == 7
    assert isinstance(readings["cpu_percent_per_core"], list)
    assert isinstance(readings["memory_available_bytes"], int)
    assert isinstance(readings["disk_free_bytes"], int)
    assert isinstance(readings["network_interfaces"], dict)
    assert isinstance(readings["temperatures"], dict)
    assert isinstance(readings["fans"], dict)
    assert readings["temperature_c"] is None or isinstance(
        readings["temperature_c"], float
    )
    assert readings["fan_rpm"] is None or isinstance(readings["fan_rpm"], float)


def test_host_snapshot_handles_platform_missing_optional_sensors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        system_sensor.psutil, "sensors_temperatures", None, raising=False
    )
    monkeypatch.setattr(system_sensor.psutil, "sensors_fans", None, raising=False)

    def unavailable_load_average() -> tuple[float, float, float]:
        raise OSError("load average unavailable")

    monkeypatch.setattr(
        system_sensor.os, "getloadavg", unavailable_load_average, raising=False
    )

    readings = host_system_readings(8)

    assert readings["temperatures"] == {}
    assert readings["fans"] == {}
    assert readings["temperature_c"] is None
    assert readings["fan_rpm"] is None
    assert readings["load_average"] is None


def test_network_sensor_permission_denied_remains_unknown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unavailable() -> None:
        raise PermissionError("network introspection unavailable")

    for name in ("net_if_stats", "net_if_addrs", "net_io_counters"):
        monkeypatch.setattr(system_sensor.psutil, name, unavailable)
    readings = host_system_readings(9)
    assert readings["network_interfaces"] == {}
    assert readings["network_up"] is None
    assert readings["network_bytes_sent"] is None
    assert readings["network_bytes_received"] is None
    assert readings["network_packets_sent"] is None
    assert readings["network_packets_received"] is None
    assert readings["network_errors_in"] is None
    assert readings["network_errors_out"] is None
    assert isinstance(readings["memory_available_bytes"], int)


def test_denied_addresses_preserve_measured_link_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unavailable() -> None:
        raise PermissionError("address inspection unavailable")

    monkeypatch.setattr(system_sensor.psutil, "net_if_addrs", unavailable)
    for link_up in (True, False):
        monkeypatch.setattr(
            system_sensor.psutil,
            "net_if_stats",
            lambda up=link_up: {
                "fixture": SimpleNamespace(isup=up, speed=100, mtu=1500)
            },
        )
        readings = host_system_readings(10)
        assert readings["network_up"] is link_up
        assert readings["network_interfaces"] == {
            "fixture": {
                "is_up": link_up,
                "speed_mbps": 100,
                "mtu": 1500,
                "addresses": None,
            },
        }


def test_denied_link_state_preserves_measured_addresses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unavailable() -> None:
        raise PermissionError("link state unavailable")

    monkeypatch.setattr(system_sensor.psutil, "net_if_stats", unavailable)
    monkeypatch.setattr(
        system_sensor.psutil,
        "net_if_addrs",
        lambda: {
            "fixture": [
                SimpleNamespace(family="AF_INET", address="192.0.2.1", netmask=None)
            ]
        },
    )
    readings = host_system_readings(11)
    assert readings["network_up"] is None
    assert readings["network_interfaces"] == {
        "fixture": {
            "is_up": None,
            "speed_mbps": None,
            "mtu": None,
            "addresses": [
                {"family": "AF_INET", "address": "192.0.2.1", "netmask": None}
            ],
        },
    }


def test_dynamic_self_model_is_real_data_driven_and_theme_safe() -> None:
    module = (STATIC / "embodiment-self-model.js").read_text(encoding="utf-8")
    styles = dashboard_css()
    console = (STATIC / "console-log.js").read_text(encoding="utf-8")

    assert 'readJson("/api/embodiment/connections")' in module
    assert 'readJson("/api/status")' in module
    assert "connections.filter((item) => item.available)" in module
    assert "host.temperature_c == null" in module
    assert "Nicht erkannte Hardware wird nicht als Organ dargestellt" in module
    assert 'body[data-theme="light"]' in styles
    assert "prefers-reduced-motion" in styles
    assert 'import "./embodiment-self-model.js"' in console
