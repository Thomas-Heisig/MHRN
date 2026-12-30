"""Bounded native CPU+trusted visualization equivalence; not scientific execution."""

from __future__ import annotations

import json
import os
import sys
import warnings
from hashlib import sha256
from pathlib import Path
from random import Random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backend_bases import KeyEvent
from PIL import Image, features

from src.core.network import Brain5DConfig, NeuralNetwork, SimulationConfig
from src.core.neuron import NeuronConfig
from src.core.synapse import SynapseConfig
from src.learning.learning_engine import LearningEngine
from src.telemetry.history import History
from src.telemetry.probes import ProbeManager
from src.telemetry.spike_history import SpikeHistory
from src.visualization.heatmap import HeatmapProjector
from src.visualization.observatory import Observatory, build_raster_points

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
# Working directory is private synthetic render output, not repository artifacts.
os.chdir(out)
net = NeuralNetwork(
    Brain5DConfig(
        dimensions=(4, 4, 4, 4, 4),
        simulation=SimulationConfig(max_delay=2, debug_invariants=True),
        neuron=NeuronConfig.isolated_reference("lif-current-v1"),
        synapse=SynapseConfig(w_max=200.0),
    ),
    Random(1),
)
ids = [
    net.add_neuron((i % 4, (i // 2) % 4, (i // 3) % 4, (i // 4) % 4, (i // 5) % 4))
    for i in range(12)
]
net.set_input_output_cells("x", 0, "x", 3)
for i in range(len(ids) - 1):
    net.connect(ids[i], ids[i + 1], 130.0, 1)
engine = LearningEngine(
    net,
    {
        "stdp": {
            "enabled": False,
            "a_plus": 1.0,
            "a_minus": 1.0,
            "min_weight": 0.0,
            "max_weight": 200.0,
        },
        "eligibility": {"enabled": True},
        "reward": {"enabled": True, "learning_rate": 3.65},
    },
)
engine.attach()
spike_history = SpikeHistory(100)
history = History(100)
probes = ProbeManager(net)
probes.add_probe(ids[0])
probes.add_probe(ids[1])
probes.add_probe(ids[2])
trace = []
for tick in range(64):
    if tick % 5 == 0:
        net.inject_current(ids[0], 400.0)
    if tick % 7 == 2:
        net.inject_current(ids[2], 400.0)
    r = net.step()
    spike_history.append(r.tick, r.spike_ids)
    history.append_from_stepresult(r)
    if tick % 11 == 4:
        engine.set_reward(1.0 if tick % 2 == 0 else -1.0, r.tick)
    v = r.to_dict()
    v.pop("core_step_ms", None)
    trace.append(v)
engine.detach()
assert (
    net.total_spikes > 0
    and net.total_events_processed > 0
    and engine.stats.reward_weight_updates > 0
)
projector = HeatmapProjector(net)
numeric = {
    k: projector.build(k).values.tolist() for k in ("activity", "weights", "energy")
}
visual = []
for dim in ("d4", "d5"):
    for kind in ("activity", "weights", "energy"):
        config = {
            "dimensions": list(net.dimensions),
            "visualization": {
                "spike_raster_neurons": 12,
                "projection_4d": dim,
                "activity_tau_ticks": 50.0,
                "show_heatmap": True,
                "heatmap_type": kind,
            },
        }
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore", message="FigureCanvasAgg is non-interactive"
            )
            obs = Observatory(net, config, spike_history, history, probes)
            obs.snapshot_dir = out / f"{dim}-{kind}"
            obs.snapshot_dir.mkdir()
            obs.draw()
            obs.draw()
            assert obs.ax_heat.get_visible() and len(obs.fig.axes) == 6
            assert obs.heatmap_view._image is not None
            assert np.array_equal(
                np.asarray(obs.heatmap_view._image.get_array()),
                projector.build(kind).values.T,
            )
            assert obs.heatmap_view._colorbar is not None
            assert (
                obs.heatmap_view._colorbar.ax.get_ylabel()
                == projector.build(kind).label
            )
            assert np.asarray(obs.raster_scatter.get_offsets()).tolist() == [
                list(x) for x in build_raster_points(spike_history.get_frames(), ids)
            ]
            assert (
                len(obs.line_spikes.get_xdata()) == 64
                and len(obs.line_v.get_ydata()) == 64
                and len(obs.line_queue.get_ydata()) == 64
            )
            assert (
                "Tick 64" in obs.status_text.get_text()
                and "Probes" in obs.probe_text.get_text()
            )
            assert len(obs.scatter_xyz._offsets3d[0]) == len(ids) and len(
                obs.scatter_xd.get_offsets()
            ) == len(ids)
            obs.ax1.view_init(elev=27, azim=46)
            assert obs.ax1.elev == 27 and obs.ax1.azim == 46
            obs.fig.canvas.draw()
            # Dispatch a real Matplotlib key callback; save_snapshot is not mocked.
            obs.fig.canvas.callbacks.process(
                "key_press_event", KeyEvent("key_press_event", obs.fig.canvas, key="s")
            )
            pics = list(obs.snapshot_dir.glob("*.png"))
            assert len(pics) == 1
            file = pics[0]
            b = file.read_bytes()
            assert len(b) > 10000
            with Image.open(file) as im:
                im.load()
                assert im.format == "PNG"
                pixel_sha = sha256(im.tobytes()).hexdigest()
                size = im.size
            visual.append(
                {
                    "dimension": dim,
                    "heatmap": kind,
                    "png_sha256": sha256(b).hexdigest(),
                    "pixel_sha256": pixel_sha,
                    "size": size,
                    "length": len(b),
                    "axes": len(obs.fig.axes),
                }
            )
            obs.heatmap_view.clear()
            assert (
                obs.heatmap_view._image is None and obs.heatmap_view._colorbar is None
            )
            plt.close(obs.fig)
config = {
    "dimensions": list(net.dimensions),
    "visualization": {"spike_raster_neurons": 12, "show_heatmap": False},
}
with warnings.catch_warnings():
    warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")
    obs = Observatory(net, config, spike_history, history, probes)
    obs.draw()
    assert not obs.ax_heat.get_visible() and obs.heatmap_view._image is None
    plt.close(obs.fig)
# Actual codec smoke, preserve exact corresponding official wheel features and outputs.
codec = []
im = Image.fromarray(np.arange(16 * 16 * 3, dtype=np.uint8).reshape((16, 16, 3)))
for fmt in (
    "PNG",
    "JPEG",
    "TIFF",
    "WEBP",
    "GIF",
    "BMP",
    "JPEG2000",
    "AVIF",
    "PPM",
    "ICO",
):
    f = out / f"codec-{fmt}.bin"
    im.save(f, format=fmt)
    with Image.open(f) as read:
        read.load()
        codec.append(
            {
                "format": fmt,
                "sha256": sha256(f.read_bytes()).hexdigest(),
                "pixel_sha256": sha256(read.convert("RGB").tobytes()).hexdigest(),
                "size": read.size,
            }
        )

summary = {
    "type": "NONCANONICAL_ENGINEERING_EQUIVALENCE",
    "trace": trace,
    "neuron_state": [n.to_dict() for n in net.neurons.values()],
    "synapse_state": [s.to_dict() for ss in net.synapses.values() for s in ss],
    "spikes": net.total_spikes,
    "events": net.total_events_processed,
    "learning_updates": engine.stats.reward_weight_updates,
    "heatmaps": numeric,
    "visualizations": visual,
    "codec_smoke": codec,
    "hidden_heatmap_verified": True,
    "matplotlib": matplotlib.__version__,
    "features": {name: features.version(name) for name in features.get_supported()},
}
(out / "comparison.json").write_text(
    json.dumps(summary, sort_keys=True, separators=(",", ":"), allow_nan=False)
)
print(
    "actual native",
    summary["spikes"],
    "spikes",
    summary["events"],
    "events",
    summary["learning_updates"],
    "updates; six actual key-triggered PNGs",
    len(visual),
    "codec roundtrips",
    len(codec),
    "comparison file",
    sha256((out / "comparison.json").read_bytes()).hexdigest(),
)
