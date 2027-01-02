from dataclasses import replace

import pytest

from src.research import d01_partial_topology_confirmation_plan as p


def test_v4c1_seed_split_and_frozen_activity_contract() -> None:
    assert p.N_ARMS == 36 and p.N_PROBES == 3456
    for seed in (41701, 41501, 41601):
        with pytest.raises(ValueError):
            p.wiring(seed, "partial-1")
    for seed in p.SEEDS:
        assert p.changed_edges(seed, "partial-1") == 2
        assert (
            p.state(seed, "original")
            == p.state(seed, "partial-1")
            == p.state(seed, "random-100")
        )
        assert len(p.cases(seed, "A")) == len(p.cases(seed, "B")) == 48
    assert p.protocol() == p.protocol()


def test_v4c1_match_and_no_match_fail_closed() -> None:
    rows = [
        p.Probe(
            v,
            s,
            h,
            i,
            (x.a, x.b),
            ((1, 1, 1, 1) if v in ("original", "partial-1") else (0, 0, 0, 0)),
        )
        for v in p.VARIANTS
        for s in p.SEEDS
        for h in p.SPLITS
        for i, x in enumerate(p.cases(s, h))
    ]
    a = p.analyze(rows)
    assert (
        a["selected"] == "partial-1"
        and a["confirmation_activity_run"]
        and not a["learning_run"]
        and not a["evidence_promoted"]
    )
    b = p.analyze(
        [
            replace(x, hidden_counts=(0, 0, 0, 0)) if x.variant != "original" else x
            for x in rows
        ]
    )
    assert b["status"] == "FAILED_ACTIVITY_CONFIRMATION" and b["selected"] is None
    with pytest.raises(ValueError):
        p.analyze(rows[:-1] + [rows[0]])
