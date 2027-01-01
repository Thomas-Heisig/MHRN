"""Prospective GEN-001 episode evaluator, NOT a registered experiment.

This additive implementation deliberately does not alter the historical v1
learning lab or its results. It shares the native NeuralNetwork/LearningEngine
mechanisms, but actual delivered cue events (not trial labels) define identity.
The candidate has no operational registry/CLI entry and its formal entry point
fails closed until an independently reviewed preregistration is approved.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any, Literal, cast

from src.core import NeuralNetwork
from src.learning.learning_engine import LearningEngine
from src.research.canonical_state import canonical_state_digest
from src.version import BRAIN5D_VERSION

Partition = Literal["train", "validation", "holdout"]
Arm = Literal["learning_on", "learning_off", "sham_replay"]
Coord = tuple[int, int, int, int, int]
Weights = tuple[float, ...]
ARMS: tuple[Arm, ...] = ("learning_on", "learning_off", "sham_replay")
PARTITIONS: tuple[Partition, ...] = ("train", "validation", "holdout")
HOLDOUT_SCALES = (1.0, 0.85, 1.15)
DRAFT_STATUS = "DRAFT_NOT_PREREGISTERED"
EXECUTION_AUTHORIZED = False


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


@dataclass(frozen=True, order=True, slots=True)
class Pulse:
    tick: int
    channel: int
    current: float


@dataclass(frozen=True, slots=True)
class Episode:
    episode_id: str
    partition: Partition
    expected_output: int
    pulses: tuple[Pulse, ...]

    def realized(self, scale: float = 1.0) -> tuple[Pulse, ...]:
        """Return the canonical physical input values actually injected."""
        _require(math.isfinite(scale) and scale > 0, "invalid drive scale")
        events = tuple(
            sorted(
                Pulse(p.tick, p.channel, float(p.current) * scale) for p in self.pulses
            )
        )
        _require(bool(events), "empty delivered cue")
        _require(
            len({(p.tick, p.channel) for p in events}) == len(events),
            "duplicate channel/tick would aggregate delivered currents",
        )
        _require(
            all(
                type(p.tick) is int
                and p.tick >= 0
                and type(p.channel) is int
                and p.channel >= 0
                and math.isfinite(p.current)
                and 0 < p.current <= 150.0
                for p in events
            ),
            "invalid delivered cue pulse",
        )
        return events

    def stimulus_sha256(self, scale: float = 1.0) -> str:
        # Do not include episode ID, class, partition, teacher or horizon.
        return _digest([asdict(p) for p in self.realized(scale)])


@dataclass(frozen=True, slots=True)
class EpisodePlan:
    seed: int
    channels: int
    ticks: int
    teacher_tick: int
    teacher_current: float
    reward: float
    episodes: tuple[Episode, ...]

    def validate(self) -> None:
        _require(type(self.seed) is int and self.seed >= 0, "invalid seed")
        _require(
            type(self.channels) is int and 2 <= self.channels <= 48, "channel budget"
        )
        _require(type(self.ticks) is int and 2 <= self.ticks <= 64, "tick budget")
        _require(
            type(self.teacher_tick) is int and 0 < self.teacher_tick < self.ticks,
            "teacher outside observation horizon",
        )
        _require(
            math.isfinite(self.teacher_current) and 0 < self.teacher_current <= 150,
            "invalid teacher current",
        )
        _require(math.isfinite(self.reward) and 0 < self.reward <= 1, "invalid reward")
        _require(6 <= len(self.episodes) <= 128, "episode budget")
        seen_ids: set[str] = set()
        seen_cues: set[str] = set()
        counts = {part: [0, 0] for part in PARTITIONS}
        for episode in self.episodes:
            _require(episode.partition in PARTITIONS, "invalid partition")
            _require(
                type(episode.expected_output) is int
                and episode.expected_output in (0, 1),
                "invalid class",
            )
            _require(
                bool(episode.episode_id) and episode.episode_id not in seen_ids,
                "duplicate episode ID",
            )
            seen_ids.add(episode.episode_id)
            counts[episode.partition][episode.expected_output] += 1
            scales = HOLDOUT_SCALES if episode.partition == "holdout" else (1.0,)
            for scale in scales:
                events = episode.realized(scale)
                _require(
                    all(
                        p.channel < self.channels and p.tick < self.ticks
                        for p in events
                    ),
                    "cue outside topology/horizon",
                )
                if episode.partition == "train":
                    _require(
                        max(p.tick for p in events) < self.teacher_tick,
                        "teacher must follow cues",
                    )
                fingerprint = episode.stimulus_sha256(scale)
                _require(
                    fingerprint not in seen_cues,
                    "duplicate delivered schedule across episodes/partitions/scales",
                )
                seen_cues.add(fingerprint)
        for part in PARTITIONS:
            left, right = counts[part]
            _require(left > 0 and left == right, f"{part} must be class balanced")

    def partition(self, name: Partition) -> tuple[Episode, ...]:
        return tuple(ep for ep in self.episodes if ep.partition == name)

    def manifest_sha256(self) -> str:
        self.validate()
        return _digest(asdict(self))


def proposed_plan(seed: int) -> EpisodePlan:
    """Build a candidate schedule manifest only; this does not run any network."""
    _require(
        type(seed) is int and 95101 <= seed <= 95120, "outside proposed seed range"
    )
    rng = random.Random(seed)
    episodes: list[Episode] = []
    # Two distinct cue families, with four shared input channels. Held-out
    # partial patterns omit more channels than training, not merely new IDs.
    families = (tuple(range(12)), tuple(range(8, 20)))
    for part, count, size in (
        ("train", 12, 8),
        ("validation", 3, 7),
        ("holdout", 4, 6),
    ):
        partition = cast(Partition, part)
        local: list[Episode] = []
        for label, family in enumerate(families):
            for i in range(count):
                channels = rng.sample(family, size)
                events = tuple(
                    sorted(
                        Pulse(rng.randrange(4), c, float(rng.choice((90, 100, 110))))
                        for c in channels
                    )
                )
                local.append(
                    Episode(f"{partition}-{label}-{i}", partition, label, events)
                )
        rng.shuffle(local)
        episodes.extend(local)
    plan = EpisodePlan(seed, 20, 16, 7, 100.0, 1.0, tuple(episodes))
    plan.validate()
    return plan


@dataclass(frozen=True, slots=True)
class TickObservation:
    tick: int
    delivered_inputs: tuple[tuple[int, float], ...]
    delivered_teacher: tuple[int, float] | None
    observed_spikes: tuple[int, ...]
    observed_outputs: tuple[int, ...]
    target_voltages: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class EpisodeObservation:
    episode_id: str
    partition: Partition
    expected_output: int
    scale: float
    cue_sha256: str
    config_sha256: str
    input_node_ids: tuple[int, ...]
    output_node_ids: tuple[int, ...]
    state_before_sha256: str
    state_after_sha256: str
    weights_before: Weights
    weights_after: Weights
    weights_before_sha256: str
    weights_after_sha256: str
    trace: tuple[TickObservation, ...]
    trace_sha256: str
    outcome: str
    reward_submitted: bool
    reward_submission: tuple[int, float] | None
    rewards_received: int
    reward_weight_updates: int

    @property
    def correct(self) -> bool:
        return self.outcome == "correct"


def classify_response(expected: int, observed_outputs: Sequence[int]) -> str:
    """Exactly one correct native output, no output or multiple targets = failure."""
    unique = set(observed_outputs)
    if not unique:
        return "no_output"
    if len(unique) != 1:
        return "multiple_outputs"
    return "correct" if unique == {expected} else "wrong_output"


def _state(
    network: NeuralNetwork, config_sha: str, learning: LearningEngine | None
) -> str:
    learning_state = None
    if learning is not None:
        traces, rewards = learning.checkpoint_state()
        learning_state = {"traces": traces, "pending_rewards": rewards}
    return canonical_state_digest(
        network,
        config_sha256=config_sha,
        brain5d_version=BRAIN5D_VERSION,
        learning_state=learning_state,
    )


def _config(config: Mapping[str, Any], seed: int, arm: Arm | None) -> dict[str, Any]:
    values = dict(config)
    values["seed"] = seed
    values["initial_neurons"] = 0
    values["stdp"] = {**dict(values.get("stdp", {})), "enabled": False}
    values["eligibility"] = {
        **dict(values.get("eligibility", {})),
        "enabled": arm in ("learning_on", "sham_replay"),
    }
    values["reward"] = {
        **dict(values.get("reward", {})),
        "enabled": arm in ("learning_on", "sham_replay"),
    }
    if arm is not None:
        _require(
            values["reward"].get("delay_ticks", 0) == 0,
            "draft requires immediate reward",
        )
    return values


def _network(
    config: dict[str, Any], plan: EpisodePlan, weights: Weights
) -> tuple[NeuralNetwork, tuple[int, ...], tuple[int, ...]]:
    _require(
        len(weights) == plan.channels * 2 and all(math.isfinite(w) for w in weights),
        "invalid weight vector",
    )
    network = NeuralNetwork(config, random.Random(plan.seed))
    coordinates = tuple(
        cast(Coord, pos)
        for pos in itertools.islice(
            itertools.product(*(range(n) for n in network.dimensions)),
            plan.channels + 2,
        )
    )
    _require(len(coordinates) == plan.channels + 2, "insufficient coordinates")
    inputs = tuple(network.add_neuron(pos) for pos in coordinates[: plan.channels])
    outputs = tuple(network.add_neuron(pos) for pos in coordinates[plan.channels :])
    network.input_cells.update(inputs)
    network.output_cells.update(outputs)
    delay = int(config.get("learning_experiment", {}).get("connection_delay_ticks", 1))
    for i, pre in enumerate(inputs):
        for j, post in enumerate(outputs):
            network.connect(pre, post, weights[2 * i + j], delay)
            # Native connection creation may clamp; never silently alter frozen weights.
            _require(
                network.synapses[pre][-1].weight == weights[2 * i + j],
                "weight installation changed supplied vector",
            )
    return network, inputs, outputs


def _weights(
    network: NeuralNetwork, inputs: tuple[int, ...], outputs: tuple[int, ...]
) -> Weights:
    result: list[float] = []
    for pre in inputs:
        by_target = {syn.target_id: syn.weight for syn in network.synapses[pre]}
        _require(
            set(by_target) == set(outputs)
            and len(network.synapses[pre]) == len(outputs),
            "topology drift",
        )
        result.extend(by_target[target] for target in outputs)
    _require(all(math.isfinite(w) for w in result), "non-finite trained weight")
    return tuple(result)


def _finite_runtime(network: NeuralNetwork) -> None:
    """Reject non-finite state anywhere, not merely the two observed outputs."""
    _require(
        all(
            math.isfinite(value)
            for neuron in network.neurons.values()
            for value in (
                neuron.v,
                neuron.u,
                neuron.energy,
                neuron.threshold_adaptation,
                neuron.last_external_current,
                neuron.last_synaptic_current,
                neuron.pre_trace,
                neuron.post_trace,
                neuron.firing_rate_estimate,
            )
        ),
        "non-finite native neuron state",
    )
    _require(
        all(
            math.isfinite(syn.weight) and math.isfinite(syn.eligibility)
            for connections in network.synapses.values()
            for syn in connections
        ),
        "non-finite native synapse state",
    )
    _require(
        all(
            math.isfinite(event.weight)
            for slot in network.event_slots
            for event in slot
        )
        and all(math.isfinite(value) for value in network.pending_currents.values()),
        "non-finite native event or input state",
    )


def _observe_episode_core(
    config: Mapping[str, Any],
    plan: EpisodePlan,
    episode: Episode,
    weights: Weights,
    *,
    arm: Arm | None = None,
    scale: float = 1.0,
) -> EpisodeObservation:
    """Native episode primitive (engineering fixtures only until formal approval).

    Training has teacher/reward on the specified target. All probes are fresh
    networks with frozen weight vectors and **no attached learning engine**.
    """
    plan.validate()
    _require(episode in plan.episodes, "episode outside manifest")
    training = arm is not None
    _require(arm in ARMS or arm is None, "unknown arm")
    _require(
        not training or (episode.partition == "train" and scale == 1.0),
        "teacher only on nominal train episodes",
    )
    allowed_scales = HOLDOUT_SCALES if episode.partition == "holdout" else (1.0,)
    _require(scale in allowed_scales, "unregistered perturbation")
    cfg = _config(config, plan.seed, arm)
    cfg_sha = _digest(cfg)
    network, inputs, outputs = _network(cfg, plan, weights)
    learning = LearningEngine(network, cfg) if training else None
    if learning is not None:
        learning.attach()
    _finite_runtime(network)
    weight_before = _weights(network, inputs, outputs)
    before = _state(network, cfg_sha, learning)
    pulses = episode.realized(scale)
    delivered: list[Pulse] = []
    observed: list[int] = []
    trace: list[TickObservation] = []
    reward_submission: tuple[int, float] | None = None
    try:
        for tick in range(plan.ticks):
            events = tuple((p.channel, p.current) for p in pulses if p.tick == tick)
            batch = {inputs[channel]: current for channel, current in events}
            teacher = (
                (episode.expected_output, plan.teacher_current)
                if training and tick == plan.teacher_tick
                else None
            )
            if teacher is not None:
                batch[outputs[teacher[0]]] = teacher[1]
            network.inject_current_batch(batch)
            _require(
                network.pending_currents == batch,
                "actual injection differs from manifest",
            )
            delivered.extend(
                Pulse(tick, channel, current) for channel, current in events
            )
            result = network.step()
            _finite_runtime(network)
            _require(
                result.tick == tick and result.external_injection_count == len(batch),
                "actual tick/input count mismatch",
            )
            _require(
                math.isclose(
                    result.external_total_current,
                    sum(batch.values()),
                    rel_tol=1e-12,
                    abs_tol=1e-12,
                ),
                "actual delivered aggregate mismatch",
            )
            spike_roles = tuple(
                i for i, nid in enumerate(outputs) if nid in result.spike_ids
            )
            observed.extend(spike_roles)
            voltages = tuple(network.neurons[nid].v for nid in outputs)
            _require(
                all(math.isfinite(v) for v in voltages), "non-finite output voltage"
            )
            trace.append(
                TickObservation(
                    tick,
                    events,
                    teacher,
                    tuple(result.spike_ids),
                    spike_roles,
                    voltages,
                )
            )
            if teacher is not None and learning is not None:
                _require(
                    teacher[0] in spike_roles,
                    "teacher failed to evoke intended target; invalid training episode",
                )
                if arm == "sham_replay":
                    learning.reset_state()  # same exposure and reward, no eligibility pairing
                learning.set_reward(plan.reward, result.tick)
                reward_submission = (result.tick, plan.reward)
        _finite_runtime(network)
        weights_after = _weights(network, inputs, outputs)
        after = _state(network, cfg_sha, learning)
        stats = learning.stats if learning is not None else None
        if not training or arm in ("learning_off", "sham_replay"):
            _require(weights_after == weight_before, "frozen/control weights changed")
        if learning is not None and arm == "sham_replay":
            _require(
                stats is not None
                and stats.rewards_received == 1
                and stats.reward_weight_updates == 0,
                "sham reward/weight integrity",
            )
        if learning is not None and arm == "learning_off":
            _require(
                stats is not None and stats.reward_weight_updates == 0,
                "learning-off weight update",
            )
        cue_sha = _digest([asdict(p) for p in sorted(delivered)])
        _require(
            cue_sha == episode.stimulus_sha256(scale),
            "realized cue fingerprint mismatch",
        )
        return EpisodeObservation(
            episode.episode_id,
            episode.partition,
            episode.expected_output,
            scale,
            cue_sha,
            cfg_sha,
            inputs,
            outputs,
            before,
            after,
            weight_before,
            weights_after,
            _digest(weight_before),
            _digest(weights_after),
            tuple(trace),
            _digest([asdict(row) for row in trace]),
            (
                "training_teacher"
                if training
                else classify_response(episode.expected_output, observed)
            ),
            reward_submission is not None,
            reward_submission,
            stats.rewards_received if stats else 0,
            stats.reward_weight_updates if stats else 0,
        )
    except Exception as exc:
        partial: dict[str, Any] = {
            "episode_id": episode.episode_id,
            "partition": episode.partition,
            "expected_output": episode.expected_output,
            "scale": scale,
            "planned_cue_sha256": episode.stimulus_sha256(scale),
            "config_sha256": cfg_sha,
            "input_node_ids": inputs,
            "output_node_ids": outputs,
            "state_before_sha256": before,
            "weights_before": weight_before,
            "reward_submission": reward_submission,
            "delivered_prefix": [asdict(p) for p in delivered],
            "trace_prefix": [asdict(row) for row in trace],
            "error_type": type(exc).__name__,
            "error": str(exc),
        }
        try:
            partial["state_at_failure_sha256"] = _state(network, cfg_sha, learning)
            partial["weights_at_failure"] = _weights(network, inputs, outputs)
        except Exception as capture_error:
            partial["failure_capture_error"] = type(capture_error).__name__
        # Do not invent state or normalize invalid numerical values into valid DATA.
        try:
            partial["trace_prefix_sha256"] = _digest(partial["trace_prefix"])
        except ValueError:
            partial["trace_prefix_sha256"] = None
        raise EpisodeIntegrityError(str(exc), partial) from exc
    finally:
        if learning is not None:
            learning.detach()


class EpisodeIntegrityError(ValueError):
    """Retain the actual available prefix of an invalid native episode."""

    def __init__(self, message: str, partial: dict[str, Any]) -> None:
        super().__init__(message)
        self.partial = partial


def observe_episode(
    config: Mapping[str, Any],
    plan: EpisodePlan,
    episode: Episode,
    weights: Weights,
    *,
    arm: Arm | None = None,
    scale: float = 1.0,
) -> EpisodeObservation:
    """Public primitive remains limited to the small engineering fixture scope."""
    _require_fixture_scope(plan)
    return _observe_episode_core(config, plan, episode, weights, arm=arm, scale=scale)


@dataclass(frozen=True, slots=True)
class ArmObservations:
    arm: Arm
    training: tuple[EpisodeObservation, ...]
    baseline: tuple[EpisodeObservation, ...]
    evaluated: tuple[EpisodeObservation, ...]
    diagnostic: EpisodeObservation
    frozen_weights: Weights


@dataclass(frozen=True, slots=True)
class HoldoutScore:
    scale: float
    baseline_accuracy: float
    accuracy: float

    @property
    def improvement(self) -> float:
        return self.accuracy - self.baseline_accuracy


def relative_holdout_improvement(
    scores: Mapping[Arm, Sequence[HoldoutScore]], *, diagnostic_correct: bool
) -> dict[str, Any]:
    """Descriptive paired comparison only, diagnostic cue cannot determine success."""
    _require(set(scores) == set(ARMS), "missing paired conditions")
    exact: dict[Arm, dict[float, HoldoutScore]] = {}
    for arm in ARMS:
        rows = scores[arm]
        indexed = {row.scale: row for row in rows}
        _require(
            len(rows) == len(indexed) == len(HOLDOUT_SCALES)
            and set(indexed) == set(HOLDOUT_SCALES),
            "missing/duplicate holdout scales",
        )
        _require(
            all(
                0 <= r.accuracy <= 1
                and 0 <= r.baseline_accuracy <= 1
                and math.isfinite(r.accuracy)
                and math.isfinite(r.baseline_accuracy)
                for r in rows
            ),
            "invalid accuracy",
        )
        exact[arm] = indexed
    comparisons: list[dict[str, float | bool]] = []
    for scale in HOLDOUT_SCALES:
        on = exact["learning_on"][scale]
        off = exact["learning_off"][scale]
        sham = exact["sham_replay"][scale]
        _require(
            on.baseline_accuracy == off.baseline_accuracy == sham.baseline_accuracy,
            "unmatched baseline",
        )
        comparisons.append(
            {
                "scale": scale,
                "learning_on_accuracy": on.accuracy,
                "learning_off_accuracy": off.accuracy,
                "sham_accuracy": sham.accuracy,
                "learning_on_improvement": on.improvement,
                "off_improvement": off.improvement,
                "sham_improvement": sham.improvement,
                "on_minus_off_improvement": on.improvement - off.improvement,
                "on_minus_sham_improvement": on.improvement - sham.improvement,
                "positive_against_both": on.improvement > 0
                and on.improvement > off.improvement
                and on.improvement > sham.improvement,
            }
        )
    return {
        "diagnostic_correct": diagnostic_correct,
        "paired_holdout_relative_improvement": all(
            bool(row["positive_against_both"]) for row in comparisons
        ),
        "comparisons": comparisons,
        "scientific_evidence": False,
        "decision_scope": "descriptive_per_seed_draft_not_preregistered",
    }


def _test_set(plan: EpisodePlan) -> tuple[tuple[Episode, float], ...]:
    parts: tuple[Partition, ...] = ("validation", "holdout")
    return tuple(
        (episode, scale)
        for part in parts
        for episode in plan.partition(part)
        for scale in (HOLDOUT_SCALES if part == "holdout" else (1.0,))
    )


def _verify_observation(
    record: EpisodeObservation,
    episode: Episode,
    scale: float,
    plan: EpisodePlan,
    arm: Arm | None,
) -> None:
    """Re-derive delivered identity and decision from raw episode traces."""
    _require(
        (record.episode_id, record.partition, record.expected_output, record.scale)
        == (episode.episode_id, episode.partition, episode.expected_output, scale),
        "episode identity mismatch",
    )
    _require(
        len(record.input_node_ids) == plan.channels
        and len(record.output_node_ids) == 2
        and len(set((*record.input_node_ids, *record.output_node_ids)))
        == plan.channels + 2,
        "invalid native node mapping",
    )
    _require(
        tuple(row.tick for row in record.trace) == tuple(range(plan.ticks)),
        "missing or unordered trace ticks",
    )
    actual_cue: list[Pulse] = []
    outputs: list[int] = []
    for row in record.trace:
        actual_cue.extend(
            Pulse(row.tick, channel, current)
            for channel, current in row.delivered_inputs
        )
        expected_teacher = (
            (episode.expected_output, plan.teacher_current)
            if arm is not None and row.tick == plan.teacher_tick
            else None
        )
        _require(
            row.delivered_teacher == expected_teacher,
            "teacher schedule mismatch/leakage",
        )
        observed_roles = tuple(
            i
            for i, nid in enumerate(record.output_node_ids)
            if nid in row.observed_spikes
        )
        _require(
            row.observed_outputs == observed_roles,
            "output roles disagree with actual native spikes",
        )
        if expected_teacher is not None:
            _require(expected_teacher[0] in observed_roles, "teacher response missing")
        outputs.extend(observed_roles)
    _require(
        tuple(sorted(actual_cue)) == episode.realized(scale),
        "delivered schedule differs from plan",
    )
    _require(record.cue_sha256 == episode.stimulus_sha256(scale), "cue digest mismatch")
    _require(
        record.trace_sha256 == _digest([asdict(row) for row in record.trace]),
        "trace digest mismatch",
    )
    _require(
        record.weights_before_sha256 == _digest(record.weights_before)
        and record.weights_after_sha256 == _digest(record.weights_after),
        "weight digest mismatch",
    )
    _require(
        all(
            len(value) == 64 and all(c in "0123456789abcdef" for c in value)
            for value in (record.state_before_sha256, record.state_after_sha256)
        ),
        "missing canonical state digest",
    )
    expected_outcome = (
        "training_teacher"
        if arm is not None
        else classify_response(episode.expected_output, outputs)
    )
    _require(
        record.outcome == expected_outcome, "outcome does not match native response"
    )
    _require(
        record.reward_submitted == (arm is not None),
        "unexpected/missing reward submission",
    )
    _require(
        record.reward_submission
        == ((plan.teacher_tick, plan.reward) if arm is not None else None),
        "reward timing/value differs from matched plan",
    )
    _require(
        record.rewards_received == (1 if arm in ("learning_on", "sham_replay") else 0),
        "reward receipt mismatch",
    )
    if arm != "learning_on":
        _require(
            record.weights_before == record.weights_after
            and record.reward_weight_updates == 0,
            "frozen/control weight mutation",
        )


def reduce_observed_seed(
    plan: EpisodePlan, arms: Mapping[Arm, ArmObservations]
) -> dict[str, Any]:
    """Paired data-only reducer of complete native traces, never retunes labels."""
    plan.validate()
    _require(set(arms) == set(ARMS), "missing paired conditions")
    train = plan.partition("train")
    test_set = _test_set(plan)
    reference = arms["learning_on"]
    _require(bool(reference.baseline), "missing baseline")
    initial = reference.baseline[0].weights_before
    scores: dict[Arm, tuple[HoldoutScore, ...]] = {}
    for arm in ARMS:
        records = arms[arm]
        _require(
            records.arm == arm and records.baseline == reference.baseline,
            "unmatched arm/baseline",
        )
        _require(
            len(records.training) == len(train)
            and len(records.evaluated) == len(records.baseline) == len(test_set),
            "incomplete paired episode observations",
        )
        weights = initial
        for observation, episode in zip(records.training, train, strict=True):
            _verify_observation(observation, episode, 1.0, plan, arm)
            _require(
                observation.weights_before == weights,
                "training weight continuation mismatch",
            )
            _require(
                observation.input_node_ids == reference.baseline[0].input_node_ids
                and observation.output_node_ids
                == reference.baseline[0].output_node_ids,
                "unmatched native topology",
            )
            weights = observation.weights_after
        _require(weights == records.frozen_weights, "incorrect frozen trained weights")
        for pre, post, (episode, scale) in zip(
            records.baseline, records.evaluated, test_set, strict=True
        ):
            _verify_observation(pre, episode, scale, plan, None)
            _verify_observation(post, episode, scale, plan, None)
            _require(
                pre.weights_before == initial and post.weights_before == weights,
                "incorrect evaluation weight vector",
            )
            _require(
                pre.input_node_ids
                == post.input_node_ids
                == reference.baseline[0].input_node_ids
                and pre.output_node_ids
                == post.output_node_ids
                == reference.baseline[0].output_node_ids,
                "unmatched native topology",
            )
        _verify_observation(records.diagnostic, train[0], 1.0, plan, None)
        _require(
            records.diagnostic.weights_before == weights,
            "diagnostic used non-frozen weights",
        )
        rows: list[HoldoutScore] = []
        for scale in HOLDOUT_SCALES:
            before_rows = tuple(
                r
                for r in records.baseline
                if r.partition == "holdout" and r.scale == scale
            )
            after_rows = tuple(
                r
                for r in records.evaluated
                if r.partition == "holdout" and r.scale == scale
            )
            rows.append(
                HoldoutScore(
                    scale,
                    sum(r.correct for r in before_rows) / len(before_rows),
                    sum(r.correct for r in after_rows) / len(after_rows),
                )
            )
        scores[arm] = tuple(rows)
    decision = relative_holdout_improvement(
        scores, diagnostic_correct=reference.diagnostic.correct
    )
    decision["plan_sha256"] = plan.manifest_sha256()
    decision["seed"] = plan.seed
    decision["native_weight_change"] = reference.frozen_weights != initial
    decision["native_association_candidate_descriptive"] = bool(
        decision["native_weight_change"]
        and decision["paired_holdout_relative_improvement"]
    )
    return decision


def _evaluate_seed_core(
    config: Mapping[str, Any],
    plan: EpisodePlan,
    emit: Callable[[dict[str, Any]], None],
) -> tuple[dict[Arm, ArmObservations], dict[str, Any]]:
    """Internal episode evaluator: only guarded fixture/consumed-owner entrypoints use it."""
    plan.validate()
    initial = float(config.get("learning_experiment", {}).get("initial_weight", 0.05))
    initial_weights = (initial,) * (plan.channels * 2)
    test_set = _test_set(plan)

    def record(
        role: str,
        episode: Episode,
        weights: Weights,
        *,
        owner_arm: Arm | None = None,
        scale: float = 1.0,
    ) -> EpisodeObservation:
        try:
            result = _observe_episode_core(
                config,
                plan,
                episode,
                weights,
                arm=owner_arm if role == "training" else None,
                scale=scale,
            )
        except EpisodeIntegrityError as exc:
            emit(
                {
                    "role": "invalid",
                    "attempted_role": role,
                    "arm": owner_arm,
                    "partial": exc.partial,
                }
            )
            raise
        emit({"role": role, "arm": owner_arm, "observation": asdict(result)})
        return result

    baseline = tuple(
        record("baseline", ep, initial_weights, scale=scale) for ep, scale in test_set
    )
    results: dict[Arm, ArmObservations] = {}
    for arm in ARMS:
        weights = initial_weights
        training: list[EpisodeObservation] = []
        for episode in plan.partition("train"):
            observation = record("training", episode, weights, owner_arm=arm)
            training.append(observation)
            weights = observation.weights_after
        evaluated = tuple(
            record("evaluated", ep, weights, owner_arm=arm, scale=scale)
            for ep, scale in test_set
        )
        diagnostic = record(
            "diagnostic", plan.partition("train")[0], weights, owner_arm=arm
        )
        results[arm] = ArmObservations(
            arm, tuple(training), baseline, evaluated, diagnostic, weights
        )
    return results, reduce_observed_seed(plan, results)


def _evaluate_seed(
    config: Mapping[str, Any], plan: EpisodePlan
) -> tuple[dict[Arm, ArmObservations], dict[str, Any]]:
    _require_fixture_scope(plan)
    return _evaluate_seed_core(config, plan, lambda _event: None)


def _require_fixture_scope(plan: EpisodePlan) -> None:
    # Public fixture entry cannot execute scientific-size or proposed-seed
    # plans. The separate one-use protected local worker verifies reviewed
    # authority, exact source/current gates and the complete reviewed plan.
    if not (
        0 <= plan.seed <= 1000
        and plan.channels <= 4
        and plan.ticks <= 8
        and len(plan.episodes) == 6
    ):
        execute_prospective_candidate()


def evaluate_engineering_fixture(
    config: Mapping[str, Any], plan: EpisodePlan
) -> tuple[dict[Arm, ArmObservations], dict[str, Any]]:
    """Exercise the complete evaluator only within the tiny draft QA envelope."""
    return _evaluate_seed(config, plan)


def execute_prospective_candidate() -> None:
    """Fail closed until the distinct protocol has reviewed frozen authority."""
    raise PermissionError(
        "GEN001-V2 is DRAFT_NOT_PREREGISTERED; formal execution is not authorized"
    )
