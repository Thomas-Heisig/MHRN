"""Independent read-only scorer of the prospective native scalar-policy observation.

No simulator, learner or decoder imports. No scoring output can promote EVID.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean
from typing import Any

from scripts.examples.native_logic.autonomous_protocol import PROTOCOL, SCORING

GATES = ("AND", "OR")
ARMS = ("scalar", "learning-off", "zero", "sham", "yoked")
CONTROLS = ("learning-off", "zero", "sham", "yoked", "majority", "random")
SEEDS = tuple(range(31001, 31021))
TRUTHS = tuple(product((0, 1), repeat=2))
OUTPUTS = ({1, 65537, 131073}, {257, 65793, 131329})
NEURONS = {
    0,
    65536,
    131072,
    196608,
    256,
    65792,
    131328,
    196864,
    512,
    66048,
    131584,
    197120,
    768,
    66304,
    131840,
    197376,
    *OUTPUTS[0],
    *OUTPUTS[1],
}
SCHEMA = "native-autonomous-scalar-v1"


class InvalidObservation(ValueError):
    """Missing/invalid data never yields a successful evaluation."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InvalidObservation(message)


def _rng(seed: int, stream: str, step: int = 0) -> Random:
    # Independently reproduce a frozen byte-level random stream, not the policy.
    return Random(
        int.from_bytes(
            sha256(f"{SCHEMA}:{seed}:{stream}:{step}".encode()).digest(), "big"
        )
    )


def _truth(gate: str, a: int, b: int) -> int:
    return int(bool(a and b) if gate == "AND" else bool(a or b))


def expected_stimuli(
    test_seed: int,
) -> list[tuple[int, int, tuple[int | None, ...], tuple[int | None, ...]]]:
    rng = Random(test_seed)

    def offsets() -> tuple[int | None, ...]:
        dropped = rng.randrange(4) if rng.random() < 0.5 else -1
        return tuple(None if i == dropped else rng.randrange(3) for i in range(4))

    result = []
    for a, b in TRUTHS:
        for _ in range(12):
            result.append((a, b, offsets(), offsets()))
    rng.shuffle(result)
    return result


def _weights(value: Any) -> tuple[float, ...]:
    require(
        isinstance(value, (tuple, list)) and len(value) == 96, "invalid weight shape"
    )
    require(
        all(
            type(v) in (float, int) and math.isfinite(v) and 0 <= v <= 200
            for v in value
        ),
        "nonfinite or unbounded weight",
    )
    return tuple(value)


def _action(commitment: Any, *, exploring: bool) -> int | None:
    require(isinstance(commitment, dict), "missing commitment")
    spikes = commitment.get("spikes")
    require(
        isinstance(spikes, (tuple, list)) and len(spikes) == 12, "invalid tick trace"
    )
    count = [0, 0]
    for tick in spikes:
        require(
            isinstance(tick, (tuple, list))
            and all(type(n) is int and n in NEURONS for n in tick),
            "unknown neuron",
        )
        require(len(tick) == len(set(tick)), "duplicate spike in native tick")
        for bit, group in enumerate(OUTPUTS):
            count[bit] += len(group.intersection(tick))
    supplied = commitment.get("counts")
    require(
        isinstance(supplied, (tuple, list))
        and all(type(x) is int for x in supplied)
        and list(supplied) == count,
        "native spike count mismatch",
    )
    decision = None if count[0] == count[1] else int(count[1] > count[0])
    action = commitment.get("action")
    require(
        "action" in commitment
        and (action is None or type(action) is int)
        and action == decision,
        "commitment does not match native spikes",
    )
    exploration = commitment.get("exploration")
    require(
        isinstance(exploration, (tuple, list))
        and len(exploration) == (6 if exploring else 0),
        "invalid exploration mode",
    )
    require(
        all(
            type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 400
            for v in exploration
        ),
        "nonfinite exploration",
    )
    return decision


