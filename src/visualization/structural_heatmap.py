"""Journal-backed structural activity heatmaps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from src.core.spatial_index import Coord5D, unpack_coords
from src.storage.structural_journal import StructuralChangeKind, StructuralChangeRecord

StructuralHeatmapKind = Literal[
    "neuron_additions",
    "neuron_removals",
    "synapse_additions",
    "synapse_removals",
    "total_structural_activity",
]


@dataclass(frozen=True, slots=True)
class StructuralHeatmapResult:
    kind: StructuralHeatmapKind
    values: NDArray[np.float64]
    min_value: float
    max_value: float
    populated_cells: int
    sequence_from: int
    sequence_to: int
    matching_count: int
    projected_count: int


class StructuralHeatmapSource:
    def __init__(self, dimensions: tuple[int, int, int, int, int]) -> None:
        self.dimensions = dimensions

    def build(
        self, records: tuple[StructuralChangeRecord, ...], kind: StructuralHeatmapKind
    ) -> StructuralHeatmapResult:
        values = np.zeros((self.dimensions[0], self.dimensions[1]), dtype=np.float64)
        wanted = {
            "neuron_additions": {StructuralChangeKind.NEURON_ADD},
            "neuron_removals": {StructuralChangeKind.NEURON_REMOVE},
            "synapse_additions": {StructuralChangeKind.SYNAPSE_ADD},
            "synapse_removals": {StructuralChangeKind.SYNAPSE_REMOVE},
            "total_structural_activity": set(StructuralChangeKind),
        }[kind]
        used_sequences: list[int] = []
        matching = 0
        for record in records:
            if record.kind not in wanted:
                continue
            matching += 1
            coord = self._record_coordinate(record)
            if coord is None or not all(
                0 <= coordinate < dimension
                for coordinate, dimension in zip(coord, self.dimensions, strict=True)
            ):
                continue
            x, y, _, _, _ = coord
            values[x, y] += 1.0
            used_sequences.append(record.sequence)
        populated = int(np.count_nonzero(values))
        return StructuralHeatmapResult(
            kind=kind,
            values=values,
            min_value=float(np.min(values)) if values.size else 0.0,
            max_value=float(np.max(values)) if values.size else 0.0,
            populated_cells=populated,
            sequence_from=min(used_sequences) if used_sequences else 0,
            sequence_to=max(used_sequences) if used_sequences else 0,
            matching_count=matching,
            projected_count=len(used_sequences),
        )

    @staticmethod
    def _record_coordinate(record: StructuralChangeRecord) -> Coord5D | None:
        """Use stored coordinates or the canonical packed 5D address.

        Removed neurons and older synapse records did not store ``coord``.
        A synapse is counted once at its source address, never at both ends.
        Reject IDs outside the packed 40-bit address rather than masking them.
        """
        if record.coord is not None:
            return record.coord
        if record.kind in (
            StructuralChangeKind.NEURON_ADD,
            StructuralChangeKind.NEURON_REMOVE,
        ):
            if record.neuron_snapshot is not None:
                return record.neuron_snapshot.coord
            neuron_id = record.neuron_id
        else:
            neuron_id = record.source_id
        return (
            unpack_coords(neuron_id)
            if type(neuron_id) is int and 0 <= neuron_id < (1 << 40)
            else None
        )
