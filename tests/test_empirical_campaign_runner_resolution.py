"""Engineering-only dispatch checks; never execute a simulator runner."""

import pytest

from scripts.empirical_campaign import runner
from src.research.experiment_suite import run_sustained_stability
from src.research.protocol_registry import OPERATIONAL_RUNNERS
from src.research.stability_followups import run_sustained_stability_v2


def test_sustained_stability_v2_resolves_exact_registered_callable() -> None:
    name = OPERATIONAL_RUNNERS["sustained_activity_stability_v2"]
    assert name == "run_sustained_stability_v2"
    assert runner(name) is run_sustained_stability_v2
    previous = OPERATIONAL_RUNNERS["sustained_activity_stability_v1"]
    assert runner(previous) is run_sustained_stability


def test_every_registered_runner_resolves_without_execution() -> None:
    for name in set(OPERATIONAL_RUNNERS.values()):
        assert callable(runner(name)), name


@pytest.mark.parametrize(
    "name",
    (
        "__dict__",
        "Path",
        "src.research.stability_followups.run_sustained_stability_v2",
        "run_nonexistent_protocol",
    ),
)
def test_unregistered_runner_names_are_rejected(name: str) -> None:
    with pytest.raises(ValueError, match="Registered runner missing"):
        runner(name)
