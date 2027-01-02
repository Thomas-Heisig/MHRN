"""Engineering parity, no performance claim or experiment."""

import random

from src.core.dirty_snapshot_cache import (
    OrderedDirtySet,
    SortedSetSnapshot,
    set_dirty_ordering,
)
from src.core.network import NeuralNetwork
from src.research.canonical_state import canonical_state_digest


def test_exact_sorted_snapshot_same_size_and_clear() -> None:
    cache = SortedSetSnapshot[int]()
    dirty = {3, 5, 1}
    first = cache.snapshot(dirty)
    assert first == (1, 3, 5) and cache.snapshot(dirty) is first
    dirty.remove(3)
    dirty.add(4)
    second = cache.snapshot(dirty)
    assert second == (1, 4, 5) and first == (1, 3, 5)
    dirty.clear()
    assert cache.snapshot(dirty) == ()
    dirty.update((5, 1, 4))
    assert cache.snapshot(dirty) == second
    ordered = OrderedDirtySet[int]({3, 5, 1})
    assert list(ordered) == [1, 3, 5] and sorted(ordered) == [1, 3, 5]
    ordered.remove(3)
    ordered.add(4)
    assert (
        list(ordered) == [1, 4, 5]
        and ordered == {1, 4, 5}
        and type(ordered.copy()) is set
    )
    ordered.clear()
    assert list(ordered) == []


def test_dirty_cache_native_state_and_step_parity() -> None:
    def make(enabled: bool) -> tuple[NeuralNetwork, list[int]]:
        cfg = {
            "dimensions": [8, 1, 1, 1, 1],
            "simulation": {"dt_ms": 1.0, "max_delay": 3, "debug_invariants": True},
            "network": {"weight_max": 100.0},
        }
        n = NeuralNetwork(cfg, random.Random(1))
        ids = [n.add_neuron((i, 0, 0, 0, 0)) for i in range(8)]
        for i, k in enumerate(ids):
            n.connect(k, ids[(i + 1) % 8], 20.0, 1)
        set_dirty_ordering(n, enabled)
        return n, ids

    a, aa = make(False)
    b, bb = make(True)
    assert aa == bb
    assert canonical_state_digest(a) == canonical_state_digest(b)
    for i in range(48):
        if i == 12:
            for n in (a, b):
                n.disconnect(aa[0], aa[1])
                n.connect(aa[0], aa[2], 20.0, 2)
        if i % 7 == 0:
            for n in (a, b):
                n.inject_current(aa[0], 100.0)
        ar = a.step().to_dict()
        br = b.step().to_dict()
        ar.pop("core_step_ms")
        br.pop("core_step_ms")
        assert ar == br and canonical_state_digest(a) == canonical_state_digest(b)
        # Same storage-consumption lifetime, preserving old snapshots.
        if i % 3 == 0:
            a._dirty_neuron_ids.clear()  # pyright: ignore[reportPrivateUsage]
            a._dirty_synapse_ids.clear()  # pyright: ignore[reportPrivateUsage]
            b._dirty_neuron_ids.clear()  # pyright: ignore[reportPrivateUsage]
            b._dirty_synapse_ids.clear()  # pyright: ignore[reportPrivateUsage]
    set_dirty_ordering(b, False)
    assert canonical_state_digest(a) == canonical_state_digest(b)
