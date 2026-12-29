"""Wave-4 canonical CUDA backend and cross-backend parity gates."""

from __future__ import annotations

import os
from copy import deepcopy
from dataclasses import replace

import pytest

from scripts import check_cuda_parity_contract
from src.acceleration.cuda import CUDABackend, execution_backend_contract_check
from src.acceleration.cuda.plasticity.contracts import (
    LEARNING_CONTRACT_STATUS,
    PLASTICITY_SEMANTICS,
    REFERENCE_PLASTICITY_RULE_VERSION,
)
from src.acceleration.cuda.plasticity.reference import SynapseConfig
from src.acceleration.cuda.recurrent import (
    CPUReferenceBackend,
    RecurrentInputs,
    capture_replay_backend_checkpoint,
    cpu_recurrent_reference,
    execute_recurrent,
    recurrent_fixture,
    recurrent_inputs_from_mapping,
    recurrent_inputs_to_mapping,
    recurrent_parity,
    restore_replay_backend_checkpoint,
)
from src.playground.cuda import recurrent as playground_recurrent
from src.playground.cuda import synapses as playground_synapses
from src.runtime.backend import ExecutionBackend, LiveRewardExecutionBackend
from src.verification.parity import (
    compare_execution_backend_runs,
    config_fingerprint,
)


def test_cuda_backend_satisfies_execution_protocol_and_declares_draft_plasticity() -> (
    None
):
    backend = CUDABackend()
    assert isinstance(backend, ExecutionBackend)
    assert execution_backend_contract_check()
    capabilities = backend.capabilities()
    assert capabilities.supports_recurrent is True
    assert capabilities.supports_plasticity is True
    assert capabilities.supports_pan_hyperstate is False
    assert capabilities.supports_structural_plasticity is False
    assert capabilities.max_neurons == 4096
    assert capabilities.max_ticks == 2000
    assert capabilities.max_edges == 65536
    assert capabilities.deterministic is True
    assert capabilities.plasticity_semantics == "NON_CANONICAL_DRAFT"
    assert capabilities.execution_mode == "BOUNDED_REPLAY_REFERENCE"
    assert PLASTICITY_SEMANTICS == "NON_CANONICAL_DRAFT"
    assert LEARNING_CONTRACT_STATUS == "ALIGNMENT_PENDING"


def test_canonical_parity_gate_tracks_current_backend_comparison() -> None:
    assert check_cuda_parity_contract.failures() == []


def test_canonical_parity_gate_rejects_non_discriminating_comparator(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        check_cuda_parity_contract,
        "compare_execution_backend_runs",
        lambda *args, **kwargs: {"passed": True},
    )
    assert (
        "canonical comparator must enforce D1 and D2 tolerance 1e-4"
        in check_cuda_parity_contract.failures()
    )


def test_playground_recurrent_and_plasticity_paths_are_compatibility_consumers() -> (
    None
):
    from src.acceleration.cuda.plasticity.reference import SynapseConfig
    from src.acceleration.cuda.recurrent import execute_recurrent

    assert playground_recurrent.execute_recurrent is execute_recurrent
    assert playground_synapses.SynapseConfig is SynapseConfig


def test_backend_snapshot_is_data_only_and_restoreable_without_device_handles() -> None:
    inputs = recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    config = recurrent_inputs_to_mapping(inputs)
    backend = CUDABackend()
    backend.initialize(config, 12345)
    snapshot = backend.snapshot()
    assert snapshot.tick == 0
    assert snapshot.payload["replay_required"] is True
    assert "ptr" not in repr(snapshot.payload).lower()
    restored = CUDABackend()
    restored.restore(snapshot)
    assert restored.snapshot().state_digest == snapshot.state_digest


def test_execution_fingerprint_is_backend_specific_while_config_identity_is_shared() -> (
    None
):
    config = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    cpu = CPUReferenceBackend()
    cuda = CUDABackend()
    cpu.initialize(config, 12345)
    cuda.initialize(config, 12345)
    assert config_fingerprint(config) == config_fingerprint(
        dict(cuda.snapshot().payload["config"])
    )
    # Execution fingerprints include backend identity by Wave-3 contract.
    from src.verification.parity import execution_fingerprint

    config_hash = config_fingerprint(config)
    cpu_fp = execution_fingerprint(
        seed=12345,
        config_hash=config_hash,
        backend_name=cpu.backend_name,
        backend_version=cpu.backend_version,
        ticks=4,
    )
    cuda_fp = execution_fingerprint(
        seed=12345,
        config_hash=config_hash,
        backend_name=cuda.backend_name,
        backend_version=cuda.backend_version,
        ticks=4,
    )
    assert cpu_fp != cuda_fp


