"""Noncanonical fixed-point fuzzy memory / hierarchical credit reference.

The binary LUT remains a separate baseline. All accepted observations are
retained; no formal run, native STDP substitution, or CUDA claim is made.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, fields
from math import isqrt
from pathlib import Path

from .fuzzy_lut_config import FuzzyLUTConfig, Q

Vector = tuple[int, ...]


def _clamp(value: int, low: int, high: int) -> int:
    return min(high, max(low, value))


def _validate_vector(vector: Vector, dimensions: int) -> None:
    if len(vector) != dimensions or any(
        type(value) is not int or not 0 <= value <= Q for value in vector
    ):
        raise ValueError("invalid fixed-point input")


def _distance(left: Vector, right: Vector, metric: str) -> int:
    delta = tuple(abs(a - b) for a, b in zip(left, right, strict=True))
    if metric == "chebyshev":
        return max(delta)
    if metric == "rms":
        return isqrt(sum(value * value for value in delta) // len(delta))
    return sum(delta) // len(delta)


@dataclass
class Prototype:
    identifier: int
    center: Vector
    radius: int
    episodes: set[int] = field(default_factory=set[int])
    count: int = 0
    sums: list[int] = field(default_factory=list[int])
    analog_sum: int = 0
    analog_count: int = 0
    support: int = 0
    opposition: int = 0
    credit: int = 0
    active: bool = True

    @property
    def output(self) -> int | None:
        return self.analog_sum // self.analog_count if self.analog_count else None

    def membership(self, vector: Vector, metric: str = "manhattan") -> int:
        distance = _distance(vector, self.center, metric)
        return max(0, (self.radius - distance) * Q // self.radius)

    def update(
        self, vector: Vector, episode: int, target: int | None, config: FuzzyLUTConfig
    ) -> None:
        if not self.sums:
            self.sums = [0] * len(vector)
        self.count += 1
        self.episodes.add(episode)
        for i, value in enumerate(vector):
            self.sums[i] += value
        if config.formation == "ema":
            rate = config.center_learning_rate
            self.center = tuple(
                (old * (Q - rate) + value * rate) // Q
                for old, value in zip(self.center, vector, strict=True)
            )
        else:
            self.center = tuple(total // self.count for total in self.sums)
        if target is not None:
            self.analog_sum += target
            self.analog_count += 1


@dataclass(frozen=True)
class Recall:
    value: int | None
    activation: int
    confidence: int | None
    novel: bool
    matched: tuple[int, ...]
    extrapolated: bool = False


@dataclass(frozen=True)
class RawEpisode:
    episode: int
    vectors: tuple[Vector, ...]
    targets: tuple[int | None, ...]
    ticks: tuple[int, ...]
    composition_target: int | None = None


@dataclass(frozen=True)
class Observation:
    episode: int
    position: int
    vector: Vector
    target: int | None
    recalled: int | None
    prototype_id: int
    outcome: str


@dataclass
class Composition:
    identifier: int
    parts: tuple[int, ...]
    episodes: set[int] = field(default_factory=set[int])
    credit: int = 0
    positive_episodes: set[int] = field(default_factory=set[int])
    negative_episodes: set[int] = field(default_factory=set[int])
    signed_promoted: bool = False
    analog_sum: int = 0
    analog_count: int = 0
    analog_episodes: set[int] = field(default_factory=set[int])

    @property
    def output(self) -> int | None:
        return self.analog_sum // self.analog_count if self.analog_count else None

    def observe_target(self, episode: int, target: int | None) -> None:
        if target is not None and episode not in self.analog_episodes:
            self.analog_episodes.add(episode)
            self.analog_sum += target
            self.analog_count += 1


@dataclass
class FuzzyHierarchy(FuzzyLUTConfig):
    journal_path: Path | None = None
    raw_episodes: dict[int, RawEpisode] = field(default_factory=dict[int, RawEpisode])
    raw_count: int = 0
    pending: set[int] = field(default_factory=set[int])
    archive: list[Observation] = field(default_factory=list[Observation])
    prototypes: dict[int, Prototype] = field(default_factory=dict[int, Prototype])
    compositions: dict[tuple[int, ...], Composition] = field(
        default_factory=dict[tuple[int, ...], Composition]
    )
    binding_rejections: list[tuple[int, int, str]] = field(
        default_factory=list[tuple[int, int, str]]
    )
    coactivations: dict[tuple[int, ...], Composition] = field(
        default_factory=dict[tuple[int, ...], Composition]
    )
    sequences: dict[tuple[int, ...], Composition] = field(
        default_factory=dict[tuple[int, ...], Composition]
    )
    connection_credit: dict[tuple[int, int], int] = field(
        default_factory=dict[tuple[int, int], int]
    )
    sequence_eligibility: dict[int, tuple[int, ...]] = field(
        default_factory=dict[int, tuple[int, ...]]
    )
    coactivation_eligibility: dict[int, tuple[int, ...]] = field(
        default_factory=dict[int, tuple[int, ...]]
    )
    episodes: set[int] = field(default_factory=set[int])
    eligibility: dict[int, tuple[int, tuple[int, ...], tuple[int, ...]]] = field(
        default_factory=dict[int, tuple[int, tuple[int, ...], tuple[int, ...]]]
    )
    feedback: dict[int, tuple[int, int]] = field(
        default_factory=dict[int, tuple[int, int]]
    )
    clock: int = 0

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.journal_path is not None:
            # Never truncate or silently append to a previous run.
            with self.journal_path.open("xb") as journal:
                journal.flush()
                os.fsync(journal.fileno())

    @classmethod
    def from_config(
        cls, config: FuzzyLUTConfig, *, journal_path: Path | None = None
    ) -> FuzzyHierarchy:
        return cls(**config.settings(), journal_path=journal_path)

    def effective_config(self) -> dict[str, object]:
        config = FuzzyLUTConfig(
            **{f.name: getattr(self, f.name) for f in fields(FuzzyLUTConfig)}
        )
        return {
            "schema_version": 1,
            "settings": config.settings(),
            "sha256": config.digest(),
            "inactive": config.inactive_fields(),
            "backend": "cpu_reference",
        }

    def _extrapolate(self, vector: Vector) -> Recall:
        if self.extrapolation_mode != "local_slope":
            return Recall(None, 0, None, True, ())
        pairs = sorted(
            (p.center[0], p.output, p.identifier)
            for p in self.prototypes.values()
            if p.active and p.output is not None
        )
        if len(pairs) < 2:
            return Recall(None, 0, None, True, ())
        x = vector[0]
        if x > pairs[-1][0]:
            near, far = pairs[-1], next(
                (p for p in reversed(pairs[:-1]) if p[0] < pairs[-1][0]), pairs[-1]
            )
        elif x < pairs[0][0]:
            near, far = pairs[0], next(
                (p for p in pairs[1:] if p[0] > pairs[0][0]), pairs[0]
            )
        else:
            return Recall(None, 0, None, True, ())
        if abs(x - near[0]) > self.extrapolation_distance or near[0] == far[0]:
            return Recall(None, 0, None, True, ())
        assert near[1] is not None and far[1] is not None
        slope = (near[1] - far[1]) * Q // (near[0] - far[0])
        if abs(slope) > self.maximum_slope_q:
            return Recall(None, 0, None, True, ())
        value = _clamp(near[1] + slope * (x - near[0]) // Q, 0, Q)
        return Recall(value, 0, None, True, (near[2], far[2]), True)

    def recall(self, vector: Vector, *, higher_only: bool = False) -> Recall:
        """Read-only graded interpolation; abstain outside support."""
        _validate_vector(vector, self.dimensions)
        matches = [
            (p, p.membership(vector, self.distance_metric))
            for p in self.prototypes.values()
            if p.active
            and (
                not higher_only
                or (
                    self.promotion_enabled
                    and len(p.episodes) >= self.promotion_episodes
                )
            )
        ]
        matches = [
            (p, weight) for p, weight in matches if weight >= self.min_membership
        ]
        if not matches:
            return (
                self._extrapolate(vector)
                if not higher_only
                else Recall(None, 0, None, True, ())
            )
        known = [(p, w) for p, w in matches if p.output is not None]
        if self.inhibition_strength and len(known) > 1:
            winner = max(known, key=lambda pair: (pair[1], -pair[0].identifier))[0]
            known = [
                (p, w if p is winner else w * (Q - self.inhibition_strength) // Q)
                for p, w in known
            ]
            known = [(p, w) for p, w in known if w > 0]
        if not known:
            value = None
        elif self.recall_mode == "winner":
            value = max(known, key=lambda pair: (pair[1], -pair[0].identifier))[
                0
            ].output
        else:
            denominator = sum(w for _, w in known)
            value = sum((p.output or 0) * w for p, w in known) // denominator
        voted = [(p, w) for p, w in matches if p.support + p.opposition > 0]
        confidence = (
            sum((Q * p.support // (p.support + p.opposition)) * w for p, w in voted)
            // sum(w for _, w in voted)
            if voted
            else None
        )
        return Recall(
            value,
            max(w for _, w in matches),
            confidence,
            False,
            tuple(p.identifier for p, _ in matches),
        )

    @property
    def promoted(self) -> tuple[int, ...]:
        """IDs of recurring categories, not copies of raw observations."""
        return tuple(
            p.identifier
            for p in self.prototypes.values()
            if p.active
            and self.promotion_enabled
            and len(p.episodes) >= self.promotion_episodes
        )

    def _binding_promoted(self, node: Composition, threshold: int) -> bool:
        episodes = (
            node.episodes
            if self.binding_relevance == "frequency"
            else node.positive_episodes
        )
        if self.binding_relevance == "signed_credit_gate":
            return len(episodes) >= threshold and node.credit > 0
        if self.binding_relevance == "signed_count_hysteresis":
            return node.signed_promoted
        return len(episodes) >= threshold

    def _binding_feedback(
        self, node: Composition, episode: int, delta: int, threshold: int
    ) -> None:
        # Raw observations and underlying eligible reward routing remain untouched.
        # Only nonzero delivered credit can contribute an episode vote.
        if delta > 0:
            node.positive_episodes.add(episode)
        elif delta < 0 and self.binding_relevance in (
            "signed_credit_gate",
            "signed_count_hysteresis",
        ):
            node.negative_episodes.add(episode)
        node.credit = _clamp(node.credit + delta, -self.credit_limit, self.credit_limit)
        if self.binding_relevance == "signed_count_hysteresis" and delta != 0:
            net = len(node.positive_episodes) - len(node.negative_episodes)
            if net >= threshold:
                node.signed_promoted = True
            elif net <= 0:
                node.signed_promoted = False

    def _lower_active(self, parts: tuple[int, ...]) -> bool:
        return all(self.prototypes[identifier].active for identifier in parts)

    @property
    def promoted_compositions(self) -> tuple[tuple[int, ...], ...]:
        return tuple(
            parts
            for parts, node in self.compositions.items()
            if self.composition_enabled
            and self._lower_active(parts)
            and self._binding_promoted(
                node, self.composition_episodes or self.promotion_episodes
            )
        )

    def _record(
        self, episode: int, position: int, vector: Vector, target: int | None
    ) -> int:
        before = self.recall(vector)
        if before.novel:
            identifier = len(self.prototypes)
            radius = self.initial_radius
            if self.novelty_policy == "resource_adaptive":
                radius += (
                    (self.maximum_radius - radius)
                    * len(self.prototypes)
                    // self.max_prototypes
                )
            prototype = Prototype(identifier, vector, radius)
            self.prototypes[identifier] = prototype
        else:
            prototype = max(
                (self.prototypes[i] for i in before.matched),
                key=lambda p: (
                    p.membership(vector, self.distance_metric),
                    -p.identifier,
                ),
            )
            identifier = prototype.identifier
        outcome = "unlabelled" if target is None else "unknown_prediction"
        if target is not None and before.value is not None:
            actual = before.value >= self.decision_threshold
            desired = target >= self.decision_threshold
            outcome = {
                (True, True): "TP",
                (False, False): "TN",
                (True, False): "FP",
                (False, True): "FN",
            }[(actual, desired)]
            # Signed evidence about the prediction, not about all silent cells.
            if outcome == "TP" or (outcome == "TN" and self.correct_negative_evidence):
                prototype.support += 1
                if outcome == "TP" and self.radius_expand:
                    prototype.radius = min(
                        self.maximum_radius,
                        prototype.radius
                        + max(1, prototype.radius * self.radius_expand // Q),
                    )
            elif outcome in ("FP", "FN") and self.negative_evidence:
                prototype.opposition += 1
                if self.radius_shrink:
                    prototype.radius = max(
                        self.minimum_radius,
                        prototype.radius
                        - max(1, prototype.radius * self.radius_shrink // Q),
                    )
        self.archive.append(
            Observation(
                episode, position, vector, target, before.value, identifier, outcome
            )
        )
        prototype.update(vector, episode, target, self)
        return identifier

    def observe_episode(
        self,
        episode: int,
        vectors: tuple[Vector, ...],
        targets: tuple[int | None, ...] | None = None,
        *,
        ticks: tuple[int, ...] | None = None,
        composition_target: int | None = None,
    ) -> tuple[int, ...] | None:
        """Record raw inputs first, then self-form categories and sequences.

        Raw storage is separate from processing capacity. A full category area
        leaves the durable raw episode pending, rather than dropping knowledge.
        A full raw store rejects explicitly and requires upstream retry.
        """
        if type(episode) is not int or episode < 0 or episode in self.raw_episodes:
            raise ValueError("episode must be new and nonnegative")
        if composition_target is not None and (
            type(composition_target) is not int or not 0 <= composition_target <= Q
        ):
            raise ValueError("invalid analog composition target")
        if not vectors:
            raise ValueError("empty episode")
        labels = (None,) * len(vectors) if targets is None else targets
        time = tuple(range(len(vectors))) if ticks is None else ticks
        if (
            len(time) != len(vectors)
            or any(type(t) is not int or t < 0 for t in time)
            or tuple(sorted(time)) != time
        ):
            raise ValueError("ticks must be nondecreasing nonnegative integers")
        if len(labels) != len(vectors):
            raise ValueError("target count mismatch")
        for vector, target in zip(vectors, labels, strict=True):
            _validate_vector(vector, self.dimensions)
            if target is not None and (type(target) is not int or not 0 <= target <= Q):
                raise ValueError("invalid analog target")
        if self.raw_count + len(vectors) > self.max_archive:
            raise BufferError("raw storage full; episode not accepted, retain upstream")
        raw = RawEpisode(episode, vectors, labels, time, composition_target)
        if self.journal_path is not None:
            payload = (
                json.dumps(
                    {
                        "episode": episode,
                        "vectors": vectors,
                        "targets": labels,
                        "ticks": time,
                        "composition_target": composition_target,
                    },
                    separators=(",", ":"),
                    sort_keys=True,
                ).encode("utf-8")
                + b"\n"
            )
            with self.journal_path.open("ab") as journal:
                journal.write(payload)
                journal.flush()
                os.fsync(journal.fileno())
        self.raw_episodes[episode] = raw
        self.raw_count += len(vectors)
        self.pending.add(episode)
        return self.process_pending(episode)

    def process_pending(self, episode: int) -> tuple[int, ...] | None:
        """Retry categorization in input order without duplicating raw records."""
        if episode not in self.pending:
            raise ValueError("episode is not pending")
        if episode != next(key for key in self.raw_episodes if key in self.pending):
            return None
        raw = self.raw_episodes[episode]
        vectors, labels = raw.vectors, raw.targets
        if (
            len(self.prototypes) + len(vectors) > self.max_prototypes
            or (
                self.composition_enabled
                and len(self.compositions) + max(0, len(vectors) - 1)
                > self.max_compositions
            )
            or (
                self.coactivation_enabled
                and len(self.coactivations) + len(vectors) > self.max_coactivations
            )
            or (
                self.sequence_enabled
                and len(self.sequences) + max(0, len(vectors) - 2) > self.max_sequences
            )
        ):
            return None
        self.episodes.add(episode)
        self.clock += 1
        identifiers = tuple(
            self._record(episode, pos, vector, label)
            for pos, (vector, label) in enumerate(zip(vectors, labels, strict=True))
        )
        # The sequence itself emerges from observations, not an oracle feature map.
        initial_promoted = set(self.promoted)
        active_compositions: set[int] = set()
        active_pair_order: list[int | None] = []
        for pos, parts in enumerate(zip(identifiers, identifiers[1:])):
            if (
                not self.composition_enabled
                or raw.ticks[pos + 1] <= raw.ticks[pos]
                or not all(part in initial_promoted for part in parts)
            ):
                active_pair_order.append(None)
                continue
            node = self.compositions.get(parts)
            if node is None:
                node = Composition(len(self.compositions), parts)
                self.compositions[parts] = node
            node.episodes.add(episode)
            node.observe_target(episode, raw.composition_target)
            active_compositions.add(node.identifier)
            if self._binding_promoted(
                node, self.composition_episodes or self.promotion_episodes
            ):
                active_pair_order.append(node.identifier)
            else:
                active_pair_order.append(None)
        # Simultaneous tick groups route by unique lower-level IDs.
        active_coactivation: set[int] = set()
        for tick in sorted(set(raw.ticks)):
            coactive_parts = tuple(
                sorted(
                    {
                        identifier
                        for identifier, t in zip(identifiers, raw.ticks, strict=True)
                        if t == tick and identifier in initial_promoted
                    }
                )
            )
            if not self.coactivation_enabled or len(coactive_parts) < 2:
                continue
            if len(coactive_parts) > self.binding_max_members:
                self.binding_rejections.append(
                    (episode, tick, "active_set_exceeds_bound")
                )
                continue
            node = self.coactivations.get(coactive_parts)
            if node is None:
                node = Composition(len(self.coactivations), coactive_parts)
                self.coactivations[coactive_parts] = node
            node.episodes.add(episode)
            node.observe_target(episode, raw.composition_target)
            active_coactivation.add(node.identifier)
        active_sequences: set[int] = set()
        if self.sequence_enabled:
            for left, right in zip(active_pair_order, active_pair_order[1:]):
                if left is None or right is None:
                    continue
                coactive_parts = (left, right)
                node = self.sequences.get(coactive_parts)
                if node is None:
                    node = Composition(len(self.sequences), coactive_parts)
                    self.sequences[coactive_parts] = node
                node.episodes.add(episode)
                node.observe_target(episode, raw.composition_target)
                active_sequences.add(node.identifier)
        self.coactivation_eligibility[episode] = tuple(sorted(active_coactivation))
        self.sequence_eligibility[episode] = tuple(sorted(active_sequences))
        self.eligibility[episode] = (
            self.clock,
            tuple(sorted(set(identifiers))),
            tuple(sorted(active_compositions)),
        )
        self.pending.remove(episode)
        return identifiers

    def apply_feedback(
        self,
        episode: int,
        reward: int,
        *,
        source: str = "external",
        delay_ticks: int | None = None,
    ) -> None:
        """Signed, delayed, episode-local credit; negative is not absence."""
        if (
            not self.signed_reward_enabled
            or source != self.feedback_source
            or source == "none"
        ):
            raise ValueError("feedback source or signed reward disabled")
        if type(reward) is not int or not -Q <= reward <= Q:
            raise ValueError("invalid signed reward")
        if episode not in self.eligibility or episode in self.feedback:
            raise ValueError("unknown or already credited episode")
        tick, lower, higher = self.eligibility[episode]
        delay = self.clock - tick
        if self.credit_timebase == "logical_ticks":
            if type(delay_ticks) is not int or delay_ticks < 0:
                raise ValueError("explicit nonnegative logical tick delay required")
            delay = delay_ticks
        elif delay_ticks is not None:
            raise ValueError("tick delay is inapplicable to episode timebase")
        delta = (abs(reward) // (1 << min(delay // self.credit_decay_episodes, 32))) * (
            1 if reward >= 0 else -1
        )
        if delay > self.credit_window:
            delta = 0
        for identifier in lower:
            p = self.prototypes[identifier]
            p.credit = _clamp(p.credit + delta, -self.credit_limit, self.credit_limit)
        composition_threshold = self.composition_episodes or self.promotion_episodes
        for node in self.compositions.values():
            if node.identifier in higher:
                self._binding_feedback(node, episode, delta, composition_threshold)
        for mapping, ids, threshold in (
            (
                self.coactivations,
                self.coactivation_eligibility[episode],
                composition_threshold,
            ),
            (
                self.sequences,
                self.sequence_eligibility[episode],
                self.sequence_episodes or self.promotion_episodes,
            ),
        ):
            for node in mapping.values():
                if node.identifier in ids:
                    self._binding_feedback(node, episode, delta, threshold)
        self.feedback[episode] = (reward, delta)

    def apply_intrinsic_error(
        self,
        episode: int,
        previous_error: int,
        observed_error: int,
        *,
        delay_ticks: int | None = None,
    ) -> None:
        if any(
            type(value) is not int or not 0 <= value <= Q
            for value in (previous_error, observed_error)
        ):
            raise ValueError("explicit normalized prediction errors required")
        self.apply_feedback(
            episode,
            previous_error - observed_error,
            source="intrinsic_prediction",
            delay_ticks=delay_ticks,
        )

    def apply_confirmed_omission(
        self, episode: int, penalty: int, *, delay_ticks: int | None = None
    ) -> None:
        if self.omission_policy != "confirmed_failure":
            raise ValueError("missing feedback is not failure under this configuration")
        if type(penalty) is not int or not 1 <= penalty <= Q:
            raise ValueError("invalid explicit penalty")
        self.apply_feedback(episode, -penalty, delay_ticks=delay_ticks)

    def observe_connection_feedback(
        self,
        source: int,
        target: int,
        *,
        pre_active: bool,
        post_active: bool,
        post_expected: bool | None,
    ) -> int:
        if not self.anti_hebbian_enabled:
            raise ValueError("connection feedback disabled")
        if source not in self.prototypes or target not in self.prototypes:
            raise ValueError("unknown source or target prototype")
        key = (source, target)
        value = self.connection_credit.get(key, 0)
        if not pre_active or post_expected is None:
            return value
        # Depression is explicit for a confirmed undesired post response or
        # correctly inhibited post; missing desired response is not depression.
        if not post_expected:
            value -= self.connection_step
        elif post_active:
            value += self.connection_step
        value = _clamp(value, -self.credit_limit, self.credit_limit)
        self.connection_credit[key] = value
        return value

    @property
    def promoted_coactivations(self) -> tuple[tuple[int, ...], ...]:
        return tuple(
            parts
            for parts, node in self.coactivations.items()
            if self._lower_active(parts)
            and self._binding_promoted(
                node, self.composition_episodes or self.promotion_episodes
            )
        )

    @property
    def promoted_sequences(self) -> tuple[tuple[int, ...], ...]:
        return tuple(
            parts
            for parts, node in self.sequences.items()
            if self._binding_promoted(
                node, self.sequence_episodes or self.promotion_episodes
            )
            and all(
                identifier
                in {
                    n.identifier
                    for pair, n in self.compositions.items()
                    if pair in self.promoted_compositions
                }
                for identifier in parts
            )
        )

    def retire_prototype(self, identifier: int) -> None:
        if self.pruning_policy != "tombstone":
            raise ValueError("tombstone pruning disabled")
        prototype = self.prototypes[identifier]
        if prototype.credit > self.prune_credit_threshold:
            raise ValueError("credit does not meet explicit retirement threshold")
        prototype.active = False
        # The raw log and references remain resolvable; dependent promotions
        # are filtered from active views. Capacity reclamation requires a
        # separate verified compaction/replay protocol.

    def recall_composition(
        self, parts: tuple[int, ...], *, kind: str = "ordered"
    ) -> Recall:
        """Read-only higher analog lookup; explicit fallback is a hypothesis."""
        if kind not in ("ordered", "simultaneous", "sequence") or not parts:
            raise ValueError("invalid composition kind or parts")
        if kind == "simultaneous":
            parts = tuple(sorted(set(parts)))
        if kind == "sequence":
            active = {
                node.identifier: node
                for key, node in self.compositions.items()
                if key in self.promoted_compositions
            }
            values = [active[i].output if i in active else None for i in parts]
            mapping, promoted = self.sequences, self.promoted_sequences
        else:
            values = [
                (
                    self.prototypes[i].output
                    if i in self.prototypes and self.prototypes[i].active
                    else None
                )
                for i in parts
            ]
            mapping, promoted = (
                (self.compositions, self.promoted_compositions)
                if kind == "ordered"
                else (self.coactivations, self.promoted_coactivations)
            )
        node = mapping.get(parts)
        if node is not None and parts in promoted and node.output is not None:
            return Recall(node.output, Q, None, False, (node.identifier,))
        if self.composition_readout == "learned_only" or any(
            value is None for value in values
        ):
            return Recall(None, 0, None, True, ())
        numeric = [value for value in values if value is not None]
        if self.composition_readout == "component_mean":
            value = sum(numeric) // len(numeric)
        elif self.composition_readout == "component_sum":
            value = min(Q, sum(numeric))
        else:
            value = Q
            for component in numeric:
                value = value * component // Q
        # A supplied operator predicts a novel combination; do not call it learned.
        return Recall(value, 0, None, True, (), True)
