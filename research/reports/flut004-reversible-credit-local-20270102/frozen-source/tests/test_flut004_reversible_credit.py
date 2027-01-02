"""Engineering invariants for opt-in reversible credit policies, not DATA."""

import pytest

from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy, Q


def _memory(policy: str) -> FuzzyHierarchy:
    memory = FuzzyHierarchy(
        1,
        initial_radius=1024,
        minimum_radius=1024,
        promotion_episodes=3,
        binding_relevance=policy,
        credit_timebase="logical_ticks",
        credit_window=200,
        credit_decay_episodes=1000,
    )
    for value in (0, 16000, 32000, 64000):
        for _ in range(3):
            memory.observe_episode(memory.raw_count, ((value,),))
    return memory


def _pair(
    memory: FuzzyHierarchy, pair: tuple[int, int], reward: int | None, delay: int = 1
) -> int:
    episode = memory.raw_count
    memory.observe_episode(episode, tuple((x,) for x in pair))
    if reward is not None:
        memory.apply_feedback(episode, reward, delay_ticks=delay)
    return episode


def test_flut004_hysteresis_reversal_preserves_unrelated_and_raw():
    m = _memory("signed_count_hysteresis")
    a = (0, 16000)
    b = (32000, 64000)
    for _ in range(3):
        _pair(m, a, Q)
        _pair(m, b, Q)
    assert set(m.promoted_compositions) == {(0, 1), (2, 3)}
    node = m.compositions[(0, 1)]
    other = m.compositions[(2, 3)]
    original_other_credit = other.credit
    _pair(m, a, -Q)
    assert (0, 1) in m.promoted_compositions
    _pair(m, a, None)
    expired = _pair(m, a, -Q, 201)
    assert expired not in node.negative_episodes and (0, 1) in m.promoted_compositions
    _pair(m, a, -Q)
    assert (0, 1) in m.promoted_compositions
    last = _pair(m, a, -Q)
    assert set(m.promoted_compositions) == {(2, 3)}
    assert (
        node.positive_episodes
        and len(node.negative_episodes) == 3
        and other.credit == original_other_credit
    )
    assert (
        len(m.raw_episodes) == 23
        and m.raw_count == 34
        and set(m.prototypes)
        == {
            0,
            1,
            2,
            3,
        }
    )
    with pytest.raises(ValueError):
        m.apply_feedback(last, -Q, delay_ticks=1)
    assert len(node.negative_episodes) == 3
    for _ in range(2):
        _pair(m, a, Q)
    assert (0, 1) not in m.promoted_compositions
    _pair(m, a, Q)
    assert (0, 1) in m.promoted_compositions


def test_flut004_signed_credit_gate_and_historical_behavior_distinct():
    h = _memory("positive_feedback")
    g = _memory("signed_credit_gate")
    for m in (h, g):
        for _ in range(3):
            _pair(m, (0, 16000), Q)
        assert (0, 1) in m.promoted_compositions
        _pair(m, (0, 16000), -Q)
    assert (0, 1) in h.promoted_compositions and (0, 1) not in g.promoted_compositions
    assert not h.compositions[(0, 1)].negative_episodes
    assert len(g.compositions[(0, 1)].negative_episodes) == 1


def test_flut004_reward_policies_require_feedback():
    for policy in ("signed_credit_gate", "signed_count_hysteresis"):
        with pytest.raises(ValueError):
            FuzzyHierarchy(1, binding_relevance=policy, feedback_source="none")
        with pytest.raises(ValueError):
            FuzzyHierarchy(1, binding_relevance=policy, signed_reward_enabled=False)