def _training(
    gate: str, seed: int, arm: str, rows: Any, checkpoint: Any
) -> tuple[float, ...]:
    require(isinstance(rows, list) and len(rows) == 80, "incomplete training")
    initial_rng = _rng(seed, "initial")
    previous = tuple(initial_rng.uniform(35.0, 65.0) for _ in range(96))
    schedule = []
    for epoch in range(20):
        pairs = list(TRUTHS)
        _rng(seed, "case-order", epoch).shuffle(pairs)
        schedule.extend(pairs)
    observed = []
    applied = []
    for index, (row, (a, b)) in enumerate(zip(rows, schedule, strict=True)):
        require(
            isinstance(row, dict) and (row.get("a"), row.get("b")) == (a, b),
            "training case order mismatch",
        )
        action = _action(row.get("commitment"), exploring=True)
        rng = _rng(seed, "exploration", index)
        require(
            tuple(row["commitment"]["exploration"])
            == tuple(rng.uniform(0.0, 400.0) for _ in range(6)),
            "unmatched exploration stream",
        )
        scalar = (
            0.0 if action is None else (1.0 if action == _truth(gate, a, b) else -1.0)
        )
        observed.append(scalar)
        supplied = row.get("environment_scalar_after_commit")
        reward = row.get("applied_scalar")
        require(
            type(supplied) in (float, int)
            and supplied == scalar
            and type(reward) in (float, int)
            and reward in (-1.0, 0.0, 1.0),
            "invalid recorded scalar",
        )
        if arm != "yoked":
            require(
                reward == (0.0 if arm == "zero" else scalar), "wrong control reward"
            )
        applied.append(float(reward))
        before, after = _weights(row.get("before")), _weights(row.get("after"))
        require(before == previous, "checkpoint chain mismatch")
        updates = row.get("reward_updates")
        require(
            type(updates) is int
            and 0 <= updates <= 96
            and updates == sum(a != b for a, b in zip(before, after, strict=True)),
            "invalid reward updates",
        )
        if arm in ("learning-off", "zero", "sham"):
            require(
                before == after and updates == 0,
                "negative control altered native weights",
            )
        previous = after
    try:
        final = json.loads(checkpoint)
    except (ValueError, TypeError) as exc:
        raise InvalidObservation("invalid checkpoint JSON") from exc
    require(
        isinstance(final, dict)
        and set(final) == {"schema", "seed", "episode", "weights"}
        and final["schema"] == SCHEMA
        and final["seed"] == seed
        and final["episode"] == 80
        and _weights(final["weights"]) == previous,
        "final checkpoint mismatch",
    )
    return tuple(applied if arm == "yoked" else observed)


def _holdout(gate: str, seed: int, rows: Any) -> dict[str, Any]:
    require(isinstance(rows, list) and len(rows) == 48, "incomplete holdout")
    test_seed = seed + 100000
    expected = expected_stimuli(test_seed)
    random_rng = _rng(test_seed, "holdout-random-baseline")
    hits: Counter[tuple[int, int]] = Counter()
    covered = 0
    random_hits = 0
    majority_hits = 0
    for row, (a, b, oa, ob) in zip(rows, expected, strict=True):
        require(
            isinstance(row, dict) and isinstance(row.get("stimulus"), dict),
            "missing stimulus",
        )
        s = row["stimulus"]
        require(
            type(s.get("a")) is int
            and type(s.get("b")) is int
            and (s["a"], s["b"]) == (a, b)
            and tuple(s.get("offsets_a", ())) == oa
            and tuple(s.get("offsets_b", ())) == ob,
            "held-out seed/stimulus mismatch",
        )
        action = _action(row.get("commitment"), exploring=False)
        target = _truth(gate, a, b)
        correct = action == target
        is_covered = action is not None
        majority = target == int(gate == "OR")
        random_hit = random_rng.randrange(2) == target
        require(
            row.get("correct") is correct
            and row.get("covered") is is_covered
            and row.get("majority_correct") is majority
            and row.get("random_correct") is random_hit,
            "untrusted declared score mismatch",
        )
        hits[a, b] += int(correct)
        covered += int(is_covered)
        majority_hits += int(majority)
        random_hits += int(random_hit)
    return {
        "macroaccuracy": sum(hits.values()) / 48,
        "truth_accuracy": {f"{a}{b}": hits[a, b] / 12 for a, b in TRUTHS},
        "coverage": covered / 48,
        "majority": majority_hits / 48,
        "random": random_hits / 48,
    }


