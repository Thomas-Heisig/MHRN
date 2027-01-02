"""One-use local native CPU RQ-HOM-001 experiment; never promotes EVID."""

from __future__ import annotations

import argparse
import gzip
import itertools
import json
import math
import random
import shutil
import socket
import statistics
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import psutil

from src.core.network import NeuralNetwork
from src.core.neuron import NeuronConfig
from src.core.synapse import SynapseConfig
from src.homeostasis.synaptic_scaling import apply_synaptic_scaling
from src.research import d03_gain_diagnostic as d03
from src.research import hom3_recurrent_plan as p
from src.research.d01_topology_transfer_runner import require

ROOT = Path(__file__).resolve().parents[2]
PLAN_SHA = "a8dab3c7bbf7214e6379b0c63072bf5b8675badec9c05e5e63e39372d6a94caf"
SOURCE_PATHS = (
    "src/homeostasis/synaptic_scaling.py",
    "src/research/hom3_recurrent_plan.py",
    "src/research/hom3_recurrent_runner.py",
    "tests/test_synaptic_scaling.py",
    "tests/test_hom3_recurrent.py",
    "src/core/network.py",
    "src/core/neuron.py",
    "src/core/synapse.py",
)
TEST_NAMES = (
    "test_factor_brackets_target",
    "test_native_weight_only_and_fixed_control",
    "test_invalid_target_cannot_partially_mutate",
    "test_protocol_is_unexecuted_and_matched",
    "test_hom3_build_native_graph",
    "test_hom3_paired_statistics_known_fixture",
    "test_hom3_protocol_fixed_recurrent",
    "test_hom3_fixed_recurrence_and_real_delivery_fixture",
)


def source_identity() -> dict[str, Any]:
    v = d03.source_identity()
    v["hom_files_sha256"] = {x: d03.file_hash(ROOT / x) for x in SOURCE_PATHS}
    return v


def verification(junit: Path, commit: str) -> dict[str, Any]:
    v = d03.verification(junit, commit)
    names = {
        x.attrib["name"]
        for x in ET.parse(junit).getroot().iter("testcase")
        if not any(x.find(k) is not None for k in ("failure", "error", "skipped"))
    }
    require(set(TEST_NAMES) <= names, "HOM engineering nodes missing")
    return {
        "source": source_identity(),
        "prior_verification": v,
        "junit": str(junit.resolve(strict=True)),
        "commit": commit,
    }


def seed_receipt(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and not path.resolve().is_relative_to(ROOT),
        "external seed audit required",
    )
    v = d03.read_json(path)
    require(
        v.get("classification") == "READ_ONLY_SEED_IDENTITY_CHECK_NOT_SCIENTIFIC_DATA"
        and v.get("seeds") == list(p.SEEDS)
        and v.get("invalid") == []
        and v.get("collisions") == []
        and v.get("unique_parsed_metadata", 0) >= 589,
        "invalid seed audit",
    )
    return {"path": str(path.resolve(strict=True)), "sha256": d03.file_hash(path)}


def freeze(junit: Path, commit: str, seed_check: Path, out: Path) -> str:
    d03.require_local_host()
    require(p.digest(p.protocol()) == PLAN_SHA, "prospective protocol changed")
    require(
        not out.exists() and not out.resolve().is_relative_to(ROOT),
        "external one-use freeze",
    )
    d03.write_once(
        out,
        {
            "schema": p.SCHEMA,
            "protocol": p.protocol(),
            "protocol_sha256": PLAN_SHA,
            "verification": verification(junit, commit),
            "seed_receipt": seed_receipt(seed_check),
            "authorization_basis": "Owner requested local research-question closure and missing implementation; bounded experimental candidate, not EVID or human review.",
            "created_utc": d03.now_utc(),
        },
    )
    return d03.file_hash(out)


def build_network(seed: int) -> tuple[NeuralNetwork, list[int]]:
    cfg = {
        "dimensions": [128, 1, 1, 1, 1],
        "simulation": {"dt_ms": 1.0, "max_delay": 3, "debug_invariants": True},
        "neuron": NeuronConfig.isolated_reference().to_dict(),
        "network": {"weight_min": 0.0, "weight_max": 40.0},
    }
    network = NeuralNetwork(cfg, random.Random(seed))
    ids = [network.add_neuron((i, 0, 0, 0, 0)) for i in range(128)]
    for src, dst, w, delay in p.wiring(seed) + p.recurrent_wiring(seed):
        require(
            network.connect(
                ids[src],
                ids[dst],
                w,
                delay,
                SynapseConfig(w_max=40.0, a_plus=0.0, a_minus=0.0),
            ),
            "native synapse creation failed",
        )
    require(
        len(network.neurons) == 128 and network.synapse_count == 576,
        "native graph budget",
    )
    return network, ids


