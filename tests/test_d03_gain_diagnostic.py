"""Checks for D03 prospective structure and synthetic decision boundaries."""

import json

from src.research import d03_gain_diagnostic as d
from src.research.generalization_episode_v2 import ARMS


def test_calibration_new_seeds_matched_disjoint_schedules() -> None:
    assert len(d.SEEDS) == 12 and not set(d.SEEDS).intersection(range(95101, 95121))
    for seed in d.SEEDS:
        p = d.calibration_plan(seed)
        p.validate()
        assert p == d.calibration_plan(seed)
        for partition, n in (("train", 24), ("validation", 6), ("holdout", 8)):
            rows = p.partition(partition)  # type: ignore[arg-type]
            assert len(rows) == n
            a = sorted(
                (
                    tuple(sorted((x.tick, x.current) for x in e.pulses))
                    for e in rows
                    if e.expected_output == 0
                )
            )
            b = sorted(
                (
                    tuple(sorted((x.tick, x.current) for x in e.pulses))
                    for e in rows
                    if e.expected_output == 1
                )
            )
            assert a == b
    plan = d.protocol()
    assert json.loads(json.dumps(plan)) == plan
    assert plan["primary_gain"] == 256 and plan["evaluation_episodes"] == 1728
    assert plan["total_native_ticks"] == 42240


def test_fixed_gain_mapping_and_measurement_controls() -> None:
    cfg, w = d.scaled_inference((0.05,) * 40, 256)
    assert cfg["network"]["weight_max"] == 512 and w == (12.8,) * 40
    for seed in d.SEEDS:
        p, w = d.measurement_control(seed)
        p.validate()
        for ep in p.partition("validation"):
            assert all(
                w[2 * pulse.channel + ep.expected_output] == 120 for pulse in ep.pulses
            )
        for ep in p.partition("holdout"):
            assert all(
                w[2 * pulse.channel] == w[2 * pulse.channel + 1] == 0
                for pulse in ep.pulses
            )


def test_d03_decision_keeps_control_and_numeric_boundaries() -> None:
    rows = [
        {
            "seed": s,
            "arm": a,
            "gain": g,
            "correct": 0,
            "wrong_output": 0,
            "multiple_outputs": 4 if a == "learning_on" and g == 256 else 0,
            "no_output": 4 if a == "learning_on" and g == 256 else 8,
        }
        for s in d.SEEDS
        for a in ARMS
        for g in d.GAINS
    ]
    got = d.analyze(rows, True)
    assert (
        got["result"] == "SUPPORTS_BOUNDED_TRANSMISSION_LIMIT_HYPOTHESIS"
        and got["learning_claim"] is False
    )
    assert d.analyze(rows, False)["result"] == "INCONCLUSIVE_OR_CONTROL_FAILURE"
    assert got["evidence_promoted"] is False

    # Lower gain activation with no response at 512 must not be misclassified
    # as a wholly negative ladder result, or as the preregistered primary success.
    for row in rows:
        row["multiple_outputs"] = (
            1 if row["arm"] == "learning_on" and row["gain"] == 16 else 0
        )
        row["no_output"] = 8 - row["multiple_outputs"]
    assert d.analyze(rows, True)["result"] == "INCONCLUSIVE_OR_CONTROL_FAILURE"
    for row in rows:
        row["multiple_outputs"] = 0
        row["no_output"] = 8
    assert d.analyze(rows, True)["result"] == "TESTED_RANGE_DID_NOT_RESCUE_ACTIVATION"
