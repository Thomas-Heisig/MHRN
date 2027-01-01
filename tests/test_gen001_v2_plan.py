"""Dry plan construction only: no scientific runner or neuron step called."""

from pathlib import Path

import pytest

from src.core.network import Brain5DConfig
from src.research import gen001_v2_plan as review


def test_exact_review_package_all_twenty_unique_balanced_schedules() -> None:
    package = review.load_exact_review_package(Path("."))
    assert package == review.review_package()
    assert package["status"] == "DRAFT_NOT_PREREGISTERED"
    assert package["execution_authorized"] is False
    assert package["scientific_evidence"] is False
    assert len(package["schedules"]) == 20
    assert len({row["plan_sha256"] for row in package["schedules"]}) == 20
    assert sum(row["class_to_output"] == [0, 1] for row in package["schedules"]) == 10
    for seed in review.SEEDS:
        plan = review.review_plan(seed)
        review.validate_review_plan(plan)
        assert len(plan.partition("train")) == 24
        assert len(plan.partition("validation")) == 6
        assert len(plan.partition("holdout")) == 8
    limits = package["resource_limits"]
    assert limits["total_native_episodes"] == 20 * (30 + 3 * (24 + 30 + 1))
    assert (
        limits["maximum_native_ticks"] == limits["total_native_episodes"] * review.TICKS
    )


def test_frozen_native_config_explicit_and_weight_bounds_consistent() -> None:
    config = review.frozen_config()
    native = Brain5DConfig.from_dict(config)
    assert native.dimensions == (5, 5, 1, 1, 1)
    assert native.simulation.dt_ms == 1.0
    assert native.neuron.model.value == "izhikevich-2003"
    assert not native.neuron.enable_threshold_adaptation
    assert not native.neuron.enable_energy_dynamics
    assert not native.neuron.enable_homeostasis
    assert native.network.weight_max == config["stdp"]["max_weight"] == 1.0
    assert config["learning_experiment"]["initial_weight"] == 0.05
    assert config["reward"]["delay_ticks"] == 0


def test_review_package_tampering_refused(tmp_path: Path) -> None:
    path = tmp_path / review.REVIEW_PATH
    path.parent.mkdir(parents=True)
    path.write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="differs from exact prospective design"):
        review.load_exact_review_package(tmp_path)


def test_explicit_prior_seed_collision_blocks_review(tmp_path: Path) -> None:
    directory = tmp_path / "research/preregistrations"
    directory.mkdir(parents=True)
    (directory / "another.json").write_text('{"seed_strategy":{"seeds":[95101]}}')
    with pytest.raises(ValueError, match="seed collision"):
        review.check_explicit_seed_collisions(tmp_path)
