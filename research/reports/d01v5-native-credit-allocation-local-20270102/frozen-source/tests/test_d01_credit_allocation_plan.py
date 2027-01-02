"""Synthetic plan fixtures, not a formal experiment or its result."""

from dataclasses import replace

import pytest

from src.playground.native_hidden_topology import original_wiring
from src.research import d01_credit_allocation_plan as p
from src.research.d01_credit_allocation_runner import guard_summary
from src.research.d01_native_plan import digest


def test_credit_plan_fixed_matrix_and_guard() -> None:
    assert (
        digest(p.protocol())
        == "525cfff6efe85bd285843e0fc536dfd29498c47ddda779515574a55cf1ec380f"
    )
    assert (
        p.protocol()["budget"]["ticks"] == 1511424
        and p.N_ARMS == 168
        and p.GUARD_PROBES == 2304
    )
    for seed in p.SEEDS:
        assert (
            len(p.training(seed)) == 640
            and len(p.heldout(seed, "A")) == len(p.heldout(seed, "B")) == 48
        )
        assert (
            sum(
                len(set(a) - set(b))
                for a, b in zip(
                    original_wiring(), p.wiring(seed, "partial-1"), strict=True
                )
            )
            == 2
        )
        assert all(sum(x) == 80 for x in p.random_labels(seed).values())
    rows = [
        {
            "variant": v,
            "seed": seed,
            "split": h,
            "i": i,
            "pair": [stim.a, stim.b],
            "hidden_spike_count": 4,
        }
        for v in p.VARIANTS
        for seed in p.SEEDS
        for h in p.SPLITS
        for i, stim in enumerate(p.heldout(seed, h))
    ]
    assert guard_summary(rows)["passed"]
    for row in rows:
        if row["variant"] == "partial-1":
            row["hidden_spike_count"] = 0
    assert not guard_summary(rows)["passed"]


def test_credit_plan_rejects_missing_or_weak_seed() -> None:
    def n(v: str, a: str) -> int:
        return (
            48
            if a == "activity" or (v == "original" and a == "native")
            else 45 if a == "native" else 40 if a == "shuffled" else 0
        )

    scores = [
        p.Score(v, s, a, h, n(v, a), n(v, a), 0, min(12, n(v, a)))
        for v in p.VARIANTS
        for s in p.SEEDS
        for a in p.ARMS
        for h in p.SPLITS
    ]
    assert p.analyze(scores)["all_primary_requirements_met"]
    with pytest.raises(ValueError):
        p.analyze(scores[:-1])
    i = next(
        i
        for i, s in enumerate(scores)
        if s.variant == "partial-1" and s.arm == "activity"
    )
    scores[i] = replace(scores[i], correct=43, covered=43)
    assert p.analyze(scores)["thresholds_met"] is False
