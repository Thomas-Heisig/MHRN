"""One technical non-campaign seed; no scientific performance inspected."""

import gzip
import json

import pytest

from src.playground.native_hidden_coincidence import NativeStimulus, initialize
from src.research import d01_native_plan as base
from src.research import d01_topology_transfer_runner as r


def test_d01v3_native_raw_recount_binds_topology_and_both_holdouts(
    tmp_path, monkeypatch
):
    seed = 12345
    state = initialize(seed)
    stim = NativeStimulus(0, 1, (0, 0, 0, 0), (0, 0, 0, 0))
    case = base.TrainingCase(0, stim)
    monkeypatch.setattr(r.f, "SEEDS", (seed,))
    monkeypatch.setattr(base, "training_cases", lambda _: (case,))
    monkeypatch.setattr(r.f, "holdout_cases", lambda seed, split: (stim,) * 48)
    monkeypatch.setattr(base, "TRAIN_EPISODES", 1)
    topology = "degree_matched"
    wiring = r.f.wiring(topology, seed)
    after, row = r.training_row(
        state,
        case,
        "XOR",
        "zero",
        "output_only",
        -1.0,
        base.random_labels(seed),
        (),
        wiring,
    )
    rows = [r.header("XOR", seed, "zero", topology, "output_only", -1.0, state), row]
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
    scores, rewards = r.recount_arm(
        path, "XOR", seed, "zero", topology, "output_only", -1.0, ()
    )
    assert len(scores) == 2 and len(rewards) == 1 and after.weights == state.weights
    for score in scores:
        assert score.correct == sum(
            int(x["correct"]) for x in rows[2:] if x["split"] == score.split
        )
    rows[0]["hidden_wiring_sha256"] = "0" * 64
    write()
    with pytest.raises(ValueError, match="wrong arm header"):
        r.recount_arm(path, "XOR", seed, "zero", topology, "output_only", -1.0, ())
    rows[0] = r.header("XOR", seed, "zero", topology, "output_only", -1.0, state)
    rows[-1]["split"] = "A"
    write()
    with pytest.raises(ValueError, match="invalid holdout state"):
        r.recount_arm(path, "XOR", seed, "zero", topology, "output_only", -1.0, ())
