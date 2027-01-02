"""Experimental optional mechanisms and config extensions, CPU references.

Existing Core sidecars remain intact. These are engineering hypotheses, not
biological simulations or canonical runtime integration.
"""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass, field, fields, is_dataclass
from typing import Any, TypeVar

T = TypeVar("T")
MODULATORS = ("dopamine", "serotonin", "acetylcholine", "norepinephrine")


def _number(value: float, lower: float, upper: float, name: str) -> None:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not lower <= value <= upper
    ):
        raise ValueError(f"{name} must be finite in [{lower}, {upper}]")


def _integer(value: int, lower: int, upper: int, name: str) -> None:
    if type(value) is not int or not lower <= value <= upper:
        raise ValueError(f"{name} must be an integer in [{lower}, {upper}]")


def _boolean(value: bool, name: str) -> None:
    if type(value) is not bool:
        raise ValueError(f"{name} must be Boolean")


def _strict(cls: type[T], settings: dict[str, Any]) -> T:
    if not isinstance(settings, dict):
        raise ValueError("configuration group must be an object")
    if not is_dataclass(cls):
        raise TypeError("configuration group must be a dataclass")
    unknown = set(settings) - {item.name for item in fields(cls)}
    if unknown:
        raise ValueError(f"unknown {cls.__name__} keys: {sorted(unknown)}")
    return cls(**settings)


@dataclass(frozen=True)
class AstrocyteExtensionConfig:
    enabled: bool = False
    calcium_threshold: float = 0.6
    calcium_decay: float = 0.98
    calcium_gain: float = 0.1
    tau_recovery_ticks: int = 100
    uptake_rate: float = 0.05
    gliotransmitter_release_probability: float = 0.1
    gliotransmitter_gain: float = 0.1
    seed: int = 42

    def __post_init__(self) -> None:
        _boolean(self.enabled, "astrocyte enabled")
        for key in (
            "calcium_threshold",
            "calcium_decay",
            "calcium_gain",
            "uptake_rate",
            "gliotransmitter_release_probability",
            "gliotransmitter_gain",
        ):
            _number(getattr(self, key), 0, 1, key)
        _integer(self.tau_recovery_ticks, 1, 1_000_000, "tau_recovery_ticks")
        _integer(self.seed, 0, 2**32 - 1, "seed")


@dataclass
class AstrocyteExtensionReference:
    config: AstrocyteExtensionConfig
    calcium: float = 0.0
    resource: float = 1.0
    releases: int = 0
    _rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._rng = random.Random(self.config.seed)

    def tick(self, activity: float) -> float:
        _number(activity, 0, 1, "activity")
        c = self.config
        if not c.enabled:
            return 1.0
        self.calcium = min(
            1.0, self.calcium * c.calcium_decay + activity * c.calcium_gain
        )
        self.resource = min(
            1.0, self.resource + (1 - self.resource) / c.tau_recovery_ticks
        )
        if (
            self.calcium >= c.calcium_threshold
            and self._rng.random() < c.gliotransmitter_release_probability
        ):
            gain = c.gliotransmitter_gain * self.resource
            self.resource = max(0.0, self.resource - c.uptake_rate)
            self.releases += 1
            return 1.0 + gain
        return 1.0


@dataclass(frozen=True)
class ModulatorChannelConfig:
    enabled: bool = False
    baseline_level: float = 0.0
    phasic_burst: float = 0.1
    decay: float = 0.95
    plasticity_gain: float = 0.0
    excitability_gain: float = 0.0
    effect: str = "both"

    def __post_init__(self) -> None:
        _boolean(self.enabled, "modulator enabled")
        for key in ("baseline_level", "phasic_burst", "decay"):
            _number(getattr(self, key), 0, 1, key)
        for key in ("plasticity_gain", "excitability_gain"):
            _number(getattr(self, key), -1, 1, key)
        if self.effect not in ("plasticity", "excitability", "both"):
            raise ValueError("unsupported modulation effect")


