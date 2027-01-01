"""Facade used by the dashboard and CLI to access Playground capabilities."""

from __future__ import annotations

from dataclasses import replace
from typing import Any, Callable, Mapping, cast

from .analysis import ensemble_summary
from .builder.session import PlaygroundSession
from .cancellation import CancellationToken
from .closed_loop import closed_loop_catalog
from .cuda import compiler_catalog, cpu_determinism_summary, parity_contract
from .geometry import geometry_literature_context
from .models import PlaygroundConfig
from .neural_io import CODEC_CATALOG, DECODER_CATALOG
from .pan import axis_schema, pan_literature_context, pan_research_candidates
from .persist.session_recorder import list_session_page, record_session
from .persist.session_replayer import replay_session
from .registry.neuron_models import NEURON_MODELS
from .registry.plasticity_rules import PLASTICITY_RULES
from .registry.readouts import READOUTS
from .registry.stimulus_generators import STIMULUS_REGISTRY
from .registry.synapse_models import SYNAPSE_MODELS
from .registry.topology_generators import TOPOLOGY_REGISTRY


def catalog() -> dict[str, object]:
    topology_notes = {
        "geometric_5d": (
            "Exploratory geometry with independent xyz Cartesian coordinates "
            "and cyclic torus coordinates a/b. State dimensions remain separate."
        ),
        "mhrn_5d": "Native MHRN (x,y,z,d4,d5) packing contract; default because it mirrors the MHRN architecture, not because it is superior.",
        "mhrn_5d_distance": "Native MHRN 5D coordinates with distance-bounded connectivity.",
        "mhrn_5d_neighbourhood": "Native MHRN 5D coordinates with k-nearest connectivity.",
        "generic_nd": "Generic N-dimensional grid (1..32D).",
        "generic_nd_distance": "Generic N-dimensional distance graph (1..32D).",
        "generic_nd_knn": "Generic N-dimensional k-nearest graph (1..32D).",
        "mhrn_experimental_nd": "Experimental extension of MHRN coordinate semantics beyond 5D; explicit tuple IDs, not canonical packed Brain5D storage.",
        "mhrn_experimental_nd_distance": "Experimental >5D MHRN-style geometry with distance connectivity; non-canonical tuple representation.",
        "mhrn_experimental_nd_neighbourhood": "Experimental >5D MHRN-style geometry with k-neighbour connectivity; non-canonical tuple representation.",
    }
    models: list[dict[str, object]] = []
    for model in NEURON_MODELS.values():
        descriptor = model.descriptor()
        descriptor["available"] = True
        descriptor["executable"] = True
        descriptor["execution_status"] = "EXECUTABLE_REFERENCE"
        models.append(descriptor)

    synapses: list[dict[str, object]] = []
    for item in SYNAPSE_MODELS.values():
        descriptor = dict(item)
        descriptor["executable"] = bool(descriptor.get("available", False))
        descriptor["execution_status"] = (
            "EXECUTABLE_REFERENCE"
            if descriptor["executable"]
            else "CATALOG_ONLY_NOT_IMPLEMENTED"
        )
        synapses.append(descriptor)

    plasticity: list[dict[str, object]] = []
    for item in PLASTICITY_RULES.values():
        descriptor = dict(item)
        descriptor["executable"] = bool(descriptor.get("available", False))
        descriptor["execution_status"] = (
            "EXECUTABLE_REFERENCE"
            if descriptor["executable"]
            else "CATALOG_ONLY_NOT_IMPLEMENTED"
        )
        plasticity.append(descriptor)

    experimental_topologies = {
        "mhrn_experimental_nd",
        "mhrn_experimental_nd_distance",
        "mhrn_experimental_nd_neighbourhood",
    }
    topologies: list[dict[str, object]] = []
    for name in TOPOLOGY_REGISTRY:
        topology_descriptor: dict[str, object] = {
            "name": name,
            "available": True,
            "executable": True,
            "execution_status": "EXECUTABLE_REFERENCE",
            "note": topology_notes.get(name, "Exploratory network building block."),
        }
        if name in experimental_topologies:
            topology_descriptor.update(
                {
                    "min_dimensions": 6,
                    "execution_status": "EXECUTABLE_REFERENCE_IF_DIMENSIONS_GT_5",
                    "note": f"{topology_descriptor['note']} Requires dimensions > 5; at 5D this entry is catalog-only.",
                }
            )
        topologies.append(topology_descriptor)

    return {
        "class": "PLAYGROUND",
        "scientific_evidence": False,
        "models": models,
        "synapses": synapses,
        "plasticity": plasticity,
        "topologies": topologies,
        "stimuli": [
            {
                "name": name,
                "available": True,
                "executable": True,
                "execution_status": "EXECUTABLE_REFERENCE",
            }
            for name in STIMULUS_REGISTRY
        ],
        "readouts": [
            {
                "name": name,
                "available": True,
                "executable": True,
                "execution_status": "EXECUTABLE_REFERENCE",
            }
            for name in READOUTS
        ],
        "analyses": [
            "ISI / CV(ISI)",
            "burst intervals",
            "first-spike / response latency",
            "persistence / propagation proxy",
            "synchrony / Fano",
            "population frequency spectrum",
            "degree distribution / hubs",
            "clustering / path length / components",
            "reciprocal and three-cycle motifs",
            "edge-distance distribution",
            "weight change / potentiation / depression / saturation",
            "structural additions / removals",
            "PCA explained variance / effective dimensionality",
            "seed-to-seed ensemble variation",
            "runtime / neuron updates / spikes per second",
            "PAN health / energy / apoptosis diagnostics",
            "PAN hyperstate population vector / bundle",
            "PAN closed-loop feedback magnitude",
            "settings-derived gate schematic",
            "dual event/continuous clock diagnostics",
            "switchable EVENT_ONLY / TICK_ONLY / HYBRID_AUTO execution diagnostics",
            "bounded generative growth/pruning diagnostics",
            "CUDA memory-budget estimate / SSD offload telemetry",
            "geometric xyz/toroidal edge decomposition",
            "geometry Moran's-I autocorrelation",
            "xyz-only conduction-delay diagnostics",
            "neural I/O boundary / codec / projection / readout diagnostics",
            "functional thalamic relay / attention gating diagnostics",
            "hybrid cortical layer assignment / gain-plasticity diagnostics",
            "reward-modulated behavioral policy learning diagnostics",
            "QUERY / WAIT / RESPONSE / TIMEOUT lifecycle tracing",
        ],
        "robustness_controls": [
            "seed ensemble",
            "coordinate shuffle control",
            "random graph control",
            "dimension ablation",
            "neuron dropout / lesion",
            "stimulus perturbation",
        ],
        "pan": {
            "available": True,
            "classification": "PLAYGROUND_PAN",
            "scientific_evidence": False,
            "pid_status": "NOT_IMPLEMENTED",
            "gate_generation_status": "IMPLEMENTED_REFERENCE",
            "dual_clock_status": "IMPLEMENTED_REFERENCE",
            "switchable_execution_status": "IMPLEMENTED_REFERENCE",
            "execution_modes": ["EVENT_ONLY", "TICK_ONLY", "HYBRID_AUTO"],
            "execution_equivalence": "NOT_MATHEMATICALLY_EQUIVALENT",
            "execution_transition_check": "SHARED_STATE_INTEGRITY_ONLY",
            "generative_growth_status": "IMPLEMENTED_FIXED_CAPACITY_REFERENCE",
            "cuda_backend_status": "GATE_CODEGEN_REFERENCE_IMPLEMENTED_GPU_EXECUTION_NOT_CLAIMED",
            "persistent_cuda_kernel_status": "COOPERATIVE_SOURCE_SCAFFOLD_IMPLEMENTED_NOT_EXECUTED",
            "dynamic_parallelism_status": "NOT_USED_STRUCTURAL_BARRIER_PHASE_REQUIRED",
            "hardware_coupling_status": "NOT_IMPLEMENTED_EXPLORATORY_IDEA",
            "thermal_feedback_status": "NOT_IMPLEMENTED_EXPLORATORY_IDEA",
            "thalamic_gating_status": "IMPLEMENTED_FUNCTIONAL_REFERENCE",
            "cortical_layers_status": "IMPLEMENTED_FIXED_LABEL_PLASTIC_GAIN_REFERENCE",
            "behavioral_learning_status": "IMPLEMENTED_ACTIVITY_GUARDED_REWARD_POLICY_REFERENCE",
            "pan_adex_bootstrap_status": "IMPLEMENTED_REFERENCE",
            "pan_adex_threshold_mv": -20.0,
            "pan_adex_v_t_mv": -55.0,
            "default_pan_bias_current": 10.0,
            "live_session_status": "IMPLEMENTED_IN_PROCESS_STATEFUL_REFERENCE",
            "stick_figure_sandbox_status": "IMPLEMENTED_REFERENCE",
            "meta_learning_status": "IMPLEMENTED_CONTEXT_POLICY_REFERENCE",
            "knowledge_base_status": "IMPLEMENTED_HASH_VECTOR_AND_FILE_INDEX",
            "night_run_status": "IMPLEMENTED_BOUNDED_RESUMABLE_REFERENCE",
            "night_checkpoint_status": "PAN_STATE_POLICY_KB_RESUMABLE",
            "night_analysis_status": "IMPLEMENTED_DESCRIPTIVE_ONLY",
            "sandbox_audio_status": "SYNTHETIC_ACTIVITY_PROXY_ONLY",
            "sandbox_llm_status": "EXISTING_GATEWAY_INTERFACE_REQUIRED",
            "behavior_storage_principle": "POLICY_PARAMETERS_NOT_RAW_PAYLOADS",
            "existing_interfaces_reused": True,
            "information_axis": "local_surprise_proxy_not_PID",
            "default_axes": axis_schema(10),
            "research_candidates": pan_research_candidates(),
            "literature_context": pan_literature_context(),
            "note": (
                "Exploratory PAN layer only. Any research transition requires "
                "a new hypothesis, preregistration, freeze and canonical rerun."
            ),
        },
        "closed_loop": closed_loop_catalog(),
        "cuda_gate_compiler": compiler_catalog(),
        "cuda_parity": parity_contract(),
        "neural_io": {
            "available": True,
            "classification": "PLAYGROUND_NEURAL_IO",
            "scientific_evidence": False,
            "exact_payload_outside_snn": True,
            "boundary_principle": "Payload != Neural Representation",
            "architecture_principle": ("Codec != GatewayTopology != GatewayLearning"),
            "roles": [
                "ASSOCIATIVE",
                "AFFERENT",
                "EFFERENT",
                "GATEWAY_AFFERENT",
                "GATEWAY_EFFERENT",
            ],
            "phases": ["IDLE", "QUERY", "WAIT", "RESPONSE", "TIMEOUT"],
            "codecs": [dict(item) for item in CODEC_CATALOG],
            "decoders": [dict(item) for item in DECODER_CATALOG],
            "network_area_adapter": (
                "src.embodiment.neural_symbiosis.NetworkAreaAdapter"
            ),
            "shared_query_response_layout": {
                "logical_shape": [100, 100],
                "logical_channels": 10_000,
                "status": "EXPERIMENTAL_CONCEPT_NOT_ALLOCATED_IN_PLAYGROUND",
            },
            "tool_plane_execution": False,
            "actuator_execution": False,
            "gateway_action_selection_status": "NOT_IMPLEMENTED",
            "external_gateway_action_selection_status": "NOT_IMPLEMENTED",
            "playground_internal_policy_selection_status": "IMPLEMENTED_REFERENCE",
            "external_round_trip_status": "NOT_IMPLEMENTED",
            "lifecycle_status": "REFERENCE_STATE_MACHINE_ONLY",
            "note": (
                "Reference implementation of the postulated MHRN Gateway "
                "Neural Interface. Exact payloads stay outside the SNN."
            ),
        },
        "geometry": {
            "available": True,
            "classification": "PLAYGROUND_GEOMETRY",
            "scientific_evidence": False,
            "state_space_independent": True,
            "geometry_dimensions": 5,
            "axes": ["x", "y", "z", "a", "b"],
            "topological_manifold": "torus_S1_x_S1",
            "klein_bottle_status": "NOT_IMPLEMENTED",
            "modes": ["mixed_additive", "shortcut_union"],
            "activity_dependent_positioning_status": "NOT_IMPLEMENTED",
            "neurogenesis_status": "NOT_IMPLEMENTED",
            "literature_context": geometry_literature_context(),
        },
        "limits": {
            "n_neurons": 1024,
            "edges": 20_000,
            "ticks": 2048,
            "dimensions": 32,
            "ensemble_runs": 8,
            "cuda_budget_mb": 16384,
            "default_cuda_budget_mb": 2048,
            "hardware_profiles": ["reference_cpu", "cuda_8gb_balanced_plan"],
        },
        "governance": {
            "promotion_path": "none",
            "registry_visible": False,
            "maturity_contributing": False,
            "canonical_reexecution_required": True,
        },
    }


