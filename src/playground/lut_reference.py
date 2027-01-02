"""Non-canonical CPU reference for prospective LUT and tick-barrier studies.

No integration with the native SNN, no automatic experiment launch, no EVID.
The teacher is explicit: integer reinforcement is not autonomous STDP.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Sequence


@dataclass
class ConfidenceLUT:
    """Compact table with a fixed, declared input projection and hysteresis."""

    input_bits: int = 4
    projection: tuple[int, ...] | None = None
    on_threshold: int = 130
    off_threshold: int = 125
    outputs: bytearray = field(init=False)
    confidence: bytearray = field(init=False)
    last_update: list[int] = field(init=False)
    last_decay_tick: int = field(init=False, default=-1)

    def __post_init__(self) -> None:
        if not 1 <= self.input_bits <= 8:
            raise ValueError("input_bits must be between 1 and 8")
        projection = (
            tuple(range(self.input_bits))
            if self.projection is None
            else self.projection
        )
        if (
            not projection
            or len(set(projection)) != len(projection)
            or any(bit < 0 or bit >= self.input_bits for bit in projection)
        ):
            raise ValueError("invalid input projection")
        if not 0 <= self.off_threshold < 127 < self.on_threshold <= 255:
            raise ValueError("thresholds must straddle neutral confidence (127)")
        self.projection = projection
        size = 1 << len(projection)
        self.outputs = bytearray(size)
        self.confidence = bytearray([127]) * size
        self.last_update = [-1] * size

    def index(self, pattern: int) -> int:
        if not isinstance(pattern, int) or not 0 <= pattern < 1 << self.input_bits:
            raise ValueError("pattern exceeds declared input width")
        assert self.projection is not None
        return sum(
            ((pattern >> source) & 1) << target
            for target, source in enumerate(self.projection)
        )

    def predict(self, pattern: int) -> int:
        """Read only: no confidence, timestamp or output mutation."""
        return self.outputs[self.index(pattern)]

    def reinforce(self, pattern: int, target: int, tick: int) -> None:
        """Explicit supervised local update. Target is never fed to predict."""
        if target not in (0, 1) or tick < 0:
            raise ValueError("target must be binary and tick nonnegative")
        index = self.index(pattern)
        if tick < self.last_update[index]:
            raise ValueError("per-entry time cannot move backwards")
        delta = 1 if target else -1
        score = min(255, max(0, self.confidence[index] + delta))
        self.confidence[index] = score
        self.last_update[index] = tick
        if score >= self.on_threshold:
            self.outputs[index] = 1
        elif score <= self.off_threshold:
            self.outputs[index] = 0

    def forget(self, tick: int, inactivity_window: int) -> None:
        """Explicit bounded decay of inactive entries toward neutral."""
        if tick < 0 or inactivity_window < 1 or max(self.last_update) > tick:
            raise ValueError("invalid decay time or window")
        if tick <= self.last_decay_tick:
            raise ValueError("decay may execute only once per increasing tick")
        self.last_decay_tick = tick
        for index, last in enumerate(self.last_update):
            if last < 0 or tick - last < inactivity_window:
                continue
            score = self.confidence[index]
            delta = 1 if score < 127 else -1 if score > 127 else 0
            self.confidence[index] = score + delta
            if self.confidence[index] <= self.off_threshold:
                self.outputs[index] = 0
            # Explicit pruning at neutral; this is a hypothesis, not a result.
            if self.confidence[index] == 127:
                self.outputs[index] = 0

    def snapshot(self) -> dict[str, object]:
        return {
            "input_bits": self.input_bits,
            "projection": self.projection,
            "on_threshold": self.on_threshold,
            "off_threshold": self.off_threshold,
            "outputs": self.outputs.hex(),
            "confidence": self.confidence.hex(),
            "last_update": self.last_update.copy(),
            "last_decay_tick": self.last_decay_tick,
        }


@dataclass(frozen=True, order=True)
class DelayedEdge:
    source: int
    target: int
    input_bit: int
    delay: int


@dataclass
class TickReference:
    """Two-phase CPU scheduler. Cross-cluster traffic arrives on later ticks.

    Delivery is a logical-time reference, not a CUDA implementation. It does
    not assume ordinary thread-block synchronization is grid synchronization.
    """

    neurons: list[ConfidenceLUT]
    clusters: tuple[int, ...]
    edges: tuple[DelayedEdge, ...] = ()
    tick: int = 0
    pending: list[tuple[int, int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.neurons or len(self.neurons) != len(self.clusters):
            raise ValueError("every neuron requires a cluster")
        if len(set(map(id, self.neurons))) != len(self.neurons):
            raise ValueError("neurons must own separate mutable tables")
        for edge in self.edges:
            if (
                not 0 <= edge.source < len(self.neurons)
                or not 0 <= edge.target < len(self.neurons)
                or not 0 <= edge.input_bit < self.neurons[edge.target].input_bits
                or edge.delay not in (1, 2)
            ):
                raise ValueError("invalid delayed edge")
        if len(set(self.edges)) != len(self.edges):
            raise ValueError("duplicate edge")

    def step(
        self,
        inputs: Sequence[int],
        *,
        targets: Sequence[int | None] | None = None,
        order: Sequence[int] | None = None,
    ) -> tuple[int, ...]:
        """Determine spikes from old state, then update and enqueue messages."""
        size = len(self.neurons)
        if len(inputs) != size:
            raise ValueError("one external pattern per neuron is required")
        if targets is not None and (
            len(targets) != size or any(t not in (None, 0, 1) for t in targets)
        ):
            raise ValueError("invalid training target vector")
        iteration = tuple(range(size)) if order is None else tuple(order)
        if len(iteration) != size or set(iteration) != set(range(size)):
            raise ValueError("order must be a complete permutation")
        patterns = list(inputs)
        for neuron, pattern in zip(self.neurons, patterns, strict=True):
            neuron.index(pattern)
        remaining = []
        for arrival, target, bit in self.pending:
            if arrival < self.tick:
                raise ValueError("undelivered event from an earlier tick")
            if arrival == self.tick:
                patterns[target] |= 1 << bit
            else:
                remaining.append((arrival, target, bit))

        outputs = [0] * size
        for index in iteration:
            outputs[index] = self.neurons[index].predict(patterns[index])
        if targets is not None:
            for index in iteration:
                intended = targets[index]
                if intended is not None:
                    self.neurons[index].reinforce(patterns[index], intended, self.tick)
        for edge in self.edges:
            if outputs[edge.source]:
                remaining.append((self.tick + edge.delay, edge.target, edge.input_bit))
        self.pending = sorted(remaining)
        self.tick += 1
        return tuple(outputs)

    def digest(self) -> str:
        """Canonical digest over local integer state and pending messages."""
        payload = {
            "tick": self.tick,
            "clusters": self.clusters,
            "edges": [
                (edge.source, edge.target, edge.input_bit, edge.delay)
                for edge in sorted(self.edges)
            ],
            "pending": sorted(self.pending),
            "neurons": [neuron.snapshot() for neuron in self.neurons],
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()
