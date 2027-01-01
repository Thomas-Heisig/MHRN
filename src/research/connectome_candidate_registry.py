"""Release-candidate adapter inventory. No runtime or evidence authority.

The active launch guard remains authoritative. This module is deliberately
absent from the active runner registry until prospectively reviewed.
"""

from __future__ import annotations

from pathlib import Path

from src.research.connectome_candidate_reference import reference_candidate
from src.research.connectome_governance import (
    ConnectomeGovernanceError,
    guard_connectome_launch,
)
from src.research.embodied_candidate import (
    efference_candidate,
    mapping_candidate,
    morphology_candidate,
    regulation_candidate,
    sensor_candidate,
)

CANDIDATES = {
    "connectome_reference_replication_v1": reference_candidate,
    "embodied_mapping_learning_v1": mapping_candidate,
    "embodied_efference_copy_v1": efference_candidate,
    "embodied_morphology_transfer_v1": morphology_candidate,
    "embodied_homeostasis_v1": regulation_candidate,
    "embodied_sensor_compensation_v1": sensor_candidate,
}


def require_operational_registration(
    research_root: Path, question: str, hypothesis: str, protocol: str
) -> None:
    """Fail closed even if an active registry is subsequently modified.

    Future integration requires deliberate removal/replacement of the second
    guard with a reviewed manifest-producing execution path.
    """
    if protocol not in CANDIDATES:
        raise ValueError("Unknown candidate adapter")
    guard_connectome_launch(research_root, question, hypothesis, protocol)
    raise ConnectomeGovernanceError(
        "Candidate implementation requires prospective review and workflow integration"
    )
