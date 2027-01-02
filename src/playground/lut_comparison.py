"""Preparation and fit/evaluate primitives for an unlocked LUT comparison.

No formal runner or automatic evidence output. All formats are experimental.
The held-out partition is not an argument to fitting or projection selection.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from typing import Literal, Sequence

from .lut_reference import ConfidenceLUT

SEEDS = tuple(range(2027010101, 2027010121))
INPUT_WIDTHS = (4, 8)
EPOCHS = 5
Sample = tuple[int, int]
Arm = Literal["exact", "learning_off", "shuffled", "random", "oracle", "selected"]


@dataclass(frozen=True)
class Partition:
    train: tuple[Sample, ...]
    validation: tuple[Sample, ...]
    holdout: tuple[Sample, ...]


def build_partition(input_bits: int, seed: int) -> Partition:
    """Predeclared stratified sampling; distinct patterns in each partition."""
    if input_bits not in INPUT_WIDTHS or seed not in SEEDS:
        raise ValueError("outside proposed width or seed inventory")
    rng = random.Random(seed)
    groups: tuple[list[Sample], list[Sample], list[Sample]] = ([], [], [])
    for label in (0, 1):
        examples = [
            (pattern, label)
            for pattern in range(1 << input_bits)
            if ((pattern & 1) ^ ((pattern >> 1) & 1)) == label
        ]
        rng.shuffle(examples)
        half = len(examples) // 2
        three_quarters = 3 * len(examples) // 4
        groups[0].extend(examples[:half])
        groups[1].extend(examples[half:three_quarters])
        groups[2].extend(examples[three_quarters:])
    for group in groups:
        rng.shuffle(group)
    return Partition(tuple(groups[0]), tuple(groups[1]), tuple(groups[2]))


def fit_local_teacher(
    input_bits: int,
    train: Sequence[Sample],
    seed: int,
    *,
    projection: tuple[int, ...] | None = None,
    learning: bool = True,
    shuffled_labels: bool = False,
) -> ConfidenceLUT:
    model = ConfidenceLUT(input_bits=input_bits, projection=projection)
    examples = list(train)
    if not examples or any(label not in (0, 1) for _, label in examples):
        raise ValueError("binary training examples required")
    if len({pattern for pattern, _ in examples}) != len(examples):
        raise ValueError("training patterns must be unique")
    for pattern, _ in examples:
        model.index(pattern)
    rng = random.Random(seed)
    if shuffled_labels:
        labels = [label for _, label in examples]
        rng.shuffle(labels)
        examples = [
            (pattern, label)
            for (pattern, _), label in zip(examples, labels, strict=True)
        ]
    tick = 0
    for _ in range(EPOCHS):
        rng.shuffle(examples)
        for pattern, label in examples:
            if learning:
                model.reinforce(pattern, label, tick)
            tick += 1
    return model


def evaluate(
    model: ConfidenceLUT, samples: Sequence[Sample]
) -> tuple[int, int, int, int]:
    """Return TN, FP, FN, TP; evaluation never mutates the trained model."""
    counts = [0, 0, 0, 0]
    for pattern, label in samples:
        if label not in (0, 1):
            raise ValueError("binary evaluation target required")
        counts[2 * label + model.predict(pattern)] += 1
    return counts[0], counts[1], counts[2], counts[3]


def balanced_accuracy(counts: tuple[int, int, int, int]) -> float:
    tn, fp, fn, tp = counts
    if tn + fp == 0 or fn + tp == 0:
        raise ValueError("both classes must be represented")
    return 0.5 * (tn / (tn + fp) + tp / (tp + fn))


def select_projection(
    input_bits: int, train: Sequence[Sample], validation: Sequence[Sample], seed: int
) -> tuple[int, ...]:
    """Select a 2-bit projection on validation only, with lexical tie break."""
    if {pattern for pattern, _ in train} & {pattern for pattern, _ in validation}:
        raise ValueError("training/validation overlap")
    scored = []
    for projection in itertools.combinations(range(input_bits), 2):
        model = fit_local_teacher(input_bits, train, seed, projection=projection)
        score = balanced_accuracy(evaluate(model, validation))
        scored.append((-score, projection))
    return min(scored)[1]


def fit_arm(
    arm: Arm,
    input_bits: int,
    train: Sequence[Sample],
    validation: Sequence[Sample],
    seed: int,
) -> ConfidenceLUT:
    """Fit one proposed CPU arm without access to the held-out split."""
    projection: tuple[int, ...] | None = None
    if arm == "random":
        projection = tuple(sorted(random.Random(seed + 1).sample(range(input_bits), 2)))
    elif arm == "oracle":
        projection = (0, 1)
    elif arm == "selected":
        projection = select_projection(input_bits, train, validation, seed)
    elif arm not in ("exact", "learning_off", "shuffled"):
        raise ValueError("unknown arm")
    return fit_local_teacher(
        input_bits,
        train,
        seed,
        projection=projection,
        learning=arm != "learning_off",
        shuffled_labels=arm == "shuffled",
    )


def majority_baseline(
    train: Sequence[Sample], samples: Sequence[Sample]
) -> tuple[int, int, int, int]:
    """Fixed majority predictor: use training labels only, ties predict zero."""
    if not train or any(label not in (0, 1) for _, label in train):
        raise ValueError("binary training examples required")
    prediction = int(2 * sum(label for _, label in train) > len(train))
    counts = [0, 0, 0, 0]
    for _, label in samples:
        if label not in (0, 1):
            raise ValueError("binary evaluation target required")
        counts[2 * label + prediction] += 1
    return counts[0], counts[1], counts[2], counts[3]
