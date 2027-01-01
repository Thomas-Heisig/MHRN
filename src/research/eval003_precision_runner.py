"""Fixed scientific implementation for the newly authorized EVAL003-V2 study.

This module is imported only by the restricted local worker; the dashboard
never imports Brian2 or runs these conditions in its request thread.
"""

from __future__ import annotations

import importlib
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from src.core.neuron import NeuronModel, create_neuron
from src.core.neuron_models import (
    apply_spike_reset,
    integrate_membrane,
    spike_threshold,
)

from .eval003_precision_authority import config
from .eval003_precision_contract import (
    CLOCK_TOL,
    binary64_digest,
    failure_observation,
    file_digest,
    require,
    write_json,
)

UPDATE_CODE = "I = stimulus(t, i)\nv += 0.5*(0.04*v*v+5*v+140-u+I)\nv += 0.5*(0.04*v*v+5*v+140-u+I)\nu += 0.02*(0.2*v-u)"


def native_run(
    initial: list[list[float]],
    inputs: list[list[float]],
    failure_capture: Path | None = None,
) -> dict[str, Any]:
    cfg = config()
    cells = [
        create_neuron(i, config=cfg, v=state[0], u=state[1])
        for i, state in enumerate(initial)
    ]
    actual_initial = [[n.v, n.u] for n in cells]
    require(
        binary64_digest(actual_initial) == binary64_digest(initial),
        "native initial state differs",
    )
    require(
        all(
            (n.a, n.b, n.c, n.d, n.model, n.config.to_dict())
            == (0.02, 0.2, -65.0, 8.0, NeuronModel.IZHIKEVICH, cfg.to_dict())
            for n in cells
        ),
        "native effective config differs",
    )
    trace: dict[str, Any] = {
        "pre_v": [],
        "pre_u": [],
        "post_v": [],
        "post_u": [],
        "spikes": [],
        "consumed_inputs": [],
        "interval_indices": [],
        "native_step_ticks": [],
        "actual_initial": actual_initial,
        "actual_config": cfg.to_dict(),
        "pre_state_source": "isolated membrane helper evaluated from actual native predecessor; actual Neuron.step post state and spike recorded separately",
        "helper_step_disagreements": [],
    }
    for t, row in enumerate(inputs):
        pv: list[float] = []
        pu: list[float] = []
        consumed: list[float] = []
        for c, (neuron, current) in enumerate(zip(cells, row, strict=True)):
            v, u = integrate_membrane(
                NeuronModel.IZHIKEVICH,
                v=neuron.v,
                u=neuron.u,
                input_current=current,
                dt_ms=cfg.dt_ms,
                a=neuron.a,
                b=neuron.b,
                lif_resting_potential=cfg.lif_resting_potential,
                lif_tau_m_ms=cfg.lif_tau_m_ms,
                lif_resistance=cfg.lif_resistance,
            )
            pv.append(v)
            pu.append(u)
            helper_spike = v >= cfg.izhikevich_threshold
            expected = (
                apply_spike_reset(
                    NeuronModel.IZHIKEVICH,
                    v=v,
                    u=u,
                    c=neuron.c,
                    d=neuron.d,
                    lif_reset=cfg.lif_reset,
                )
                if helper_spike
                else (v, u)
            )
            observed = neuron.step(
                current, t + 1, external_current=current, synaptic_current=0.0
            )
            if observed:
                trace["spikes"].append([t, c])
            if helper_spike != observed or expected != (neuron.v, neuron.u):
                trace["helper_step_disagreements"].append([t, c])
            # The actual public step records the consumed numeric external current.
            consumed.append(neuron.last_external_current + neuron.last_synaptic_current)
            if not all(
                math.isfinite(x) for x in (v, u, neuron.v, neuron.u, consumed[-1])
            ):
                if failure_capture is not None:
                    failure_observation(
                        failure_capture,
                        {
                            "finite_prefix": trace,
                            "offending_tick": t,
                            "cell": c,
                            "input": current,
                            "pre": [v, u],
                            "post": [neuron.v, neuron.u],
                        },
                    )
                raise ValueError(f"nonfinite native state at tick {t} cell {c}")
        trace["pre_v"].append(pv)
        trace["pre_u"].append(pu)
        trace["post_v"].append([n.v for n in cells])
        trace["post_u"].append([n.u for n in cells])
        trace["consumed_inputs"].append(consumed)
        trace["interval_indices"].append(t)
        trace["native_step_ticks"].append(t + 1)
    return trace


