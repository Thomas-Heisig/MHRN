from __future__ import annotations

import pytest

from src.memory.neural_episodic import NeuralEpisode
from src.memory.semantic import SemanticMemory, SemanticMemoryError
from src.memory.compression import (
    CompressionMemoryLedger,
    MemoryCompressionError,
    ReplayArm,
    serialize_raw_record,
    validate_retention_rule,
)


def _episode(episode_id: str, tick: int, spikes: tuple[int, ...]) -> NeuralEpisode:
    return NeuralEpisode(
        run_id="semantic-run",
        episode_id=episode_id,
        tick=tick,
        sensor_id="camera",
        modality="vision",
        spike_ids=spikes,
        frame_payload={"kind": "training"},
        actual_state={"observed": True},
    )


def test_semantic_prototype_extracts_recurrence_across_independent_episodes() -> None:
    memory = SemanticMemory(
        min_episode_support=3,
        prototype_support=2 / 3,
        match_threshold=0.5,
    )
    episodes = (
        _episode("a-1", 1, (1, 2, 3, 8)),
        _episode("a-2", 2, (1, 2, 3, 9)),
        _episode("a-3", 3, (1, 2, 3, 10)),
        _episode("noise", 4, (40, 41, 42)),
    )

    assert memory.consolidate(episodes) == 4

    mature = memory.mature_concepts
    assert len(mature) == 1
    assert mature[0].episode_count == 3
    assert mature[0].prototype_spike_ids == (1, 2, 3)

    matches = memory.query((1, 2, 3, 11), sensor_id="camera", modality="vision")
    assert matches[0].concept.concept_id == mature[0].concept_id
    assert matches[0].prototype_coverage == 1.0
    assert matches[0].score == pytest.approx(6 / 7)


def test_repeating_one_episode_cannot_create_semantic_support() -> None:
    memory = SemanticMemory(min_episode_support=2)
    episode = _episode("same", 1, (1, 2, 3))

    assert memory.consolidate((episode, episode)) == 1
    assert memory.consolidate((episode,)) == 0
    assert memory.mature_concepts == ()
    assert memory.concepts[0].episode_count == 1


def test_unrelated_patterns_do_not_become_false_semantic_concept() -> None:
    memory = SemanticMemory(min_episode_support=2, match_threshold=0.5)
    memory.consolidate(
        (
            _episode("r-1", 1, (1, 2, 3)),
            _episode("r-2", 2, (10, 11, 12)),
            _episode("r-3", 3, (20, 21, 22)),
        )
    )

    assert len(memory.concepts) == 3
    assert memory.mature_concepts == ()
    assert memory.query((1, 2), sensor_id="camera", modality="vision") == ()


def test_semantic_state_roundtrip_preserves_future_generalization() -> None:
    memory = SemanticMemory(min_episode_support=2, prototype_support=0.5)
    memory.consolidate(
        (
            _episode("a-1", 1, (1, 2, 8)),
            _episode("a-2", 2, (1, 2, 9)),
        )
    )
    restored = SemanticMemory.from_state_dict(memory.state_dict())

    assert restored.state_dict() == memory.state_dict()
    assert restored.query(
        (1, 2, 10), sensor_id="camera", modality="vision"
    ) == memory.query((1, 2, 10), sensor_id="camera", modality="vision")


def test_semantic_state_fails_closed_on_tamper() -> None:
    memory = SemanticMemory(min_episode_support=2)
    memory.consolidate((_episode("a-1", 1, (1, 2, 3)),))
    state = memory.state_dict()
    state["max_concepts"] = 999

    with pytest.raises(SemanticMemoryError, match="integrity"):
        SemanticMemory.from_state_dict(state)


def test_compression_ledger_charges_10_percent_exactly() -> None:
    ledger = CompressionMemoryLedger(arm=ReplayArm.SEMANTIC_10, b100=1001)
    assert ledger.b10 == 100
    ledger.set_category("retained_episodic_records", 60, record_count=4)
    ledger.set_category("prototype_accumulators", 40, record_count=2)
    ledger.charge_workspace(99)
    snapshot = ledger.snapshot(task=2)

    assert snapshot.boundary_bytes == 100
    assert snapshot.peak_bytes == 100
    assert snapshot.workspace_peak_bytes == 99
    assert ledger.restore_digest() == ledger.restore_digest()


def test_compression_ledger_rejects_capacity_exceedance() -> None:
    ledger = CompressionMemoryLedger(arm=ReplayArm.RAW_10, b100=999)
    with pytest.raises(MemoryCompressionError, match="capacity exceeded"):
        ledger.set_category("header", 101)


def test_raw_record_serializer_is_little_endian_and_deterministic() -> None:
    first = serialize_raw_record(
        features=(9, 2, 2),
        label=3,
        task_id=1,
        record_index=7,
        provenance_id=b"prov",
        rng_state=b"rng",
    )
    second = serialize_raw_record(
        features=(2, 9),
        label=3,
        task_id=1,
        record_index=7,
        provenance_id=b"prov",
        rng_state=b"rng",
    )
    assert first == second
    assert first.startswith(b"MHRNR1\x01")


def test_compression_retention_rule_requires_complete_seed_pairs() -> None:
    seeds = {seed: 0.6 for seed in range(95001, 95031)}
    result = validate_retention_rule(
        semantic_retention=seeds,
        raw_full_retention=seeds,
        raw_10_retention=seeds,
        random_retention={seed: 0.5 for seed in seeds},
        no_replay_retention={seed: 0.3 for seed in seeds},
    )
    assert result["bootstrap_resamples"] == 20_000
    assert result["bootstrap_seed"] == 20261024
    assert result["decision"] == "retain_semantic_memory"
