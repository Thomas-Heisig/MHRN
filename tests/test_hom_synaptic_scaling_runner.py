"""Synthetic engineering fixtures; no preregistered measurement."""

from src.research.hom_synaptic_scaling_plan import SEEDS
from src.research.hom_synaptic_scaling_runner import build_network, paired_result


def test_build_native_graph() -> None:
    n, ids = build_network(SEEDS[0])
    assert len(ids) == 32 and n.synapse_count == 96
    assert all(len(n.get_incoming_synapses(i)) == 4 for i in ids[8:])
    assert all(not n.neurons[i].config.enable_homeostasis for i in ids)


def test_paired_statistics_known_fixture() -> None:
    x = paired_result([1.0] * 4, [2.0] * 4)
    assert x["p_one_sided_exact_signflip"] == 0.0625 and x["relative_reduction"] == 0.5
