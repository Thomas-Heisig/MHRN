from __future__ import annotations


from pathlib import Path

import hashlib

ROOT = Path(__file__).resolve().parents[1]


def test_mem_compression_protocol_declares_all_freeze_decisions() -> None:
    protocol = (
        ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.md"
    ).read_text(encoding="utf-8")
    for required in (
        "B100",
        "B10=floor(B100/10)",
        "20,000 resamples",
        "analysis RNG seed 20261024",
        "Thirty seeds",
    ):
        assert required in protocol


def test_mem_compression_freeze_script_is_source_bound_and_non_authorizing() -> None:
    script = (
        ROOT / "scripts/freeze_mem_compression_r1.py"
    ).read_text(encoding="utf-8")
    assert 'OUTPUT = ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.freeze.json"' in script
    assert '"execution_authorized": False' in script
    assert '"automatic_evidence_promotion": False' in script
    assert hashlib.sha256(script.encode("utf-8")).hexdigest()
