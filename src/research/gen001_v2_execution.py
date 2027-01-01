"""Protected GEN001-V2 local execution bridge and independent data-only reducer.

This is not a registered runner. A local operator must review the exact plan,
verify current source/gates, and issue one-use authority outside Git first. The
statistical helpers do not execute any network and never promote evidence.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import fields
from fractions import Fraction
from math import comb
from pathlib import Path
from typing import Any, cast

from src.core.spatial_index import pack_coords
from src.research import gen001_v2_plan as review
from src.research.gen001_v2_authority import verify_consumed_authorization
from src.research.generalization_episode_v2 import (
    ARMS,
    HOLDOUT_SCALES,
    Arm,
    ArmObservations,
    Episode,
    EpisodeObservation,
    EpisodePlan,
    Partition,
    TickObservation,
    _config,  # pyright: ignore[reportPrivateUsage]
    _evaluate_seed_core,  # pyright: ignore[reportPrivateUsage]
    _require_fixture_scope,  # pyright: ignore[reportPrivateUsage]
    reduce_observed_seed,
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _object(value: object, keys: set[str]) -> dict[str, Any]:
    _require(isinstance(value, dict), "expected raw object")
    raw = cast(dict[str, Any], value)
    _require(set(raw) == keys, "unexpected/missing raw fields")
    return raw


def _list(value: object) -> list[object]:
    _require(isinstance(value, list), "expected raw array")
    return cast(list[object], value)


def _int(value: object) -> int:
    _require(type(value) is int, "expected integer")
    return cast(int, value)


def _float(value: object) -> float:
    _require(type(value) in (float, int), "expected numeric value")
    number = float(cast(float | int, value))
    _require(math.isfinite(number), "non-finite raw number")
    return number


def _text(value: object) -> str:
    _require(isinstance(value, str), "expected text value")
    return cast(str, value)


def _bool(value: object) -> bool:
    _require(type(value) is bool, "expected boolean")
    return cast(bool, value)


def _pulse_pair(value: object) -> tuple[int, float]:
    items = _list(value)
    _require(len(items) == 2, "invalid event pair")
    return _int(items[0]), _float(items[1])


def _optional_pair(value: object) -> tuple[int, float] | None:
    return None if value is None else _pulse_pair(value)


def _observation(value: object) -> EpisodeObservation:
    raw = _object(value, {field.name for field in fields(EpisodeObservation)})
    trace: list[TickObservation] = []
    for item in _list(raw["trace"]):
        row = _object(item, {field.name for field in fields(TickObservation)})
        trace.append(
            TickObservation(
                _int(row["tick"]),
                tuple(_pulse_pair(p) for p in _list(row["delivered_inputs"])),
                _optional_pair(row["delivered_teacher"]),
                tuple(_int(p) for p in _list(row["observed_spikes"])),
                tuple(_int(p) for p in _list(row["observed_outputs"])),
                tuple(_float(p) for p in _list(row["target_voltages"])),
            )
        )
    partition = _text(raw["partition"])
    _require(partition in ("train", "validation", "holdout"), "unknown partition")
    return EpisodeObservation(
        episode_id=_text(raw["episode_id"]),
        partition=cast(Partition, partition),
        expected_output=_int(raw["expected_output"]),
        scale=_float(raw["scale"]),
        cue_sha256=_text(raw["cue_sha256"]),
        config_sha256=_text(raw["config_sha256"]),
        input_node_ids=tuple(_int(p) for p in _list(raw["input_node_ids"])),
        output_node_ids=tuple(_int(p) for p in _list(raw["output_node_ids"])),
        state_before_sha256=_text(raw["state_before_sha256"]),
        state_after_sha256=_text(raw["state_after_sha256"]),
        weights_before=tuple(_float(p) for p in _list(raw["weights_before"])),
        weights_after=tuple(_float(p) for p in _list(raw["weights_after"])),
        weights_before_sha256=_text(raw["weights_before_sha256"]),
        weights_after_sha256=_text(raw["weights_after_sha256"]),
        trace=tuple(trace),
        trace_sha256=_text(raw["trace_sha256"]),
        outcome=_text(raw["outcome"]),
        reward_submitted=_bool(raw["reward_submitted"]),
        reward_submission=_optional_pair(raw["reward_submission"]),
        rewards_received=_int(raw["rewards_received"]),
        reward_weight_updates=_int(raw["reward_weight_updates"]),
    )


def _identity(
    record: EpisodeObservation,
    config: Mapping[str, Any],
    plan: EpisodePlan,
    arm: Arm | None,
) -> None:
    import itertools

    actual_cfg = _config(config, plan.seed, arm)
    expected = hashlib.sha256(review.canonical_json(actual_cfg)).hexdigest()
    _require(
        record.config_sha256 == expected, "recorded effective configuration mismatch"
    )
    dims = cast(Sequence[int], config["dimensions"])
    positions = tuple(
        itertools.islice(
            itertools.product(*(range(n) for n in dims)), plan.channels + 2
        )
    )
    nodes = tuple(
        pack_coords(*cast(tuple[int, int, int, int, int], coord)) for coord in positions
    )
    _require(
        record.input_node_ids == nodes[: plan.channels]
        and record.output_node_ids == nodes[plan.channels :],
        "unexpected native topology mapping",
    )
    weight_bounds = cast(Mapping[str, Any], config["network"])
    low, high = float(weight_bounds["weight_min"]), float(weight_bounds["weight_max"])
    _require(
        len(record.weights_before) == len(record.weights_after) == plan.channels * 2
        and all(
            low <= w <= high for w in (*record.weights_before, *record.weights_after)
        ),
        "weight vector outside frozen bounds",
    )
    for row in record.trace:
        _require(set(row.observed_spikes) <= set(nodes), "unknown native spike node")
        _require(len(row.target_voltages) == 2, "output voltage count mismatch")


def _events_to_arms(
    plan: EpisodePlan, config: Mapping[str, Any], events: Sequence[dict[str, Any]]
) -> dict[Arm, ArmObservations]:
    """Strictly ordered raw receipts; reject any missing, extra or invalid event."""
    parts: tuple[Partition, ...] = ("validation", "holdout")
    test_set = tuple(
        (ep, scale)
        for part in parts
        for ep in plan.partition(part)
        for scale in (HOLDOUT_SCALES if part == "holdout" else (1.0,))
    )
    train = plan.partition("train")
    expected_events = len(test_set) + len(ARMS) * (len(train) + len(test_set) + 1)
    _require(len(events) == expected_events, "incomplete or excess seed event log")
    iterator = iter(events)

    def read(
        role: str, arm: Arm | None, episode: Episode, scale: float = 1.0
    ) -> EpisodeObservation:
        # Canonical roundtrip normalizes the in-memory tuples emitted by the
        # worker to the same JSON arrays that independent file readback sees.
        event = _object(
            json.loads(review.canonical_json(next(iterator))),
            {"role", "arm", "observation"},
        )
        _require(
            event["role"] == role and event["arm"] == arm,
            "raw event order or arm mismatch",
        )
        result = _observation(event["observation"])
        _require(
            (result.episode_id, result.expected_output, result.scale)
            == (episode.episode_id, episode.expected_output, scale),
            "raw episode mismatch",
        )
        _identity(result, config, plan, arm if role == "training" else None)
        return result

    baseline = tuple(read("baseline", None, ep, scale) for ep, scale in test_set)
    initial = float(
        cast(Mapping[str, Any], config["learning_experiment"])["initial_weight"]
    )
    initial_weights = (initial,) * (plan.channels * 2)
    _require(
        all(r.weights_before == initial_weights for r in baseline),
        "baseline initial weights mismatch",
    )
    arms: dict[Arm, ArmObservations] = {}
    for arm in ARMS:
        training = tuple(read("training", arm, ep) for ep in train)
        evaluated = tuple(read("evaluated", arm, ep, scale) for ep, scale in test_set)
        diagnostic = read("diagnostic", arm, train[0])
        arms[arm] = ArmObservations(
            arm, training, baseline, evaluated, diagnostic, training[-1].weights_after
        )
    return arms


def _seed_report(
    plan: EpisodePlan, arms: Mapping[Arm, ArmObservations]
) -> dict[str, Any]:
    decision = reduce_observed_seed(plan, arms)
    _, output_map = review.role_mapping(plan.seed)
    counts: list[dict[str, Any]] = []
    for scale in HOLDOUT_SCALES:
        row: dict[str, Any] = {"scale": scale, "arms": {}}
        for arm in ARMS:
            record = arms[arm]
            before = tuple(
                r
                for r in record.baseline
                if r.partition == "holdout" and r.scale == scale
            )
            after = tuple(
                r
                for r in record.evaluated
                if r.partition == "holdout" and r.scale == scale
            )
            _require(len(before) == len(after) == 8, "wrong heldout count")
            family_counts = [
                sum(r.correct for r in after if r.expected_output == output_map[family])
                for family in (0, 1)
            ]
            _require(
                all(
                    sum(r.expected_output == output_map[family] for r in after) == 4
                    for family in (0, 1)
                ),
                "unbalanced heldout family",
            )
            row["arms"][arm] = {
                "baseline_correct": sum(r.correct for r in before),
                "correct": sum(r.correct for r in after),
                "family_correct": family_counts,
            }
        counts.append(row)
    return {
        "seed": plan.seed,
        "plan_sha256": plan.manifest_sha256(),
        "status": "valid",
        "holdout_counts": counts,
        "native_weight_change": decision["native_weight_change"],
        "diagnostic_correct": decision["diagnostic_correct"],
        "paired_holdout_relative_improvement": decision[
            "paired_holdout_relative_improvement"
        ],
        "validation_correct": {
            arm: sum(
                r.correct for r in arms[arm].evaluated if r.partition == "validation"
            )
            for arm in ARMS
        },
        "scientific_evidence": False,
    }


def reduce_seed_events(seed: int, events: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Independent exact planned-seed reduction from actual raw event content."""
    plan = review.review_plan(seed)
    arms = _events_to_arms(plan, review.frozen_config(), events)
    return _seed_report(plan, arms)