def _versioned_plastic_inputs() -> RecurrentInputs:
    return RecurrentInputs(
        n_neurons=2,
        ticks=6,
        offsets=(0, 1, 2),
        sources=(1, 0),
        delays=(2, 1),
        weights=(3.0, 4.0),
        external=(500.0, 500.0) * 6,
        voltage=(-49.0, -49.0),
        adaptation=(0.0, 0.0),
        synapses=SynapseConfig(rule_version=REFERENCE_PLASTICITY_RULE_VERSION),
        rewards=(0.0, 1.0, 0.0, -0.5, 0.0, 0.25),
    )


@pytest.mark.parametrize("backend_type", [CPUReferenceBackend, CUDABackend])
def test_live_reward_validation_is_fail_closed(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    config = recurrent_inputs_to_mapping(_versioned_plastic_inputs())
    backend = backend_type()
    backend.initialize(config, 12345)
    assert isinstance(backend, LiveRewardExecutionBackend)
    assert backend.capabilities().supports_live_reward_input
    before = backend.snapshot()
    for tick, value in (
        (1, 1.0),
        (False, 1.0),
        (0, True),
        (0, float("nan")),
        (0, 10**1000),
    ):
        with pytest.raises(ValueError, match="reward"):
            backend.set_reward_tick(tick, value)
        assert backend.snapshot() == before
    backend.set_reward_tick(0, -0.5)
    assert backend.get_reward_tick(0) == -0.5
    before = backend.snapshot()
    for currents, reward in (
        ([1.0, 1.0], float("nan")),
        ([float("nan"), 1.0], 0.5),
        ([1.0], 0.5),
    ):
        with pytest.raises(ValueError):
            backend.set_live_tick(0, currents, reward)
        assert backend.snapshot() == before
    with pytest.raises(ValueError, match="reward"):
        backend.get_reward_tick(1)
    plastic = _versioned_plastic_inputs()
    assert plastic.synapses is not None
    disabled = replace(
        plastic, synapses=replace(plastic.synapses, reward_modulated=False)
    )
    backend.initialize(recurrent_inputs_to_mapping(disabled), 12345)
    before = backend.snapshot()
    with pytest.raises(ValueError, match="reward-modulated plasticity"):
        backend.set_reward_tick(0, 1.0)
    assert backend.snapshot() == before
    without_plasticity = recurrent_inputs_to_mapping(
        recurrent_fixture(n_neurons=8, ticks=4, model="lif")
    )
    backend.initialize(without_plasticity, 12345)
    before = backend.snapshot()
    with pytest.raises(ValueError, match="reward-modulated plasticity"):
        backend.set_reward_tick(0, 1.0)
    assert backend.snapshot() == before


@pytest.mark.parametrize(
    "backend_type",
    [
        CPUReferenceBackend,
        pytest.param(
            CUDABackend,
            marks=pytest.mark.skipif(
                os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
                reason="opt-in physical CUDA test",
            ),
        ),
    ],
)
def test_live_reward_matches_fixed_replay_and_survives_checkpoint(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    inputs = RecurrentInputs(
        n_neurons=2,
        ticks=5,
        offsets=(0, 0, 1),
        sources=(0,),
        delays=(1,),
        weights=(10.0,),
        external=(1000.0, 0.0, 0.0, 1000.0, 1000.0, 0.0, 0.0, 0.0, 0.0, 0.0),
        voltage=(-65.0, -65.0),
        adaptation=(0.0, 0.0),
        synapses=SynapseConfig(
            stdp=False,
            stp=False,
            weight_decay=0.0,
            rule_version=REFERENCE_PLASTICITY_RULE_VERSION,
        ),
        rewards=(0.0,) * 5,
    )
    live = backend_type()
    live.initialize(recurrent_inputs_to_mapping(inputs), 12345)
    first = live.step(0)
    before = live.snapshot()
    with pytest.raises(ValueError, match="continuation cursor"):
        live.set_reward_tick(0, 1.0)
    assert live.snapshot() == before
    live.set_reward_tick(1, 1.0)
    checkpoint = capture_replay_backend_checkpoint(live)
    live_steps = (first, *(live.step(tick) for tick in range(1, 5)))

    frozen = backend_type()
    frozen.initialize(
        recurrent_inputs_to_mapping(replace(inputs, rewards=(0, 1, 0, 0, 0))), 12345
    )
    assert frozen.run(5).steps == live_steps
    restored = backend_type()
    restore_replay_backend_checkpoint(restored, checkpoint)
    assert restored.run(4).steps == live_steps[1:]
    control = backend_type()
    control.initialize(recurrent_inputs_to_mapping(inputs), 12345)
    assert (
        control.run(5).steps[-1].metrics["voltage"] != live_steps[-1].metrics["voltage"]
    )


@pytest.mark.parametrize("backend_type", [CPUReferenceBackend, CUDABackend])
def test_replay_plasticity_rule_version_survives_snapshot(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
) -> None:
    inputs = _versioned_plastic_inputs()
    assert inputs.synapses is not None
    legacy = replace(inputs, synapses=replace(inputs.synapses, rule_version=None))
    legacy_config = recurrent_inputs_to_mapping(legacy)
    config = recurrent_inputs_to_mapping(inputs)
    legacy_synapses = legacy_config["synapses"]
    assert isinstance(legacy_synapses, dict)
    assert "rule_version" not in legacy_synapses
    assert config_fingerprint(legacy_config) != config_fingerprint(config)
    assert recurrent_inputs_from_mapping(config, seed=12345) == inputs
    disabled = replace(inputs, synapses=replace(inputs.synapses, stdp=False, stp=False))
    assert (
        recurrent_inputs_from_mapping(recurrent_inputs_to_mapping(disabled), seed=12345)
        == disabled
    )

    backend = backend_type()
    backend.initialize(config, 12345)
    checkpoint = backend.snapshot()
    assert checkpoint.payload["config"] == config
    restored = backend_type()
    restored.restore(checkpoint)
    assert restored.snapshot() == checkpoint


def test_version_tag_does_not_change_bounded_reference_rule() -> None:
    inputs = _versioned_plastic_inputs()
    assert inputs.synapses is not None
    legacy = replace(inputs, synapses=replace(inputs.synapses, rule_version=None))
    assert cpu_recurrent_reference(inputs) == cpu_recurrent_reference(legacy)


@pytest.mark.skipif(
    os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
    reason="opt-in physical CUDA cross-backend acceptance",
)
def test_physical_versioned_bounded_plasticity_parity() -> None:
    config = recurrent_inputs_to_mapping(_versioned_plastic_inputs())
    inputs = recurrent_inputs_from_mapping(config, seed=12345)
    reference = cpu_recurrent_reference(inputs)
    candidate = execute_recurrent(inputs)["outputs"]
    spikes = reference["spikes"]
    assert isinstance(spikes, list)
    assert any(spikes)
    assert recurrent_parity(reference, candidate)["passed"] is True

    cpu, cuda = CPUReferenceBackend(), CUDABackend()
    cpu.initialize(config, 12345)
    cuda.initialize(config, 12345)
    cpu.run(3)
    cuda.run(3)
    cpu_checkpoint, cuda_checkpoint = cpu.snapshot(), cuda.snapshot()
    cpu_continued, cuda_continued = cpu.run(3), cuda.run(3)
    assert compare_execution_backend_runs(
        cpu_continued, cuda_continued, require_non_empty=False
    )["passed"]
    restored_cpu, restored_cuda = CPUReferenceBackend(), CUDABackend()
    restored_cpu.restore(cpu_checkpoint)
    restored_cuda.restore(cuda_checkpoint)
    assert restored_cpu.run(3) == cpu_continued
    assert restored_cuda.run(3) == cuda_continued


def _identified_parallel_inputs() -> RecurrentInputs:
    return RecurrentInputs(
        n_neurons=2,
        ticks=5,
        offsets=(0, 0, 2),
        sources=(0, 0),
        delays=(1, 2),
        weights=(400.0, 400.0),
        external=(0.0,) * 10,
        voltage=(-49.0, -65.0),
        adaptation=(0.0, 0.0),
        neuron_ids=(1000, 7),
        edge_ids=(55, 56),
    )


@pytest.mark.parametrize("backend_type", [CPUReferenceBackend, CUDABackend])
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("neuron_ids", [1000, 1000]),
        ("neuron_ids", [1000]),
        ("neuron_ids", [1000, True]),
        ("edge_ids", [55, 55]),
        ("edge_ids", [55]),
        ("edge_ids", [55, -1]),
        ("edge_ids", [55, 2**64]),
        ("edge_ids", None),
        ("topology_identity_version", None),
        ("topology_identity_version", True),
        ("topology_identity_version", 2),
    ],
)
def test_backend_rejects_invalid_explicit_topology_identity(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    field: str,
    value: object,
) -> None:
    backend = backend_type()
    config = recurrent_inputs_to_mapping(_identified_parallel_inputs())
    backend.initialize(config, 12345)
    original = backend.snapshot()
    invalid = deepcopy(config)
    if value is None:
        del invalid[field]
    else:
        invalid[field] = value
    with pytest.raises(ValueError):
        backend.initialize(invalid, 12345)
    assert backend.snapshot() == original


