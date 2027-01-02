"""Engineering-only three-stage native spiking architecture candidate.

A fixed, symmetric coincidence topology covers all input combinations, but it
does not encode any output target. All synapses are plastic under the existing
native three-factor LearningEngine. The output receives only actual native
spikes and target-blind exploration currents. No task, labels, training loop,
accuracy results, scientific source freeze, or EVID are provided here.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from hashlib import sha256
from random import Random
from typing import Literal, cast

from src.core.network import Brain5DConfig, NeuralNetwork, SimulationConfig
from src.core.neuron import NeuronConfig
from src.core.spatial_index import unpack_coords
from src.core.synapse import SynapseConfig
from src.learning.learning_engine import LearningEngine
from src.playground.native_hidden_topology import Wiring, validate_wiring

DRIVE = 400.0
POPULATION = 4


@dataclass(frozen=True)
class NativeStimulus:
    """Two independent rails and their actual per-cell input timings."""

    a: int
    b: int
    offsets_a: tuple[int | None, ...]
    offsets_b: tuple[int | None, ...]


def decode(output_counts: tuple[int, int]) -> int | None:
    zero, one = output_counts
    return None if zero == one else int(one > zero)


SCHEMA = "native-hidden-coincidence-engineering-v1"
HIDDEN_POPULATION = 4
OUTPUT_POPULATION = 3
HIDDEN_EDGES = 4 * HIDDEN_POPULATION * 2 * POPULATION
OUTPUT_EDGES = 4 * HIDDEN_POPULATION * 2 * OUTPUT_POPULATION
EDGE_COUNT = HIDDEN_EDGES + OUTPUT_EDGES
TICKS = 12
EXPLORATION_TICK = 6
EXPLORATION_MAX = 400.0
INITIAL_HIDDEN_WEIGHT = 60.0
MAX_WEIGHT = 200.0


def _rng(seed: int, stream: str, step: int = 0) -> Random:
    digest = sha256(f"{SCHEMA}:{seed}:{stream}:{step}".encode()).digest()
    return Random(int.from_bytes(digest, "big"))


@dataclass(frozen=True)
class HiddenPolicyState:
    seed: int
    episode: int
    weights: tuple[float, ...]

    def __post_init__(self) -> None:
        if (
            type(self.seed) is not int
            or type(self.episode) is not int
            or self.episode < 0
        ):
            raise ValueError("invalid episode identity")
        if len(self.weights) != EDGE_COUNT or any(
            type(w) not in (int, float)
            or not math.isfinite(w)
            or not 0 <= w <= MAX_WEIGHT
            for w in self.weights
        ):
            raise ValueError("invalid weight state")

    def snapshot(self) -> str:
        # Episode boundary only. Timing/eligibility reset by the explicit
        # episode contract; this is not a continuous-runtime checkpoint.
        return json.dumps(
            {"schema": SCHEMA, **asdict(self)},
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )

    @classmethod
    def restore(cls, snapshot: str) -> HiddenPolicyState:
        raw: object = json.loads(snapshot)
        if not isinstance(raw, dict):
            raise ValueError("invalid episode checkpoint")
        row = cast(dict[str, object], raw)
        if (
            set(row) != {"schema", "seed", "episode", "weights"}
            or row["schema"] != SCHEMA
        ):
            raise ValueError("invalid episode checkpoint")
        seed, episode, weights = row["seed"], row["episode"], row["weights"]
        if (
            type(seed) is not int
            or type(episode) is not int
            or not isinstance(weights, list)
        ):
            raise ValueError("invalid episode checkpoint")
        values = cast(list[object], weights)
        if any(type(w) not in (int, float) for w in values):
            raise ValueError("invalid weight state")
        return cls(seed, episode, tuple(cast(list[float], values)))


def initialize(seed: int) -> HiddenPolicyState:
    rng = _rng(seed, "initial")
    return HiddenPolicyState(
        seed,
        0,
        (INITIAL_HIDDEN_WEIGHT,) * HIDDEN_EDGES
        + tuple(rng.uniform(35.0, 65.0) for _ in range(OUTPUT_EDGES)),
    )


@dataclass(frozen=True)
class HiddenCircuit:
    network: NeuralNetwork
    inputs: tuple[tuple[tuple[int, ...], ...], ...]
    hidden: tuple[tuple[int, ...], ...]
    outputs: tuple[tuple[int, ...], ...]
    edges: tuple[tuple[int, int], ...]

    def weights(self) -> tuple[float, ...]:
        # Persist in the explicit graph order, independent of dictionary
        # insertion or iteration order inside NeuralNetwork.
        return tuple(
            next(
                syn.weight
                for syn in self.network.synapses[pre]
                if syn.target_id == post
            )
            for pre, post in self.edges
        )


def build_circuit(
    state: HiddenPolicyState,
    *,
    hidden_wiring: Wiring | None = None,
    sensor_delay: int = 1,
) -> HiddenCircuit:
    if type(sensor_delay) is not int or not 1 <= sensor_delay <= 4:
        raise ValueError("invalid experimental sensor delay")
    config = Brain5DConfig(
        dimensions=(3, 4, POPULATION, 2, 1),
        simulation=SimulationConfig(
            max_delay=max(2, sensor_delay), debug_invariants=True
        ),
        neuron=NeuronConfig.isolated_reference(
            "lif-current-v1", lif_tau_m_ms=20.0, refractory_ticks=6
        ),
        synapse=SynapseConfig(w_max=MAX_WEIGHT),
    )
    net = NeuralNetwork(config, Random(0))
    inputs = tuple(
        tuple(
            tuple(
                net.add_neuron((0, variable * 2 + rail, cell, 0, 0))
                for cell in range(POPULATION)
            )
            for rail in (0, 1)
        )
        for variable in (0, 1)
    )
    hidden = tuple(
        tuple(
            net.add_neuron((1, group, cell, 0, 0)) for cell in range(HIDDEN_POPULATION)
        )
        for group in range(4)
    )
    outputs = tuple(
        tuple(
            net.add_neuron((2, rail, cell, 0, 0)) for cell in range(OUTPUT_POPULATION)
        )
        for rail in (0, 1)
    )
    net.set_input_output_cells("x", 0, "x", 2)
    weights = iter(state.weights)
    edges: list[tuple[int, int]] = []

    def connect(pre: int, post: int) -> None:
        weight = next(weights)
        if not net.connect(
            pre, post, weight, sensor_delay if len(edges) < HIDDEN_EDGES else 1
        ):
            raise RuntimeError("native connection was rejected")
        edges.append((pre, post))

    # Each of the four groups has exactly the same architecture and weight
    # initialization, differing only in which of the two rails it receives.
    # This is generic nonlinear feature wiring, not a learned hidden topology.
    # The output topology is identical for every possible future task.
    if hidden_wiring is None:
        for a in range(2):
            for b in range(2):
                for post in hidden[2 * a + b]:
                    for pre in inputs[0][a] + inputs[1][b]:
                        connect(pre, post)
    else:
        validate_wiring(hidden_wiring)
        sensor_ids = tuple(
            cell for variable in inputs for rail in variable for cell in rail
        )
        hidden_ids = tuple(cell for group in hidden for cell in group)
        for post, row in zip(hidden_ids, hidden_wiring, strict=True):
            for index in row:
                connect(sensor_ids[index], post)
    for group in hidden:
        for pre in group:
            for rail in outputs:
                for post in rail:
                    connect(pre, post)
    if len(edges) != EDGE_COUNT:
        raise RuntimeError("unexpected native edge count")
    return HiddenCircuit(net, inputs, hidden, outputs, tuple(edges))


@dataclass(frozen=True)
class HiddenCommitment:
    action: int | None
    output_counts: tuple[int, int]
    hidden_counts: tuple[int, ...]
    spikes: tuple[tuple[int, ...], ...]
    sensory_injections: tuple[tuple[int, ...], ...]
    exploration_currents: tuple[float, ...]
    neuron_ids: tuple[int, ...]
    voltage_trace: tuple[tuple[float, ...], ...]
    adaptation_trace: tuple[tuple[float, ...], ...]
    current_trace: tuple[tuple[float, ...], ...]


@dataclass
class HiddenEpisode:
    initial: HiddenPolicyState
    circuit: HiddenCircuit
    engine: LearningEngine | None
    commitment: HiddenCommitment
    finished: bool = False


def commit(
    state: HiddenPolicyState,
    stimulus: NativeStimulus,
    *,
    explore: bool,
    learning: bool,
    plasticity_scope: Literal["all", "output_only"] = "all",
    hidden_wiring: Wiring | None = None,
) -> HiddenEpisode:
    """The native graph and action are independent of any task or reward."""
    if (
        type(stimulus.a) is not int
        or type(stimulus.b) is not int
        or stimulus.a not in (0, 1)
        or stimulus.b not in (0, 1)
    ):
        raise ValueError("invalid binary rails")
    if plasticity_scope not in ("all", "output_only"):
        raise ValueError("unsupported native hidden CPU plasticity scope")
    circuit = build_circuit(state, hidden_wiring=hidden_wiring)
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
    for tick in range(TICKS):
        sensory = schedule.get(tick, {})
        sensory_trace.append(tuple(sorted(sensory)))
        currents = dict(sensory)
        if explore and tick == EXPLORATION_TICK:
            currents.update(zip(outputs, noise, strict=True))
        net.inject_current_batch(currents)
        step = net.step()
        spikes = tuple(step.spike_ids)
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
    return HiddenEpisode(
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


def feedback(episode: HiddenEpisode, scalar: float) -> tuple[HiddenPolicyState, int]:
    """Apply a single signed scalar only after an immutable commitment."""
    if episode.finished or episode.circuit.network.current_tick != TICKS:
        raise ValueError("episode is not available for reward")
    if type(scalar) not in (int, float) or scalar not in (-1.0, 0.0, 1.0):
        raise ValueError("reward must be one finite signed scalar")
    updates = 0
    if episode.engine is not None:
        episode.engine.set_reward(scalar, TICKS - 1)
        updates = episode.engine.stats.reward_weight_updates
        episode.engine.detach()
    episode.finished = True
    return (
        HiddenPolicyState(
            episode.initial.seed, episode.initial.episode + 1, episode.circuit.weights()
        ),
        updates,
    )


def describe_circuit(circuit: HiddenCircuit) -> dict[str, object]:
    """Describe the real instantiated Core graph, lossless for browser uint64 IDs."""
    role = {
        nid: "sensor"
        for variable in circuit.inputs
        for rail in variable
        for nid in rail
    }
    role.update({nid: "coincidence" for group in circuit.hidden for nid in group})
    role.update({nid: "output" for rail in circuit.outputs for nid in rail})
    return {
        "neurons": [
            {"id": str(nid), "coordinates": list(unpack_coords(nid)), "role": role[nid]}
            for nid in sorted(circuit.network.neurons)
        ],
        "synapses": [
            {
                "source": str(pre),
                "target": str(post),
                "delay_ticks": next(
                    syn.delay
                    for syn in circuit.network.synapses[pre]
                    if syn.target_id == post
                ),
                "weight": weight,
            }
            for (pre, post), weight in zip(
                circuit.edges, circuit.weights(), strict=True
            )
        ],
    }
