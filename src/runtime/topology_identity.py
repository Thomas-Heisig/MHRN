"""Logical identities for a fixed backend topology."""

from __future__ import annotations

from dataclasses import dataclass

TOPOLOGY_IDENTITY_VERSION = 1


@dataclass(frozen=True, slots=True)
class TopologyIdentity:
    """Bind logical neuron and edge IDs to the current dense storage positions."""

    neuron_ids: tuple[int, ...]
    edge_ids: tuple[int, ...]

    def __post_init__(self) -> None:
        for name, ids in (
            ("neuron_ids", self.neuron_ids),
            ("edge_ids", self.edge_ids),
        ):
            if not isinstance(ids, tuple):
                raise ValueError(f"{name} must be an immutable tuple")
            if any(type(value) is not int or not 0 <= value < 2**64 for value in ids):
                raise ValueError(f"{name} must contain uint64 logical IDs")
            if len(set(ids)) != len(ids):
                raise ValueError(f"{name} must contain unique logical IDs")

    def validate_shape(self, *, neurons: int, edges: int) -> None:
        if len(self.neuron_ids) != neurons:
            raise ValueError("neuron_ids must match the neuron count")
        if len(self.edge_ids) != edges:
            raise ValueError("edge_ids must match the edge count")
