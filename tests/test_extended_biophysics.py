"""Reference-mechanism and configuration checks; no scientific run."""

import pytest

from src.playground.extended_biophysics import (
    MODULATORS,
    AstrocyteExtensionConfig,
    AstrocyteExtensionReference,
    DendriteExtensionConfig,
    DendriteExtensionReference,
    LearningApproachConfig,
    ModulatorChannelConfig,
    NeuromodulatorReference,
    PlasticityInteractionConfig,
    PopulationEncodingConfig,
    coordinate_proposals,
    encode_population,
    resolve_extensions,
    surrogate_derivative,
)


def test_astrocyte_threshold_recovery_and_seed():
    c = AstrocyteExtensionConfig(
        enabled=True,
        calcium_threshold=0.1,
        calcium_gain=1,
        gliotransmitter_release_probability=1,
    )
    a, b = AstrocyteExtensionReference(c), AstrocyteExtensionReference(c)
    assert a.tick(0) == 1
    assert b.tick(0) == 1
    assert a.tick(1) == b.tick(1) > 1
    assert a.releases == 1 and a.resource < 1
    assert AstrocyteExtensionReference(AstrocyteExtensionConfig()).tick(1) == 1


def test_independent_modulators_and_dendritic_modes():
    channels = {name: ModulatorChannelConfig() for name in MODULATORS}
    channels["dopamine"] = ModulatorChannelConfig(
        enabled=True, plasticity_gain=1, phasic_burst=1, effect="plasticity"
    )
    a = NeuromodulatorReference(channels)
    assert a.tick({"dopamine": 1}) == {"plasticity_gain": 2, "excitability_gain": 1}
    assert a.levels["serotonin"] == 0
    linear = DendriteExtensionReference(
        DendriteExtensionConfig(enabled=True, mode="linear")
    )
    plateau = DendriteExtensionReference(
        DendriteExtensionConfig(enabled=True, mode="nmda_plateau")
    )
    assert plateau.tick((0.7, 0)) > linear.tick((0.7, 0))
    assert plateau.plateau[0] > 0


def test_interaction_order_reference_and_gradient_shapes():
    deltas = {"stdp": 0.5, "homeostasis": -0.5}
    assert (
        coordinate_proposals(
            0.8, deltas, PlasticityInteractionConfig(mode="sequential")
        )
        == 0.5
    )
    assert (
        coordinate_proposals(
            0.8, deltas, PlasticityInteractionConfig(mode="concurrent")
        )
        == 0.8
    )
    assert (
        coordinate_proposals(
            0.8, deltas, PlasticityInteractionConfig(mode="hierarchical")
        )
        == 1
    )
    assert surrogate_derivative(
        0.3, LearningApproachConfig(surrogate_gradient_type="arctan")
    ) != surrogate_derivative(0.3, LearningApproachConfig())


def test_population_and_strict_extension_config():
    c = PopulationEncodingConfig(population_size=5, population_noise_sigma=0.1)
    assert encode_population(0.5, c, 3) == encode_population(0.5, c, 3)
    assert len(encode_population(0.5, c)) == 5
    config = resolve_extensions(
        {
            "neuromodulators": {"serotonin": {"enabled": True}},
            "exchange": {"export_format": "neuroml"},
        }
    )
    assert config["neuromodulators"]["serotonin"]["enabled"]
    assert config["exchange"]["export_format"] == "neuroml"
    with pytest.raises(ValueError):
        resolve_extensions({"astrocyte": {"ghost": 5}})
