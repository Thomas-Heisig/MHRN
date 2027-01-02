"""Prospective plan and nonformal engineering fixtures; no scientific DATA."""

from collections import Counter
from typing import Any

import pytest

from src.playground.native_hidden_coincidence import NativeStimulus, initialize
from src.research import d01_v12_readout_gain_plan as p
from src.research.d01_v12_readout_gain_runner import choose_action, diagnostic


def test_v12_disjoint_potential_bank() -> None:
    for seed in (*p.SEEDS, 17):
        data = p.schedule(seed)
        seen = {x.stimulus for x in p.baseline_schedule(seed)}
        groups = [
            data.initial,
            *data.extra_bank,
            *data.diagnostics,
            tuple(x.stimulus for x in data.probes),
            *data.holdout.values(),
        ]
        for group in groups:
            assert len(set(group)) == len(group) and not seen.intersection(group)
            seen.update(group)
        assert len(data.initial) == 96 and len(data.extra_bank) == 160
        for i, slot in enumerate(data.extra_bank):
            assert tuple((x.a, x.b) for x in slot) == p.PAIRS
            assert all(p.v11.context(x) == p.context_at(i) for x in slot)
        assert len(data.diagnostics) == 5 and all(
            len(x) == 48 for x in data.diagnostics
        )
        assert set(
            Counter(
                (p.v11.context(x.stimulus), x.action, x.stimulus.a, x.stimulus.b)
                for x in data.probes
            ).values()
        ) == {8}
        assert all(len(x) == 48 for x in data.holdout.values())
        assert sorted(p.shuffle_order(seed)) == list(range(288))
    assert p.N_EPISODES == 49536 and p.N_EPISODES * 15 == 743040


def test_v12_equal_budget_and_deficit_reserve() -> None:
    for calibration in p.CALIBRATIONS:
        exposure = [0] * 4
        for batch in range(20):
            latest = (4, 9, 10, 11)
            chosen = p.allocate(17, calibration, batch, latest, tuple(exposure))
            assert len(chosen) == 8 and chosen == p.allocate(
                17, calibration, batch, latest, tuple(exposure)
            )
            counts = Counter(chosen)
            if calibration == "balanced":
                assert counts == {0: 2, 1: 2, 2: 2, 3: 2}
            else:
                assert counts[0] == 6 and sorted(counts.values()) == [1, 1, 6]
            for i in chosen:
                exposure[i] += 1
        assert sum(exposure) == 160 and (
            calibration != "balanced" or exposure == [40] * 4
        )
    with pytest.raises(ValueError):
        p.allocate(17, "adaptive", 4, (99, 0, 0, 0), (8, 8, 8, 8))
    with pytest.raises(ValueError):
        p.allocate(17, "adaptive", 0, (3, 1, 1, 1), (1, 0, 0, 0))


def test_v12_table_policy_and_native_diagnostic() -> None:
    low = p.GainTable()
    high = p.GainTable(high_tie=True)
    blind = p.GainTable(high_tie=True, blind=True)
    for table in (low, high, blind):
        table.update(2, 1, 1)
        table.update(2, 2, 1)
    assert low.choose(2) == 1 and high.choose(2) == 2 and blind.choose(4) == 2
    assert (
        choose_action("off", 2, {}) == 0
        and choose_action("fixed-high", 4, {}) == 2
        and choose_action("oracle", 3, {}) == 1
    )
    with pytest.raises(ValueError):
        high.update(2, 0, 0)
    state = initialize(99999242)
    rows: list[dict[str, Any]] = []

    def check(row: dict[str, Any]) -> int | None:
        return row["commitment"]["action"]

    stimuli = tuple(
        NativeStimulus(a, b, (0, None, 1, None), (0, None, 2, None)) for a, b in p.PAIRS
    )
    after, counts = diagnostic(
        state, stimuli, rows.append, check, {"calibration": "fixture", "round": 0}
    )
    assert after.weights == state.weights and after.episode == 4 and len(counts) == 4
    assert len(rows) == 4 and all(
        x["native_feedback"] == 0 and x["native_reward_updates"] == 0 for x in rows
    )


def test_v12_analysis_fail_closed() -> None:
    with pytest.raises(ValueError, match="incomplete"):
        p.analyze([])
    scores = [
        p.Score(
            s,
            c,
            a,
            h,
            48 if a in ("learned-high", "oracle") else 0,
            48 if a in ("learned-high", "oracle") else 0,
            0 if a in ("learned-high", "oracle") else 48,
        )
        for s in p.SEEDS
        for c in p.CALIBRATIONS
        for a in p.ARMS
        for h in p.SPLITS
    ]
    result = p.analyze(scores)
    assert (
        result["all_primary_requirements_met"]
        and result["tie_requirements_met"]
        and not result["recruitment_requirements_met"]
    )
    i = next(
        i
        for i, x in enumerate(scores)
        if x.calibration == "adaptive" and x.arm == "oracle" and x.split == "A"
    )
    x = scores[i]
    scores[i] = p.Score(x.seed, x.calibration, x.arm, x.split, 43, 43, 5)
    assert not p.analyze(scores)["all_primary_requirements_met"]
