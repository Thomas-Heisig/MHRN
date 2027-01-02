"""Experimental continuous-episode native event-queue normalization.

Gain is provided a NativeStimulus reconstructed exclusively from completed
sensor spikes. No task target, known mask, hidden state or future input is
passed to it. Never used by the canonical default runtime.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Callable, Literal

from src.learning.learning_engine import LearningEngine
from src.playground.native_hidden_coincidence import (
    DRIVE,
    EXPLORATION_MAX,
    HIDDEN_EDGES,
    MAX_WEIGHT,
    POPULATION,
    HiddenCircuit,
    HiddenCommitment,
    HiddenEpisode,
    HiddenPolicyState,
    NativeStimulus,  # pyright: ignore[reportPrivateUsage]
    _rng,  # pyright: ignore[reportPrivateUsage]
    build_circuit,
    decode,
)
from src.playground.native_hidden_topology import Wiring


def observed_stimulus(
    circuit: HiddenCircuit, spikes: tuple[tuple[int, ...], ...]
) -> NativeStimulus:
    if len(spikes) != 3:
        raise ValueError("three completed sensor ticks required")
    rails: list[int] = []
    offsets: list[tuple[int | None, ...]] = []
    sensor_ids = {n for variable in circuit.inputs for rail in variable for n in rail}
    if any(
        not set(events) <= sensor_ids or len(events) != len(set(events))
        for events in spikes
    ):
        raise ValueError("non-sensor or duplicate early spike")
    for variable in circuit.inputs:
        seen: dict[int, int] = {}
        for tick, events in enumerate(spikes):
            for n in events:
                if n in variable[0] or n in variable[1]:
                    if n in seen:
                        raise ValueError("duplicate sensor spike")
                    seen[n] = tick
        selected = [
            i for i, rail in enumerate(variable) if any(n in seen for n in rail)
        ]
        if len(selected) != 1:
            raise ValueError("ambiguous sensor rail")
        rail = selected[0]
        rails.append(rail)
        offsets.append(tuple(seen.get(n) for n in variable[rail]))
    counts = [sum(x is not None for x in row) for row in offsets]
    if counts[0] != counts[1] or counts[0] not in (2, 3, 4):
        raise ValueError("outside symmetric sensor-count protocol")
    return NativeStimulus(rails[0], rails[1], offsets[0], offsets[1])


def transform_queued(
    circuit: HiddenCircuit,
    spikes: tuple[tuple[int, ...], ...],
    policy: Callable[[NativeStimulus], float],
) -> dict[str, Any]:
    net = circuit.network
    if net.current_tick != 3:
        raise ValueError("gain boundary must be exactly tick3")
    observed = observed_stimulus(circuit, spikes)
    gain = policy(observed)
    if gain not in (1.0, 4.0 / 3.0, 2.0):
        raise ValueError("unregistered gain")
    expected = Counter(
        (pre, post, t + 4)
        for t, events in enumerate(spikes)
        for pre, post in circuit.edges[:HIDDEN_EDGES]
        if pre in events
    )
    queued = [event for slot in net.event_slots for event in slot]
    found = Counter((e.source_id, e.target_id, e.delivery_tick) for e in queued)
    if found != expected or any(
        e.weight != 60.0 or e.delivery_tick < 4 for e in queued
    ):
        raise ValueError("queued afferent scope or delivery invariant")
    if len(queued) != sum(expected.values()):
        raise ValueError("queued event count changed")
    rows = [
        [str(e.source_id), str(e.target_id), e.delivery_tick, e.weight, e.weight * gain]
        for e in queued
    ]
    # Transactional validation above: no queue write until all source,
    # identities, multiplicity, delivery times and prior weights match.
    for event in queued:
        event.weight *= gain
    if Counter((e.source_id, e.target_id, e.delivery_tick) for e in queued) != found:
        raise RuntimeError("event identity changed")
    return {
        "boundary_tick": 3,
        "observed": {
            "a": observed.a,
            "b": observed.b,
            "offsets_a": list(observed.offsets_a),
            "offsets_b": list(observed.offsets_b),
        },
        "gain": gain,
        "queued": len(queued),
        "events": rows,
    }


def commit_native_gain(
    state: HiddenPolicyState,
    stimulus: NativeStimulus,
    *,
    explore: bool,
    learning: bool,
    gain_policy: Callable[[NativeStimulus], float],
    plasticity_scope: Literal["output_only"] = "output_only",
    hidden_wiring: Wiring | None = None,
) -> tuple[HiddenEpisode, dict[str, Any]]:
    """The native graph and action are independent of any task or reward."""
    if (
        type(stimulus.a) is not int
        or type(stimulus.b) is not int
        or stimulus.a not in (0, 1)
        or stimulus.b not in (0, 1)
    ):
        raise ValueError("invalid binary rails")
    if plasticity_scope != "output_only":
        raise ValueError("unsupported native hidden CPU plasticity scope")
    circuit = build_circuit(state, hidden_wiring=hidden_wiring, sensor_delay=4)
    net = circuit.network
    engine = None
    if learning:
        engine = LearningEngine(
            net,
            {
                "stdp": {
                    "enabled": False,
                    "a_plus": 1.0,
                    "a_minus": 1.0,
                    "tau_plus": 20.0,
                    "tau_minus": 20.0,
                    "min_weight": 0.0,
                    "max_weight": MAX_WEIGHT,
                },
                "eligibility": {"enabled": True, "tau_ticks": 200.0},
                **(
                    {
                        "plasticity_scope": {
                            "mode": "explicit",
                            "keys": [
                                [str(a), str(b)]
                                for a, b in circuit.edges[HIDDEN_EDGES:]
                            ],
                        }
                    }
                    if plasticity_scope == "output_only"
                    else {}
                ),
                "reward": {
                    "enabled": True,
                    "learning_rate": 3.65,
                    "delay_ticks": 0,
                    "clamp_weights": True,
                    "reset_trace_after_reward": True,
                },
            },
        )
        engine.attach()
    schedule: dict[int, dict[int, float]] = {}
    for variable, (rail, offsets) in enumerate(
        ((stimulus.a, stimulus.offsets_a), (stimulus.b, stimulus.offsets_b))
    ):
        if len(offsets) != POPULATION or any(
            x is not None and (type(x) is not int or x not in range(3)) for x in offsets
        ):
            raise ValueError("invalid sensory timing")
        for cell, tick in enumerate(offsets):
            if tick is not None:
                schedule.setdefault(tick, {})[
                    circuit.inputs[variable][rail][cell]
                ] = DRIVE
    rng = _rng(state.seed, "exploration", state.episode)
    outputs = tuple(cell for rail in circuit.outputs for cell in rail)
    noise = tuple(rng.uniform(0.0, EXPLORATION_MAX) for _ in outputs) if explore else ()
    hidden_groups = tuple(set(group) for group in circuit.hidden)
    output_groups = tuple(set(group) for group in circuit.outputs)
    hidden_counts = [0] * len(hidden_groups)
    counts = [0, 0]
    spike_trace: list[tuple[int, ...]] = []
    sensory_trace: list[tuple[int, ...]] = []
    neuron_ids = tuple(sorted(net.neurons))
    voltage_trace: list[tuple[float, ...]] = []
    adaptation_trace: list[tuple[float, ...]] = []
    current_trace: list[tuple[float, ...]] = []
    delivered_counts: list[int] = []
    queued_counts: list[int] = []
    gate: dict[str, Any] | None = None
    for tick in range(15):
        if tick == 3:
            gate = transform_queued(circuit, tuple(spike_trace), gain_policy)
        sensory = schedule.get(tick, {})
        sensory_trace.append(tuple(sorted(sensory)))
        currents = dict(sensory)
        if explore and tick == 9:
            currents.update(zip(outputs, noise, strict=True))
        net.inject_current_batch(currents)
        step = net.step()
        delivered_counts.append(step.delivered_events)
        queued_counts.append(step.queued_events)
        spikes = tuple(step.spike_ids)
        if tick < 4 and step.delivered_events != 0:
            raise ValueError("premature native delivery")
        spike_trace.append(spikes)
        voltage_trace.append(tuple(net.neurons[nid].v for nid in neuron_ids))
        adaptation_trace.append(tuple(net.neurons[nid].u for nid in neuron_ids))
        current_trace.append(tuple(currents.get(nid, 0.0) for nid in neuron_ids))
        for group, members in enumerate(hidden_groups):
            hidden_counts[group] += len(members.intersection(spikes))
        for group, members in enumerate(output_groups):
            counts[group] += len(members.intersection(step.output_spike_ids))
    count_pair = (counts[0], counts[1])
    if circuit.weights() != state.weights:
        raise RuntimeError("weights changed before scalar feedback")
    if gate is None:
        raise RuntimeError("native gain gate did not execute")
    sensor_ids = {n for variable in circuit.inputs for rail in variable for n in rail}
    if any(sensor_ids.intersection(t) for t in spike_trace[3:]):
        raise ValueError("late sensory spike outside declared window")
    episode = HiddenEpisode(
        state,
        circuit,
        engine,
        HiddenCommitment(
            decode(count_pair),
            count_pair,
            tuple(hidden_counts),
            tuple(spike_trace),
            tuple(sensory_trace),
            noise,
            neuron_ids,
            tuple(voltage_trace),
            tuple(adaptation_trace),
            tuple(current_trace),
        ),
    )
    gate["delivered_counts"] = delivered_counts
    gate["queued_counts"] = queued_counts
    return episode, gate


def feedback_native_gain(
    episode: HiddenEpisode, scalar: float
) -> tuple[HiddenPolicyState, int]:
    """Apply a single signed scalar only after an immutable commitment."""
    if episode.finished or episode.circuit.network.current_tick != 15:
        raise ValueError("episode is not available for reward")
    if type(scalar) not in (int, float) or scalar not in (-1.0, 0.0, 1.0):
        raise ValueError("reward must be one finite signed scalar")
    updates = 0
    if episode.engine is not None:
        episode.engine.set_reward(scalar, 14)
        updates = episode.engine.stats.reward_weight_updates
        episode.engine.detach()
    episode.finished = True
    return (
        HiddenPolicyState(
            episode.initial.seed, episode.initial.episode + 1, episode.circuit.weights()
        ),
        updates,
    )