def resource(proc: psutil.Process, out: Path, started: float) -> None:
    require(
        psutil.virtual_memory().available >= 4 * 1024**3
        and shutil.disk_usage(out).free >= 8 * 1024**3
        and proc.memory_info().rss <= 8 * 1024**3
        and time.monotonic() - started < 2700,
        "resource or campaign limit",
    )


def simulate_arm(
    seed: int,
    condition: str,
    path: Path,
    donor: list[list[float]] | None,
    proc: psutil.Process,
    started: float,
) -> dict[str, Any]:
    require(
        seed in p.SEEDS and condition in p.CONDITIONS and not path.exists(),
        "invalid arm",
    )
    require((donor is not None) == (condition == "open_yoked"), "wrong donor")
    if donor is not None:
        require(
            len(donor) == 18 and all(len(x) == 96 for x in donor), "wrong donor shape"
        )
    net, ids = build_network(seed)
    rev = {n: i for i, n in enumerate(ids)}
    pulses = p.stimulus(seed)
    counts = [0] * 96
    phase_counts = [[0] * 96 for _ in range(3)]
    factors_all: list[list[float]] = []
    recurrent = {(s, t): (w, d) for s, t, w, d in p.recurrent_wiring(seed)}
    recurrent_phase = [0, 0, 0]

    def fixed_edges() -> list[list[int | float]]:
        result = sorted(
            [rev[pre], target, syn.weight, syn.delay]
            for target in p.TARGETS
            for pre, syn in net.get_incoming_synapses(ids[target])
            if rev[pre] in p.TARGETS
        )
        require(
            len(result) == 192
            and all(recurrent[(int(a), int(b))] == (w, d) for a, b, w, d in result),
            "fixed recurrent edge changed",
        )
        return result

    def raw(line: dict[str, Any]) -> None:
        f.write(
            json.dumps(line, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n"
        )

    with gzip.open(path, "xt", encoding="utf-8") as f:
        raw(
            {
                "kind": "header",
                "seed": seed,
                "condition": condition,
                "wiring": p.wiring(seed),
                "recurrent_wiring": p.recurrent_wiring(seed),
                "fixed_recurrent_initial": fixed_edges(),
                "source_ids": list(p.SOURCES),
                "target_ids": list(p.TARGETS),
                "donor_seed": p.paired_donor(seed) if donor is not None else None,
            }
        )
        for tick, pulse in enumerate(pulses):
            if tick % 100 == 0:
                resource(proc, path.parent, started)
            if pulse:
                net.inject_current_batch({ids[i]: p.CURRENT for i in pulse})
            slot = net.event_slots[net.current_tick % len(net.event_slots)]
            recurrent_events = sorted(
                [rev[ev.source_id], rev[ev.target_id], ev.weight, ev.delivery_tick]
                for ev in slot
                if rev[ev.source_id] in p.TARGETS
            )
            require(
                all(
                    (int(a), int(b)) in recurrent
                    and recurrent[(int(a), int(b))][0] == w
                    and dt == tick
                    for a, b, w, dt in recurrent_events
                ),
                "recurrent delivery identity",
            )
            if tick // 100 in p.MEASURE_WINDOWS:
                recurrent_phase[tick // p.PHASE_TICKS] += len(recurrent_events)
            step = net.step()
            require(
                step.delivered_events >= len(recurrent_events), "recurrent event count"
            )
            spikes = sorted(rev[x] for x in step.spike_ids)
            require(
                len(set(spikes)) == len(spikes) and all(0 <= i < 128 for i in spikes),
                "invalid spike set",
            )
            for i in spikes:
                if i >= 32:
                    counts[i - 32] += 1
                    if tick // 100 in p.MEASURE_WINDOWS:
                        phase_counts[tick // p.PHASE_TICKS][i - 32] += 1
            raw(
                {
                    "kind": "tick",
                    "tick": tick,
                    "pulse": pulse,
                    "spikes": spikes,
                    "delivered": step.delivered_events,
                    "queued": step.queued_events,
                    "recurrent_delivered": recurrent_events,
                    "voltage": [net.neurons[i].v for i in ids],
                    "adaptation": [net.neurons[i].u for i in ids],
                }
            )
            if (tick + 1) % p.PARAMS.window_ticks == 0:
                w = tick // p.PARAMS.window_ticks
                factors = (
                    [p.PARAMS.factor(x) for x in counts]
                    if condition == "closed_live"
                    else (
                        [1.0] * 96
                        if condition == "off_fixed"
                        else list(donor[w]) if donor is not None else []
                    )
                )
                require(len(factors) == 96, "missing scaling factors")
                changes = apply_synaptic_scaling(
                    net,
                    {ids[i]: factors[i - 32] for i in p.TARGETS},
                    tuple(ids[i] for i in p.SOURCES),
                    p.PARAMS,
                )
                require(
                    len(changes) == 384 and net.synapse_count == 576, "topology altered"
                )
                raw(
                    {
                        "kind": "window",
                        "window": w,
                        "process_rss_bytes": proc.memory_info().rss,
                        "fixed_recurrent_edges": fixed_edges(),
                        "counts": counts,
                        "factors": factors,
                        "edges": [
                            [rev[x.source], rev[x.target], x.before, x.after, x.factor]
                            for x in changes
                        ],
                    }
                )
                factors_all.append(factors)
                counts = [0] * 96
                f.flush()
        require(
            net.current_tick == p.TOTAL_TICKS
            and all(
                math.isfinite(n.v) and math.isfinite(n.u) for n in net.neurons.values()
            ),
            "invalid terminal state",
        )
        rates = [[x * 1000 / 300 for x in a] for a in phase_counts]
        error = statistics.mean(
            abs(x - p.PARAMS.target_rate_hz) for a in rates for x in a
        )
        result = {
            "seed": seed,
            "condition": condition,
            "phase_counts": phase_counts,
            "rates": rates,
            "absolute_error_hz": error,
            "non_silence": all(sum(x) > 0 for x in phase_counts),
            "recurrent_phase_deliveries": recurrent_phase,
            "fixed_recurrent_final": fixed_edges(),
            "factors": factors_all,
            "ticks": p.TOTAL_TICKS,
            "finite": True,
        }
        raw({"kind": "footer", **result})
    return {
        **result,
        "raw_sha256": d03.file_hash(path),
        "raw_bytes": path.stat().st_size,
        "path": path.name,
    }


def paired_result(live: list[float], control: list[float]) -> dict[str, Any]:
    require(len(live) == len(control) and len(live) >= 2, "unmatched seeds")
    delta = [a - b for a, b in zip(control, live)]
    observed = sum(delta)
    prob = sum(
        sum(sign * x for sign, x in zip(signs, delta)) >= observed - 1e-12
        for signs in itertools.product((-1, 1), repeat=len(delta))
    ) / (2 ** len(delta))
    base = statistics.mean(control)
    return {
        "mean_live_error": statistics.mean(live),
        "mean_control_error": base,
        "mean_gain_hz": statistics.mean(delta),
        "relative_reduction": statistics.mean(delta) / base if base > 0 else None,
        "p_one_sided_exact_signflip": prob,
        "paired_seed_n": len(delta),
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    a = {(x["condition"], x["seed"]): x for x in rows}
    require(
        len(a) == 36 and set(a) == set(itertools.product(p.CONDITIONS, p.SEEDS)),
        "incomplete matrix",
    )
    live = [a["closed_live", s]["absolute_error_hz"] for s in p.SEEDS]
    results = {
        c: paired_result(live, [a[c, s]["absolute_error_hz"] for s in p.SEEDS])
        for c in ("off_fixed", "open_yoked")
    }
    ranked = sorted(results, key=lambda c: results[c]["p_one_sided_exact_signflip"])
    prior = 0.0
    for i, c in enumerate(ranked):
        prior = min(1.0, max(prior, (2 - i) * results[c]["p_one_sided_exact_signflip"]))
        results[c]["p_holm"] = prior
    nonsilence = all(a["closed_live", s]["non_silence"] for s in p.SEEDS)
    recurrence = all(
        all(v > 0 for v in a["closed_live", s]["recurrent_phase_deliveries"])
        for s in p.SEEDS
    )
    met = (
        nonsilence
        and recurrence
        and all(
            isinstance(z["relative_reduction"], float)
            and z["relative_reduction"] >= 0.2
            and z["p_holm"] <= 0.05
            for z in results.values()
        )
    )
    return {
        "comparisons": results,
        "non_silence_all_closed_seeds": nonsilence,
        "recurrent_delivery_all_closed_seeds": recurrence,
        "all_primary_requirements_met": met,
        "evidence_promoted": False,
    }


def run(frozen: Path, sha: str, out: Path) -> None:
    d03.require_local_host()
    require(
        d03.file_hash(frozen) == sha and p.digest(p.protocol()) == PLAN_SHA,
        "invalid freeze",
    )
    packet = d03.read_json(frozen)
    require(
        packet["protocol"] == p.protocol() and packet["protocol_sha256"] == PLAN_SHA,
        "changed plan",
    )
    v = packet["verification"]
    require(
        v == verification(Path(v["junit"]), v["commit"]), "source/local QA mismatch"
    )
    sr = packet["seed_receipt"]
    require(sr == seed_receipt(Path(sr["path"])), "changed seed receipt")
    out = out.resolve()
    used = frozen.with_suffix(frozen.suffix + ".consumed.json")
    require(
        out.name.startswith("EXP-LOCAL-HOM003-")
        and not out.exists()
        and not used.exists()
        and not out.is_relative_to(ROOT),
        "one-use local output",
    )
    out.mkdir()
    d03.write_once(
        used, {"sha256": sha, "run_id": out.name, "created_utc": d03.now_utc()}
    )
    (out / "frozen.json").write_bytes(frozen.read_bytes())
    (out / "seed-check.json").write_bytes(Path(sr["path"]).read_bytes())
    (out / "arms").mkdir()
    (out / "progress").mkdir()
    proc = psutil.Process()
    started = time.monotonic()
    rows: list[dict[str, Any]] = []
    donors: dict[int, list[list[float]]] = {}
    d03.write_once(
        out / "started.json",
        {
            "source_commit": v["commit"],
            "freeze_sha256": sha,
            "host": socket.gethostname(),
            "pid": proc.pid,
            "time_utc": d03.now_utc(),
        },
    )
    try:
        for c in ("closed_live", "off_fixed", "open_yoked"):
            for seed in p.SEEDS:
                resource(proc, out, started)
                require(source_identity() == v["source"], "source changed")
                result = simulate_arm(
                    seed,
                    c,
                    out / "arms" / f"{c}-{seed}.jsonl.gz",
                    donors[p.paired_donor(seed)] if c == "open_yoked" else None,
                    proc,
                    started,
                )
                if c == "closed_live":
                    donors[seed] = result["factors"]
                rows.append(result)
                d03.write_once(
                    out / "progress" / f"{len(rows):02d}.json",
                    {
                        "seed": seed,
                        "condition": c,
                        "completed_arms": len(rows),
                        "total_arms": 36,
                        "native_ticks": len(rows) * p.TOTAL_TICKS,
                        "status": "MEASURING",
                        "time_utc": d03.now_utc(),
                    },
                )
        summary = summarize(rows)
        d03.write_once(
            out / "analysis.json",
            {
                "source_commit": v["commit"],
                "frozen_sha256": sha,
                "complete_arms": len(rows),
                "native_ticks": sum(x["ticks"] for x in rows),
                "raw_files": rows,
                **summary,
            },
        )
    except BaseException as e:
        d03.write_once(
            out / "invalid.json",
            {
                "reason": repr(e),
                "complete_arms": len(rows),
                "preserve_all_artifacts": True,
                "evidence_promoted": False,
            },
        )
        raise


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    fr = sub.add_parser("freeze")
    fr.add_argument("--junit", type=Path, required=True)
    fr.add_argument("--commit", required=True)
    fr.add_argument("--seed-check", type=Path, required=True)
    fr.add_argument("--out", type=Path, required=True)
    rr = sub.add_parser("run")
    rr.add_argument("--frozen", type=Path, required=True)
    rr.add_argument("--sha256", required=True)
    rr.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    if a.command == "freeze":
        print(freeze(a.junit, a.commit, a.seed_check, a.out))
    else:
        run(a.frozen, a.sha256, a.output)


if __name__ == "__main__":
    main()
