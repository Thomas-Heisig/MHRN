"""Synthetic engineering fixtures; no preregistered measurement."""

from src.homeostasis.synaptic_scaling import apply_synaptic_scaling
from src.research.hom3_recurrent_plan import PARAMS, SEEDS, protocol
from src.research.hom3_recurrent_runner import build_network, paired_result


def test_hom3_build_native_graph() -> None:
    n, ids = build_network(SEEDS[0])
    assert len(ids) == 128 and n.synapse_count == 576
    assert all(len(n.get_incoming_synapses(i)) == 6 for i in ids[32:])
    assert all(not n.neurons[i].config.enable_homeostasis for i in ids)


def test_hom3_paired_statistics_known_fixture() -> None:
    x = paired_result([1.0] * 4, [2.0] * 4)
    assert x["p_one_sided_exact_signflip"] == 0.0625 and x["relative_reduction"] == 0.5


def test_hom3_protocol_fixed_recurrent() -> None:
    p = protocol()
    assert p["neurons"] == 128 and p["synapses"] == 576
    assert p["arms"] == 36 and p["native_ticks_total"] == 64800
    assert p["seeds"] == list(range(42601, 42613))
    assert all(len(s["wiring"]) == 384 for s in p["schedule"])
    assert all(len(s["recurrent_wiring"]) == 192 for s in p["schedule"])


def test_hom3_fixed_recurrence_and_real_delivery_fixture() -> None:
    # Engineering sentinel only: no formal stimulus schedule or rate endpoint.
    net, ids = build_network(SEEDS[0])
    targets = set(ids[32:])
    before = {
        (pre, post): (syn.weight, syn.delay)
        for post in targets
        for pre, syn in net.get_incoming_synapses(post)
        if pre in targets
    }
    changes = apply_synaptic_scaling(
        net, {post: 1.25 for post in targets}, tuple(ids[:32]), PARAMS
    )
    assert len(changes) == 384 and all(x.source not in targets for x in changes)
    assert before == {
        (pre, post): (syn.weight, syn.delay)
        for post in targets
        for pre, syn in net.get_incoming_synapses(post)
        if pre in targets
    }
    net.inject_current_batch({ids[32]: 1000.0})
    step = net.step()
    assert ids[32] in step.spike_ids
    events = [ev for slot in net.event_slots for ev in slot if ev.source_id == ids[32]]
    assert len(events) == 2 and {ev.target_id for ev in events} == {ids[33], ids[127]}
    assert all(before[(ev.source_id, ev.target_id)][0] == ev.weight for ev in events)
    for _ in range(3):
        expected = [
            ev
            for ev in net.event_slots[net.current_tick % len(net.event_slots)]
            if ev.source_id == ids[32]
        ]
        result = net.step()
        assert result.delivered_events >= len(expected)
