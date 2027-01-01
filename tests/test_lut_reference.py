"""Engineering invariants, not scientific experiment outcomes."""

import pytest

from src.playground.lut_reference import ConfidenceLUT, DelayedEdge, TickReference


def test_local_confidence_saturates_without_wraparound() -> None:
    model = ConfidenceLUT()
    for tick in range(300):
        model.reinforce(3, 1, tick)
    assert model.confidence[3] == 255 and model.predict(3) == 1
    assert model.predict(7) == 0
    for tick in range(300, 600):
        model.reinforce(3, 0, tick)
    assert model.confidence[3] == 0 and model.predict(3) == 0
    assert model.confidence[7] == 127


def test_holdout_reads_do_not_change_state() -> None:
    model = ConfidenceLUT()
    for tick in range(5):
        model.reinforce(2, 1, tick)
    before = model.snapshot()
    assert model.predict(2) == 1 and model.predict(10) == 0
    assert model.snapshot() == before


def test_projection_is_explicit_and_compact_not_learned() -> None:
    model = ConfidenceLUT(input_bits=4, projection=(0, 1))
    assert len(model.outputs) == 4
    for tick in range(5):
        model.reinforce(1, 1, tick)
    assert model.predict(9) == 1
    assert model.predict(2) == 0


def test_decay_is_bounded_and_only_for_inactive_entries() -> None:
    model = ConfidenceLUT()
    for tick in range(5):
        model.reinforce(1, 1, tick)
    model.reinforce(2, 1, 100)
    for tick in range(100, 105):
        model.forget(tick, inactivity_window=10)
    assert model.confidence[1] == 127 and model.predict(1) == 0
    assert model.confidence[2] == 128
    with pytest.raises(ValueError):
        model.forget(104, inactivity_window=10)


def create_reference(delay: int = 1) -> TickReference:
    first = ConfidenceLUT()
    second = ConfidenceLUT()
    for _ in range(5):
        first.reinforce(1, 1, 0)
        second.reinforce(2, 1, 0)
    return TickReference(
        [first, second], (0, 1), (DelayedEdge(0, 1, 1, delay),)
    )


@pytest.mark.parametrize("delay", [1, 2])
def test_tick_delivery_and_iteration_order(delay: int) -> None:
    forward = create_reference(delay)
    reversed_order = create_reference(delay)
    observed = []
    for tick in range(5):
        inputs = (1, 0) if tick == 0 else (0, 0)
        output = forward.step(inputs)
        assert output == reversed_order.step(inputs, order=(1, 0))
        assert forward.digest() == reversed_order.digest()
        observed.append(output)
    assert observed[0] == (1, 0)
    assert observed[delay] == (0, 1)
    assert all(
        value == (0, 0) for i, value in enumerate(observed) if i not in (0, delay)
    )


def test_invalid_projection_and_delays_fail_closed() -> None:
    with pytest.raises(ValueError):
        ConfidenceLUT(projection=(0, 0))
    with pytest.raises(ValueError):
        TickReference([ConfidenceLUT()], (0,), (DelayedEdge(0, 0, 0, 0),))
    with pytest.raises(ValueError):
        create_reference().step((1, 0), order=(0, 0))
