"""Opt-in cache for identical canonical dirty-set outputs, not state compression."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Generic, TypeVar

if TYPE_CHECKING:
    from src.core.network import NeuralNetwork

_T = TypeVar("_T", bound=int | tuple[int, int])


class SortedSetSnapshot(Generic[_T]):
    """Return the exact sorted immutable tuple even after same-size changes.

    No dependency on mutation counts, external set identity or insertion order.
    Old immutable tuples held by observers are never modified. The comparison
    still checks every set member; only sorting/copying identical sets is avoided.
    """

    def __init__(self) -> None:
        self._previous: set[_T] = set()
        self._ordered: tuple[_T, ...] = ()

    def snapshot(self, values: set[_T]) -> tuple[_T, ...]:
        if values != self._previous:
            copied = values.copy()
            self._ordered = tuple(sorted(copied))
            self._previous = copied
        return self._ordered


class OrderedDirtySet(set[_T]):
    """Set semantics unchanged; provide cached sorted iteration to native sorted().

    This is an experimental adapter, not a change to the locked Core. The native
    sorted() still allocates its output list/tuple; TimSort gets an ordered stream.
    Membership, any mutation, equality and copy are inherited from built-in set.
    """

    def __init__(self, values: set[_T]) -> None:
        super().__init__(values)
        self._snapshot: SortedSetSnapshot[_T] = SortedSetSnapshot()

    def __iter__(self) -> Iterator[_T]:
        return iter(self._snapshot.snapshot(self))


def set_dirty_ordering(net: NeuralNetwork, enabled: bool) -> None:
    """Explicit benchmark-only adapter; not persisted and off by default."""
    if type(enabled) is not bool:
        raise TypeError("enabled must be boolean")
    # The locked native network keeps exactly these two set objects and consumes
    # them exclusively through add() and sorted(). No global monkeypatch.
    n = net._dirty_neuron_ids  # pyright: ignore[reportPrivateUsage]
    s = net._dirty_synapse_ids  # pyright: ignore[reportPrivateUsage]
    if enabled:
        if not isinstance(n, OrderedDirtySet):
            ordered_n = OrderedDirtySet(n)
            net._dirty_neuron_ids = ordered_n  # pyright: ignore[reportPrivateUsage]
        if not isinstance(s, OrderedDirtySet):
            ordered_s = OrderedDirtySet(s)
            net._dirty_synapse_ids = ordered_s  # pyright: ignore[reportPrivateUsage]
    else:
        if isinstance(n, OrderedDirtySet):
            net._dirty_neuron_ids = n.copy()  # pyright: ignore[reportPrivateUsage]
        if isinstance(s, OrderedDirtySet):
            net._dirty_synapse_ids = s.copy()  # pyright: ignore[reportPrivateUsage]