def ordered_scalar_run(
    initial: list[list[float]],
    inputs: list[list[float]],
    failure_capture: Path | None = None,
) -> dict[str, Any]:
    """Independent written arithmetic expression; never invokes native helpers."""
    states = [list(row) for row in initial]
    trace: dict[str, Any] = {
        "pre_v": [],
        "pre_u": [],
        "post_v": [],
        "post_u": [],
        "spikes": [],
        "consumed_inputs": [],
        "interval_indices": [],
        "actual_initial": initial,
        "control_class": "ordered scalar engineering arithmetic, not external simulator",
    }
    for t, row in enumerate(inputs):
        pv: list[float] = []
        pu: list[float] = []
        for c, current in enumerate(row):
            v, u = states[c]
            v += 0.5 * (0.04 * v * v + 5.0 * v + 140.0 - u + current)
            v += 0.5 * (0.04 * v * v + 5.0 * v + 140.0 - u + current)
            u += 0.02 * (0.2 * v - u)
            pv.append(v)
            pu.append(u)
            if v >= 30.0:
                v = -65.0
                u += 8.0
                trace["spikes"].append([t, c])
            if not all(math.isfinite(x) for x in (pv[-1], pu[-1], v, u)):
                if failure_capture is not None:
                    failure_observation(
                        failure_capture,
                        {
                            "finite_prefix": trace,
                            "offending_tick": t,
                            "cell": c,
                            "input": current,
                            "pre": [pv[-1], pu[-1]],
                            "post": [v, u],
                        },
                    )
                raise ValueError(f"nonfinite scalar state at tick {t} cell {c}")
            states[c] = [v, u]
        trace["pre_v"].append(pv)
        trace["pre_u"].append(pu)
        trace["post_v"].append([row[0] for row in states])
        trace["post_u"].append([row[1] for row in states])
        trace["consumed_inputs"].append(list(row))
        trace["interval_indices"].append(t)
    return trace


def threshold_edge_fixture() -> list[dict[str, Any]]:
    cfg = config()
    threshold = spike_threshold(
        NeuronModel.IZHIKEVICH,
        izhikevich_threshold=cfg.izhikevich_threshold,
        lif_threshold=cfg.lif_threshold,
    )
    result: list[dict[str, Any]] = []
    for v in (math.nextafter(30.0, -math.inf), 30.0, math.nextafter(30.0, math.inf)):
        spike = v >= threshold
        post = (
            apply_spike_reset(
                NeuronModel.IZHIKEVICH,
                v=v,
                u=-13.0,
                c=cfg.c,
                d=cfg.d,
                lif_reset=cfg.lif_reset,
            )
            if spike
            else (v, -13.0)
        )
        result.append(
            {
                "v": v,
                "u": -13.0,
                "threshold": threshold,
                "spike": spike,
                "post_v": post[0],
                "post_u": post[1],
                "engineering_control": True,
            }
        )
    return result


def _generated_code(obj: Any) -> list[dict[str, Any]]:
    """Capture the actual CodeObject blocks, not reconstructed DSL text."""
    records: list[dict[str, Any]] = []
    for codeobj in obj.code_objects:
        code: object = codeobj.code
        if isinstance(code, str):
            blocks: dict[object, object] = {"run": code}
        elif isinstance(code, Mapping):
            blocks = dict(cast(Mapping[object, object], code))
        else:
            raise ValueError("unsupported generated Brian2 code block type")
        require(
            bool(blocks)
            and all(
                isinstance(k, str) and isinstance(v, str) for k, v in blocks.items()
            )
            and any(isinstance(v, str) and v.strip() for v in blocks.values()),
            "actual generated Brian2 code absent",
        )
        records.append(
            {
                "name": str(codeobj.name),
                "template": str(codeobj.template_name),
                "blocks": blocks,
            }
        )
    require(bool(records), "Brian2 CodeObject not generated before groups execution")
    return records