@dataclass
class NeuromodulatorReference:
    channels: dict[str, ModulatorChannelConfig]
    levels: dict[str, float] = field(init=False)

    def __post_init__(self) -> None:
        if set(self.channels) != set(MODULATORS):
            raise ValueError("all four explicit modulator channels required")
        self.levels = {
            key: value.baseline_level for key, value in self.channels.items()
        }

    def tick(self, impulses: dict[str, float]) -> dict[str, float]:
        if set(impulses) - set(MODULATORS):
            raise ValueError("unknown modulator input")
        for key, value in impulses.items():
            _number(value, -1, 1, key)
        plasticity = excitability = 1.0
        for key in MODULATORS:
            c = self.channels[key]
            if not c.enabled:
                continue
            self.levels[key] = max(
                0.0,
                min(
                    1.0,
                    c.baseline_level
                    + (self.levels[key] - c.baseline_level) * c.decay
                    + impulses.get(key, 0.0) * c.phasic_burst,
                ),
            )
            if c.effect in ("both", "plasticity"):
                plasticity += c.plasticity_gain * self.levels[key]
            if c.effect in ("both", "excitability"):
                excitability += c.excitability_gain * self.levels[key]
        return {
            "plasticity_gain": max(0.0, min(2.0, plasticity)),
            "excitability_gain": max(0.0, min(2.0, excitability)),
        }


@dataclass(frozen=True)
class DendriteExtensionConfig:
    enabled: bool = False
    mode: str = "linear"
    branches: int = 2
    dendritic_spike_threshold: float = 0.6
    nmda_plateau_duration_ticks: int = 5
    nmda_plateau_gain: float = 0.2
    dendritic_branch_coupling: float = 0.05
    integration_decay: float = 0.9

    def __post_init__(self) -> None:
        _boolean(self.enabled, "dendrite enabled")
        if self.mode not in ("linear", "nmda_plateau", "calcium_spike"):
            raise ValueError("unsupported dendritic reference mode")
        _integer(self.branches, 1, 4096, "branches")
        _integer(self.nmda_plateau_duration_ticks, 1, 100000, "plateau duration")
        for key in (
            "dendritic_spike_threshold",
            "nmda_plateau_gain",
            "dendritic_branch_coupling",
            "integration_decay",
        ):
            _number(getattr(self, key), 0, 1, key)


@dataclass
class DendriteExtensionReference:
    config: DendriteExtensionConfig
    state: list[float] = field(init=False)
    plateau: list[int] = field(init=False)

    def __post_init__(self) -> None:
        self.state = [0.0] * self.config.branches
        self.plateau = [0] * self.config.branches

    def tick(self, inputs: tuple[float, ...]) -> float:
        c = self.config
        if len(inputs) != c.branches:
            raise ValueError("branch count mismatch")
        for value in inputs:
            _number(value, -1, 1, "dendritic input")
        if not c.enabled:
            return sum(inputs) / len(inputs)
        old = self.state.copy()
        average = sum(old) / len(old)
        output = []
        for i, current in enumerate(inputs):
            value = max(
                -1.0,
                min(
                    1.0,
                    old[i] * c.integration_decay
                    + current
                    + c.dendritic_branch_coupling * (average - old[i]),
                ),
            )
            if (
                c.mode == "nmda_plateau"
                and value >= c.dendritic_spike_threshold
                and self.plateau[i] == 0
            ):
                self.plateau[i] = c.nmda_plateau_duration_ticks
            if c.mode == "calcium_spike" and value >= c.dendritic_spike_threshold:
                value = min(1.0, value + c.nmda_plateau_gain)
            if self.plateau[i]:
                value = min(1.0, value + c.nmda_plateau_gain)
                self.plateau[i] -= 1
            self.state[i] = value
            output.append(value)
        return sum(output) / len(output)


@dataclass(frozen=True)
class PlasticityInteractionConfig:
    mode: str = "sequential"
    rule_order: tuple[str, ...] = ("stdp", "homeostasis", "structural")
    structural_plasticity_trigger: str = "homeostatic_error"
    homeostatic_scaling_target_hz: float = 5.0
    weight_min: float = 0.0
    weight_max: float = 1.0

    def __post_init__(self) -> None:
        if self.mode not in ("sequential", "concurrent", "hierarchical"):
            raise ValueError("invalid interaction mode")
        if (
            set(self.rule_order) != {"stdp", "homeostasis", "structural"}
            or len(self.rule_order) != 3
        ):
            raise ValueError("all three unique rules required")
        if self.structural_plasticity_trigger not in (
            "homeostatic_error",
            "novelty",
            "reward",
        ):
            raise ValueError("unknown structural trigger")
        _number(self.homeostatic_scaling_target_hz, 0, 10000, "homeostatic target")
        _number(self.weight_min, -1000, 1000, "weight_min")
        _number(self.weight_max, self.weight_min, 1000, "weight_max")


