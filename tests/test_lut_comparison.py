"""Split, control and fit/evaluation boundary engineering tests."""

import pytest

from src.playground.lut_comparison import (
    INPUT_WIDTHS,
    SEEDS,
    balanced_accuracy,
    build_partition,
    evaluate,
    fit_arm,
    majority_baseline,
    select_projection,
)


@pytest.mark.parametrize("width", INPUT_WIDTHS)
def test_candidate_partitions_are_disjoint_balanced_and_complete(width: int) -> None:
    for seed in SEEDS:
        parts = build_partition(width, seed)
        sets = [
            {pattern for pattern, _ in part}
            for part in (parts.train, parts.validation, parts.holdout)
        ]
        assert len(set.union(*sets)) == 1 << width
        assert sum(map(len, sets)) == 1 << width
        for partition in (parts.train, parts.validation, parts.holdout):
            assert sum(label for _, label in partition) * 2 == len(partition)
        assert parts == build_partition(width, seed)


def test_control_and_read_only_evaluation() -> None:
    # A tiny fixed engineering fixture, not the formal candidate experiment.
    train = ((0, 0), (1, 1), (2, 1), (3, 0))
    validation = ((4, 0), (5, 1), (6, 1), (7, 0))
    test = ((8, 0), (9, 1), (10, 1), (11, 0))
    model = fit_arm("oracle", 4, train, validation, SEEDS[0])
    before = model.snapshot()
    assert balanced_accuracy(evaluate(model, test)) == 1.0
    assert model.snapshot() == before
    assert balanced_accuracy(majority_baseline(train, test)) == 0.5
    control = fit_arm("learning_off", 4, train, validation, SEEDS[0])
    assert not any(control.outputs)
    with pytest.raises(ValueError):
        select_projection(4, train, train, SEEDS[0])
