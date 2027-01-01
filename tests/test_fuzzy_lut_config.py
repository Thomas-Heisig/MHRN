"""Central configuration and switched behavior, technical checks only."""

import json
from pathlib import Path

import pytest

from src.playground.fuzzy_lut_config import (
    FuzzyLUTConfig,
    Q,
    comparison_presets,
    configuration_schema,
)
from src.playground.fuzzy_lut_hierarchy import FuzzyHierarchy


def test_config_roundtrip_and_effective_receipt():
    example = Path("configs/examples/fuzzy_lut_hierarchy.json")
    config = FuzzyLUTConfig.load(example)
    resolved = FuzzyHierarchy.from_config(config).effective_config()
    assert resolved["settings"] == config.settings()
    assert resolved["sha256"] == config.digest()
    assert "maximum_slope_q" in resolved["inactive"]
    assert (
        FuzzyLUTConfig.from_mapping(json.loads(example.read_text())).digest()
        == config.digest()
    )
    with pytest.raises(ValueError):
        FuzzyLUTConfig.from_mapping({"dimensions": 1, "mystery": 5})
    with pytest.raises(ValueError):
        FuzzyLUTConfig.from_mapping({"dimensions": True})
    with pytest.raises(ValueError):
        FuzzyLUTConfig(dimensions=1, formation="GNG")
    with pytest.raises(ValueError):
        FuzzyLUTConfig(
            dimensions=2, extrapolation_mode="local_slope", extrapolation_distance=10
        )


def test_alternative_interpolation_and_extrapolation_are_explicit():
    common = dict(dimensions=1, initial_radius=1024, minimum_radius=100)
    abstain = FuzzyHierarchy.from_config(FuzzyLUTConfig(**common))
    slope = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(
            **common,
            extrapolation_mode="local_slope",
            extrapolation_distance=10000,
        )
    )
    for model in (abstain, slope):
        model.observe_episode(0, ((0,),), (0,))
        model.observe_episode(1, ((32768,),), (30000,))
    assert abstain.recall((40000,)).value is None
    predicted = slope.recall((40000,))
    assert predicted.novel and predicted.extrapolated
    assert 30000 < predicted.value <= Q
    assert len(slope.raw_episodes) == 2  # confirmatory recall is read only
    assert slope.recall((60000,)).value is None


def test_distance_and_center_learning_switches_change_behavior():
    a = FuzzyHierarchy.from_config(FuzzyLUTConfig(dimensions=2, initial_radius=10000))
    b = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(
            dimensions=2,
            initial_radius=10000,
            distance_metric="chebyshev",
        )
    )
    a.observe_episode(0, ((0, 0),))
    b.observe_episode(0, ((0, 0),))
    assert not a.recall((15000, 0)).novel
    assert b.recall((15000, 0)).novel
    e = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(dimensions=1, formation="ema", center_learning_rate=0)
    )
    e.observe_episode(0, ((0,),))
    e.observe_episode(1, ((4000,),))
    assert e.prototypes[0].center == (0,)


def test_coactivation_and_temporal_sequence_are_separate_and_self_form():
    model = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(
            dimensions=1,
            promotion_episodes=2,
            composition_episodes=2,
            sequence_episodes=2,
        )
    )
    for i in range(3):
        model.observe_episode(i, ((0,), (Q,)), ticks=(0, 0))
    assert model.promoted_coactivations == ((0, 1),)
    assert not model.compositions
    for i in range(3, 7):
        model.observe_episode(i, ((0,), (Q,), (0,)))
    assert model.promoted_compositions
    assert model.promoted_sequences
    assert len(model.raw_episodes) == 7


def test_negatives_omission_inhibition_and_credit_configuration():
    c = FuzzyLUTConfig(
        dimensions=1,
        anti_hebbian_enabled=True,
        omission_policy="confirmed_failure",
        credit_decay_episodes=2,
    )
    model = FuzzyHierarchy.from_config(c)
    model.observe_episode(0, ((0,), (Q,)))
    assert (
        model.observe_connection_feedback(
            0, 1, pre_active=True, post_active=False, post_expected=None
        )
        == 0
    )
    assert (
        model.observe_connection_feedback(
            0, 1, pre_active=True, post_active=False, post_expected=False
        )
        < 0
    )
    model.apply_confirmed_omission(0, 100)
    assert model.prototypes[0].credit == -100
    with pytest.raises(ValueError):
        FuzzyHierarchy(1).apply_confirmed_omission(0, 100)
    off = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(dimensions=1, negative_evidence=False, promotion_enabled=False)
    )
    off.observe_episode(0, ((0,),), (0,))
    off.observe_episode(1, ((0,),), (Q,))
    off.observe_episode(2, ((0,),), (0,))
    assert off.prototypes[0].opposition == 0
    assert not off.promoted
    assert off.recall((0,), higher_only=True).novel


def test_schema_covers_every_configuration_and_presets_are_resolved():
    cfg = FuzzyLUTConfig(dimensions=1)
    schema = configuration_schema()
    assert set(schema["properties"]) == set(cfg.settings())
    assert schema["additionalProperties"] is False
    variants = comparison_presets(cfg)
    assert len(variants) == 24
    assert len({variant.digest() for variant in variants.values()}) == len(variants)
    assert variants["bounded_extrapolation"].extrapolation_mode == "local_slope"
    assert variants["no_signed_reward"].inactive_fields()["credit_decay_episodes"]
    for variant in variants.values():
        assert (
            FuzzyLUTConfig.from_mapping(variant.settings()).digest() == variant.digest()
        )


def test_credit_timebase_window_intrinsic_and_no_feedback_are_distinct():
    model = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(
            dimensions=1,
            feedback_source="intrinsic_prediction",
            credit_timebase="logical_ticks",
            credit_decay_episodes=20,
            credit_window=200,
        )
    )
    model.observe_episode(0, ((0,),))
    with pytest.raises(ValueError):
        model.apply_feedback(0, Q, delay_ticks=50)
    model.apply_intrinsic_error(0, 0, Q, delay_ticks=40)
    assert model.prototypes[0].credit == -(Q // 4)
    model.observe_episode(1, ((Q,),))
    model.apply_intrinsic_error(1, Q, 0, delay_ticks=201)
    assert model.prototypes[1].credit == 0


def test_binding_cap_relevance_and_retirement_preserve_raw():
    model = FuzzyHierarchy.from_config(
        FuzzyLUTConfig(
            dimensions=1,
            promotion_episodes=2,
            binding_max_members=2,
            binding_relevance="positive_feedback",
            pruning_policy="tombstone",
            prune_credit_threshold=-10,
        )
    )
    for i in range(3):
        model.observe_episode(i, ((0,), (Q,)), ticks=(0, 0))
    assert not model.promoted_coactivations
    model.apply_feedback(1, Q)
    model.apply_feedback(2, Q)
    assert model.promoted_coactivations == ((0, 1),)
    model.observe_episode(3, ((0,),))
    model.apply_feedback(3, -Q)
    model.observe_episode(4, ((0,),))
    model.apply_feedback(4, -Q)
    model.retire_prototype(0)
    assert 0 in model.prototypes and not model.prototypes[0].active
    assert model.recall((0,)).novel
    assert not model.promoted_coactivations
    assert len(model.raw_episodes) == 5
