"""Controlled tiny native engineering check, not a campaign run."""

import gzip
import json

import pytest

from src.playground.native_hidden_coincidence import NativeStimulus, initialize
from src.playground.native_hidden_topology import original_wiring
from src.research import d01_native_plan as base
from src.research import d01_readout_recruitment_runner as r


def test_v4a_native_sentinel_and_recount(tmp_path, monkeypatch):
    result = r.sentinel()
    assert result["passed"] and len(result["observations"]) == 6
    seed = 12345
    state = initialize(seed)
    stim = NativeStimulus(0, 1, (0, 0, 0, 0), (0, 0, 0, 0))
    case = base.TrainingCase(0, stim)
    monkeypatch.setattr(r.f, "SEEDS", (seed,))
    monkeypatch.setattr(r.f, "training_cases", lambda seed, budget: (case,))
    monkeypatch.setattr(r.f, "holdout_cases", lambda seed, split: (stim,) * 48)
    wiring = original_wiring()
    after, row = r.training_row(
        state,
        case,
        "AND",
        "zero",
        "output_only",
        r.f.TIE,
        r.f.random_labels(seed, 80),
        (),
        wiring,
    )
    rows = [r.header("AND", seed, "zero", 80, state), row]
    for split in r.f.SPLITS:
        rows.extend(
            r.holdout_row(after, stim, "AND", "output_only", i, split, wiring)
            for i in range(48)
        )
    path = tmp_path / "engineering.jsonl.gz"

    def write():
        with gzip.open(path, "wt", encoding="utf-8") as file:
            for item in rows:
                file.write(json.dumps(item) + "\n")

    write()
    scores, rewards, silence, prefix = r.recount_arm(path, "AND", seed, "zero", 80, ())
    assert len(prefix) == 64
    assert len(scores) == 2 and len(rewards) == 1 and after.weights == state.weights
    assert all(sum(silence[score.split].values()) == score.silent for score in scores)
    rows[0]["budget"] = 160
    write()
    with pytest.raises(ValueError, match="wrong arm header"):
        r.recount_arm(path, "AND", seed, "zero", 80, ())
    rows[0] = r.header("AND", seed, "zero", 80, state)
    rows[-1]["commitment"]["output_counts"] = [999, 999]
    write()
    with pytest.raises(ValueError, match="recorded counts"):
        r.recount_arm(path, "AND", seed, "zero", 80, ())


def test_v4a_seed_receipt_rejects_collision_or_mutation(tmp_path):
    path = tmp_path / "seed.json"
    value = {
        "classification": "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA",
        "seeds": list(r.f.SEEDS),
        "invalid": [],
        "collisions": [],
        "unique_parsed_metadata": 587,
    }
    path.write_text(json.dumps(value), encoding="utf-8")
    before = r.seed_receipt(path)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")
    assert r.seed_receipt(path) != before
    value["collisions"] = [{"seed": 41401}]
    path.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(ValueError, match="collision-free"):
        r.seed_receipt(path)