def reduce_engineering_fixture_events(
    config: Mapping[str, Any], plan: EpisodePlan, events: Sequence[dict[str, Any]]
) -> dict[str, Any]:
    """Raw replay fixture only, cannot substitute a scientific seed design."""
    _require_fixture_scope(plan)
    return reduce_observed_seed(plan, _events_to_arms(plan, config, events))


def evaluate_authorized_seed(
    root: Path,
    experiment_id: str,
    authorization: dict[str, Any],
    seed: int,
    emit: Callable[[dict[str, Any]], None],
) -> dict[str, Any]:
    """Only a consumed local owner permit can reach the private native evaluator."""
    verify_consumed_authorization(root, experiment_id, authorization)
    review.load_exact_review_package(root)
    plan = review.review_plan(seed)
    _require(seed in review.SEEDS, "seed not frozen")
    # The protected worker emits every episode immediately; an error preserves
    # actual available prefix, aborts the seed/campaign, and never retries.
    observations, _decision = _evaluate_seed_core(review.frozen_config(), plan, emit)
    return _seed_report(plan, observations)


def exact_sign_flip(differences: Sequence[int]) -> Fraction:
    """Exact one-sided conditional sign-flip tail, tally integer differences."""
    _require(
        bool(differences)
        and len(differences) <= 20
        and all(type(d) is int and -8 <= d <= 8 for d in differences),
        "invalid paired difference budget",
    )
    distribution: Counter[int] = Counter({0: 1})
    for d in differences:
        updated: Counter[int] = Counter()
        for total, count in distribution.items():
            updated[total + d] += count
            updated[total - d] += count
        distribution = updated
    threshold = sum(differences)
    return Fraction(
        sum(count for total, count in distribution.items() if total >= threshold),
        2 ** len(differences),
    )


