from __future__ import annotations

import hashlib
from pathlib import Path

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
    script = (ROOT / "scripts/freeze_mem_compression_r1.py").read_text(encoding="utf-8")
    assert (
        'OUTPUT = ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.freeze.json"'
        in script
    )
    assert '"execution_authorized": False' in script
    assert '"automatic_evidence_promotion": False' in script
    assert hashlib.sha256(script.encode("utf-8")).hexdigest()


def test_mem_compression_has_canonical_rq_h_registry_binding() -> None:
    questions = (ROOT / "research/registry/questions.behavior_memory.yaml").read_text(
        encoding="utf-8"
    )
    hypotheses = (ROOT / "research/registry/hypotheses.behavior_memory.yaml").read_text(
        encoding="utf-8"
    )
    protocol = (
        ROOT / "research/preregistrations/PREREG-MEM-COMPRESSION-R1.md"
    ).read_text(encoding="utf-8")

    assert "RQ-MEM-COMP-001" in questions
    assert "H-MEM-COMP-001-A" in hypotheses
    assert "RQ-MEM-COMP-001 / H-MEM-COMP-001-A" in protocol