def _sign_test(deltas: list[float]) -> float:
    positive = sum(d > 0 for d in deltas)
    negative = sum(d < 0 for d in deltas)
    n = positive + negative
    if n == 0:
        return 1.0
    return float(sum(math.comb(n, k) for k in range(positive, n + 1)) / 2**n)


def _paired_ci(deltas: list[float], name: str) -> tuple[float, float]:
    rng = Random(int.from_bytes(sha256(f"243726:{name}".encode()).digest(), "big"))
    n = len(deltas)
    vals = sorted(
        sum(deltas[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000)
    )
    return vals[249], vals[9749]  # 2.5/97.5% nearest lower fixed order statistic


def _holm(values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(values, key=lambda name: (values[name], name))
    adjusted = {}
    running = 0.0
    for i, name in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - i) * values[name]))
        adjusted[name] = running
    return adjusted


def score_complete(
    seed_metrics: dict[tuple[str, int, str], dict[str, Any]],
) -> dict[str, Any]:
    require(
        set(seed_metrics) == {(g, s, a) for g in GATES for s in SEEDS for a in ARMS},
        "incomplete paired seeds/arms",
    )
    for metric in seed_metrics.values():
        require(
            set(metric)
            == {"macroaccuracy", "truth_accuracy", "coverage", "majority", "random"},
            "invalid metric keys",
        )
        truths = metric["truth_accuracy"]
        require(
            isinstance(truths, dict) and set(truths) == {"00", "01", "10", "11"},
            "incomplete truth row",
        )
        numeric = [
            metric[k] for k in ("macroaccuracy", "coverage", "majority", "random")
        ] + list(truths.values())
        require(
            all(
                type(v) in (float, int) and math.isfinite(v) and 0 <= v <= 1
                for v in numeric
            ),
            "nonfinite or unbounded metric",
        )
        require(
            math.isclose(
                metric["macroaccuracy"], mean(truths.values()), abs_tol=1e-12, rel_tol=0
            ),
            "macroaccuracy does not match truth rows",
        )
    gates = {}
    tests = {}
    for gate in GATES:
        valid = [seed_metrics[gate, s, "scalar"] for s in SEEDS]
        macro = mean(v["macroaccuracy"] for v in valid)
        truths = {
            k: mean(v["truth_accuracy"][k] for v in valid)
            for k in ("00", "01", "10", "11")
        }
        coverage = mean(v["coverage"] for v in valid)
        gates[gate] = {
            "macroaccuracy": macro,
            "truth_accuracy": truths,
            "coverage": coverage,
            "accuracy_coverage_pass": macro >= 0.9
            and min(truths.values()) >= 0.8
            and coverage >= 0.9,
        }
        for comparator in CONTROLS:
            baseline = (
                [v[comparator] for v in valid]
                if comparator in ("majority", "random")
                else [seed_metrics[gate, s, comparator]["macroaccuracy"] for s in SEEDS]
            )
            delta = [
                a["macroaccuracy"] - b for a, b in zip(valid, baseline, strict=True)
            ]
            name = f"{gate}:{comparator}"
            tests[name] = {
                "paired_seed_count": len(delta),
                "positive_pairs": sum(d > 0 for d in delta),
                "negative_pairs": sum(d < 0 for d in delta),
                "ties": sum(d == 0 for d in delta),
                "mean_delta": mean(delta),
                "paired_bootstrap_ci95": _paired_ci(delta, name),
                "sign_p": _sign_test(delta),
            }
    require(len(tests) == 12, "unexpected comparison family")
    adjusted = _holm({name: v["sign_p"] for name, v in tests.items()})
    for name, value in tests.items():
        value["holm_p"] = adjusted[name]
        value["comparison_pass"] = (
            adjusted[name] <= 0.05
            and value["mean_delta"] > 0
            and value["paired_bootstrap_ci95"][0] > 0
        )
    passed = all(v["accuracy_coverage_pass"] for v in gates.values()) and all(
        v["comparison_pass"] for v in tests.values()
    )
    return {
        "outcome": "PASS_ENGINEERING_THRESHOLDS" if passed else "NO_SUPPORT",
        "gates": gates,
        "comparisons": tests,
    }


