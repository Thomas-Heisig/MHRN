"""Local-only bounded design reference. No native mutation or experiment launch."""

from __future__ import annotations

import json
from typing import Any, cast

from src.dashboard.d01_local_progress import local_d01_progress
from src.playground.native_hidden_preview import run_hidden
from src.playground.network_configurator import (
    configuration_catalog,
    validate_network_plan,
)
from src.playground.recurrent_preview import run_recurrent
from src.playground.signal_gate_graph import (
    active_n2_example,
    catalog,
    compile_graph,
    example_frame,
    example_graph,
    focused_cluster_example,
    learning_example_frame,
    learning_example_graph,
    run_reference,
    threshold_example_frame,
    threshold_example_graph,
)
from src.research.benchmark_exchange import capability_catalog

PREFIX = "/api/network-design/"


def get_design(operation: str) -> dict[str, Any] | None:
    if operation == "catalog":
        return configuration_catalog()
    if operation == "d01/progress":
        return local_d01_progress()
    if operation == "benchmark/catalog":
        return capability_catalog()
    if operation == "gate/catalog":
        return catalog()
    if operation == "gate/example":
        return {"graph": example_graph(), "frame": example_frame()}
    if operation == "gate/learning-example":
        return {"graph": learning_example_graph(), "frame": learning_example_frame()}
    if operation == "gate/threshold-example":
        return {"graph": threshold_example_graph(), "frame": threshold_example_frame()}
    if operation in ("gate/focused-110-example", "gate/n2-14-example"):
        graph, frame = (
            focused_cluster_example()
            if operation == "gate/focused-110-example"
            else active_n2_example()
        )
        return {"graph": graph, "frame": frame}
    return None


def post_design(operation: str, body: dict[str, Any]) -> dict[str, Any] | None:
    if operation == "validate":
        return validate_network_plan(body)
    if operation == "gate/compile":
        return compile_graph(body)
    if operation in {"recurrent/trace", "native-hidden/trace"}:
        if set(body) != {"plan", "plan_sha256"}:
            raise ValueError("recurrent trace requires validated plan and hash")
        receipt = validate_network_plan(body["plan"])
        if receipt["plan_sha256"] != body["plan_sha256"]:
            raise ValueError("recurrent preview plan hash mismatch; validate again")
        expected = (
            "native_recurrent" if operation == "recurrent/trace" else "native_hidden"
        )
        if (
            not receipt["local_preview_allowed"]
            or receipt["local_preview_kind"] != expected
        ):
            raise ValueError(
                "preview requires a single isolated region of the requested engine"
            )
        profile = next(iter(receipt["regions"].values()))
        result = (
            run_recurrent(profile["effective"])
            if expected == "native_recurrent"
            else run_hidden(profile["effective"])
        )
        result["plan_sha256"] = receipt["plan_sha256"]
        return result
    if operation != "gate/trace":
        return None
    if set(body) != {"graph", "frames"}:
        raise ValueError("trace requires graph and frames only")
    raw_graph: object = body["graph"]
    raw_frames: object = body["frames"]
    if not isinstance(raw_graph, dict) or not isinstance(raw_frames, list):
        raise ValueError("invalid graph or frames")
    graph = cast(dict[str, Any], raw_graph)
    frames_unchecked = cast(list[object], raw_frames)
    gates: object = graph.get("gates")
    if not isinstance(gates, list):
        raise ValueError("local dashboard trace requires a gate list")
    if (
        not 1 <= len(cast(list[object], gates)) <= 512
        or not 1 <= len(frames_unchecked) <= 32
    ):
        raise ValueError("local dashboard trace limited to 512 gates, 32 ticks")
    frames: list[dict[str, Any]] = []
    for raw_frame in frames_unchecked:
        if not isinstance(raw_frame, dict):
            raise ValueError("invalid frame or vector over 64 values")
        frame = cast(dict[str, Any], raw_frame)
        if any(
            isinstance(v, list) and len(cast(list[object], v)) > 64
            for v in frame.values()
        ):
            raise ValueError("invalid frame or vector over 64 values")
        frames.append(frame)
    result = run_reference(graph, frames)
    if len(json.dumps(result, allow_nan=False).encode()) > 4 * 1024 * 1024:
        raise ValueError("trace response exceeds local reference budget")
    return result