def test_cpu_replay_preserves_explicit_ids_across_pending_delays() -> None:
    config = recurrent_inputs_to_mapping(_identified_parallel_inputs())
    backend = CPUReferenceBackend()
    backend.initialize(config, 12345)
    first = backend.run(1)
    checkpoint = backend.snapshot()
    expected = backend.run(4)
    restored = CPUReferenceBackend()
    restored.restore(checkpoint)

    assert first.steps[0].spikes == (1000,)
    assert any(7 in step.spikes for step in expected.steps)
    assert restored.run(4) == expected
    saved_config = checkpoint.payload["config"]
    assert isinstance(saved_config, dict)
    assert saved_config["neuron_ids"] == [1000, 7]
    assert saved_config["edge_ids"] == [55, 56]
    assert saved_config["topology_identity_version"] == 1


@pytest.mark.parametrize("backend_type", [CPUReferenceBackend, CUDABackend])
def test_backend_reports_logical_not_dense_spike_ids(
    backend_type: type[CPUReferenceBackend] | type[CUDABackend],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    backend = backend_type()
    backend.initialize(
        recurrent_inputs_to_mapping(_identified_parallel_inputs()), 12345
    )
    monkeypatch.setattr(
        backend,
        "_execute_prefix",
        lambda _ticks: {
            "voltage": [-65.0, -65.0],
            "adaptation": [0.0, 0.0],
            "spikes": [1, 1],
        },
    )
    assert backend.step(0).spikes == (7, 1000)


@pytest.mark.skipif(
    os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
    reason="opt-in physical CUDA cross-backend acceptance",
)
def test_physical_explicit_ids_parallel_edges_and_delayed_replay() -> None:
    config = recurrent_inputs_to_mapping(_identified_parallel_inputs())
    cpu = CPUReferenceBackend()
    cuda = CUDABackend()
    cpu.initialize(config, 12345)
    cuda.initialize(config, 12345)

    assert cpu.run(1).steps[0].spikes == cuda.run(1).steps[0].spikes == (1000,)
    cpu_checkpoint, cuda_checkpoint = cpu.snapshot(), cuda.snapshot()
    cpu_continued, cuda_continued = cpu.run(4), cuda.run(4)
    assert compare_execution_backend_runs(cpu_continued, cuda_continued)["passed"]
    assert any(7 in step.spikes for step in cuda_continued.steps)

    restored_cpu, restored_cuda = CPUReferenceBackend(), CUDABackend()
    restored_cpu.restore(cpu_checkpoint)
    restored_cuda.restore(cuda_checkpoint)
    assert restored_cpu.run(4) == cpu_continued
    assert restored_cuda.run(4) == cuda_continued


@pytest.mark.skipif(
    os.environ.get("MHRN_TEST_CUDA_HARDWARE") != "1",
    reason="opt-in physical CUDA cross-backend acceptance",
)
def test_physical_cpu_cuda_cross_backend_d1_d2_parity() -> None:
    inputs = recurrent_fixture(n_neurons=129, ticks=100, model="pan_adex_5d")
    config = recurrent_inputs_to_mapping(inputs)
    cpu = CPUReferenceBackend()
    cuda = CUDABackend()
    cpu.initialize(config, 12345)
    cuda.initialize(config, 12345)

    reference = cpu.run(100)
    candidate = cuda.run(100)

    result = compare_execution_backend_runs(reference, candidate)
    assert result["passed"] is True

    # Backend identity is provenance and therefore intentionally differs.
    assert result["reference_fingerprint"] != result["candidate_fingerprint"]