def brian_run(
    initial: list[list[float]],
    inputs: list[list[float]],
    code_capture: Path,
    failure_capture: Path | None = None,
) -> dict[str, Any]:
    """One fixed matched Brian2 backend in a worker main thread, no code mutation."""
    brian: Any = importlib.import_module("brian2")
    np: Any = importlib.import_module("numpy")
    require(brian.__version__ == "2.10.1", "Brian2 dependency version not frozen")
    brian.start_scope()
    brian.prefs.codegen.target = "numpy"
    brian.prefs.core.default_float_dtype = np.float64
    arr = np.asarray(inputs, dtype=np.float64)
    stimulus = brian.TimedArray(arr, dt=brian.ms)
    group = brian.NeuronGroup(
        len(initial),
        "v : 1\nu : 1\nI : 1",
        threshold="v >= 30",
        reset="v = -65; u += 8",
        dt=brian.ms,
        dtype=np.float64,
        namespace={"stimulus": stimulus},
    )
    group.v = np.asarray([s[0] for s in initial], dtype=np.float64)
    group.u = np.asarray([s[1] for s in initial], dtype=np.float64)
    actual_initial = np.column_stack((group.v[:], group.u[:])).tolist()
    require(
        binary64_digest(actual_initial) == binary64_digest(initial),
        "Brian2 actual initial state differs",
    )
    update = group.run_regularly(UPDATE_CODE, dt=brian.ms, when="groups", order=0)
    pre = brian.StateMonitor(
        group, ("v", "u", "I"), record=True, when="thresholds", order=1
    )
    post = brian.StateMonitor(group, ("v", "u"), record=True, when="end")
    spikes = brian.SpikeMonitor(group)
    dtype = {name: str(group.variables[name].dtype) for name in ("v", "u", "I")}
    require(
        dtype == {"v": "float64", "u": "float64", "I": "float64"},
        "Brian2 actual dtype mismatch",
    )
    captured = False

    def capture() -> None:
        nonlocal captured
        if captured:
            return
        require(
            float(group.clock.t / brian.ms) == 0.0,
            "code capture did not occur at time zero before state update",
        )
        objects = {
            "membrane_update": update,
            "threshold": group.thresholder["spike"],
            "reset": group.resetter["spike"],
            "pre_monitor": pre,
            "post_monitor": post,
            "spike_monitor": spikes,
        }
        payload = {
            "brian2": str(brian.__version__),
            "backend": "numpy",
            "dtype": dtype,
            "clock_dt_ms": float(group.clock.dt / brian.ms),
            "clock_start_ms": float(group.clock.t / brian.ms),
            "schedule": list(network.schedule),
            "scheduling_summary": str(network.scheduling_summary()),
            "objects": {
                label: {
                    "when": str(obj.when),
                    "order": int(obj.order),
                    "code_objects": _generated_code(obj),
                }
                for label, obj in objects.items()
            },
            "actual_initial_sha256": binary64_digest(actual_initial),
            "frozen_input_sha256": binary64_digest(inputs),
            "captured_before_first_groups_step": True,
        }
        require(payload["clock_dt_ms"] == 1.0, "Brian2 actual dt differs")
        write_json(code_capture, payload)
        captured = True

    observer = brian.NetworkOperation(
        capture, clock=group.clock, when="start", order=-1000
    )
    network = brian.Network(group, pre, post, spikes, observer)
    # group already owns run_regularly and thresholder/resetter. A read-only start
    # callback sees all final generated code objects after before_run, prior to
    # the first groups update. No extra numerical step is executed here.
    try:
        network.run(len(inputs) * brian.ms)
    except BaseException:
        if failure_capture is not None:
            try:
                failure_observation(
                    failure_capture,
                    {
                        "pre_v": pre.v.T.tolist(),
                        "pre_u": pre.u.T.tolist(),
                        "post_v": post.v.T.tolist(),
                        "post_u": post.u.T.tolist(),
                        "consumed_inputs": pre.I.T.tolist(),
                        "spike_clock_ms": [float(t / brian.ms) for t in spikes.t],
                        "spike_cell": spikes.i.tolist(),
                    },
                )
            except Exception:
                pass  # stage failure preserves original exception and pre-run code receipt
        raise
    require(
        captured and code_capture.is_file(),
        "actual code was not captured before stepping",
    )
    times_threshold = [float(t / brian.ms) for t in pre.t]
    times_end = [float(t / brian.ms) for t in post.t]
    require(
        len(times_threshold) == len(inputs) and len(times_end) == len(inputs),
        "Brian2 clock window incomplete",
    )
    require(
        all(abs(t - k) <= CLOCK_TOL for k, t in enumerate(times_threshold))
        and all(abs(t - k) <= CLOCK_TOL for k, t in enumerate(times_end)),
        "Brian2 clock/phase window mismatch",
    )
    spike_ms = [float(t / brian.ms) for t in spikes.t]
    require(
        all(abs(t - round(t)) <= CLOCK_TOL for t in spike_ms),
        "Brian2 spike outside integer-ms clock",
    )
    return {
        "pre_v": pre.v.T.tolist(),
        "pre_u": pre.u.T.tolist(),
        "post_v": post.v.T.tolist(),
        "post_u": post.u.T.tolist(),
        "spikes": [
            [int(round(t)), int(i)] for t, i in zip(spike_ms, spikes.i, strict=True)
        ],
        "consumed_inputs": pre.I.T.tolist(),
        "interval_indices": list(range(len(inputs))),
        "threshold_clock_ms": times_threshold,
        "end_clock_ms": times_end,
        "spike_clock_ms": spike_ms,
        "actual_initial": actual_initial,
        "dtype": dtype,
        "code_capture_sha256": file_digest(code_capture),
        "pre_state_source": "actual Brian2 thresholds phase order 1, before resets",
    }
