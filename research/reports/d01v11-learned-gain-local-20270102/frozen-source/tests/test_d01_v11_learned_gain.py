"""Pure prospective schedule and non-formal native gate engineering fixtures."""

from collections import Counter

import pytest

from src.playground.native_hidden_coincidence import NativeStimulus, initialize
from src.research import d01_v11_learned_gain_plan as p
from src.research.d01_v11_learned_gain_runner import choose_action, native_row


def test_v11_unique_balanced_schedules() -> None:
    for seed in p.SEEDS:
        train = {x.stimulus for x in p.training(seed)}
        probes, held = p.schedule(seed)
        assert len(probes) == 288
        assert set(
            Counter(
                (p.context(x.stimulus), x.action, x.stimulus.a, x.stimulus.b)
                for x in probes
            ).values()
        ) == {8}
        ps = {x.stimulus for x in probes}
        assert len(ps) == 288 and not ps & train
        all_held = {x for rows in held.values() for x in rows}
        assert len(all_held) == 144 and not all_held & (train | ps)
        for h, n in zip(p.SPLITS, (4, 3, 2), strict=True):
            assert all(p.context(x) == n for x in held[h])
            assert set(Counter((x.a, x.b) for x in held[h]).values()) == {12}
        assert sorted(p.reward_order(seed)) == list(range(288))
    assert p.N_EPISODES * 15 == 322560


def test_v11_table_feedback_and_ties() -> None:
    table = p.GainTable()
    blind = p.GainTable(True)
    off = p.GainTable()
    for n in p.COUNTS:
        assert table.choose(n) == 0
    table.update(2, 2, 1)
    table.update(2, 0, -1)
    table.update(3, 1, 1)
    assert table.choose(2) == 2 and table.choose(3) == 1 and table.choose(4) == 0
    table.update(2, 2, -1)
    assert table.choose(2) == 1  # equal zero, lowest among the tied actions
    for n in p.COUNTS:
        blind.update(n, 1, 1)
    assert [blind.choose(n) for n in p.COUNTS] == [1, 1, 1]
    assert choose_action("learned", 4, {"learned": table}) == 0
    assert choose_action("off", 2, {"off": off}) == 0
    with pytest.raises(ValueError):
        table.update(2, 0, 0)
    with pytest.raises(ValueError):
        table.choose(1)


def test_v11_no_plasticity_sentinel() -> None:
    state = initialize(99999241)
    stim = NativeStimulus(0, 1, (0, None, 1, None), (0, None, 2, None))
    seen: list[int] = []

    def selector(n: int) -> int:
        seen.append(n)
        return 2

    new, row = native_row(state, stim, selector, train=False)
    assert new.weights == state.weights and new.episode == 1
    assert (
        seen == [2]
        and row["native_reward_updates"] == 0
        and row["native_feedback"] == 0
    )
    assert (
        row["context"] == 2
        and row["gain_action"] == 2
        and len(row["commitment"]["spikes"]) == 15
    )
    assert row["gate"]["queued"] == 32
    assert all(x[3] == 60.0 and x[4] == 120.0 for x in row["gate"]["events"])


def test_v11_analysis_fail_closed() -> None:
    with pytest.raises(ValueError, match="incomplete"):
        p.analyze([])
    rows = [
        p.Score(
            s,
            a,
            h,
            48 if a in ("learned", "oracle") else 0,
            48 if a in ("learned", "oracle") else 0,
            0 if a in ("learned", "oracle") else 48,
        )
        for s in p.SEEDS
        for a in p.ARMS
        for h in p.SPLITS
    ]
    assert p.analyze(rows)["all_primary_requirements_met"]
    rows[0] = p.Score(rows[0].seed, rows[0].arm, rows[0].split, 35, 35, 13)
    assert not p.analyze(rows)["all_primary_requirements_met"]
