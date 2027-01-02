"""Synthetic engineering fixtures; no preregistered measurement."""

from src.research.hom2_scaling_plan import SEEDS, protocol
from src.research.hom2_scaling_runner import build_network, paired_result


def test_hom2_build_native_graph() -> None:
    n, ids = build_network(SEEDS[0])
    assert len(ids) == 128 and n.synapse_count == 384
    assert all(len(n.get_incoming_synapses(i)) == 4 for i in ids[32:])
    assert all(not n.neurons[i].config.enable_homeostasis for i in ids)


def test_hom2_paired_statistics_known_fixture() -> None:
    x = paired_result([1.0] * 4, [2.0] * 4)
    assert x["p_one_sided_exact_signflip"] == 0.0625 and x["relative_reduction"] == 0.5


def test_hom2_protocol_fixed_scale() -> None:
    p = protocol()
    assert p["neurons"] == 128 and p["synapses"] == 384
    assert p["arms"] == 36 and p["native_ticks_total"] == 64800
    assert p["seeds"] == list(range(42501, 42513))
    assert all(len(s["wiring"]) == 384 for s in p["schedule"])