def evaluate(
    observation: Any,
    protocol: Any,
    *,
    protocol_sha: str,
    expected_commit: str,
    expected_policy_sha: str,
) -> dict[str, Any]:
    result = {
        "scientific_evidence": False,
        "validity": False,
        "scoring_rule": SCORING,
        "protocol_sha256": protocol_sha,
    }
    try:
        require(protocol == PROTOCOL, "wrong frozen protocol")
        require(
            isinstance(observation, dict)
            and observation.get("classification")
            == "PROSPECTIVE_NONCANONICAL_ENGINEERING_ONLY"
            and observation.get("status") == "COMPLETE_UNREVIEWED"
            and observation.get("scientific_evidence") is False
            and observation.get("validity") is False,
            "not a complete noncanonical observation",
        )
        require(
            observation.get("operator_confirmed_protocol_sha256") == protocol_sha
            and observation.get("policy_source_sha256") == expected_policy_sha,
            "unbound raw observation",
        )
        identity = observation.get("source_identity")
        require(
            isinstance(identity, dict)
            and identity.get("commit") == expected_commit
            and identity.get("working_tree_dirty") is False,
            "unbound source identity",
        )
        rows = observation.get("rows")
        require(
            isinstance(rows, list) and len(rows) == 200, "incomplete experiment arms"
        )
        seen = {}
        for row in rows:
            require(isinstance(row, dict), "invalid arm")
            gate, seed, arm = row.get("gate"), row.get("seed"), row.get("condition")
            require(
                gate in GATES and type(seed) is int and seed in SEEDS and arm in ARMS,
                "unexpected arm identity",
            )
            key = (gate, seed, arm)
            require(key not in seen, "duplicated arm")
            seen[key] = row
        metrics = {}
        scalars = {}
        for gate in GATES:
            for seed in SEEDS:
                for arm in ARMS:
                    require((gate, seed, arm) in seen, "missing paired arm")
                    row = seen[gate, seed, arm]
                    scalars[gate, seed, arm] = _training(
                        gate, seed, arm, row.get("training"), row.get("checkpoint")
                    )
                    metrics[gate, seed, arm] = _holdout(gate, seed, row.get("holdout"))
                shuffled = list(scalars[gate, seed, "scalar"])
                _rng(seed, "yoked-shuffle").shuffle(shuffled)
                require(
                    tuple(shuffled) == scalars[gate, seed, "yoked"],
                    "yoked scalar sequence mismatch",
                )
        result.update(score_complete(metrics))
    except (InvalidObservation, TypeError, KeyError, ValueError, OverflowError) as exc:
        result.update(outcome="INCONCLUSIVE", reason=str(exc))
    return result


def _load(path: Path) -> Any:
    def reject_constant(text: str) -> Any:
        raise InvalidObservation(f"nonfinite JSON value {text}")

    return json.loads(path.read_bytes(), parse_constant=reject_constant)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observation", type=Path, required=True)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--protocol-sha256", required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--policy-source-sha256", required=True)
    args = parser.parse_args()
    protocol_bytes = args.protocol.read_bytes()
    if sha256(protocol_bytes).hexdigest() != args.protocol_sha256:
        parser.error("protocol byte digest does not match explicit approval")
    try:
        result = evaluate(
            _load(args.observation),
            _load(args.protocol),
            protocol_sha=args.protocol_sha256,
            expected_commit=args.expected_commit,
            expected_policy_sha=args.policy_source_sha256,
        )
    except (InvalidObservation, ValueError) as exc:
        result = {
            "outcome": "INCONCLUSIVE",
            "reason": str(exc),
            "scientific_evidence": False,
            "validity": False,
        }
    result["observation_sha256"] = sha256(args.observation.read_bytes()).hexdigest()
    result["scorer_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
