"""Opt-in, target-blind attenuation of native output eligibility.

No labels, actions, desired output rail or external desired class enter allocation.
The reward scalar is still provided separately after the committed native episode.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from hashlib import sha256
from random import Random
from typing import Literal

from src.playground.native_hidden_coincidence import (
    HIDDEN_EDGES,
    TICKS,
    HiddenEpisode,
    HiddenPolicyState,
)

Mode = Literal["activity", "shuffled"]
Edge = tuple[int, int]


@dataclass(frozen=True)
class Allocation:
    activity_factors: tuple[float, ...]
    shuffled_factors: tuple[float, ...]
    activity_mass: float
    shuffled_mass: float
    common_budget: float


def allocate(
    counts: tuple[int, ...], group_masses: tuple[float, ...], seed: int, episode: int
) -> Allocation:
    """Same within-state eligibility L1 budget for activity/shuffled attenuation.

    Never amplify a native trace. Shuffle relative weights only among active groups;
    ties and one active group naturally give identical attribution. Common budget
    uses both counterfactual masks at the same state, not results from another arm.
    Across divergent histories realized budgets can differ and must be reported.
    """
    if (
        len(counts) != 4
        or len(group_masses) != 4
        or any(type(c) is not int or c < 0 for c in counts)
        or any(
            type(x) not in (int, float) or not math.isfinite(x) or x < 0
            for x in group_masses
        )
        or type(seed) is not int
        or type(episode) is not int
        or episode < 0
    ):
        raise ValueError("invalid allocation inputs")
    active = [i for i, c in enumerate(counts) if c > 0]
    largest = max(counts)
    factors = tuple(c / largest if largest else 0.0 for c in counts)
    values = [factors[i] for i in active]
    rng = Random(
        int.from_bytes(
            sha256(f"MHRN-CREDIT-V5:{seed}:{episode}".encode()).digest(), "big"
        )
    )
    rng.shuffle(values)
    shuffled_list = [0.0] * 4
    for i, f in zip(active, values, strict=True):
        shuffled_list[i] = f
    shuffled = tuple(shuffled_list)
    a = math.fsum(f * mass for f, mass in zip(factors, group_masses, strict=True))
    b = math.fsum(f * mass for f, mass in zip(shuffled, group_masses, strict=True))
    budget = min(a, b)
    return Allocation(
        tuple(f * budget / a if a else 0.0 for f in factors),
        tuple(f * budget / b if b else 0.0 for f in shuffled),
        a,
        b,
        budget,
    )


@dataclass(frozen=True)
class CreditReceipt:
    counts: tuple[int, ...]
    group_masses: tuple[float, ...]
    native_eligibility: tuple[float, ...]
    allocation: Allocation
    applied_factor: tuple[float, ...]
    predicted_unclamped_mass: float
    actual_weight_l1_change: float
    updates: int


def allocated_feedback(
    ep: HiddenEpisode, scalar: float, mode: Mode
) -> tuple[HiddenPolicyState, CreditReceipt]:
    """Allocate reward after the existing immutable commitment; use real native weights."""
    if (
        ep.finished
        or ep.circuit.network.current_tick != TICKS
        or ep.engine is None
        or mode not in ("activity", "shuffled")
        or type(scalar) not in (int, float)
        or scalar not in (-1.0, 0.0, 1.0)
    ):
        raise ValueError(
            "allocated feedback requires an unfinished native learning episode"
        )
    engine = ep.engine
    edges = ep.circuit.edges[HIDDEN_EDGES:]
    groups = {nid: i for i, cells in enumerate(ep.circuit.hidden) for nid in cells}
    if not all(engine.is_plastic(*edge) for edge in edges) or any(
        engine.is_plastic(*edge) for edge in ep.circuit.edges[:HIDDEN_EDGES]
    ):
        raise ValueError("allocated feedback requires output-only plasticity")
    eligibility = tuple(engine.get_eligibility(*edge, TICKS - 1) for edge in edges)
    epsilon = engine.params.reward_trace_epsilon
    masses = tuple(
        math.fsum(
            abs(e)
            for edge, e in zip(edges, eligibility, strict=True)
            if groups[edge[0]] == i and abs(e) > epsilon
        )
        for i in range(4)
    )
    allocation = allocate(
        ep.commitment.hidden_counts, masses, ep.initial.seed, ep.initial.episode
    )
    factors = (
        allocation.activity_factors
        if mode == "activity"
        else allocation.shuffled_factors
    )
    edge_factors: dict[Edge, float] = {edge: factors[groups[edge[0]]] for edge in edges}
    predicted = (
        math.fsum(
            abs(e) * edge_factors[edge]
            for edge, e in zip(edges, eligibility, strict=True)
            if abs(e) > epsilon
        )
        * abs(scalar)
        * engine.params.reward_learning_rate
    )
    # Original engine owns the update. A zero scalar leaves weights unchanged.
    engine.set_allocated_reward(scalar, TICKS - 1, edge_factors)
    after = ep.circuit.weights()
    updates = engine.stats.reward_weight_updates
    engine.detach()
    ep.finished = True
    if after[:HIDDEN_EDGES] != ep.initial.weights[:HIDDEN_EDGES]:
        raise RuntimeError("hidden weights changed under output-only allocation")
    receipt = CreditReceipt(
        ep.commitment.hidden_counts,
        masses,
        eligibility,
        allocation,
        factors,
        predicted,
        math.fsum(abs(a - b) for a, b in zip(after, ep.initial.weights, strict=True)),
        updates,
    )
    return HiddenPolicyState(ep.initial.seed, ep.initial.episode + 1, after), receipt