def exact_threshold_win(differences: Sequence[int]) -> Fraction:
    """Exact Binomial(n,.5) upper tail for ≥1 extra correct cue; ties fail."""
    _require(
        bool(differences)
        and len(differences) <= 20
        and all(type(d) is int and -8 <= d <= 8 for d in differences),
        "invalid paired difference budget",
    )
    wins = sum(d >= 1 for d in differences)
    n = len(differences)
    return Fraction(sum(comb(n, k) for k in range(wins, n + 1)), 2**n)


def holm_adjust(values: Sequence[Fraction]) -> tuple[Fraction, ...]:
    _require(
        bool(values) and all(0 <= v <= 1 for v in values), "invalid p-value family"
    )
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    result = [Fraction(0)] * len(values)
    previous = Fraction(0)
    for rank, i in enumerate(order):
        previous = min(Fraction(1), max(previous, (len(values) - rank) * values[i]))
        result[i] = previous
    return tuple(result)


def _fraction(value: Fraction) -> dict[str, int | float]:
    return {
        "numerator": value.numerator,
        "denominator": value.denominator,
        "decimal": float(value),
    }


def _validate_report(seed: int, report: Mapping[str, Any]) -> None:
    _require(
        report.get("seed") == seed
        and report.get("status") == "valid"
        and report.get("scientific_evidence") is False,
        "invalid seed report identity/authority",
    )
    _require(
        report.get("plan_sha256") == review.review_plan(seed).manifest_sha256(),
        "seed report plan mismatch",
    )
    _require(
        type(report.get("native_weight_change")) is bool,
        "missing actual weight change indicator",
    )
    rows = _list(report["holdout_counts"])
    _require(len(rows) == 3, "incorrect scale count")
    for row_raw, scale in zip(rows, HOLDOUT_SCALES, strict=True):
        row = _object(row_raw, {"scale", "arms"})
        _require(_float(row["scale"]) == scale, "scale order mismatch")
        arm_rows = _object(row["arms"], set(ARMS))
        common_baseline: int | None = None
        for arm in ARMS:
            values = _object(
                arm_rows[arm], {"baseline_correct", "correct", "family_correct"}
            )
            before, after = _int(values["baseline_correct"]), _int(values["correct"])
            families = [_int(x) for x in _list(values["family_correct"])]
            _require(
                0 <= before <= 8
                and 0 <= after <= 8
                and len(families) == 2
                and all(0 <= x <= 4 for x in families)
                and sum(families) == after,
                "invalid or unbalanced seed scores",
            )
            if common_baseline is None:
                common_baseline = before
            _require(before == common_baseline, "unmatched pretraining baseline")