def _single(
    config: PlaygroundConfig,
    cancellation_token: CancellationToken | None = None,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
) -> dict[str, object]:
    return PlaygroundSession(
        config,
        cancellation_token=cancellation_token,
        progress_callback=progress_callback,
    ).run()


def run(
    payload: Mapping[str, object],
    cancellation_token: CancellationToken | None = None,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
) -> dict[str, object]:
    config = PlaygroundConfig.from_mapping(payload)
    # No member of a requested ensemble is persisted as a complete result until
    # every member has finished. The result explicitly identifies the primary
    # raw trajectory and separate compact seed-to-seed records.
    ensemble: list[dict[str, object]] = []
    for offset in range(config.ensemble_runs):
        if cancellation_token is not None:
            cancellation_token.raise_if_cancelled()
        ensemble.append(
            _single(
                replace(
                    config, seed=config.seed + offset, ensemble_runs=1, persist=False
                ),
                cancellation_token,
                progress_callback,
            )
        )
    if cancellation_token is not None:
        cancellation_token.raise_if_cancelled()
    primary = ensemble[0]
    primary["run_status"] = "completed"
    primary["config"] = config.to_dict()
    if config.ensemble_runs > 1:
        summary = ensemble_summary(ensemble)
        summary.update(
            {
                "requested_runs": config.ensemble_runs,
                "completed_runs": len(ensemble),
                "primary_raw_seed": config.seed,
                "members": [
                    {
                        "seed": config.seed + offset,
                        "session_id": item["session_id"],
                        "metrics": item.get("metrics"),
                        "raw_trajectory_retained": offset == 0,
                    }
                    for offset, item in enumerate(ensemble)
                ],
            }
        )
        primary["ensemble"] = summary
    if config.persist:
        # Keep the externally returned and persisted scientific fields equal;
        # the local path receipt is added only after the successful write.
        path = record_session(str(primary["session_id"]), primary)
        primary["persisted_path"] = str(path)
    return primary


