"""Read-only prospective GEN001-V2 review package; no simulation or approval.

This builds exact, inspectable schedules before any scientific run. The
checked-in package is a draft for human review, never a self-authorization.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict
from pathlib import Path
from typing import Any, cast

from src.core.neuron import NeuronConfig, NeuronModel
from src.research.generalization_episode_v2 import (
    ARMS,
    HOLDOUT_SCALES,
    Episode,
    EpisodePlan,
    Partition,
    Pulse,
)

PROTOCOL = "learning_generalization_episode_v2"
SEEDS = tuple(range(95101, 95121))
TICKS = 16
CHANNELS = 20
OUTPUTS = 2
TRAIN_PER_CLASS = 12
VALIDATION_PER_CLASS = 3
HOLDOUT_PER_CLASS = 4
TEACHER_TICK = 7
TEACHER_CURRENT = 100.0
REWARD = 1.0
MAX_EPISODES = 3900
MAX_TICKS = 62400
TIMEOUT_SECONDS = 900
MAX_RAW_BYTES = 256 * 1024**2
GIB = 1024**3
REVIEW_PATH = Path("research/proposals/PROPOSED-GEN001-V2-review.json")
STATUS = "DRAFT_NOT_PREREGISTERED"
FAMILIES = (tuple(range(12)), tuple(range(8, 20)))


def canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _hash(value: object) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def frozen_config() -> dict[str, Any]:
    """All effective native parameters fixed prospectively, not seed-calibrated."""
    neuron = NeuronConfig.isolated_reference(
        model=NeuronModel.IZHIKEVICH,
        dt_ms=1.0,
        a=0.02,
        b=0.2,
        c=-65.0,
        d=8.0,
        initial_v=-65.0,
        initial_u=-13.0,
        izhikevich_threshold=30.0,
        refractory_ticks=0,
    )
    return {
        "seed": 0,  # replaced by the exact per-seed manifest
        "dimensions": [5, 5, 1, 1, 1],
        "initial_neurons": 0,
        "max_neurons": 25,
        "simulation": {
            "dt_ms": 1.0,
            "ticks": TICKS,
            "max_delay": 4,
            "debug_invariants": True,
        },
        "neuron": neuron.to_dict(),
        "network": {
            "weight_min": 0.0,
            "weight_max": 1.0,
            "initial_connections_per_neuron": 0,
            "neighbour_radius": 0.0,
        },
        "topology": {
            "allow_self_connections": False,
            "allow_parallel_connections": False,
        },
        "energy": {"initial": 1.0, "spike_cost": 0.001, "affects_firing": False},
        "stdp": {
            "enabled": False,
            "a_plus": 0.1,
            "a_minus": 0.12,
            "tau_plus": 20.0,
            "tau_minus": 20.0,
            "min_weight": 0.0,
            "max_weight": 1.0,
            "enable_triplet": False,
            "enable_metaplasticity": False,
        },
        "eligibility": {"enabled": True, "tau_ticks": 200.0},
        "reward": {
            "enabled": True,
            "learning_rate": 0.5,
            "delay_ticks": 0,
            "clamp_weights": True,
            "reset_trace_after_reward": True,
            "trace_epsilon": 1e-12,
        },
        "learning_experiment": {"connection_delay_ticks": 1, "initial_weight": 0.05},
    }


def _rng(seed: int, stream: str) -> random.Random:
    return random.Random(
        int.from_bytes(
            hashlib.sha256(f"GEN001-V2-review:{seed}:{stream}".encode()).digest(), "big"
        )
    )


def role_mapping(seed: int) -> tuple[tuple[int, ...], tuple[int, int]]:
    if type(seed) is not int or seed not in SEEDS:
        raise ValueError("unregistered prospective seed")
    roles = list(range(CHANNELS))
    _rng(seed, "physical-role-permutation").shuffle(roles)
    # Balanced exactly ten each orientation; a fixed effect of output coordinate
    # cannot systematically equal the semantic family across this design.
    output = (0, 1) if seed % 2 else (1, 0)
    return tuple(roles), output


def review_plan(seed: int) -> EpisodePlan:
    """Exact prospective cue schedules. This function never steps a network."""
    roles, outputs = role_mapping(seed)
    episodes: list[Episode] = []
    splits: tuple[tuple[Partition, int, int], ...] = (
        ("train", TRAIN_PER_CLASS, 8),
        ("validation", VALIDATION_PER_CLASS, 7),
        ("holdout", HOLDOUT_PER_CLASS, 6),
    )
    for part, count, size in splits:
        wave = _rng(seed, f"{part}:wave")
        masks = (_rng(seed, f"{part}:mask0"), _rng(seed, f"{part}:mask1"))
        # Equal realized current/tick multiset in each matched class pair;
        # labels cannot leak through aggregate stimulus count/strength/timing.
        used: list[set[tuple[int, ...]]] = [set(), set()]
        local: list[Episode] = []
        for index in range(count):
            waveform = tuple(
                (wave.randrange(4), float(wave.choice((90, 100, 110))))
                for _ in range(size)
            )
            for family, pool in enumerate(FAMILIES):
                rng = masks[family]
                for _ in range(1000):
                    logical = tuple(sorted(rng.sample(pool, size)))
                    if logical not in used[family]:
                        used[family].add(logical)
                        break
                else:
                    raise ValueError("could not generate unique channel subset")
                physical = [roles[channel] for channel in logical]
                rng.shuffle(physical)
                pulses = tuple(
                    sorted(
                        Pulse(tick, channel, current)
                        for channel, (tick, current) in zip(
                            physical, waveform, strict=True
                        )
                    )
                )
                local.append(
                    Episode(f"{part}-{family}-{index}", part, outputs[family], pulses)
                )
        _rng(seed, f"{part}:order").shuffle(local)
        episodes.extend(local)
    plan = EpisodePlan(
        seed, CHANNELS, TICKS, TEACHER_TICK, TEACHER_CURRENT, REWARD, tuple(episodes)
    )
    validate_review_plan(plan)
    return plan


def validate_review_plan(plan: EpisodePlan) -> None:
    """Audit physical subset novelty and matching, not merely unique IDs."""
    plan.validate()
    if (
        plan.channels,
        plan.ticks,
        plan.teacher_tick,
        plan.teacher_current,
        plan.reward,
    ) != (CHANNELS, TICKS, TEACHER_TICK, TEACHER_CURRENT, REWARD):
        raise ValueError("reviewed fixed episode envelope mismatch")
    roles, outputs = role_mapping(plan.seed)
    families = tuple({roles[channel] for channel in family} for family in FAMILIES)
    subsets: set[frozenset[int]] = set()
    splits: tuple[tuple[Partition, int, int], ...] = (
        ("train", TRAIN_PER_CLASS, 8),
        ("validation", VALIDATION_PER_CLASS, 7),
        ("holdout", HOLDOUT_PER_CLASS, 6),
    )
    for part, count, size in splits:
        rows = {ep.episode_id: ep for ep in plan.partition(part)}
        if len(rows) != 2 * count:
            raise ValueError("wrong split budget")
        for i in range(count):
            waveforms: list[list[tuple[int, float]]] = []
            for family in (0, 1):
                ep = rows[f"{part}-{family}-{i}"]
                cue = frozenset(p.channel for p in ep.pulses)
                if (
                    ep.expected_output != outputs[family]
                    or len(cue) != size
                    or len(ep.pulses) != size
                    or not cue <= families[family]
                    or len(cue - families[1 - family]) < 2
                    or cue in subsets
                ):
                    raise ValueError(
                        "family, class mapping or unique-subset integrity failure"
                    )
                subsets.add(cue)
                waveforms.append(sorted((p.tick, p.current) for p in ep.pulses))
            if waveforms[0] != waveforms[1]:
                raise ValueError("class-correlated aggregate timing or current")


def _seed_package(seed: int) -> dict[str, Any]:
    plan = review_plan(seed)
    roles, outputs = role_mapping(seed)
    realized: list[dict[str, Any]] = []
    for ep in plan.episodes:
        for scale in HOLDOUT_SCALES if ep.partition == "holdout" else (1.0,):
            realized.append(
                {
                    "episode_id": ep.episode_id,
                    "partition": ep.partition,
                    "scale": scale,
                    "cue_sha256": ep.stimulus_sha256(scale),
                    "delivered_inputs": [asdict(p) for p in ep.realized(scale)],
                }
            )
    return {
        "seed": seed,
        "input_role_permutation": list(roles),
        "class_to_output": list(outputs),
        "physical_families": [
            [roles[channel] for channel in family] for family in FAMILIES
        ],
        "plan_sha256": plan.manifest_sha256(),
        "plan": asdict(plan),
        "realized": realized,
    }


def review_package() -> dict[str, Any]:
    """Exact content to present for human review before one-use local approval."""
    config = frozen_config()
    return {
        "schema": "MHRN_GEN001_V2_REVIEW_PACKAGE_V1",
        "protocol": PROTOCOL,
        "research_question": "RQ-GEN-001",
        "hypothesis": "H-GEN-001-A",
        "historical_preregistration": "PREREG-GEN-001",
        "status": STATUS,
        "execution_authorized": False,
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "scope": "Exploratory paired finite-schedule native two-target supervised association, not autonomous logic, continuous adaptation, real biology or independent replication.",
        "configuration": config,
        "config_sha256": _hash(config),
        "topology": {
            "native_cells": 22,
            "native_synapses": 40,
            "input_to_both_output_targets": True,
            "recurrence": False,
            "input_roles": "first 20 lexicographically enumerated coordinates; next two are outputs",
            "role_permutation": "seed-specific input roles and balanced class-to-output mapping",
            "episode_reset": "fresh network/dynamics/RNG/learning traces each episode; only native weight vector carries between train episodes; no cross-episode state",
            "weight_frozen_for_all_evaluation": True,
        },
        "calibration_boundary": "No native execution on any of these proposed seed schedules before human review and a source-specific one-use owner permit. No parameter tuning, schedule or outcome-rule selection on heldout or validation outcomes. Any separate calibration must use nonoverlapping seeds and a separately reviewed rationale.",
        "waveform_units": "dt=1 ms; each listed current is a single-tick native model input in internal current units, not an asserted physical biological current. Teacher is one tick at 7; reward submitted after observed teacher tick, immediate zero-delay.",
        "seed_design": {
            "seeds": list(SEEDS),
            "finite_prespecified_schedules": True,
            "random_population_sampling_claim": False,
            "collision_audit": "Check explicit integer seed lists in existing preregistrations at local preflight; this does not prove that no unrecorded past exploratory run used these values.",
            "seed_effect": "Independent deterministic schedule RNG substreams for roles, masks, matched waveforms and order. The initial weights/state are fixed, not independent biological realizations.",
        },
        "schedules": [_seed_package(seed) for seed in SEEDS],
        "conditions": {
            "baseline": "one common fresh native frozen-initial-weight probe for each validation and heldout schedule/scale; no teacher/reward/learning",
            "matched_arms": list(ARMS),
            "learning_on": "plain STDP disabled; reward/eligibility enabled; teacher at tick7, scalar reward1 after actual teacher tick; carry only weights",
            "learning_off": "same cues, teacher and reward submission, all plasticity disabled",
            "sham_replay": "same cues, teacher and immediate reward; clear eligibility/timing before reward; exact zero control weight changes required",
            "evaluation": "freeze post-training weights; fresh network, no teacher, reward or attached LearningEngine. Validation descriptive only. Diagnostic seen train cue separate; no evaluation-driven parameter changes.",
            "class_leakage": "Family-specific channel subsets are intended stimuli; waveform tick/current multiset identical within class pairs, class mapping balanced across outputs, labels never injected during evaluation, disjoint actual delivered cue hashes across partitions and scales plus novel physical subsets. Shared four channels out of each 12 family; size6 heldout contains >=2 exclusive channels by construction; physically ambiguous class labels excluded before launch.",
        },
        "metrics": {
            "primary": "exclusive native target classification on actual heldout cue traces (8 balanced episodes per seed per scale)",
            "failure": "wrong target, missing target or both targets responding; repeated spikes of only the correct target remain correct",
            "secondary": "validation accuracy, seen diagnostic cue accuracy separately, exact native plastic weight changes, per-family accuracy, teacher and spontaneous spikes",
            "scales": list(HOLDOUT_SCALES),
            "effect": "mean paired (on minus common baseline) minus (control minus common baseline) in accuracy; same baseline cancels exactly",
            "meaningful_effect": 0.125,
            "meaningful_effect_reason": "one additional correct decision per eight heldout cues; design-based practical threshold, not calibrated evidence or biological threshold",
            "absolute_accuracy_target": 0.75,
            "absolute_accuracy_reason": "six of eight average correct decisions; proposed practical benchmark, not an empirically estimated detectable effect",
            "descriptive_benchmark": "all three scales: mean on accuracy >=.75, each semantic family accuracy >=.75, mean gain over shared baseline >=.125, mean on-minus-control improvement >=.125 for both controls, and native weight change in at least one learning-on seed (report count). Use exact integer count comparisons; report valid negative if not met",
            "no_automatic_evidence": True,
        },
        "analysis": {
            "unit": "seed-level paired contrasts; each seed contributes equally, not pooled episode pseudoreplication",
            "family": "six predeclared one-sided comparisons: learning_on versus each matched control at each of three heldout scales",
            "descriptive": "per-seed integer correct counts and paired gains, absolute accuracies, family accuracies, mean contrast, threshold-wins >=1/8; prespecified practical target only",
            "exact_sign_flip_sensitivity": "enumerate sign flips of integer on-minus-control correct counts (2^20 equally weighted flips including zeros), one-sided tail sum >= observed; exact conditional only under sign-symmetry/pair-label exchangeability and independent seed units",
            "threshold_win_sensitivity": "one-sided exact Binomial(20,.5) tail for threshold-win count under independent null Pr(D>=1/8)<=.5; ties/smaller gains are failures, not dropped",
            "holm": "Holm adjustment across each six-comparison sensitivity family separately; alpha .05 diagnostic threshold only",
            "inference_limit": "The fixed deterministic seeds and mechanistically different arms do not establish random sampling, pair-label exchangeability or sign symmetry. Report sensitivity p-values explicitly conditional, no confirmatory inference or significance claim, even when threshold met. Human review must decide if a future randomized study justifies formal inference.",
        },
        "invalid_handling": {
            "negative": "wrong/no/multiple output, no gain, control matches treatment: retain as valid negative, continue",
            "invalid": "source/environment/authority mismatch, missing episode, teacher injection fails intended spike, wrong delivered events or trace hash, control weight changes, nonfinite state or incomplete raw data: stop safely, preserve partial raw and error receipt, mark remaining seeds NOT_RUN",
            "cohort": "all 20 complete valid paired seeds required; no retries, replacements, exclusions, imputation or only-success selection. Incomplete cohort retains descriptive valid subset with denominator, no family benchmark or sensitivity p-values.",
        },
        "resource_limits": {
            "seed_count": len(SEEDS),
            "train_per_seed_per_arm": TRAIN_PER_CLASS * 2,
            "validation_per_seed": VALIDATION_PER_CLASS * 2,
            "holdout_per_seed_per_scale": HOLDOUT_PER_CLASS * 2,
            "baseline_per_seed": 30,
            "episodes_per_seed": 195,
            "total_native_episodes": MAX_EPISODES,
            "maximum_native_ticks": MAX_TICKS,
            "single_worker_timeout_seconds": TIMEOUT_SECONDS,
            "maximum_worker_rss_bytes": 8 * GIB,
            "minimum_host_available_bytes": 4 * GIB,
            "minimum_free_disk_bytes": 4 * GIB,
            "maximum_raw_bytes": MAX_RAW_BYTES,
            "local_only": True,
            "no_network_or_external_ai": True,
        },
        "history_boundary": "Original frozen PREREG-GEN-001 and historical results remain byte-identical. V82b/V84 partial-cue results motivate selectivity, not calibration or an interchangeable protocol; their overlap/cue cardinality differs. This task uses two independently taught outputs and 4/12 (33.3%) family overlap with exact masked schedules; not XOR, autonomous Boolean learning, or open-ended general intelligence.",
        "approval_required": "Separate owner/human review of exact package and current clean source; source-bound CI and scoped gates; one-use local Windows THOMAS-PC authorization, no issuance from code. No registered scientific runner or dashboard activation in this candidate.",
    }


def package_sha256() -> str:
    return hashlib.sha256(canonical_json(review_package()) + b"\n").hexdigest()


def check_explicit_seed_collisions(root: Path) -> None:
    """Read only explicit preregistration lists; no experiment/raw inspection."""

    def explicit(value: object) -> set[int]:
        found: set[int] = set()
        if isinstance(value, dict):
            for key, sub in cast(dict[str, object], value).items():
                found.update(explicit(sub))
                if key.lower() in (
                    "seeds",
                    "explicit_seeds",
                    "seed_list",
                ) and isinstance(sub, list):
                    found.update(x for x in cast(list[object], sub) if type(x) is int)
        elif isinstance(value, list):
            for sub in cast(list[object], value):
                found.update(explicit(sub))
        return found

    directory = root / "research" / "preregistrations"
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError("missing or unsafe preregistration directory")
    for path in directory.rglob("*.json"):
        if (
            not path.is_file()
            or path.is_symlink()
            or not path.resolve().is_relative_to(directory.resolve())
            or path.stat().st_size > 4 * 1024**2
        ):
            raise ValueError("unsafe preregistration for seed collision audit")
        if explicit(json.loads(path.read_bytes())) & set(SEEDS):
            raise ValueError(f"explicit preregistration seed collision: {path.name}")


def load_exact_review_package(root: Path) -> dict[str, Any]:
    path = root / REVIEW_PATH
    if (
        not path.is_file()
        or path.is_symlink()
        or not path.resolve().is_relative_to(root.resolve())
        or path.stat().st_size > 4 * 1024**2
    ):
        raise ValueError("missing or unsafe prospective review package")
    expected = review_package()
    if path.read_bytes() != canonical_json(expected) + b"\n":
        raise ValueError("review package differs from exact prospective design")
    check_explicit_seed_collisions(root)
    return expected
