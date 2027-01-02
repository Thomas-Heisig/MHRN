import json
from pathlib import Path

import pytest

from src.research import tier50_cpu_latency_plan as p
from src.research import tier50_cpu_latency_runner as r


def test_tier50_exact_deadline_metrics() -> None:
    rows = [
        {
            "tick": i,
            "compute_ns": 10_000_000,
            "wall_ns": 20_000_000,
            "spike_count": 1,
            "events_processed": 2,
            "rss_bytes": 1024,
        }
        for i in range(p.WARMUP, p.WARMUP + p.MEASURED)
    ]
    s = p.metrics(rows)
    assert (
        s["deadline_candidate"]
        and s["wall"]["ticks_per_second"] == 50
        and s["wall"]["p99_ns"] == 20_000_000
        and s["spikes"] == 256
    )
    rows[-1]["wall_ns"] += 1
    assert not p.metrics(rows)["deadline_candidate"]
    with pytest.raises(ValueError):
        p.metrics(rows[:-1])


def test_tier50_matrix_fail_closed() -> None:
    rows = [
        {"seed": s, "neurons": n, "summary": {"deadline_candidate": n <= 5000}}
        for s in p.SEEDS
        for n in p.COUNTS
    ]
    result = p.analyze(rows)
    assert (
        result["largest_observed_passing_size"] == 5000
        and result["measured_ticks"] == 18 * 256
        and not result["evidence_promoted"]
    )
    with pytest.raises(ValueError):
        p.analyze(rows[:-1] + [rows[0]])


def test_tier50_native_tiny_fixture_no_skips(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(r, "resource", lambda proc, output: 1024)
    raw = tmp_path / "tiny.jsonl"
    result = r.measure(12345, 128, raw, 2, 4)
    rows = [json.loads(line) for line in raw.read_text(encoding="utf-8").splitlines()]
    assert (
        result["ticks"] == 6
        and result["finite_state"]
        and len(rows) == 8
        and rows[0]["synapses"] == 512
    )
    assert [x["tick"] for x in rows[1:-1]] == list(range(6))
    assert sum(x["spike_count"] for x in rows[1:-1]) == result["total_spikes"]
