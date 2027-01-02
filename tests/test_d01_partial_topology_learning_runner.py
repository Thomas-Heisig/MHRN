"""Controlled tiny native engineering check, not a campaign run."""

import gzip
import json

import pytest

from src.playground.native_hidden_coincidence import NativeStimulus, initialize
from src.research import d01_native_plan as base
from src.research import d01_partial_topology_confirmation_plan as guard
from src.research import d01_partial_topology_learning_runner as r


def test_v4c2_native_sentinel_and_recount(tmp_path, monkeypatch):
    result = r.sentinel()
    assert result["passed"] and len(result["observations"]) == 6
    seed = 12345
    state = initialize(seed)
    stim = NativeStimulus(0, 1, (0, 0, 0, 0), (0, 0, 0, 0))
    case = base.TrainingCase(0, stim)
    monkeypatch.setattr(r.f, "SEEDS", (seed,))
    monkeypatch.setattr(guard, "SEEDS", (seed,))
    monkeypatch.setattr(r.f, "training_cases", lambda seed: (case,))
    monkeypatch.setattr(r.f, "holdout_cases", lambda seed, split: (stim,) * 48)
    wiring = r.f.wiring(seed, "partial-1")
    after, row = r.training_row(
        state,
        case,
        "XOR",
        "zero",
        "output_only",
        r.f.TIE,
        r.f.random_labels(seed),
        (),
        wiring,
    )
    rows = [r.header("XOR", seed, "zero", "partial-1", state), row]
    for split in r.f.SPLITS:
        rows.extend(
            r.holdout_row(after, stim, "XOR", "output_only", i, split, wiring)
            for i in range(48)
        )
    path = tmp_path / "engineering.jsonl.gz"

    def write():
        with gzip.open(path, "wt", encoding="utf-8") as file:
            for item in rows:
                file.write(json.dumps(item) + "\n")

    write()
    scores, rewards, silence, prefix = r.recount_arm(
        path, "XOR", seed, "zero", "partial-1", ()
    )
    assert len(prefix) == 64
    assert len(scores) == 2 and len(rewards) == 1 and after.weights == state.weights
    assert all(sum(silence[score.split].values()) == score.silent for score in scores)
    rows[0]["topology"] = "original"
    write()
    with pytest.raises(ValueError, match="wrong arm header"):
        r.recount_arm(path, "XOR", seed, "zero", "partial-1", ())
    rows[0] = r.header("XOR", seed, "zero", "partial-1", state)
    rows[-1]["commitment"]["output_counts"] = [999, 999]
    write()
    with pytest.raises(ValueError, match="recorded counts"):
        r.recount_arm(path, "XOR", seed, "zero", "partial-1", ())


def test_v4c2_guard_receipt_rejects_failure_or_mutation(tmp_path):
    path = tmp_path / "guard.json"
    path.write_text(
        json.dumps({"status": "FAILED_ACTIVITY_CONFIRMATION", "selected": None}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="activity guard not confirmed"):
        r.activity_receipt(path)
    path.write_text(
        json.dumps(
            {"status": "CONFIRMED_ACTIVITY_OPPORTUNITY", "selected": "partial-2"}
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="activity guard not confirmed"):
        r.activity_receipt(path)
