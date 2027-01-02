from dataclasses import replace

import pytest

from src.playground.native_hidden_coincidence import HIDDEN_EDGES
from src.research import d01_partial_topology_calibration_plan as p


def test_v4c0_seed_split_and_frozen_activity_contract() -> None:
    assert p.N_ARMS == 72 and p.N_PROBES == 6912
    assert set(p.SEEDS).isdisjoint(p.RESERVED_CONFIRMATION_SEEDS)
    with pytest.raises(ValueError):
        p.cases(p.RESERVED_CONFIRMATION_SEEDS[0], "A")
    for seed in (*p.RESERVED_CONFIRMATION_SEEDS, 41601, 41501):
        with pytest.raises(ValueError):
            p.wiring(seed, "partial-1")
    for s in p.SEEDS:
        original = p.state(s, "original")
        previous_removed = [set() for _ in range(16)]
        for count in p.SWAPS:
            variant = f"partial-{count}"
            x = p.state(s, variant)
            assert x == original and set(x.weights[:HIDDEN_EDGES]) == {60.0}
            before = p.wiring(s, "original")
            after = p.wiring(s, variant)
            assert (
                sum(len(set(a) - set(b)) for a, b in zip(before, after, strict=True))
                == 2 * count
            )
            p.validate_wiring(after)
            removed = [set(a) - set(b) for a, b in zip(before, after, strict=True)]
            assert all(a <= b for a, b in zip(previous_removed, removed, strict=True))
            previous_removed = removed
        assert len(p.cases(s, "A")) == len(p.cases(s, "B")) == 48
    assert p.protocol() == p.protocol()


def test_v4c0_match_and_no_match_fail_closed() -> None:
    rows = [
        p.Probe(
            v,
            s,
            h,
            i,
            (x.a, x.b),
            (
                (1, 1, 1, 1)
                if v in ("original", "partial-4", "partial-8")
                else (0, 0, 0, 0)
            ),
        )
        for v in p.VARIANTS
        for s in p.SEEDS
        for h in p.SPLITS
        for i, x in enumerate(p.cases(s, h))
    ]
    a = p.analyze(rows)
    assert (
        a["selected"] == "partial-8"
        and not a["confirmation_run"]
        and not a["evidence_promoted"]
    )
    b = p.analyze(
        [
            replace(x, hidden_counts=(0, 0, 0, 0)) if x.variant != "original" else x
            for x in rows
        ]
    )
    assert b["status"] == "NO_MATCH" and b["selected"] is None
    with pytest.raises(ValueError):
        p.analyze(rows[:-1] + [rows[0]])
