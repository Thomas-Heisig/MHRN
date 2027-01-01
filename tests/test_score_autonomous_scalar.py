"""Synthetic scoring fixtures only; no neuron simulation or full training."""

from copy import deepcopy

import pytest

from scripts.examples.native_logic import score_autonomous_scalar as scorer
from scripts.examples.native_logic.autonomous_protocol import PROTOCOL


def metric(value, coverage=1.0, truth=None):
    return {
        "macroaccuracy": value,
        "truth_accuracy": truth or {k: value for k in ("00", "01", "10", "11")},
        "coverage": coverage,
        "majority": 0.75,
        "random": 0.5,
    }


def metrics(scalar=1.0, control=0.5):
    return {
        (gate, seed, arm): metric(scalar if arm == "scalar" else control)
        for gate in scorer.GATES
        for seed in scorer.SEEDS
        for arm in scorer.ARMS
    }


def test_paired_seed_success_and_holm_family():
    result = scorer.score_complete(metrics())
    assert result["outcome"] == "PASS_ENGINEERING_THRESHOLDS"
    assert len(result["comparisons"]) == 12
    assert all(
        x["paired_seed_count"] == 20 and x["holm_p"] < 0.05 and x["comparison_pass"]
        for x in result["comparisons"].values()
    )


def test_no_support_for_tied_controls_and_worst_row():
    result = scorer.score_complete(metrics(1.0, 1.0))
    assert result["outcome"] == "NO_SUPPORT"
    assert result["comparisons"]["AND:zero"]["ties"] == 20
    assert result["comparisons"]["AND:zero"]["sign_p"] == 1.0
    data = metrics()
    for seed in scorer.SEEDS:
        data["AND", seed, "scalar"] = metric(
            0.925, truth={"00": 0.7, "01": 1.0, "10": 1.0, "11": 1.0}
        )
    result = scorer.score_complete(data)
    assert (
        result["outcome"] == "NO_SUPPORT"
        and not result["gates"]["AND"]["accuracy_coverage_pass"]
    )


def test_nonfinite_or_incomplete_is_rejected():
    data = metrics()
    del data["AND", scorer.SEEDS[0], "yoked"]
    with pytest.raises(scorer.InvalidObservation, match="incomplete paired"):
        scorer.score_complete(data)
    data = metrics()
    data["AND", scorer.SEEDS[0], "scalar"]["coverage"] = float("nan")
    with pytest.raises(scorer.InvalidObservation, match="nonfinite"):
        scorer.score_complete(data)
    obs = {
        "classification": "PROSPECTIVE_NONCANONICAL_ENGINEERING_ONLY",
        "status": "COMPLETE_UNREVIEWED",
        "scientific_evidence": False,
        "validity": False,
        "operator_confirmed_protocol_sha256": "p",
        "policy_source_sha256": "s",
        "source_identity": {"commit": "c", "working_tree_dirty": False},
        "rows": [],
    }
    result = scorer.evaluate(
        obs, PROTOCOL, protocol_sha="p", expected_commit="c", expected_policy_sha="s"
    )
    assert (
        result["outcome"] == "INCONCLUSIVE" and result["scientific_evidence"] is False
    )


def synthetic_holdout(gate, seed, abstain=False):
    rng = scorer._rng(seed + 100000, "holdout-random-baseline")
    rows = []
    for a, b, oa, ob in scorer.expected_stimuli(seed + 100000):
        target = scorer._truth(gate, a, b)
        action = None if abstain else target
        spikes = [[] for _ in range(12)]
        if action is not None:
            spikes[3] = [min(scorer.OUTPUTS[action])]
        rows.append(
            {
                "stimulus": {"a": a, "b": b, "offsets_a": oa, "offsets_b": ob},
                "commitment": {
                    "counts": [int(action == 0), int(action == 1)],
                    "action": action,
                    "spikes": spikes,
                    "exploration": [],
                },
                "correct": action == target,
                "covered": action is not None,
                "majority_correct": target == int(gate == "OR"),
                "random_correct": rng.randrange(2) == target,
            }
        )
    return rows


