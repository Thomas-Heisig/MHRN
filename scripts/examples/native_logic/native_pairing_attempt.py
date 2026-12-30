"""Independent noncanonical teacher-paired synaptic acquisition attempt.

Uses native LearningEngine reward eligibility. The teacher exists exclusively
in training; evaluation uses the same fixed spike-count decoder. The shared
hardwired same-rail topology is a strong inductive bias. Not autonomous learning.
"""

from __future__ import annotations

import json
from itertools import product
from random import Random
from typing import Literal

from scripts.examples.native_logic.native_logic_gate import (
    DRIVE,
    SEEDS,
    Circuit,
    Gate,
    bare_circuit,
    expected,
    observe,
    source_identity,
    stimuli,
)
from src.learning.learning_engine import LearningEngine

Condition = Literal["paired", "learning-off", "sham", "shuffled-teacher"]
TRAIN_SEEDS = (3101, 4701, 8901)
EPOCHS = 20
TEACHER_TICK = 4
LR = 3.65
INITIAL_WEIGHT = 0.0


def weights_of(circuit: Circuit) -> tuple[float, ...]:
    return tuple(s.weight for syns in circuit.network.synapses.values() for s in syns)


def pairing_circuit(weights: tuple[float, ...]) -> Circuit:
    # Completely identical topology for both gates and all conditions. No gate
    # parameter or label enters this graph constructor or evaluation.
    circuit = bare_circuit()
    weight_iter = iter(weights)
    for variable in circuit.inputs:
        for bit, rail in enumerate(variable):
            for pre in rail:
                for post in circuit.outputs[bit]:
                    circuit.network.connect(pre, post, next(weight_iter), 1)
    if next(weight_iter, None) is not None:
        raise ValueError("incorrect weight shape")
    return circuit


def acquisition(
    gate: Gate, condition: Condition, seed: int
) -> tuple[tuple[float, ...], list[dict[str, object]]]:
    rng = Random(seed)
    weights = (INITIAL_WEIGHT,) * 48
    log = []
    for epoch in range(EPOCHS):
        cases = list(product((0, 1), repeat=2))
        rng.shuffle(cases)
        teacher_labels = [expected(gate, a, b) for a, b in cases]
        if condition == "shuffled-teacher":
            # Preserve per-epoch class counts and common case order. Separate
            # RNG so all controls share the exact same input sequence.
            Random(seed + 100000 + epoch).shuffle(teacher_labels)
        for (a, b), teacher in zip(cases, teacher_labels):
            circuit = pairing_circuit(weights)
            net = circuit.network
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
                        "max_weight": 200.0,
                    },
                    "eligibility": {
                        "enabled": condition != "learning-off",
                        "tau_ticks": 200.0,
                    },
                    "reward": {
                        "enabled": condition != "learning-off",
                        "learning_rate": LR,
                        "delay_ticks": 0,
                        "clamp_weights": True,
                        "reset_trace_after_reward": True,
                    },
                },
            )
            engine.attach()
            train_inputs = (*circuit.inputs[0][a], *circuit.inputs[1][b])
            net.inject_current_batch({cell: DRIVE for cell in train_inputs})
            trace = []
            for tick in range(TEACHER_TICK + 1):
                if tick == TEACHER_TICK:
                    net.inject_current_batch(
                        {cell: DRIVE for cell in circuit.outputs[teacher]}
                    )
                step = net.step()
                trace.append({"tick": tick, "spike_ids": list(step.spike_ids)})
            if condition == "sham":
                engine.reset_state()
            engine.set_reward(1.0, TEACHER_TICK)
            engine.detach()
            after = weights_of(circuit)
            log.append(
                {
                    "epoch": epoch,
                    "a": a,
                    "b": b,
                    "teacher": teacher,
                    "reward_updates": engine.stats.reward_weight_updates,
                    "rewards_applied": engine.stats.rewards_applied,
                    "weights_before": weights,
                    "weights_after": after,
                    "spikes": trace,
                }
            )
            weights = after
    return weights, log


def run() -> dict[str, object]:
    source = source_identity()
    training = []
    observations = []
    for gate in ("AND", "OR"):
        for seed, train_seed in zip(SEEDS, TRAIN_SEEDS):
            for condition in ("paired", "learning-off", "sham", "shuffled-teacher"):
                weights, training_log = acquisition(gate, condition, train_seed)
                training.append(
                    {
                        "gate": gate,
                        "condition": condition,
                        "seed": train_seed,
                        "final_weights": weights,
                        "training": training_log,
                    }
                )
                for stimulus in stimuli(seed):
                    circuit = pairing_circuit(weights)
                    before = weights_of(circuit)
                    row = observe(circuit, stimulus)
                    assert before == weights_of(circuit) == weights
                    target = expected(gate, stimulus.a, stimulus.b)
                    observations.append(
                        {
                            "gate": gate,
                            "condition": condition,
                            "seed": seed,
                            "a": stimulus.a,
                            "b": stimulus.b,
                            "input_offsets_a": stimulus.offsets_a,
                            "input_offsets_b": stimulus.offsets_b,
                            "target": target,
                            "correct": row["prediction"] == target,
                            **row,
                        }
                    )
    return {
        "classification": "NONCANONICAL_ENGINEERING_TEACHER_PAIRED_ATTEMPT",
        "source_identity": source,
        "training": training,
        "observations": observations,
    }


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":"), sort_keys=True))
