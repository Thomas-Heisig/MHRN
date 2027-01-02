"""Only synthetic engineering checks; no formal experiment is executed."""

from __future__ import annotations

import random

import pytest

from src.core.network import NeuralNetwork
from src.core.synapse import SynapseConfig
from src.homeostasis.synaptic_scaling import (
    SynapticScalingParameters,
    apply_synaptic_scaling,
)
from src.research.hom_synaptic_scaling_plan import (
    SEEDS,
    TOTAL_TICKS,
    protocol,
    stimulus,
    wiring,
)


def make_net() -> tuple[NeuralNetwork, tuple[int, int], int]:
    net = NeuralNetwork(
        {"dimensions": [3, 1, 1, 1, 1], "simulation": {"dt_ms": 1.0, "max_delay": 2}},
        random.Random(1),
    )
    a, b, c = (net.add_neuron((n, 0, 0, 0, 0)) for n in range(3))
    net.connect(a, c, 10.0, 1, SynapseConfig(w_max=40.0))
    net.connect(b, c, 20.0, 2, SynapseConfig(w_max=40.0))
    return net, (a, b), c


def test_factor_brackets_target() -> None:
    p = SynapticScalingParameters()
    assert p.factor(2) == 1.0
    assert p.factor(0) > 1 and p.factor(10) < 1
    assert p.factor(0) <= p.factor_max and p.factor(100) >= p.factor_min
    with pytest.raises(ValueError):
        p.factor(-1)
    with pytest.raises(ValueError):
        SynapticScalingParameters(target_rate_hz=float("nan"))


def test_native_weight_only_and_fixed_control() -> None:
    n, s, t = make_net()
    p = SynapticScalingParameters()
    before = n.neurons[t].threshold_adaptation
    z = apply_synaptic_scaling(n, {t: 1.0}, s, p)
    assert [v.before for v in z] == [v.after for v in z]
    z = apply_synaptic_scaling(n, {t: 1.2}, s, p)
    assert [v.after for v in z] == [12.0, 24.0]
    assert [v.weight for _, v in n.get_incoming_synapses(t)] == [12.0, 24.0]
    assert n.neurons[t].threshold_adaptation == before and n.synapse_count == 2


def test_invalid_target_cannot_partially_mutate() -> None:
    n, s, t = make_net()
    p = SynapticScalingParameters()
    with pytest.raises(ValueError):
        apply_synaptic_scaling(n, {t: 1.2, 999999999999: 1.2}, s, p)
    assert [v.weight for _, v in n.get_incoming_synapses(t)] == [10.0, 20.0]


def test_protocol_is_unexecuted_and_matched() -> None:
    p = protocol()
    assert p["arms"] == 36 and p["native_ticks_total"] == 64800
    for s in SEEDS:
        assert len(wiring(s)) == 96 and len(stimulus(s)) == TOTAL_TICKS
        assert all(len(set(v)) == len(v) for v in stimulus(s))
    assert all(v["seed"] != v["donor"] for v in p["schedule"])
