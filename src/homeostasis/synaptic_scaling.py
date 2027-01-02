"""Experimental, opt-in rate-dependent excitatory synaptic scaling.

This explicit window-boundary operation is not attached to the canonical
runtime implicitly. It changes native incoming weights, not thresholds,
reward, STDP or inhibitory weights. The caller owns the recorded spike window
and must preserve the returned before/after weights for scientific audit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

from src.core.network import NeuralNetwork
from src.core.synapse import Synapse


@dataclass(frozen=True, slots=True)
class SynapticScalingParameters:
    target_rate_hz: float = 20.0
    window_ticks: int = 100
    learning_rate: float = 0.25
    factor_min: float = 0.75
    factor_max: float = 1.25
    weight_min: float = 0.1
    weight_max: float = 40.0

    def __post_init__(self) -> None:
        values = (
            self.target_rate_hz,
            self.learning_rate,
            self.factor_min,
            self.factor_max,
            self.weight_min,
            self.weight_max,
        )
        if not all(math.isfinite(x) for x in values):
            raise ValueError("Scaling parameters must be finite")
        if (
            self.target_rate_hz <= 0
            or type(self.window_ticks) is not int
            or self.window_ticks < 1
            or self.learning_rate < 0
            or not 0 < self.factor_min <= 1 <= self.factor_max
            or not 0 <= self.weight_min <= self.weight_max
        ):
            raise ValueError("Invalid scaling parameter bounds")

    def factor(self, spikes: int) -> float:
        if type(spikes) is not int or not 0 <= spikes <= self.window_ticks:
            raise ValueError("Invalid spike count for an observed window")
        rate = 1000.0 * spikes / self.window_ticks
        exponent = (
            self.learning_rate * (self.target_rate_hz - rate) / self.target_rate_hz
        )
        # Bound before exponentiation, avoiding overflow for valid finite inputs.
        exponent = min(
            math.log(self.factor_max), max(math.log(self.factor_min), exponent)
        )
        return math.exp(exponent)


@dataclass(frozen=True, slots=True)
class ScaledEdge:
    source: int
    target: int
    before: float
    after: float
    factor: float


def apply_synaptic_scaling(
    network: NeuralNetwork,
    factors: Mapping[int, float],
    sources: tuple[int, ...],
    params: SynapticScalingParameters,
) -> tuple[ScaledEdge, ...]:
    """Apply one fully validated atomic scaling operation to selected incoming edges.

    Factor 1 is exactly inert. Factors may be computed from this arm's own
    observed spike counts, or supplied by a frozen matched donor (yoked).
    All changes are validated before any mutation. No topology change is made.
    """
    if not sources or len(set(sources)) != len(sources) or not factors:
        raise ValueError("Explicit unique source and nonempty target sets required")
    if any(
        n not in network.neurons or network.neurons[n].is_inhibitory for n in sources
    ):
        raise ValueError("Scaling sources must be existing excitatory neurons")
    if set(sources) & set(factors):
        raise ValueError("Target and source sets must be disjoint")
    pending: list[tuple[Synapse, ScaledEdge]] = []
    for target, factor in sorted(factors.items()):
        if (
            target not in network.neurons
            or not math.isfinite(factor)
            or not params.factor_min <= factor <= params.factor_max
        ):
            raise ValueError("Invalid target or scaling factor")
        incoming = sorted(network.get_incoming_synapses(target), key=lambda x: x[0])
        selected = [(pre, syn) for pre, syn in incoming if pre in sources]
        if not selected or len({pre for pre, _ in selected}) != len(selected):
            raise ValueError("Each target requires simple selected incoming edges")
        for pre, syn in selected:
            low = max(params.weight_min, syn.config.w_min)
            high = min(params.weight_max, syn.config.w_max)
            if not math.isfinite(syn.weight) or not low <= syn.weight <= high:
                raise ValueError("Original weight outside common declared bounds")
            after = (
                syn.weight
                if factor == 1.0
                else min(high, max(low, syn.weight * factor))
            )
            pending.append((syn, ScaledEdge(pre, target, syn.weight, after, factor)))
    for syn, item in pending:
        if item.after != item.before:
            syn.weight = item.after
            syn.mark_dirty()
    return tuple(item for _, item in pending)