def coordinate_proposals(
    weight: float, deltas: dict[str, float], config: PlasticityInteractionConfig
) -> float:
    """Combine proposed deltas, not native structural graph mutations."""
    _number(weight, config.weight_min, config.weight_max, "weight")
    if set(deltas) - set(config.rule_order):
        raise ValueError("unknown plasticity rule")
    for value in deltas.values():
        _number(value, -1000, 1000, "delta")

    def clamp(value: float) -> float:
        return max(config.weight_min, min(config.weight_max, value))

    if config.mode == "concurrent":
        return clamp(weight + sum(deltas.get(rule, 0.0) for rule in config.rule_order))
    for rule in config.rule_order:
        delta = deltas.get(rule, 0.0)
        if delta:
            weight = clamp(weight + delta)
            if config.mode == "hierarchical":
                break
    return weight


@dataclass(frozen=True)
class LearningApproachConfig:
    learning_rule_type: str = "stdp"
    predictive_coding_error_tolerance: float = 0.01
    nudging_phase_duration_ticks: int = 20
    surrogate_gradient_type: str = "fast_sigmoid"
    surrogate_gradient_scale: float = 1.0

    def __post_init__(self) -> None:
        if self.learning_rule_type not in (
            "stdp",
            "predictive_coding",
            "equilibrium_propagation",
            "surrogate_gradient",
        ):
            raise ValueError("unknown learning approach")
        if self.surrogate_gradient_type not in ("arctan", "sigmoid", "fast_sigmoid"):
            raise ValueError("unknown surrogate gradient")
        _number(self.predictive_coding_error_tolerance, 0, 1, "error tolerance")
        _integer(self.nudging_phase_duration_ticks, 1, 1000000, "nudging duration")
        _number(self.surrogate_gradient_scale, 0.001, 1000, "surrogate scale")


def surrogate_derivative(value: float, config: LearningApproachConfig) -> float:
    _number(value, -1000, 1000, "gradient input")
    k = config.surrogate_gradient_scale
    if config.surrogate_gradient_type == "arctan":
        return k / (1 + (math.pi * k * value / 2) ** 2) / 2
    if config.surrogate_gradient_type == "sigmoid":
        exp = math.exp(-abs(k * value))
        return k * exp / ((1 + exp) ** 2)
    return 1 / ((1 + k * abs(value)) ** 2)


@dataclass(frozen=True)
class PopulationEncodingConfig:
    population_size: int = 16
    population_overlap: float = 0.25
    population_noise_sigma: float = 0.0
    seed: int = 42

    def __post_init__(self) -> None:
        _integer(self.population_size, 2, 4096, "population size")
        _number(self.population_overlap, 0.001, 1, "population overlap")
        _number(self.population_noise_sigma, 0, 1, "population noise")
        _integer(self.seed, 0, 2**32 - 1, "seed")


def encode_population(
    value: float, config: PopulationEncodingConfig, sample: int = 0
) -> tuple[float, ...]:
    _number(value, 0, 1, "normalized input")
    _integer(sample, 0, 2**32 - 1, "sample")
    rng = random.Random(config.seed + sample)
    width = config.population_overlap
    return tuple(
        max(
            0.0,
            min(
                1.0,
                math.exp(
                    -0.5 * ((value - i / (config.population_size - 1)) / width) ** 2
                )
                + rng.gauss(0, config.population_noise_sigma),
            ),
        )
        for i in range(config.population_size)
    )


@dataclass(frozen=True)
class ExchangeConfig:
    export_format: str = "mhrn_json"

    def __post_init__(self) -> None:
        if self.export_format not in ("mhrn_json", "pynn", "neuroml"):
            raise ValueError("unsupported exchange format")


@dataclass(frozen=True)
class AnalogThresholdConfig:
    enabled: bool = False
    mode: str = "linear"
    base_threshold: float = 99.0
    threshold_min: float = 0.0
    threshold_max: float = 255.0
    norepinephrine_baseline: float = 1.0
    norepinephrine_gain: float = 5.0
    membership_width: float = 50.0

    def __post_init__(self) -> None:
        _boolean(self.enabled, "analog threshold enabled")
        if self.mode not in ("hard", "linear", "sigmoid"):
            raise ValueError("invalid threshold membership mode")
        _number(self.threshold_min, 0, 255, "minimum threshold")
        _number(self.threshold_max, self.threshold_min, 255, "maximum threshold")
        _number(
            self.base_threshold,
            self.threshold_min,
            self.threshold_max,
            "base threshold",
        )
        _number(self.norepinephrine_baseline, 0, 2, "modulator baseline")
        _number(self.norepinephrine_gain, -255, 255, "modulator threshold gain")
        _number(self.membership_width, 0.001, 255, "membership width")


