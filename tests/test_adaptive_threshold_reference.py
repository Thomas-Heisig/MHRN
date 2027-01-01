"""Bounded threshold and scheduling reference, not scientific evidence."""

import pytest

from src.dashboard.network_design_api import get_design, post_design
from src.playground.extended_biophysics import (
    ActivityWindowConfig,
    AnalogThresholdConfig,
    analog_threshold,
    resolve_extensions,
    suggested_window,
)


def test_threshold_distinguishes_membership_spike_and_modulation():
    cfg = AnalogThresholdConfig(enabled=True)
    assert analog_threshold(98, 1, cfg) == {
        "effective_threshold": 99,
        "membership": 0.48,
        "spike": False,
    }
    assert analog_threshold(98, 2, cfg) == {
        "effective_threshold": 94,
        "membership": 0.58,
        "spike": True,
    }
    assert analog_threshold(98, 2, AnalogThresholdConfig())["spike"] is False
    assert analog_threshold(0, 0, cfg)["membership"] == 0
    assert analog_threshold(255, 0, cfg)["membership"] == 1
    assert (
        analog_threshold(
            6,
            2,
            AnalogThresholdConfig(enabled=True, base_threshold=10, threshold_min=8),
        )["effective_threshold"]
        == 8
    )
    with pytest.raises(ValueError):
        analog_threshold(99, float("nan"), cfg)


def test_activity_window_is_only_proposal():
    cfg = ActivityWindowConfig(enabled=True, max_idle_stride_ticks=8)
    assert suggested_window(0, False, cfg) == 8
    assert suggested_window(0, True, cfg) == 1
    assert suggested_window(0.1, False, cfg) == 1
    assert suggested_window(0, False, ActivityWindowConfig()) == 1
    resolved = resolve_extensions(
        {"activity_window": {"enabled": True}, "analog_threshold": {"enabled": True}}
    )
    assert resolved["activity_window"]["target_hz"] == 50
    assert resolved["analog_threshold"]["enabled"]


def test_real_gate_reference_neutral_and_modulated():
    old = get_design("gate/learning-example")
    new = get_design("gate/threshold-example")
    assert post_design("gate/compile", new["graph"])["gate_count"] == 181
    a = post_design("gate/trace", {"graph": old["graph"], "frames": [old["frame"]] * 6})
    b = post_design("gate/trace", {"graph": new["graph"], "frames": [new["frame"]] * 6})
    for x, y in zip(a["traces"], b["traces"]):
        assert all(y["signals"][k] == v for k, v in x["signals"].items())
        assert y["outputs"]["NA.threshold.hi"] == 99
        assert 0 <= y["outputs"]["N5.membership.hi"] <= 1
    new["frame"]["na_level"] = 2
    c = post_design("gate/trace", {"graph": new["graph"], "frames": [new["frame"]] * 6})
    assert c["traces"][-1]["outputs"]["NA.threshold.hi"] == 94
    assert c["scientific_evidence"] is False and c["cuda_verified"] is False
