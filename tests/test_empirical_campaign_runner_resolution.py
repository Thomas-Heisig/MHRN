"""Engineering-only dispatch checks; never execute a simulator runner."""

import pytest

from scripts.empirical_campaign import make_plan, runner
from src.research.experiment_suite import run_all, run_sustained_stability
from src.research.protocol_registry import OPERATIONAL_RUNNERS
from src.research.stability_followups import run_sustained_stability_v2


def test_sustained_stability_v2_resolves_exact_registered_callable() -> None:
    name = OPERATIONAL_RUNNERS["sustained_activity_stability_v2"]
    assert name == "run_sustained_stability_v2"
    assert runner(name) is run_sustained_stability_v2
    previous = OPERATIONAL_RUNNERS["sustained_activity_stability_v1"]
    assert runner(previous) is run_sustained_stability


def test_foundational_composite_is_the_exact_explicit_runner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The current registry ALSO aliases run_all for science_suite_registered_v1.
    # The independently appended composite must remain resolvable even if a
    # future registry revision retires that alias. Never call the runner here.
    assert OPERATIONAL_RUNNERS["science_suite_registered_v1"] == "run_all"
    for key in tuple(OPERATIONAL_RUNNERS):
        if OPERATIONAL_RUNNERS[key] == "run_all":
            monkeypatch.delitem(OPERATIONAL_RUNNERS, key)
    assert "run_all" not in OPERATIONAL_RUNNERS.values()
    assert runner("run_all") is run_all


def test_actual_campaign_plan_resolves_all_selected_runners_without_execution() -> None:
    # make_plan only validates contracts, inspects callable signatures and hashes
    # source. It does not invoke any selected runner or scientific protocol.
    selections = make_plan()["selections"]
    composite = [
        row for row in selections if row["protocol"] == "foundational_seven_suite"
    ]
    assert len(composite) == 1 and composite[0]["runner"] == "run_all"
    assert runner(composite[0]["runner"]) is run_all
    assert {row["runner"] for row in selections} <= set(
        OPERATIONAL_RUNNERS.values()
    ) | {"run_all"}
    assert all(callable(runner(row["runner"])) for row in selections)


def test_every_registered_runner_resolves_without_execution() -> None:
    for name in set(OPERATIONAL_RUNNERS.values()):
        assert callable(runner(name)), name


@pytest.mark.parametrize(
    "name",
    (
        "__dict__",
        "Path",
        "src.research.stability_followups.run_sustained_stability_v2",
        "src.research.experiment_suite.run_all",
        "run_nonexistent_protocol",
    ),
)
def test_unregistered_runner_names_are_rejected(name: str) -> None:
    with pytest.raises(ValueError, match="Registered runner missing"):
        runner(name)
