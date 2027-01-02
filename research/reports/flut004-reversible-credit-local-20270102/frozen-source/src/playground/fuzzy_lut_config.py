"""Central experiment configuration contract; no changes to canonical Core."""

from __future__ import annotations

import hashlib
import json
from dataclasses import MISSING, dataclass, fields, replace
from pathlib import Path
from typing import Any

Q = 65535


@dataclass
class FuzzyLUTConfig:
    dimensions: int
    initial_radius: int = 8192
    minimum_radius: int = 1024
    maximum_radius: int = Q
    promotion_episodes: int = 3
    composition_episodes: int | None = None
    sequence_episodes: int | None = None
    max_archive: int = 100_000
    max_prototypes: int = 10_000
    max_compositions: int = 10_000
    max_coactivations: int = 10_000
    max_sequences: int = 10_000
    decision_threshold: int = Q // 2
    distance_metric: str = "manhattan"
    formation: str = "centroid"
    center_learning_rate: int = Q // 4
    recall_mode: str = "weighted"
    min_membership: int = 1
    radius_expand: int = 0
    radius_shrink: int = Q // 8
    negative_evidence: bool = True
    correct_negative_evidence: bool = True
    promotion_enabled: bool = True
    composition_enabled: bool = True
    coactivation_enabled: bool = True
    sequence_enabled: bool = True
    signed_reward_enabled: bool = True
    inhibition_strength: int = 0
    anti_hebbian_enabled: bool = False
    connection_step: int = 1024
    credit_decay_episodes: int = 1
    credit_limit: int = Q
    omission_policy: str = "ignore"
    extrapolation_mode: str = "abstain"
    extrapolation_distance: int = 0
    maximum_slope_q: int = 4 * Q
    feedback_source: str = "external"
    credit_timebase: str = "episodes"
    credit_window: int = 256
    binding_relevance: str = "frequency"
    binding_max_members: int = 32
    novelty_policy: str = "fixed"
    pruning_policy: str = "disabled"
    prune_credit_threshold: int = -Q // 2
    composition_readout: str = "learned_only"

    def __post_init__(self) -> None:
        boolean_fields = (
            "negative_evidence",
            "correct_negative_evidence",
            "promotion_enabled",
            "composition_enabled",
            "coactivation_enabled",
            "sequence_enabled",
            "signed_reward_enabled",
            "anti_hebbian_enabled",
        )
        for name in boolean_fields:
            if type(getattr(self, name)) is not bool:
                raise ValueError(f"{name} must be Boolean")
        for field in fields(FuzzyLUTConfig):
            value = getattr(self, field.name)
            if (
                field.name
                in (
                    "distance_metric",
                    "formation",
                    "recall_mode",
                    "omission_policy",
                    "extrapolation_mode",
                    "feedback_source",
                    "credit_timebase",
                    "binding_relevance",
                    "novelty_policy",
                    "pruning_policy",
                    "composition_readout",
                )
                or field.name in boolean_fields
            ):
                continue
            if (
                field.name in ("composition_episodes", "sequence_episodes")
                and value is None
            ):
                continue
            if type(value) is not int:
                raise ValueError(f"{field.name} must be integer")
        if not (
            1 <= self.dimensions <= 4096
            and 0
            < self.minimum_radius
            <= self.initial_radius
            <= self.maximum_radius
            <= Q
            and self.promotion_episodes >= 2
            and (self.composition_episodes is None or self.composition_episodes >= 2)
            and (self.sequence_episodes is None or self.sequence_episodes >= 2)
            and min(
                self.max_archive,
                self.max_prototypes,
                self.max_compositions,
                self.max_coactivations,
                self.max_sequences,
            )
            >= 1
            and 0 < self.decision_threshold <= Q
            and 0 < self.min_membership <= Q
            and 0 <= self.center_learning_rate <= Q
            and 0 <= self.radius_expand <= Q
            and 0 <= self.radius_shrink <= Q
            and 0 <= self.inhibition_strength <= Q
            and 0 < self.connection_step <= Q
            and self.credit_decay_episodes >= 1
            and 1 <= self.credit_limit <= Q
            and 0 <= self.extrapolation_distance <= Q
            and 1 <= self.maximum_slope_q <= 16 * Q
            and 1 <= self.credit_window <= 1000000
            and 2 <= self.binding_max_members <= 4096
            and -Q <= self.prune_credit_threshold <= 0
        ):
            raise ValueError("invalid fuzzy LUT configuration bounds")
        if self.distance_metric not in ("manhattan", "chebyshev", "rms"):
            raise ValueError("unsupported distance metric")
        if self.formation not in ("centroid", "ema"):
            raise ValueError(
                "unsupported formation; GNG/SOM/ART require separate adapters"
            )
        if self.recall_mode not in ("weighted", "winner"):
            raise ValueError("unsupported recall mode")
        if self.omission_policy not in ("ignore", "confirmed_failure"):
            raise ValueError("unsupported omission policy")
        if self.extrapolation_mode not in ("abstain", "local_slope"):
            raise ValueError("unsupported extrapolation mode")
        if self.feedback_source not in ("external", "intrinsic_prediction", "none"):
            raise ValueError("unsupported feedback source")
        if self.credit_timebase not in ("episodes", "logical_ticks"):
            raise ValueError("unsupported credit timebase")
        if self.binding_relevance not in (
            "frequency",
            "positive_feedback",
            "signed_credit_gate",
            "signed_count_hysteresis",
        ):
            raise ValueError("unsupported binding relevance")
        if self.novelty_policy not in ("fixed", "resource_adaptive"):
            raise ValueError("unsupported novelty policy")
        if self.pruning_policy not in ("disabled", "tombstone"):
            raise ValueError("unsupported pruning policy")
        if self.composition_readout not in (
            "learned_only",
            "component_mean",
            "component_sum",
            "component_product",
        ):
            raise ValueError("unsupported composition readout")
        if self.binding_relevance != "frequency" and (
            self.feedback_source == "none" or not self.signed_reward_enabled
        ):
            raise ValueError(
                "reward-confirmed binding requires selected feedback channel"
            )
        if (
            self.omission_policy == "confirmed_failure"
            and self.feedback_source != "external"
        ):
            raise ValueError(
                "confirmed missing external feedback requires external source"
            )
        if self.extrapolation_mode == "local_slope" and (
            self.dimensions != 1 or self.extrapolation_distance == 0
        ):
            raise ValueError("local slope requires 1D and a positive distance bound")

    def inactive_fields(self) -> dict[str, str]:
        result: dict[str, str] = {}
        if self.formation != "ema":
            result["center_learning_rate"] = "centroid formation"
        if self.extrapolation_mode == "abstain":
            result["extrapolation_distance"] = "abstention selected"
            result["maximum_slope_q"] = "abstention selected"
        if not self.anti_hebbian_enabled:
            result["connection_step"] = "connection feedback disabled"
        if not self.signed_reward_enabled:
            result["omission_policy"] = "signed reward disabled"
            result["credit_decay_episodes"] = "signed reward disabled"
        if not self.composition_enabled and not self.coactivation_enabled:
            result["composition_episodes"] = "composition and coactivation disabled"
        if not self.sequence_enabled or not self.composition_enabled:
            result["sequence_episodes"] = "sequence formation disabled"
        if self.novelty_policy == "fixed":
            if not self.radius_expand:
                result["maximum_radius"] = "fixed novelty and no radius expansion"
        if self.pruning_policy == "disabled":
            result["prune_credit_threshold"] = "pruning disabled"
        if self.feedback_source == "none":
            result["credit_window"] = "no feedback source"
            result["credit_timebase"] = "no feedback source"
        if not self.negative_evidence:
            result["radius_shrink"] = "negative prediction evidence disabled"
        return result

    @classmethod
    def from_mapping(cls, config: dict[str, Any]) -> FuzzyLUTConfig:
        known = {item.name for item in fields(FuzzyLUTConfig)}
        if set(config) - known:
            raise ValueError(
                f"unknown configuration keys: {sorted(set(config) - known)}"
            )
        return cls(**config)

    @classmethod
    def load(cls, path: Path) -> FuzzyLUTConfig:
        return cls.from_mapping(json.loads(path.read_text(encoding="utf-8")))

    def settings(self) -> dict[str, Any]:
        return {item.name: getattr(self, item.name) for item in fields(FuzzyLUTConfig)}

    def digest(self) -> str:
        data = json.dumps(self.settings(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(data.encode("utf-8")).hexdigest()


# Single contract consumed by config editors and CLI; defaults come from the model.
ENUMS = {
    "distance_metric": ["manhattan", "chebyshev", "rms"],
    "formation": ["centroid", "ema"],
    "recall_mode": ["weighted", "winner"],
    "omission_policy": ["ignore", "confirmed_failure"],
    "extrapolation_mode": ["abstain", "local_slope"],
    "feedback_source": ["external", "intrinsic_prediction", "none"],
    "credit_timebase": ["episodes", "logical_ticks"],
    "binding_relevance": [
        "frequency",
        "positive_feedback",
        "signed_credit_gate",
        "signed_count_hysteresis",
    ],
    "novelty_policy": ["fixed", "resource_adaptive"],
    "pruning_policy": ["disabled", "tombstone"],
    "composition_readout": [
        "learned_only",
        "component_mean",
        "component_sum",
        "component_product",
    ],
}
BOUNDS = {
    "dimensions": (1, 4096),
    "initial_radius": (1, Q),
    "minimum_radius": (1, Q),
    "maximum_radius": (1, Q),
    "promotion_episodes": (2, None),
    "composition_episodes": (2, None),
    "sequence_episodes": (2, None),
    "max_archive": (1, None),
    "max_prototypes": (1, None),
    "max_compositions": (1, None),
    "max_coactivations": (1, None),
    "max_sequences": (1, None),
    "decision_threshold": (1, Q),
    "center_learning_rate": (0, Q),
    "min_membership": (1, Q),
    "radius_expand": (0, Q),
    "radius_shrink": (0, Q),
    "inhibition_strength": (0, Q),
    "connection_step": (1, Q),
    "credit_decay_episodes": (1, None),
    "credit_limit": (1, Q),
    "extrapolation_distance": (0, Q),
    "maximum_slope_q": (1, 16 * Q),
    "credit_window": (1, 1000000),
    "binding_max_members": (2, 4096),
    "prune_credit_threshold": (-Q, 0),
}
UNITS = {
    "dimensions": "features",
    "initial_radius": "q16_input",
    "minimum_radius": "q16_input",
    "maximum_radius": "q16_input",
    "decision_threshold": "q16_output",
    "center_learning_rate": "q16_fraction",
    "min_membership": "q16_membership",
    "radius_expand": "q16_fraction",
    "radius_shrink": "q16_fraction",
    "inhibition_strength": "q16_fraction",
    "credit_limit": "q16_signed_credit",
    "connection_step": "q16_signed_credit",
    "extrapolation_distance": "q16_input",
    "maximum_slope_q": "q16_output_per_input",
    "max_archive": "observations",
    "max_prototypes": "nodes",
    "max_compositions": "nodes",
    "max_coactivations": "nodes",
    "max_sequences": "nodes",
    "credit_window": "selected_timebase",
    "binding_max_members": "members",
    "prune_credit_threshold": "q16_signed_credit",
}


def configuration_schema() -> dict[str, Any]:
    properties = {}
    for item in fields(FuzzyLUTConfig):
        definition: dict[str, Any]
        if item.name in ENUMS:
            definition = {"type": "string", "enum": ENUMS[item.name]}
        elif item.name in BOUNDS:
            low, high = BOUNDS[item.name]
            bounded = {"type": "integer", "minimum": low}
            if high is not None:
                bounded["maximum"] = high
            definition = (
                {"anyOf": [bounded, {"type": "null"}]}
                if item.default is None
                else bounded
            )
        elif type(item.default) is bool:
            definition = {"type": "boolean"}
        else:
            raise RuntimeError(f"unclassified configuration option {item.name}")
        if item.default is not MISSING:
            definition["default"] = item.default
        if item.name in UNITS:
            definition["x-unit"] = UNITS[item.name]
        elif item.name.endswith("_episodes"):
            definition["x-unit"] = "distinct_episodes"
        properties[item.name] = definition
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "MHRN experimental fuzzy LUT configuration v1",
        "type": "object",
        "additionalProperties": False,
        "required": ["dimensions"],
        "properties": properties,
        "x-schema-version": 1,
        "x-backend": "cpu_reference",
        "x-validation": "FuzzyLUTConfig.from_mapping also checks cross-field constraints",
        "x-planned-adapters": ["gng", "som", "fuzzy_art", "native_stdp", "cuda"],
    }


def comparison_presets(config: FuzzyLUTConfig) -> dict[str, FuzzyLUTConfig]:
    changes: dict[str, dict[str, Any]] = {
        "reference": {},
        "ema": {"formation": "ema"},
        "chebyshev": {"distance_metric": "chebyshev"},
        "rms": {"distance_metric": "rms"},
        "winner": {"recall_mode": "winner"},
        "no_promotion": {"promotion_enabled": False},
        "no_temporal_composition": {"composition_enabled": False},
        "no_coactivation": {"coactivation_enabled": False},
        "no_sequences": {"sequence_enabled": False},
        "no_negative_evidence": {"negative_evidence": False},
        "no_true_negative_evidence": {"correct_negative_evidence": False},
        "no_signed_reward": {"signed_reward_enabled": False},
        "lateral_inhibition": {"inhibition_strength": Q // 2},
        "anti_hebbian": {"anti_hebbian_enabled": True},
        "confirmed_omission": {
            "omission_policy": "confirmed_failure",
            "feedback_source": "external",
        },
        "resource_adaptive_novelty": {"novelty_policy": "resource_adaptive"},
        "short_credit_window": {"credit_window": 20},
        "long_tick_credit": {"credit_timebase": "logical_ticks", "credit_window": 256},
        "reward_confirmed_binding": {
            "binding_relevance": "positive_feedback",
            "feedback_source": "external",
            "signed_reward_enabled": True,
        },
        "intrinsic_prediction": {
            "feedback_source": "intrinsic_prediction",
            "omission_policy": "ignore",
        },
        "no_feedback": {
            "feedback_source": "none",
            "binding_relevance": "frequency",
            "omission_policy": "ignore",
        },
        "bounded_binding": {"binding_max_members": 2},
        "tombstone_pruning": {"pruning_policy": "tombstone"},
    }
    if config.dimensions == 1:
        changes["bounded_extrapolation"] = {
            "extrapolation_mode": "local_slope",
            "extrapolation_distance": 8192,
        }
    return {name: replace(config, **options) for name, options in changes.items()}


def main() -> None:
    """Discover or validate configs; never execute experiments."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_mutually_exclusive_group(required=True)
    commands.add_argument("--schema", action="store_true")
    commands.add_argument("--validate", type=Path)
    commands.add_argument("--presets", type=Path)
    args = parser.parse_args()
    if args.schema:
        output = configuration_schema()
    elif args.validate:
        cfg = FuzzyLUTConfig.load(args.validate)
        output = {
            "settings": cfg.settings(),
            "sha256": cfg.digest(),
            "inactive": cfg.inactive_fields(),
            "schema_version": 1,
        }
    else:
        cfg = FuzzyLUTConfig.load(args.presets)
        output = {
            name: {
                "settings": variant.settings(),
                "sha256": variant.digest(),
                "inactive": variant.inactive_fields(),
            }
            for name, variant in comparison_presets(cfg).items()
        }
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
