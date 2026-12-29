"""Noncanonical CPU engineering example: deliberately wired native spike gates.

No research registry, release gate, autonomous learning or CUDA claim. Logic is
in native synaptic wiring; prediction consumes only native output spike IDs.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from typing import Literal

from src.core.network import Brain5DConfig, NeuralNetwork, SimulationConfig
from src.core.neuron import NeuronConfig
from src.core.synapse import SynapseConfig

# Report actual source identity, never pin a future checkout to historical data.
SOURCE_FILES = (
    "src/core/neuron.py",
    "src/core/neuron_models.py",
    "src/core/network.py",
    "src/core/spatial_index.py",
    "src/core/synapse.py",
    "src/learning/learning_engine.py",
    "src/learning/eligibility.py",
    "src/learning/reward.py",
    "scripts/examples/native_logic/native_logic_gate.py",
    "scripts/examples/native_logic/native_pairing_attempt.py",
)


def source_identity() -> dict[str, object]:
    """Record actual Git identity and selected byte hashes, not a release claim."""
    root = Path(__file__).resolve().parents[3]
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        status = subprocess.check_output(
            ["git", "status", "--porcelain"],
            cwd=root,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        dirty = bool(status)
    except (OSError, subprocess.SubprocessError):
        commit = None
        dirty = None
    files = {
        path: sha256((root / path).read_bytes()).hexdigest() for path in SOURCE_FILES
    }
    return {
        "commit": commit,
        "working_tree_dirty": dirty,
        "selected_file_sha256": files,
        "scientific_source_freeze": False,
    }


Gate = Literal["AND", "OR"]
Control = Literal["wired", "disconnected", "swapped-output"]
SEEDS = (31, 47, 89)
REPEATS = 12
POPULATION = 4
OUTPUT_POPULATION = 3
TICKS = 12
DRIVE = 400.0
SINGLE_RAIL_WEIGHT = 130.0
COINCIDENCE_WEIGHT = 60.0


@dataclass(frozen=True)
class Stimulus:
    # Each input population independently sends a bit over one of two rails.
    a: int
    b: int
    offsets_a: tuple[int | None, ...]
    offsets_b: tuple[int | None, ...]


def stimuli(seed: int) -> list[Stimulus]:
    rng = Random(seed)
    results = []
    for a, b in product((0, 1), repeat=2):
        for _ in range(REPEATS):

            def offsets() -> tuple[int | None, ...]:
                dropped = rng.randrange(POPULATION) if rng.random() < 0.5 else -1
                return tuple(
                    None if i == dropped else rng.randrange(3)
                    for i in range(POPULATION)
                )

            results.append(Stimulus(a, b, offsets(), offsets()))
    rng.shuffle(results)
    return results


@dataclass(frozen=True)
class Circuit:
    network: NeuralNetwork
    inputs: tuple[tuple[tuple[int, ...], ...], ...]
    outputs: tuple[tuple[int, ...], ...]


def bare_circuit() -> Circuit:
    config = Brain5DConfig(
        dimensions=(2, 4, POPULATION, 2, 1),
        simulation=SimulationConfig(max_delay=2, debug_invariants=True),
        neuron=NeuronConfig.isolated_reference(
            "lif-current-v1", lif_tau_m_ms=20.0, refractory_ticks=6
        ),
        synapse=SynapseConfig(w_max=200.0),
    )
    net = NeuralNetwork(config, Random(0))
    inputs = tuple(
        tuple(
            tuple(
                net.add_neuron((0, variable * 2 + bit, cell, 0, 0))
                for cell in range(POPULATION)
            )
            for bit in (0, 1)
        )
        for variable in (0, 1)
    )
    outputs = tuple(
        tuple(net.add_neuron((1, bit, cell, 0, 0)) for cell in range(OUTPUT_POPULATION))
        for bit in (0, 1)
    )
    net.set_input_output_cells("x", 0, "x", 1)
    return Circuit(net, inputs, outputs)


def build(gate: Gate, control: Control) -> Circuit:
    if gate not in ("AND", "OR") or control not in (
        "wired",
        "disconnected",
        "swapped-output",
    ):
        raise ValueError("unsupported engineering circuit")
    circuit = bare_circuit()
    net, inputs, outputs = circuit.network, circuit.inputs, circuit.outputs
    # Both gates are ordinary excitatory threshold circuits. AND-1 requires
    # coincidence of A1+B1; AND-0 is an OR on the complement rails. OR uses
    # the opposite thresholds. No truth-table-conditioned evaluation code.
    coincidence_rail = 1 if gate == "AND" else 0
    if control != "disconnected":
        for variable in inputs:
            for bit, rail in enumerate(variable):
                weight = (
                    COINCIDENCE_WEIGHT
                    if bit == coincidence_rail
                    else SINGLE_RAIL_WEIGHT
                )
                target_bit = 1 - bit if control == "swapped-output" else bit
                for pre in rail:
                    for post in outputs[target_bit]:
                        net.connect(pre, post, weight, 1)
    return Circuit(net, inputs, outputs)


def decode(output_counts: tuple[int, int]) -> int | None:
    """Fixed population spike-count argmax, abstain on tie, no trained decoder."""
    zero, one = output_counts
    if zero == one:
        return None
    return int(one > zero)


def observe(circuit: Circuit, stimulus: Stimulus) -> dict[str, object]:
    net = circuit.network
    if net.current_tick != 0:
        raise ValueError("use a fresh network for each episode")
    if stimulus.a not in (0, 1) or stimulus.b not in (0, 1):
        raise ValueError("binary stimulus required")
    schedule: dict[int, dict[int, float]] = {}
    for variable, (bit, offsets) in enumerate(
        ((stimulus.a, stimulus.offsets_a), (stimulus.b, stimulus.offsets_b))
    ):
        if len(offsets) != POPULATION or any(
            x is not None and x not in range(3) for x in offsets
        ):
            raise ValueError("invalid fixed-window stimulus")
        for cell, tick in enumerate(offsets):
            if tick is not None:
                schedule.setdefault(tick, {})[
                    circuit.inputs[variable][bit][cell]
                ] = DRIVE
    output_sets = tuple(set(group) for group in circuit.outputs)
    counts = [0, 0]
    delivered = 0
    trace = []
    for tick in range(TICKS):
        # External input only occurs at declared sensory neurons.
        currents = schedule.get(tick, {})
        assert set(currents) <= net.input_cells
        net.inject_current_batch(currents)
        step = net.step()
        delivered += step.delivered_events
        trace.append(
            {
                "tick": tick,
                "input_spikes": sorted(set(step.spike_ids) & net.input_cells),
                "output_spikes": list(step.output_spike_ids),
                "delivered_events": step.delivered_events,
            }
        )
        for bit, group in enumerate(output_sets):
            counts[bit] += len(group.intersection(step.output_spike_ids))
    return {
        "output_counts": counts,
        "prediction": decode((counts[0], counts[1])),
        "delivered_events": delivered,
        "trace": trace,
    }


def expected(gate: Gate, a: int, b: int) -> int:
    # Evaluation only; never called by build, stimulus selection or observe.
    return a & b if gate == "AND" else a | b


def run() -> dict[str, object]:
    source = source_identity()
    data = []
    for gate in ("AND", "OR"):
        for seed in SEEDS:
            for stimulus in stimuli(seed):
                for control in ("wired", "disconnected", "swapped-output"):
                    circuit = build(gate, control)
                    before = tuple(
                        s.weight
                        for syns in circuit.network.synapses.values()
                        for s in syns
                    )
                    row = observe(circuit, stimulus)
                    after = tuple(
                        s.weight
                        for syns in circuit.network.synapses.values()
                        for s in syns
                    )
                    assert before == after, "frozen inference modified synaptic weights"
                    target = expected(gate, stimulus.a, stimulus.b)
                    data.append(
                        {
                            "gate": gate,
                            "condition": control,
                            "seed": seed,
                            "a": stimulus.a,
                            "b": stimulus.b,
                            "input_offsets_a": stimulus.offsets_a,
                            "input_offsets_b": stimulus.offsets_b,
                            "target": target,
                            "weights_sha256": sha256(
                                json.dumps(before).encode()
                            ).hexdigest(),
                            "correct": row["prediction"] == target,
                            **row,
                        }
                    )
    return {
        "classification": "NONCANONICAL_ENGINEERING_FIXED_WIRING",
        "source_identity": source,
        "mechanism": "Native CPU NeuralNetwork.step; LIF; frozen excitatory threshold circuit; no learning",
        "results": data,
    }


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":"), sort_keys=True))
