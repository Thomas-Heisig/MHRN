"""Canonical FE-3 live-backend bridge tests."""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

import pytest

from src.acceleration.cuda import CUDABackend
from src.acceleration.cuda.plasticity.contracts import REFERENCE_PLASTICITY_RULE_VERSION
from src.acceleration.cuda.plasticity.reference import SynapseConfig
from src.acceleration.cuda.recurrent import (
    CPUReferenceBackend,
    RecurrentInputs,
    cpu_recurrent_reference,
    execute_recurrent,
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
    recurrent_parity,
)
from src.embodiment.deterministic import DeterministicTargetEnvironment
from src.runtime.backend import LiveInputExecutionBackend
from src.verification.frozen_environment import (
    deterministic_target_currents,
    load_manifest_artifact,
    run_fe3_backend_parity,
    run_fe3_backend_trace,
    serialize_manifest_artifact,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = (
    ROOT
    / "research"
    / "verification"
    / "frozen_environment"
    / "FE3_DETERMINISTIC_TARGET_V1.json"
)
MANIFEST_SHA256 = "e0356fcfafb5b9af37b080754ba00877f60c662243a262a3bc348e310c092e35"


def _world() -> DeterministicTargetEnvironment:
    return DeterministicTargetEnvironment(target=2)


def test_fe3_manifest_is_versioned_and_self_verifying() -> None:
    manifest = load_manifest_artifact(MANIFEST)
    assert manifest.manifest_sha256 == MANIFEST_SHA256
    assert manifest.environment_id == "deterministic-target-v1"
    assert manifest.sensor_schedule == (0, 1, 2)


def test_fe3_manifest_serialization_is_reproducible() -> None:
    first = load_manifest_artifact(MANIFEST)
    second = load_manifest_artifact(MANIFEST)
    assert first.manifest_sha256 == second.manifest_sha256 == MANIFEST_SHA256
    assert serialize_manifest_artifact(first) == serialize_manifest_artifact(second)


def test_fe3_live_adapter_is_backend_neutral() -> None:
    adapter_source = (
        ROOT / "src" / "verification" / "frozen_environment" / "backend_adapter.py"
    ).read_text(encoding="utf-8")
    assert "src.acceleration.cuda" not in adapter_source
    assert "CUDABackend" not in adapter_source
    assert "LiveInputExecutionBackend" in adapter_source


def test_deterministic_target_sensor_encoder_covers_both_directions_and_hold() -> None:
    assert deterministic_target_currents({"position": 0, "target": 2}) == (400.0, 0.0)
    assert deterministic_target_currents({"position": 3, "target": 2}) == (0.0, 400.0)
    assert deterministic_target_currents({"position": 2, "target": 2}) == (0.0, 0.0)


def test_cpu_reference_backend_declares_live_external_input_contract() -> None:
    backend = CPUReferenceBackend()
    assert isinstance(backend, LiveInputExecutionBackend)
    assert backend.capabilities().supports_live_external_input is True


def test_fe3_cpu_self_backend_bridge_is_exact_and_causal() -> None:
    manifest = load_manifest_artifact(MANIFEST)
    result = run_fe3_backend_parity(
        manifest,
        _world,
        CPUReferenceBackend,
        CPUReferenceBackend,
    )
    assert result.passed, result.to_mapping()
    assert result.details["live_input_fingerprint_exact"] is True
    assert result.details["trajectory_sha256_exact"] is True

    run = run_fe3_backend_trace(manifest, _world, CPUReferenceBackend)
    assert len(run.trace.records) == 3
    assert all(record.boundary_frame_hashes for record in run.trace.records)


def _reward_backend_config() -> dict[str, object]:
    return recurrent_inputs_to_mapping(
        RecurrentInputs(
            n_neurons=2,
            ticks=3,
            offsets=(0, 0, 1),
            sources=(0,),
            delays=(1,),
            weights=(3.0,),
            external=(0.0,) * 6,
            voltage=(-65.0, -65.0),
            adaptation=(0.0, 0.0),
            synapses=SynapseConfig(
                stdp=False,
                stp=False,
                weight_decay=0.0,
                rule_version=REFERENCE_PLASTICITY_RULE_VERSION,
            ),
            rewards=(0.0,) * 3,
        )
    )


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA FE-3 acceptance",
            ),
        ),
    ],
)
def test_fe3_reward_feedback_is_causal_and_changes_learning(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    manifest = load_manifest_artifact(MANIFEST)
    backend = backend_type()
    run = run_fe3_backend_trace(
        manifest,
        _world,
        lambda: backend,
        reward_feedback=True,
        backend_config=_reward_backend_config(),
    )
    assert run.reward_inputs == (0.0, 0.0, 1.0)
    assert run.pending_final_reward == 1.0
    config = backend.snapshot().payload["config"]
    assert isinstance(config, dict)
    assert config["rewards"] == [0.0, 0.0, 1.0]
    rewarded = cpu_recurrent_reference(
        recurrent_inputs_from_mapping(config, seed=12345)
    )
    control_config = {**config, "rewards": [0.0, 0.0, 0.0]}
    control = cpu_recurrent_reference(
        recurrent_inputs_from_mapping(control_config, seed=12345)
    )
    assert rewarded["weights"] != control["weights"]
    if backend_type is CUDABackend:
        candidate = execute_recurrent(recurrent_inputs_from_mapping(config, seed=12345))
        outputs = candidate["outputs"]
        assert isinstance(outputs, dict)
        assert recurrent_parity(rewarded, outputs)["passed"] is True


def test_fe3_reward_feedback_rejects_unfrozen_reward_rows() -> None:
    manifest = load_manifest_artifact(MANIFEST)
    config = _reward_backend_config()
    config["rewards"] = [0.0, 1.0, 0.0]
    with pytest.raises(ValueError, match="start with zero rewards"):
        run_fe3_backend_trace(
            manifest,
            _world,
            CPUReferenceBackend,
            reward_feedback=True,
            backend_config=config,
        )
    config = _reward_backend_config()
    synapses = config["synapses"]
    assert isinstance(synapses, dict)
    del synapses["rule_version"]
    with pytest.raises(ValueError, match="versioned reward-modulated plasticity"):
        run_fe3_backend_trace(
            manifest,
            _world,
            CPUReferenceBackend,
            reward_feedback=True,
            backend_config=config,
        )


def test_fe3_reward_feedback_rejects_backend_that_discards_rewards() -> None:
    class DroppedRewardBackend(CPUReferenceBackend):
        def set_reward_tick(self, tick: int, reward: float) -> None:
            pass

        def set_live_tick(
            self, tick: int, currents: Sequence[float], reward: float
        ) -> None:
            super().set_live_tick(tick, currents, 0.0)

    manifest = load_manifest_artifact(MANIFEST)
    with pytest.raises(RuntimeError, match="did not retain the live reward"):
        run_fe3_backend_trace(
            manifest,
            _world,
            DroppedRewardBackend,
            reward_feedback=True,
            backend_config=_reward_backend_config(),
        )


def test_fe3_reward_feedback_uses_combined_preparation_when_available() -> None:
    class CombinedBackend(CPUReferenceBackend):
        def set_external_tick(self, tick: int, currents: Sequence[float]) -> None:
            raise AssertionError("combined backend must not set inputs separately")

        def set_reward_tick(self, tick: int, reward: float) -> None:
            raise AssertionError("combined backend must not set rewards separately")

    backend = CombinedBackend()
    run = run_fe3_backend_trace(
        load_manifest_artifact(MANIFEST),
        _world,
        lambda: backend,
        reward_feedback=True,
        backend_config=_reward_backend_config(),
    )
    assert run.reward_inputs == (0.0, 0.0, 1.0)
    config = backend.snapshot().payload["config"]
    assert isinstance(config, dict)
    assert config["rewards"] == [0.0, 0.0, 1.0]


@pytest.mark.parametrize("corrupt_reward", [False, True])
def test_fe3_legacy_reward_backend_checks_reward_after_input(
    corrupt_reward: bool,
) -> None:
    class LegacyBackend(CPUReferenceBackend):
        set_live_tick = None  # type: ignore[assignment]

        def set_external_tick(self, tick: int, currents: Sequence[float]) -> None:
            super().set_external_tick(tick, currents)
            if corrupt_reward:
                self.set_reward_tick(tick, 0.0)

    backend = LegacyBackend()
    args = (
        load_manifest_artifact(MANIFEST),
        _world,
        lambda: backend,
    )
    if corrupt_reward:
        with pytest.raises(RuntimeError, match="did not retain the live reward"):
            run_fe3_backend_trace(
                *args, reward_feedback=True, backend_config=_reward_backend_config()
            )
        assert backend.snapshot().tick == 2
    else:
        run = run_fe3_backend_trace(
            *args, reward_feedback=True, backend_config=_reward_backend_config()
        )
        assert run.reward_inputs == (0.0, 0.0, 1.0)
        config = backend.snapshot().payload["config"]
        assert isinstance(config, dict)
        assert config["rewards"] == [0.0, 0.0, 1.0]


def test_fe3_reward_feedback_cpu_self_parity() -> None:
    result = run_fe3_backend_parity(
        load_manifest_artifact(MANIFEST),
        _world,
        CPUReferenceBackend,
        CPUReferenceBackend,
        reward_feedback=True,
        backend_config=_reward_backend_config(),
    )
    assert result.passed, result.to_mapping()
    assert result.details["live_input_fingerprint_exact"] is True
    details = result.details["reward_feedback"]
    assert isinstance(details, dict)
    assert details["final_reward"] == "PENDING_NOT_APPLIED"


@pytest.mark.skipif(
    os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
    reason="opt-in physical CUDA FE-3 acceptance",
)
def test_physical_fe3_cpu_cuda_d3c_exact() -> None:
    manifest = load_manifest_artifact(MANIFEST)
    result = run_fe3_backend_parity(
        manifest,
        _world,
        CPUReferenceBackend,
        CUDABackend,
    )
    assert result.passed, result.to_mapping()
    assert result.details["live_input_fingerprint_exact"] is True
    assert result.details["trajectory_sha256_exact"] is True
    # Wave-3 provenance deliberately includes backend identity.
    assert result.details["execution_fingerprints_equal"] is False


@pytest.mark.skipif(
    os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
    reason="opt-in physical CUDA FE-3 reward acceptance",
)
def test_physical_fe3_live_reward_cpu_cuda_parity() -> None:
    manifest = load_manifest_artifact(MANIFEST)
    result = run_fe3_backend_parity(
        manifest,
        _world,
        CPUReferenceBackend,
        CUDABackend,
        reward_feedback=True,
        backend_config=_reward_backend_config(),
    )
    assert result.passed, result.to_mapping()
    assert result.details["live_input_fingerprint_exact"] is True
    reference = result.details["reference"]
    candidate = result.details["candidate"]
    assert isinstance(reference, dict) and isinstance(candidate, dict)
    assert reference["reward_inputs"] == candidate["reward_inputs"] == [0.0, 0.0, 1.0]
    assert reference["pending_final_reward"] == candidate["pending_final_reward"] == 1.0
