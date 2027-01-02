import gzip
import json

import pytest

from src.research import d01_partial_topology_calibration_runner as r


def test_v4c0_native_raw_recount_never_learns(tmp_path, monkeypatch):
    seed = 12345
    monkeypatch.setattr(r.p, "SEEDS", (seed,))
    stim = r.p.cases(seed, "A")[0]
    monkeypatch.setattr(r.p, "cases", lambda s, h: (stim,) * 48)
    rows = [r.header(seed, "partial-16")]
    for h in r.p.SPLITS:
        rows.extend(r.probe_row(seed, "partial-16", h, i, stim) for i in range(48))
    path = tmp_path / "raw.jsonl.gz"

    def write():
        with gzip.open(path, "wt", encoding="utf-8") as file:
            for x in rows:
                file.write(json.dumps(x) + "\n")

    write()
    probes = r.recount(path, seed, "partial-16")
    assert len(probes) == 96 and all(
        x["reward"] is None and x["learning"] is False for x in rows
    )
    rows[-1]["commitment"]["hidden_counts"][0] += 1
    write()
    with pytest.raises(ValueError, match="recorded counts"):
        r.recount(path, seed, "partial-16")
