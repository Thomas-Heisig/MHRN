"""Engineering invariant tests only, not experimental evidence."""

import json

import pytest

from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy, Q


def test_novelty_archives_and_recurrence_promotes_without_preseeded_prototypes():
    memory = FuzzyHierarchy(1)
    assert memory.recall((0,)).novel
    for episode in range(3):
        memory.observe_episode(episode, ((1000 + episode,),), (0,))
    assert len(memory.archive) == 3
    assert len(memory.prototypes) == 1
    assert memory.promoted == (0,)
    assert memory.recall((1001,)).value == 0
    assert memory.recall((Q,)).novel
    memory.observe_episode(3, ((Q,),))
    assert memory.promoted == (0,)
    assert len(memory.prototypes) == 2
    assert memory.recall((Q,)).value is None
    assert memory.archive[-1].vector == (Q,)


def test_analog_interpolation_and_unknown_are_distinct_from_zero():
    memory = FuzzyHierarchy(1, initial_radius=12000)
    memory.observe_episode(0, ((10000,),), (0,))
    memory.observe_episode(1, ((27000,),), (Q,))
    recall = memory.recall((18500,))
    assert recall.matched == (0, 1)
    assert 0 < recall.value < Q
    assert memory.recall((Q,)).value is None


def test_all_four_outcomes_and_negative_evidence():
    memory = FuzzyHierarchy(1)
    memory.observe_episode(0, ((1000,),), (0,))
    memory.observe_episode(1, ((1000,),), (0,))
    memory.observe_episode(2, ((1000,),), (Q,))
    memory.observe_episode(3, ((Q,),), (Q,))
    memory.observe_episode(4, ((Q,),), (Q,))
    memory.observe_episode(5, ((Q,),), (0,))
    assert [row.outcome for row in memory.archive] == [
        "unknown_prediction",
        "TN",
        "FN",
        "unknown_prediction",
        "TP",
        "FP",
    ]
    assert memory.prototypes[0].support == 1
    assert memory.prototypes[0].opposition == 1
    assert memory.prototypes[1].support == 1
    assert memory.prototypes[1].opposition == 1


def test_composition_self_forms_and_requires_distinct_episodes():
    memory = FuzzyHierarchy(1, promotion_episodes=2)
    memory.observe_episode(0, ((0,), (0,), (Q,)))
    assert not memory.promoted
    memory.observe_episode(1, ((0,), (Q,)))
    assert memory.promoted == (0, 1)
    assert not memory.promoted_compositions
    memory.observe_episode(2, ((0,), (Q,)))
    assert memory.promoted_compositions == ((0, 1),)
    assert (1, 0) not in memory.compositions


def test_positive_negative_credit_only_touches_eligible_nodes():
    memory = FuzzyHierarchy(1)
    memory.observe_episode(1, ((0,),))
    memory.observe_episode(2, ((Q,),))
    memory.apply_feedback(1, Q)
    assert memory.prototypes[0].credit == Q // 2
    assert memory.prototypes[1].credit == 0
    memory.apply_feedback(2, -Q)
    assert memory.prototypes[1].credit == -Q
    with pytest.raises(ValueError):
        memory.apply_feedback(2, Q)


def test_backpressure_retains_prior_archive_and_is_explicit():
    memory = FuzzyHierarchy(1, max_archive=1)
    memory.observe_episode(0, ((0,),))
    with pytest.raises(BufferError):
        memory.observe_episode(1, ((Q,),))
    assert len(memory.archive) == 1
    assert 1 not in memory.episodes
    assert len(memory.prototypes) == 1


def test_raw_journal_precedes_processing_and_pending_can_recover(tmp_path):
    journal = tmp_path / "raw.jsonl"
    memory = FuzzyHierarchy(1, max_prototypes=1, journal_path=journal)
    assert memory.observe_episode(0, ((0,),)) == (0,)
    assert memory.observe_episode(1, ((Q,),), (Q,)) is None
    assert memory.pending == {1}
    rows = [json.loads(line) for line in journal.read_text().splitlines()]
    assert rows == [
        {
            "episode": 0,
            "targets": [None],
            "vectors": [[0]],
            "ticks": [0],
            "composition_target": None,
        },
        {
            "episode": 1,
            "targets": [Q],
            "vectors": [[Q]],
            "ticks": [0],
            "composition_target": None,
        },
    ]
    assert len(memory.archive) == 1
    memory.max_prototypes = 2
    assert memory.process_pending(1) == (1,)
    assert not memory.pending
    assert len(journal.read_text().splitlines()) == 2
    with pytest.raises(FileExistsError):
        FuzzyHierarchy(1, journal_path=journal)


def test_higher_level_analog_targets_and_configured_composition_fallback():
    model = FuzzyHierarchy(1, promotion_episodes=2, composition_episodes=2)
    for i in range(3):
        model.observe_episode(i, ((0,), (Q,)), (1000, 9000), composition_target=12000)
    assert model.recall_composition((0, 1)).value == 12000
    assert model.recall_composition((1, 0)).value is None
    candidate = FuzzyHierarchy(1, composition_readout="component_sum")
    candidate.observe_episode(0, ((0,), (Q,)), (1000, 9000))
    before = len(candidate.archive)
    result = candidate.recall_composition((1, 0))
    assert result.novel and result.extrapolated and result.value == 10000
    assert len(candidate.archive) == before