def test_holdout_recomputes_native_spikes_and_abstention():
    rows = synthetic_holdout("AND", 31001)
    assert scorer._holdout("AND", 31001, rows)["macroaccuracy"] == 1
    abstained = scorer._holdout("AND", 31001, synthetic_holdout("AND", 31001, True))
    assert abstained["macroaccuracy"] == abstained["coverage"] == 0
    altered = deepcopy(rows)
    altered[0]["commitment"]["counts"] = [99, 0]
    with pytest.raises(scorer.InvalidObservation, match="native spike"):
        scorer._holdout("AND", 31001, altered)
    altered = deepcopy(rows)
    altered[0]["correct"] = False
    with pytest.raises(scorer.InvalidObservation, match="declared score"):
        scorer._holdout("AND", 31001, altered)
    with pytest.raises(scorer.InvalidObservation, match="held-out seed"):
        scorer._holdout("AND", 31002, rows)


def test_scoring_rules_bound_to_protocol():
    assert PROTOCOL["scoring"]["unit"] == "independent_paired_seed"
    assert PROTOCOL["scoring"]["macroaccuracy_min"] == 0.9
    changed = deepcopy(PROTOCOL)
    changed["scoring"]["coverage_min"] = 0.01
    result = scorer.evaluate(
        {}, changed, protocol_sha="p", expected_commit="c", expected_policy_sha="s"
    )
    assert result["outcome"] == "INCONCLUSIVE" and "protocol" in result["reason"]


def test_complete_raw_synthetic_campaign_exercises_independent_validation():
    """Synthetic logs only, with constructed traces and weight chains."""
    rows = []
    for gate in scorer.GATES:
        for seed in scorer.SEEDS:
            case_order = []
            for epoch in range(20):
                pairs = list(scorer.TRUTHS)
                scorer._rng(seed, "case-order", epoch).shuffle(pairs)
                case_order.extend(pairs)
            initial_rng = scorer._rng(seed, "initial")
            initial = tuple(initial_rng.uniform(35.0, 65.0) for _ in range(96))
            for arm in scorer.ARMS:
                train = []
                current = initial
                for index, (a, b) in enumerate(case_order):
                    target = scorer._truth(gate, a, b)
                    action = target if arm == "scalar" else None
                    spikes = [[] for _ in range(12)]
                    if action is not None:
                        spikes[4] = [min(scorer.OUTPUTS[action])]
                    rng = scorer._rng(seed, "exploration", index)
                    noise = [rng.uniform(0, 400) for _ in range(6)]
                    commitment = {
                        "counts": [int(action == 0), int(action == 1)],
                        "action": action,
                        "spikes": spikes,
                        "exploration": noise,
                    }
                    observed = float(action is not None)
                    reward = 1.0 if arm in ("scalar", "yoked") else 0.0
                    after = (
                        (current[0] + 0.01, *current[1:])
                        if arm == "scalar"
                        else current
                    )
                    train.append(
                        {
                            "a": a,
                            "b": b,
                            "commitment": commitment,
                            "environment_scalar_after_commit": observed,
                            "applied_scalar": reward,
                            "before": current,
                            "after": after,
                            "reward_updates": int(arm == "scalar"),
                        }
                    )
                    current = after
                import json

                checkpoint = json.dumps(
                    {
                        "schema": scorer.SCHEMA,
                        "seed": seed,
                        "episode": 80,
                        "weights": current,
                    }
                )
                rows.append(
                    {
                        "gate": gate,
                        "seed": seed,
                        "condition": arm,
                        "training": train,
                        "checkpoint": checkpoint,
                        "holdout": synthetic_holdout(gate, seed, arm != "scalar"),
                    }
                )
    observation = {
        "classification": "PROSPECTIVE_NONCANONICAL_ENGINEERING_ONLY",
        "status": "COMPLETE_UNREVIEWED",
        "scientific_evidence": False,
        "validity": False,
        "operator_confirmed_protocol_sha256": "p",
        "policy_source_sha256": "s",
        "source_identity": {"commit": "c", "working_tree_dirty": False},
        "rows": rows,
    }
    outcome = scorer.evaluate(
        observation,
        PROTOCOL,
        protocol_sha="p",
        expected_commit="c",
        expected_policy_sha="s",
    )
    assert outcome["outcome"] == "PASS_ENGINEERING_THRESHOLDS", outcome
    # Mutating a raw training reward makes the whole result inconclusive.
    rows[0]["training"][0]["environment_scalar_after_commit"] = -1.0
    outcome = scorer.evaluate(
        observation,
        PROTOCOL,
        protocol_sha="p",
        expected_commit="c",
        expected_policy_sha="s",
    )
    assert outcome["outcome"] == "INCONCLUSIVE"
