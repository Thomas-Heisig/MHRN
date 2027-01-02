from typing import Any

import pytest

from src.playground.native_hidden_coincidence import HIDDEN_EDGES, initialize
from src.research import d01_credit_allocation_plan as p
from src.research.d01_credit_allocation_runner import train_row
from src.research.d01_native_plan import digest


def test_credit_runner_native_and_allocated_single_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Single unregistered diagnostic fixture; no full scored experiment or freeze.
    seed = 61401
    monkeypatch.setattr(p, "SEEDS", (seed,))
    state = initialize(seed)
    case = p.training(seed)[0]
    labels = p.random_labels(seed)
    rows: list[dict[str, Any]] = []
    for arm in p.ARMS:
        after, row = train_row(state, case, "partial-1", arm, labels, (0.0,) * 640)
        assert (
            after.episode == 1
            and after.weights[:HIDDEN_EDGES] == state.weights[:HIDDEN_EDGES]
        )
        if arm in ("learning-off", "zero", "yoked"):
            assert after.weights == state.weights and row["native_reward_updates"] == 0
        assert digest(row["native_arrays"]) == row["commitment"]["state_trace_sha256"]
        rows.append(row)
    assert (
        rows[1]["commitment"] == rows[2]["commitment"]
        and rows[1]["allocation"]["allocation"] == rows[2]["allocation"]["allocation"]
    )
