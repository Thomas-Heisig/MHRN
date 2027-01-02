from dataclasses import replace

import pytest

from src.playground.native_hidden_coincidence import HIDDEN_EDGES
from src.research import d01_topology_calibration_plan as p


def test_v4b0_seed_split_and_frozen_activity_contract() -> None:
    assert p.N_ARMS == 72 and p.N_PROBES == 6912
    assert set(p.SEEDS).isdisjoint(p.RESERVED_CONFIRMATION_SEEDS)
    with pytest.raises(ValueError):
        p.cases(p.RESERVED_CONFIRMATION_SEEDS[0], "A")
    for s in p.SEEDS:
        original = p.state(s, "original")
        for scale in p.SCALES:
            x = p.state(s, f"random-{scale}")
            assert x.weights[HIDDEN_EDGES:] == original.weights[HIDDEN_EDGES:]
            assert set(x.weights[:HIDDEN_EDGES]) == {60.0 * scale / 100}
        assert len(p.cases(s, "A")) == len(p.cases(s, "B")) == 48
    assert p.protocol() == p.protocol()


def test_v4b0_match_and_no_match_fail_closed() -> None:
    rows = [
        p.Probe(
            v,
            s,
            h,
            i,
            (x.a, x.b),
            (
                (1, 1, 1, 1)
                if v in ("original", "random-100", "random-125")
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
        a["selected"] == "random-100"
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
