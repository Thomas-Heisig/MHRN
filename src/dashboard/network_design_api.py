"""Local-only bounded design reference. No native mutation or experiment launch."""

from __future__ import annotations

import json
from typing import Any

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
    if operation == "recurrent/trace":
        if set(body) != {"plan", "plan_sha256"}:
            raise ValueError("recurrent trace requires validated plan and hash")
        receipt = validate_network_plan(body["plan"])
        if receipt["plan_sha256"] != body["plan_sha256"]:
            raise ValueError("recurrent preview plan hash mismatch; validate again")
        if not receipt["local_preview_allowed"]:
            raise ValueError(
                "recurrent preview requires a single isolated recurrent region"
            )
        profile = next(iter(receipt["regions"].values()))
        result = run_recurrent(profile["effective"])
        result["plan_sha256"] = receipt["plan_sha256"]
        return result
    if operation != "gate/trace":
        return None
    if set(body) != {"graph", "frames"}:
        raise ValueError("trace requires graph and frames only")
    graph, frames = body["graph"], body["frames"]
    if not isinstance(graph, dict) or not isinstance(frames, list):
        raise ValueError("invalid graph or frames")
    gates = graph.get("gates")
    if (
        not isinstance(gates, list)
        or not 1 <= len(gates) <= 512
        or not 1 <= len(frames) <= 32
    ):
        raise ValueError("local dashboard trace limited to 512 gates, 32 ticks")
    if any(
        not isinstance(frame, dict)
        or any(isinstance(v, list) and len(v) > 64 for v in frame.values())
        for frame in frames
    ):
        raise ValueError("invalid frame or vector over 64 values")
    result = run_reference(graph, frames)
    if len(json.dumps(result, allow_nan=False).encode()) > 4 * 1024 * 1024:
        raise ValueError("trace response exceeds local reference budget")
    return result
