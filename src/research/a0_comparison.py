"""Prospective A0 CPU membrane comparison. No registration or launch authority.

The exact review package is immutable. Scientific arms are reached only through
a separate, locally authorized worker. Public engineering fixtures are limited
to eight synthetic ticks and cannot exercise a reviewed 512-tick arm.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from collections.abc import Callable, Sequence
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

PACKAGE_PATH = Path("research/proposals/PROPOSED-A0-PAN-pilot-review.json")
PACKAGE_SHA256 = "857314b4e676ca5cd302d23d2f8fc69c7bfac4ed39c53a8f22595bcce33551fb"
PROTOCOL = "a0_matched_cpu_membrane_v1"
SEEDS = tuple(range(970101, 970107))
TICKS = 512
MAX_ARMS = 552
GIB = 1024**3
MAX_ARM_RAW = 32 * 1024**2
MAX_STAGE_RAW = 2 * GIB
ARM_TIMEOUT = 60
STAGE_TIMEOUT = 7200
PLAYGROUND = (
    "izhikevich_rs",
    "izhikevich_fs",
    "izhikevich_ib",
    "izhikevich_chattering",
    "izhikevich_lts",
    "izhikevich_resonator",
    "izhikevich_sensory",
    "izhikevich_motor",
    "lif",
    "adex",
    "pan_adex_5d",
    "hodgkin_huxley_na_k_ca",
    "multi_compartment_linear",
    "multi_compartment_nmda",
)
NATIVE = (
    "REGULAR_SPIKING",
    "FAST_SPIKING",
    "INTRINSICALLY_BURSTING",
    "CHATTERING",
    "LOW_THRESHOLD_SPIKING",
    "RESONATOR",
    "SENSORY",
    "MOTOR",
    "LIF",
)
WAVEFORMS = ("silence", "step", "brief_pulse_train", "frequency_train")
PathName = Literal["playground_cpu", "native_cpu"]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(json_bytes(value)).hexdigest()


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024**2), b""):
            h.update(chunk)
    return h.hexdigest()


def object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        require(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw: bytes) -> dict[str, Any]:
    value: object = json.loads(raw, object_pairs_hook=object_pairs)
    require(isinstance(value, dict), "expected JSON object")
    json_bytes(value)
    return cast(dict[str, Any], value)


def object_value(value: object) -> dict[str, Any]:
    require(isinstance(value, dict), "expected object")
    return cast(dict[str, Any], value)


def load_exact(root: Path) -> dict[str, Any]:
    path = root / PACKAGE_PATH
    require(
        path.is_file()
        and not path.is_symlink()
        and path.resolve().is_relative_to(root.resolve()),
        "exact review package missing",
    )
    require(
        path.stat().st_size <= 1024**2 and file_digest(path) == PACKAGE_SHA256,
        "review package bytes changed",
    )
    payload = decode(path.read_bytes())
    require(
        payload.get("schema") == "MHRN_PROPOSED_A0_PAN_SEMANTIC_PILOT_V1"
        and payload.get("status") == "PROPOSED_NOT_REGISTERED_NOT_AUTHORIZED"
        and payload.get("execution_authorized") is False
        and payload.get("scientific_evidence") is False,
        "review package status changed",
    )
    files = object_value(object_value(payload["source"])["files"])
    for name, item in files.items():
        doc = object_value(item)
        file = root / name
        require(
            file.is_file()
            and not file.is_symlink()
            and file.resolve().is_relative_to(root.resolve()),
            "review-bound source missing",
        )
        require(
            file_digest(file) == doc["main_sha256"] == doc["develop_sha256"],
            f"review-bound source changed: {name}",
        )
    return payload


@dataclass(frozen=True, slots=True)
class Arm:
    index: int
    seed: int
    path: PathName
    profile: str
    waveform: str
    currents: tuple[int, ...]

    @property
    def arm_id(self) -> str:
        return f"A{self.index:04d}"

    def identity(self) -> dict[str, Any]:
        return {
            "arm_id": self.arm_id,
            "seed": self.seed,
            "path": self.path,
            "profile": self.profile,
            "waveform": self.waveform,
            "input_sha256": digest(list(self.currents)),
            "ticks": len(self.currents),
        }


def reviewed_arms(root: Path) -> tuple[Arm, ...]:
    raw = load_exact(root)
    a0 = object_value(raw["A0_matched"])
    require(
        a0["dt_ms"] == 1
        and a0["ticks_per_arm"] == TICKS
        and a0["playground_labels"] == list(PLAYGROUND)
        and a0["native_labels"] == list(NATIVE)
        and a0["playground_arms"] == 336
        and a0["native_arms"] == 216
        and a0["cuda_membrane_arms_conditional"] == 72,
        "reviewed A0 factors changed",
    )
    require(raw["seeds"]["matched_a0"] == list(SEEDS), "seed order changed")
    rows = cast(list[dict[str, Any]], a0["waveforms"])
    require(len(rows) == len(SEEDS), "missing seed waveform")
    arms: list[Arm] = []
    for seed, row in zip(SEEDS, rows, strict=True):
        require(row["seed"] == seed, "waveform seed mismatch")
        waves = object_value(row["waveforms"])
        require(set(waves) == set(WAVEFORMS), "waveform set changed")
        currents: dict[str, tuple[int, ...]] = {}
        for wave in WAVEFORMS:
            item = object_value(waves[wave])
            values = cast(list[object], item["currents"])
            require(
                len(values) == TICKS
                and all(type(v) is int and 0 <= v <= 64 for v in values),
                "invalid matched current vector",
            )
            require(digest(values) == item["sha256"], "waveform hash changed")
            currents[wave] = tuple(cast(list[int], values))
        for path, profiles in (("playground_cpu", PLAYGROUND), ("native_cpu", NATIVE)):
            for profile in profiles:
                for wave in WAVEFORMS:
                    arms.append(
                        Arm(
                            len(arms) + 1,
                            seed,
                            cast(PathName, path),
                            profile,
                            wave,
                            currents[wave],
                        )
                    )
    require(len(arms) == MAX_ARMS, "incorrect reviewed arm count")
    return tuple(arms)


def _finite(value: object) -> bool:
    if type(value) is float:
        return math.isfinite(value)
    if (
        type(value) is int
        or type(value) is bool
        or value is None
        or isinstance(value, str)
    ):
        return True
    if isinstance(value, list):
        return all(_finite(v) for v in cast(list[object], value))
    if isinstance(value, dict):
        return all(_finite(v) for v in cast(dict[str, object], value).values())
    return False


def tagged(value: object) -> object:
    """Preserve invalid numeric prefix without allowing it into valid reduction."""
    if type(value) is float and not math.isfinite(value):
        return {"NONFINITE": repr(value)}
    if isinstance(value, list):
        return [tagged(v) for v in cast(list[object], value)]
    if isinstance(value, dict):
        return {k: tagged(v) for k, v in cast(dict[str, object], value).items()}
    return value


@dataclass
class _Engine:
    parameters: dict[str, Any]
    snapshot: Callable[[], dict[str, Any]]
    step: Callable[[int, int], bool]
    consumed: Callable[[int], int | float]


def _engine(path: PathName, profile: str) -> _Engine:
    if path == "playground_cpu":
        from src.playground.registry.neuron_models import get_neuron_model

        require(profile in PLAYGROUND, "unknown Playground profile")
        spec = get_neuron_model(profile)
        params = dict(spec.parameters)
        state = spec.state_factory(params)

        def playground_step(_tick: int, current: int) -> bool:
            return spec.step(state, float(current), 1.0, params)

        return _Engine(
            params, lambda: deepcopy(state), playground_step, lambda current: current
        )
    require(path == "native_cpu" and profile in NATIVE, "unknown native profile")
    from src.core.neuron import NeuronConfig, NeuronModel, NeuronType, create_neuron

    kind = NeuronType.REGULAR_SPIKING if profile == "LIF" else NeuronType[profile]
    model = (
        NeuronModel.LEAKY_INTEGRATE_AND_FIRE
        if profile == "LIF"
        else NeuronModel.IZHIKEVICH
    )
    a, b, c, d = kind.default_params
    cfg = NeuronConfig.isolated_reference(
        model=model,
        dt_ms=1.0,
        a=a,
        b=b,
        c=c,
        d=d,
        initial_v=-65.0,
        initial_u=b * -65.0,
        refractory_ticks=0,
    )
    neuron = create_neuron(0, neuron_type=kind, config=cfg)
    require(
        (neuron.a, neuron.b, neuron.c, neuron.d, neuron.v, neuron.u)
        == (a, b, c, d, -65.0, b * -65.0),
        "native effective initial config mismatch",
    )

    def snapshot() -> dict[str, Any]:
        raw = neuron.to_dict()
        # Static config emitted once; role metadata is separate from actual state.
        return {
            k: v
            for k, v in raw.items()
            if k
            not in {
                "config",
                "neuron_type",
                "neuron_id",
                "model",
                "model_version",
                "schema_version",
                "a",
                "b",
                "c",
                "d",
                "spike_cost",
            }
        }

    def native_step(tick: int, current: int) -> bool:
        return neuron.step(
            float(current), tick, external_current=float(current), synaptic_current=0.0
        )

    return _Engine(
        neuron.config.to_dict(),
        snapshot,
        native_step,
        lambda _current: neuron.last_external_current,
    )


def profile_metadata() -> dict[str, dict[str, Any]]:
    """Instantiate initial state only; no numerical step or scientific run."""
    result: dict[str, dict[str, Any]] = {}
    for path, profiles in (("playground_cpu", PLAYGROUND), ("native_cpu", NATIVE)):
        for profile in profiles:
            engine = _engine(cast(PathName, path), profile)
            result[f"{path}/{profile}"] = {
                "parameters": engine.parameters,
                "initial": engine.snapshot(),
            }
    return result


def _observe(arm: Arm, emit: Callable[[dict[str, Any]], None]) -> None:
    """Actual sequential call path, only guarded local worker or tiny fixture."""
    engine = _engine(arm.path, arm.profile)
    started = time.monotonic()
    emit(
        {
            "kind": "header",
            "arm": arm.identity(),
            "input_receipt": (
                "delivered_step_argument"
                if arm.path == "playground_cpu"
                else "actual_native_external_current"
            ),
            "parameters": engine.parameters,
            "initial": engine.snapshot(),
            "dt_ms": 1.0,
            "scientific_evidence": False,
        }
    )
    for tick, current in enumerate(arm.currents):
        pre = engine.snapshot()
        post: dict[str, Any] | None = None
        spiked: bool | None = None
        try:
            require(
                time.monotonic() - started < ARM_TIMEOUT, "arm time budget exhausted"
            )
            require(_finite(pre), "nonfinite pre-state")
            spiked = engine.step(tick, current)
            post = engine.snapshot()
            consumed = engine.consumed(current)
            require(type(spiked) is bool, "non-boolean native spike return")
            require(
                _finite(post) and _finite(consumed),
                "nonfinite post-state or actual input",
            )
            require(consumed == current, "actual input mismatch")
            emit(
                {
                    "kind": "tick",
                    "tick": tick,
                    "input": current,
                    "consumed_input": consumed,
                    "pre": pre,
                    "post": post,
                    "spiked": spiked,
                }
            )
        except BaseException as exc:
            # Partial failed step retained, including explicit NaN/Inf markers.
            if post is None:
                try:
                    post = engine.snapshot()
                except Exception:
                    pass
            emit(
                {
                    "kind": "invalid",
                    "tick": tick,
                    "input": current,
                    "pre": tagged(pre),
                    "post": tagged(post),
                    "spiked": spiked,
                    "error_type": type(exc).__name__,
                    "reason": str(exc)[:4000],
                }
            )
            raise


def engineering_fixture(
    path: PathName, profile: str, currents: Sequence[int]
) -> list[dict[str, Any]]:
    """Small engineering trace only; cannot execute the exact reviewed schedule."""
    require(
        1 <= len(currents) <= 8
        and all(type(i) is int and -10 <= i <= 64 for i in currents),
        "tiny fixture limits",
    )
    rows: list[dict[str, Any]] = []
    _observe(Arm(0, 0, path, profile, "fixture", tuple(currents)), rows.append)
    return rows


def _state_shape(arm: Arm, state: dict[str, Any]) -> None:
    if arm.path == "playground_cpu":
        if arm.profile.startswith("izhikevich"):
            expected = {"v", "u"}
        elif arm.profile == "lif":
            expected = {"v"}
        elif arm.profile in ("adex", "pan_adex_5d"):
            expected = {"v", "w"}
        elif arm.profile == "hodgkin_huxley_na_k_ca":
            expected = {"v", "m", "h", "n", "ca_gate", "prev_v"}
        else:
            expected = {"v", "soma_v", "dendrite_v"}
        require(set(state) == expected, "unexpected Playground state shape")
        for key in expected:
            item = state[key]
            if key == "dendrite_v":
                require(
                    isinstance(item, list)
                    and len(cast(list[object], item)) == 2
                    and all(type(v) in (float, int) for v in cast(list[object], item)),
                    "bad dendrite state",
                )
            else:
                require(type(item) in (float, int), "bad membrane state")
    else:
        expected = {
            "v",
            "u",
            "energy",
            "spike_counter",
            "last_spike_tick",
            "threshold_adaptation",
            "last_external_current",
            "last_synaptic_current",
            "pre_trace",
            "post_trace",
            "firing_rate_estimate",
            "model_switch_count",
            "last_model_switch_tick",
            "enabled",
            "spike_count_window",
            "last_update_tick",
            "refractory_until_tick",
            "has_stepped",
        }
        require(set(state) == expected, "unexpected native state shape")
        for key in expected:
            val = state[key]
            if key in {"enabled", "has_stepped"}:
                require(type(val) is bool, "invalid native boolean state")
            elif key in {
                "spike_counter",
                "last_spike_tick",
                "model_switch_count",
                "last_model_switch_tick",
                "spike_count_window",
                "last_update_tick",
                "refractory_until_tick",
            }:
                require(type(val) is int, "invalid native counter")
            else:
                require(type(val) in (int, float), "invalid native numerical state")
    require(_finite(state), "nonfinite state")


def reduce_arm(
    arm: Arm, rows: Sequence[dict[str, Any]], expected: dict[str, Any]
) -> dict[str, Any]:
    """Data-only independent reducer: never calls an engine or fills missing data."""
    require(len(rows) == len(arm.currents) + 1, "incomplete or excess raw records")
    header = rows[0]
    require(
        set(header)
        == {
            "kind",
            "arm",
            "input_receipt",
            "parameters",
            "initial",
            "dt_ms",
            "scientific_evidence",
        }
        and header["kind"] == "header"
        and header["arm"] == arm.identity()
        and header["dt_ms"] == 1.0
        and header["scientific_evidence"] is False
        and header["input_receipt"]
        == (
            "delivered_step_argument"
            if arm.path == "playground_cpu"
            else "actual_native_external_current"
        ),
        "raw arm identity mismatch",
    )
    params = object_value(header["parameters"])
    require(
        bool(params)
        and _finite(params)
        and json_bytes(params) == json_bytes(expected["parameters"]),
        "invalid or mismatched parameter receipt",
    )
    previous = object_value(header["initial"])
    require(
        json_bytes(previous) == json_bytes(expected["initial"]),
        "initial-state receipt mismatch",
    )
    _state_shape(arm, previous)
    initial_v = float(previous["v"])
    trace_hash = hashlib.sha256()
    trace_hash.update(json_bytes(previous) + b"\n")
    spikes: list[int] = []
    voltages = [initial_v]
    for tick, (current, row) in enumerate(zip(arm.currents, rows[1:], strict=True)):
        require(
            set(row)
            == {"kind", "tick", "input", "consumed_input", "pre", "post", "spiked"}
            and row["kind"] == "tick"
            and type(row["tick"]) is int
            and row["tick"] == tick,
            "invalid, missing or unordered tick observation",
        )
        require(
            type(row["input"]) is int
            and row["input"] == current
            and type(row["consumed_input"]) in (int, float)
            and row["consumed_input"] == current
            and type(row["spiked"]) is bool,
            "input/spike receipt mismatch",
        )
        pre, post = object_value(row["pre"]), object_value(row["post"])
        _state_shape(arm, pre)
        _state_shape(arm, post)
        # Exact serialized predecessor, not tolerant/rounded waveform matching.
        require(
            json_bytes(pre) == json_bytes(previous),
            "raw predecessor continuity mismatch",
        )
        if arm.path == "native_cpu":
            require(
                post["last_external_current"] == current
                and post["last_synaptic_current"] == 0
                and post["spike_counter"] == pre["spike_counter"] + int(row["spiked"])
                and post["last_spike_tick"]
                == (tick if row["spiked"] else pre["last_spike_tick"])
                and post["last_update_tick"] == tick
                and post["has_stepped"] is True
                and post["threshold_adaptation"] == 0
                and post["pre_trace"] == post["post_trace"] == 0,
                "native receipt does not agree with actual step bookkeeping",
            )
        if row["spiked"]:
            spikes.append(tick)
        post_v = float(post["v"])
        voltages.append(post_v)
        trace_hash.update(
            json_bytes({"post": post, "spiked": row["spiked"], "input": current})
            + b"\n"
        )
        previous = post
    isi = [b - a for a, b in zip(spikes, spikes[1:])]
    driven = [i for i, current in enumerate(arm.currents) if current != 0]
    onset = driven[0] if driven else None
    offset = driven[-1] if driven else None
    first_after_onset = next(
        (tick for tick in spikes if onset is not None and tick >= onset), None
    )
    return {
        "arm": arm.identity(),
        "status": "valid_observations",
        "response": "silent" if not spikes else "spiking",
        "spike_count": len(spikes),
        "spike_ticks": spikes,
        "first_spike_tick": spikes[0] if spikes else None,
        "isi_ticks": isi,
        "stimulus_onset_tick": onset,
        "first_spike_at_or_after_stimulus_tick": first_after_onset,
        "first_spike_latency_from_onset_ticks": (
            first_after_onset - onset
            if first_after_onset is not None and onset is not None
            else None
        ),
        "spikes_before_onset": (
            sum(t < onset for t in spikes) if onset is not None else len(spikes)
        ),
        "spikes_during_nonzero_input": sum(arm.currents[t] != 0 for t in spikes),
        "spikes_after_last_nonzero_input": (
            sum(t > offset for t in spikes) if offset is not None else None
        ),
        "rate_hz": len(spikes) * 1000.0 / len(arm.currents),
        "initial_v": initial_v,
        "final_v": voltages[-1],
        "min_v": min(voltages),
        "max_v": max(voltages),
        "parameters_sha256": digest(params),
        "observed_trace_sha256": trace_hash.hexdigest(),
        "observed_state_fields": sorted(previous),
        "u_endpoint_for_lif": False if arm.profile in ("lif", "LIF") else None,
        "scientific_evidence": False,
    }
