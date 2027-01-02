"""Experience configuration must reach the runtime without implicit activation."""

from pathlib import Path

import pytest
import yaml

from src.config.loader import load_config


def test_experience_profile_roundtrip(tmp_path: Path) -> None:
    profile = {
        "enabled": True,
        "sensor": {"provider": "deterministic_trace", "trace": [{"cpu_percent": 25}]},
        "environment": {"type": "deterministic_target"},
        "memory": {"enabled": True, "run_id": "engineering-test"},
    }
    path = tmp_path / "profile.yaml"
    path.write_text(
        yaml.safe_dump(
            {"dimensions": [2] * 5, "initial_neurons": 4, "experience": profile}
        )
    )
    assert load_config(path)["experience"] == profile


@pytest.mark.parametrize(
    "experience",
    [
        None,
        "false",
        {"enabled": "false"},
        {"enabled": True, "memory": {"enabled": "false"}},
    ],
)
def test_invalid_experience_is_not_activated(
    tmp_path: Path, experience: object
) -> None:
    path = tmp_path / "profile.yaml"
    path.write_text(
        yaml.safe_dump(
            {"dimensions": [2] * 5, "initial_neurons": 4, "experience": experience}
        )
    )
    with pytest.raises(ValueError, match="experience"):
        load_config(path)


def test_existing_live_profile_remains_disabled() -> None:
    path = Path(__file__).resolve().parents[1] / "configs" / "poc_alpha5_live.yaml"
    assert load_config(path)["experience"]["enabled"] is False