def aggregate_seed_reports(
    reports: Mapping[int, dict[str, Any]], invalid: Mapping[int, str]
) -> dict[str, Any]:
    """A complete fixed cohort only; incomplete valid subset is descriptive."""
    _require(
        set(reports).isdisjoint(invalid)
        and (set(reports) | set(invalid)) <= set(review.SEEDS),
        "invalid/missing cohort identity",
    )
    for seed, report in reports.items():
        _validate_report(seed, report)
    valid = tuple(seed for seed in review.SEEDS if seed in reports)
    complete = valid == review.SEEDS and not invalid
    output: dict[str, Any] = {
        "protocol": review.PROTOCOL,
        "valid_seeds": list(valid),
        "invalid_seeds": {str(k): v for k, v in invalid.items()},
        "not_run_seeds": [
            s for s in review.SEEDS if s not in reports and s not in invalid
        ],
        "valid_seed_count": len(valid),
        "declared_seed_count": len(review.SEEDS),
        "cohort_complete": complete,
        "scientific_evidence": False,
        "confirmatory_inference": False,
        "descriptive_benchmark_met": None,
        "sensitivity": None,
        "inference_limit": "Fixed deterministic schedules and mechanistically different arms do not establish randomized sampling or pair-label exchangeability. Exact conditional sensitivity only; no significance, independent replication or EVID claim.",
    }
    if not valid:
        output["descriptive"] = []
        return output
    descriptive: list[dict[str, Any]] = []
    comparisons: list[dict[str, Any]] = []
    sign_values: list[Fraction] = []
    win_values: list[Fraction] = []
    benchmark = any(reports[s]["native_weight_change"] for s in valid)
    for index, scale in enumerate(HOLDOUT_SCALES):
        rows = [reports[s]["holdout_counts"][index]["arms"] for s in valid]
        baseline_count = sum(row["learning_on"]["baseline_correct"] for row in rows)
        counts = {arm: sum(row[arm]["correct"] for row in rows) for arm in ARMS}
        family_counts = [
            sum(row["learning_on"]["family_correct"][f] for row in rows) for f in (0, 1)
        ]
        baseline = baseline_count / (8 * len(rows))
        means = {arm: count / (8 * len(rows)) for arm, count in counts.items()}
        families = [count / (4 * len(rows)) for count in family_counts]
        gain = (counts["learning_on"] - baseline_count) / (8 * len(rows))
        description: dict[str, Any] = {
            "scale": scale,
            "valid_n": len(rows),
            "baseline_accuracy": baseline,
            "accuracy": means,
            "treatment_family_accuracy": families,
            "treatment_gain": gain,
            "paired_contrasts": {},
        }
        benchmark = (
            benchmark
            and counts["learning_on"] >= 6 * len(rows)
            and min(family_counts) >= 3 * len(rows)
            and counts["learning_on"] - baseline_count >= len(rows)
        )
        for control in ("learning_off", "sham_replay"):
            differences = [
                row["learning_on"]["correct"] - row[control]["correct"] for row in rows
            ]
            mean = sum(differences) / (8 * len(rows))
            wins = sum(d >= 1 for d in differences)
            description["paired_contrasts"][control] = {
                "mean_accuracy_difference": mean,
                "threshold_wins": wins,
                "integer_correct_differences_by_seed": dict(
                    zip((str(s) for s in valid), differences, strict=True)
                ),
            }
            benchmark = benchmark and sum(differences) >= len(rows)
            if complete:
                sign_values.append(exact_sign_flip(differences))
                win_values.append(exact_threshold_win(differences))
                comparisons.append(
                    {"scale": scale, "control": control, "threshold_wins": wins}
                )
        descriptive.append(description)
    output["descriptive"] = descriptive
    output["native_weight_change_seed_count"] = sum(
        bool(reports[s]["native_weight_change"]) for s in valid
    )
    if complete:
        output["descriptive_benchmark_met"] = bool(benchmark)
        sign_adjusted, win_adjusted = holm_adjust(sign_values), holm_adjust(win_values)
        for i, row in enumerate(comparisons):
            row.update(
                {
                    "sign_flip_conditional_p": _fraction(sign_values[i]),
                    "sign_flip_holm": _fraction(sign_adjusted[i]),
                    "threshold_win_conditional_p": _fraction(win_values[i]),
                    "threshold_win_holm": _fraction(win_adjusted[i]),
                }
            )
        output["sensitivity"] = {
            "conditional_only": True,
            "comparisons": comparisons,
            "family_size_each_method": 6,
            "alpha_display": 0.05,
            "confirmatory_claim": False,
        }
    return output