def analog_threshold(
    value: float, norepinephrine: float, config: AnalogThresholdConfig
) -> dict[str, float | bool]:
    """Bounded deterministic fuzzy activation; binary spike remains distinct."""
    _number(value, 0, 255, "analog input")
    _number(norepinephrine, 0, 2, "normalized modulator")
    threshold = config.base_threshold
    if config.enabled:
        threshold = max(
            config.threshold_min,
            min(
                config.threshold_max,
                threshold
                - config.norepinephrine_gain
                * (norepinephrine - config.norepinephrine_baseline),
            ),
        )
    margin = value - threshold
    spike = margin > 0
    if not config.enabled or config.mode == "hard":
        membership = float(spike)
    elif config.mode == "linear":
        membership = max(0.0, min(1.0, 0.5 + margin / config.membership_width))
    else:
        z = margin / config.membership_width
        membership = 1 / (1 + math.exp(-max(-60, min(60, z))))
    return {"effective_threshold": threshold, "membership": membership, "spike": spike}


@dataclass(frozen=True)
class ActivityWindowConfig:
    enabled: bool = False
    target_hz: int = 50
    activity_cutoff: float = 0.05
    max_idle_stride_ticks: int = 5

    def __post_init__(self) -> None:
        _boolean(self.enabled, "activity window enabled")
        _integer(self.target_hz, 1, 1000, "wall clock target")
        _number(self.activity_cutoff, 0, 1, "activity cutoff")
        _integer(self.max_idle_stride_ticks, 1, 1000, "idle stride")


def suggested_window(
    activity: float, pending_event: bool, config: ActivityWindowConfig
) -> int:
    """Proposal only: no logical ticks or state evolution are skipped."""
    _number(activity, 0, 1, "activity")
    _boolean(pending_event, "event pending")
    if not config.enabled or pending_event or activity >= config.activity_cutoff:
        return 1
    return config.max_idle_stride_ticks


def extension_config_contract() -> dict[str, Any]:
    groups = {
        "astrocyte": AstrocyteExtensionConfig,
        "neuromodulator_channel": ModulatorChannelConfig,
        "dendrite": DendriteExtensionConfig,
        "plasticity_interaction": PlasticityInteractionConfig,
        "learning": LearningApproachConfig,
        "population_encoding": PopulationEncodingConfig,
        "exchange": ExchangeConfig,
        "analog_threshold": AnalogThresholdConfig,
        "activity_window": ActivityWindowConfig,
    }
    return {
        "groups": {
            name: {"default": asdict(cls()), "fields": [f.name for f in fields(cls)]}
            for name, cls in groups.items()
        },
        "neuromodulator_types": MODULATORS,
        "implemented_reference_only": [
            "astrocyte threshold/recovery/release",
            "independent modulation gains",
            "dendrite plateau/branch coupling",
            "proposal ordering",
            "surrogate derivative",
            "population encoding",
            "analog threshold and membership",
            "activity-window proposal",
        ],
        "not_operational": [
            "full hierarchical predictive coding",
            "equilibrium propagation training",
            "surrogate-gradient training adapter",
            "native integration of extension mechanisms",
            "PyNN and NeuroML import/export adapters",
            "event-window runtime scheduling and parity",
        ],
    }


def resolve_extensions(settings: dict[str, Any]) -> dict[str, Any]:
    classes = {
        "astrocyte": AstrocyteExtensionConfig,
        "dendrite": DendriteExtensionConfig,
        "plasticity_interaction": PlasticityInteractionConfig,
        "learning": LearningApproachConfig,
        "population_encoding": PopulationEncodingConfig,
        "exchange": ExchangeConfig,
        "analog_threshold": AnalogThresholdConfig,
        "activity_window": ActivityWindowConfig,
    }
    if set(settings) - (set(classes) | {"neuromodulators"}):
        raise ValueError("unknown extension group")
    result = {
        name: asdict(_strict(cls, settings.get(name, {})))
        for name, cls in classes.items()
    }
    raw = settings.get("neuromodulators", {})
    if not isinstance(raw, dict) or set(raw) - set(MODULATORS):
        raise ValueError("invalid neuromodulator channels")
    result["neuromodulators"] = {
        name: asdict(_strict(ModulatorChannelConfig, raw.get(name, {})))
        for name in MODULATORS
    }
    return result