def determinism(payload: Mapping[str, object]) -> dict[str, object]:
    """Run the same bounded CPU Playground configuration twice and compare it."""

    config_payload = dict(payload)
    config_payload["neuron_backend"] = "cpu"
    config_payload["persist"] = False
    config_payload["ensemble_runs"] = 1
    config_payload["freeze_actions"] = False
    config_payload["frozen_action_sequence"] = []
    config_payload["freeze_rewards"] = False
    config_payload["frozen_reward_sequence"] = []
    config_payload["parity_reference_commit"] = ""

    first = run(config_payload)
    second = run(config_payload)
    summary = cpu_determinism_summary(first, second)

    closed_loop = first.get("closed_loop")
    loop_map: Mapping[str, Any] = {}
    if isinstance(closed_loop, Mapping):
        loop_map = cast(Mapping[str, Any], closed_loop)
    summary["reference"] = {
        "seed": config_payload.get("seed"),
        "ticks": config_payload.get("ticks"),
        "action_sequence": list(loop_map.get("action_history") or []),
        "reward_sequence": list(loop_map.get("reward_history") or []),
    }
    summary["note"] = (
        "CPU reference check only. A passing result does not establish "
        "CPU/CUDA parity or scientific evidence."
    )
    return summary


def robustness(
    payload: Mapping[str, object],
    cancellation_token: CancellationToken | None = None,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
) -> dict[str, object]:
    """Run bounded exploratory controls without producing scientific evidence."""

    base = PlaygroundConfig.from_mapping(payload)
    base = replace(base, ensemble_runs=1, persist=False)
    primary = _single(base, cancellation_token, progress_callback)
    controls: dict[str, object] = {}

    controls["coordinate_shuffle"] = _single(
        replace(base, topology="5d_shuffled", dimensions=5),
        cancellation_token,
        progress_callback,
    )
    controls["random_graph"] = _single(
        replace(base, topology="random_graph", dimensions=2),
        cancellation_token,
        progress_callback,
    )

    ablations: list[dict[str, object]] = []
    for dimensions in sorted({2, 3, max(1, base.dimensions - 1), base.dimensions}):
        ablations.append(
            _single(
                replace(
                    base,
                    topology="generic_nd",
                    dimensions=dimensions,
                    seed=base.seed + 100 + dimensions,
                ),
                cancellation_token,
                progress_callback,
            )
        )
    dimension_ablation: list[dict[str, object]] = []
    for item in ablations:
        topology_value = item.get("topology")
        dimensions_value = (
            cast(Mapping[str, object], topology_value).get("dimensions")
            if isinstance(topology_value, Mapping)
            else None
        )
        dimension_ablation.append(
            {
                "dimensions": dimensions_value,
                "metrics": item.get("metrics"),
            }
        )
    controls["dimension_ablation"] = dimension_ablation

    reduced_n = max(2, int(base.n_neurons * 0.8))
    reduced_budget = max(
        reduced_n,
        min(base.edge_budget, reduced_n * (reduced_n - 1)),
    )
    controls["neuron_dropout_20pct"] = _single(
        replace(
            base,
            n_neurons=reduced_n,
            edge_budget=reduced_budget,
            seed=base.seed + 201,
        ),
        cancellation_token,
        progress_callback,
    )

    controls["stimulus_perturbation"] = _single(
        replace(
            base,
            stimulus_current=min(500.0, base.stimulus_current * 1.1 + 0.1),
            seed=base.seed + 301,
        ),
        cancellation_token,
        progress_callback,
    )

    def summary(item: object) -> object:
        if isinstance(item, dict):
            record = cast(dict[str, Any], item)
            if "metrics" in record:
                topology = record.get("topology")
                topology_map = (
                    cast(dict[str, Any], topology) if isinstance(topology, dict) else {}
                )
                return {
                    "metrics": record.get("metrics"),
                    "analysis": record.get("analysis"),
                    "topology": {
                        "name": topology_map.get("name"),
                        "dimensions": topology_map.get("dimensions"),
                    },
                }
            return record
        return item

    return {
        "manifest": primary["manifest"],
        "classification": "PLAYGROUND_ROBUSTNESS",
        "scientific_evidence": False,
        "primary": summary(primary),
        "controls": {
            key: (
                [summary(value) for value in cast(list[object], item)]
                if isinstance(item, list)
                else summary(item)
            )
            for key, item in controls.items()
        },
        "note": (
            "Exploratory robustness controls only. These are not matched, "
            "preregistered or evidence-eligible comparisons."
        ),
    }


def sessions(*, page: int = 1, limit: int = 100) -> dict[str, object]:
    return {
        "class": "PLAYGROUND",
        "scientific_evidence": False,
        **list_session_page(page=page, limit=limit),
    }


def replay(session_id: str) -> dict[str, object]:
    return replay_session(session_id)
