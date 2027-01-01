"""Registered, locally gated EVAL003-V2 experiment orchestration.

The dashboard passes only the fixed experiment identifier, seeds and tick
budget. Both authorization and worker request are source-bound. Conditions run
sequentially in isolated, owned Windows CPU workers; no arbitrary commands,
auto-retry, EVID promotion or existing source/result rewrites.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from time import perf_counter
from typing import Any, cast

from .engineering_supervisor import supervise_eval003_condition
from .eval003_precision_analysis import reduce_observations
from .eval003_precision_authority import (
    ID_PATTERN,
    authorization_path,
    config,
    consume_authorization,
    source_files,
    validate_authorization,
)
from .eval003_precision_contract import (
    CELLS,
    ENVELOPES,
    HYPOTHESES,
    PLAN_SHA256,
    PREREG_SHA256,
    PROTOCOL,
    QUESTION,
    SEEDS,
    STAGES,
    STATES,
    TICKS,
    digest,
    exact_prereg,
    file_digest,
    json_bytes,
    keys_for_stage,
    raw_name,
    require,
    validate_budget,
    write_json,
)
from .experiment_recorder import ExperimentRecorder


def _object(path: Path) -> dict[str, Any]:
    require(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_size <= 4 * 1024 * 1024,
        "missing or malformed stage receipt",
    )
    raw: object = json.loads(path.read_bytes())
    require(isinstance(raw, dict), "invalid receipt object")
    json_bytes(raw)
    return cast(dict[str, Any], raw)


def _root(research_root: Path) -> Path:
    root = Path(__file__).resolve().parents[2]
    require(
        research_root.resolve() == (root / "research").resolve(),
        "EVAL003 V2 must run in the authorized isolated source checkout",
    )
    return root


def _reserve_check(research_root: Path, experiment_id: str) -> Path:
    require(
        ID_PATTERN.fullmatch(experiment_id) is not None, "unsafe experiment identifier"
    )
    output = research_root / "experiments" / experiment_id
    require(
        not output.exists() and not output.is_symlink(),
        "experiment ID already exists; no replacement/retry",
    )
    index = research_root / "archive" / "experiment_index.json"
    if index.exists():
        require(
            experiment_id not in _object(index).get("experiments", {}),
            "experiment ID belongs to historical archive",
        )
    for path in (research_root / "experiments").glob("*/manifest.json"):
        value = _object(path)
        require(
            value.get("experiment_id") != experiment_id,
            "experiment ID belongs to existing record",
        )
        require(
            value.get("experiment_status") != "running",
            "another scientific manifest is still running; operator must verify idle",
        )
    return output


def _check_sources(root: Path, authorization: dict[str, Any]) -> None:
    exact_prereg(root / "research")
    require(
        digest(json_bytes(source_files(root))) == authorization["source_sha256"],
        "source bytes changed during scientific execution",
    )
    actual = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        capture_output=True,
        check=True,
        text=True,
        timeout=10,
    ).stdout.strip()
    tracked_dirty = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"],
        capture_output=True,
        check=True,
        text=True,
        timeout=15,
    ).stdout
    require(
        actual == authorization["source_commit"] and not tracked_dirty.strip(),
        "tracked source changed during scientific execution",
    )
    require(
        digest(json_bytes(config().to_dict())) == authorization["neuron_config_sha256"],
        "actual isolated config changed",
    )


def _check_stage_receipt(
    directory: Path, stage: str, request_sha: str, authorization: dict[str, Any]
) -> tuple[dict[str, str], dict[str, str]]:
    receipt = _object(directory / "stage-receipt.json")
    require(
        receipt.get("schema") == "MHRN_EVAL003_STAGE_RECEIPT_V1"
        and receipt.get("status") == "completed_observations"
        and receipt.get("stage") == stage
        and receipt.get("experiment_id") == authorization["experiment_id"]
        and receipt.get("request_sha256") == request_sha
        and receipt.get("source_sha256") == authorization["source_sha256"]
        and receipt.get("preregistration_sha256") == PREREG_SHA256
        and receipt.get("config_sha256") == authorization["neuron_config_sha256"]
        and receipt.get("environment") == authorization["environment"],
        "condition receipt mismatch",
    )
    require(
        file_digest(directory / "callables.json") == receipt.get("callables_sha256"),
        "condition callable receipt mismatch",
    )
    callables = _object(directory / "callables.json")
    expected_callables = {
        "Neuron.step",
        "integrate_membrane",
        "apply_spike_reset",
        "spike_threshold",
        "brian_run",
        "native_run",
        "ordered_scalar_run",
        "threshold_edge_fixture",
        "common_predecessors",
        "currents",
        "local_states",
        "validated_trace",
        "compare",
    }
    require(
        set(callables) == expected_callables
        and all(
            record["bytecode_sha256"] == record["source_callable_sha256"]
            and len(record["bytecode_sha256"]) == 64
            for record in callables.values()
        ),
        "condition callable source/loaded mismatch",
    )
    raw = cast(dict[str, str], receipt["raw_files"])
    code = cast(dict[str, str], receipt["generated_code_files"])
    expected_raw = {
        raw_name(stage, envelope, seed) for envelope, seed in keys_for_stage(stage)
    }
    expected_code: set[str] = (
        {f"code__{envelope}__{seed}.json" for envelope, seed in keys_for_stage(stage)}
        if stage in ("local_common_state", *ENVELOPES, "common_predecessor_replay")
        else set()
    )
    require(
        set(raw) == expected_raw and set(code) == expected_code,
        "condition output set is incomplete",
    )
    for name, value in {**raw, **code}.items():
        path = directory / name
        require(
            path.is_file() and not path.is_symlink() and file_digest(path) == value,
            "condition output byte mismatch",
        )
    return (
        {f"{stage}/{name}": value for name, value in raw.items()},
        {f"{stage}/{name}": value for name, value in code.items()},
    )


def run_registered_precision(
    research_root: Path,
    experiment_id: str,
    seeds: tuple[int, ...],
    ticks: int,
    question_id: str,
    hypothesis_id: str,
) -> dict[str, Any]:
    """Only called by the fixed dashboard protocol handler. Always fail closed first."""
    require(
        question_id == QUESTION and hypothesis_id == HYPOTHESES[0],
        "wrong question/hypothesis for new precision study",
    )
    validate_budget(seeds, ticks)
    root = _root(research_root)
    output = _reserve_check(research_root, experiment_id)
    authorization = validate_authorization(root, experiment_id)
    # The receipt is reserved once, *before* any scientific invocation; a failed
    # attempt cannot rerun the same approved condition or experiment ID.
    consumed = consume_authorization(root, experiment_id, authorization)
    output.mkdir(parents=True, exist_ok=False)
    recorder = ExperimentRecorder(experiment_id, output_dir=output, fail_fast=True)
    recorder.manifest["experiment_status"] = "running"
    recorder.manifest["scientific_evidence"] = False
    recorder.manifest["automatic_evidence_promotion"] = False
    recorder.manifest["independent_authorship_replication"] = False
    recorder.manifest["execution_semantics"] = {
        "kind": "functional_experiment",
        "snn_involved": True,
        "direct_test_of_hypothesis": True,
        "scientific_evidence": False,
        "automatic_evidence_promotion": False,
        "claim_scope": "local Izhikevich precision and bounded diagnostic; no generalized conformance",
    }
    recorder.record_research_links(
        [QUESTION], list(HYPOTHESES)
    ).record_simulation_params(
        protocol=PROTOCOL,
        seeds=list(SEEDS),
        ticks=TICKS,
        cells=CELLS,
        local_states_per_seed=STATES,
    )
    recorder.manifest["approved_plan_sha256"] = PLAN_SHA256
    recorder.manifest["preregistration_sha256"] = PREREG_SHA256
    recorder.manifest["local_authorization_receipt_sha256"] = file_digest(
        authorization_path(root, experiment_id)
    )
    recorder.manifest["local_authorization_consumption_sha256"] = file_digest(consumed)
    recorder.manifest["original_V1_disposition"] = "PRESERVED_NEGATIVE_UNCHANGED"
    recorder.manifest["human_review_required"] = True
    recorder.save()
    started = perf_counter()
    files: dict[str, str] = {}
    code: dict[str, str] = {}
    supervisors: dict[str, Any] = {}
    try:
        require(
            recorder.manifest.get("git", {}).get("commit")
            == authorization["source_commit"]
            and recorder.manifest.get("git", {}).get("dirty") is False,
            "source checkout not clean at experiment start",
        )
        execution = output / "execution"
        execution.mkdir()
        analysis = output / "analysis"
        analysis.mkdir()
        data = output / "DATA"
        data.mkdir()
        # Use the actual explicitly frozen model configuration, not unrelated YAML defaults.
        with (output / "neuron-config.json").open("xb") as stream:
            stream.write(json_bytes(config().to_dict()))
        require(
            file_digest(output / "neuron-config.json")
            == authorization["neuron_config_sha256"],
            "config snapshot digest mismatch",
        )
        (output / "preregistration.json").write_bytes(
            exact_prereg(research_root).read_bytes()
        )
        require(
            file_digest(output / "preregistration.json") == PREREG_SHA256,
            "preregistration snapshot mismatch",
        )
        write_json(
            output / "workflow.json",
            {
                "experiment_id": experiment_id,
                "research_question": QUESTION,
                "hypotheses": list(HYPOTHESES),
                "protocol": PROTOCOL,
                "seeds": list(SEEDS),
                "ticks": TICKS,
                "conditions": list(STAGES),
                "approved_report_sha256": PLAN_SHA256,
                "scientific_evidence": False,
                "execution": "isolated local CPU conditions, actual raw observations only",
            },
        )
        # Retain exact source files map and actual environment (not credentials).
        write_json(
            execution / "source-environment.json",
            {
                "source_commit": authorization["source_commit"],
                "source_sha256": authorization["source_sha256"],
                "source_files": source_files(root),
                "neuron_config_sha256": authorization["neuron_config_sha256"],
                "environment": authorization["environment"],
                "preregistration_sha256": PREREG_SHA256,
            },
        )
        recorder.record_config(
            "neuron-config.json", authorization["neuron_config_sha256"]
        ).record_artifact("workflow", "workflow.json").record_artifact(
            "configuration", "neuron-config.json"
        ).record_artifact(
            "preregistration", "preregistration.json"
        ).record_artifact(
            "source_environment", "execution/source-environment.json"
        )
        recorder.save()
        for stage in STAGES:
            _check_sources(root, authorization)
            directory = execution / stage
            directory.mkdir(exist_ok=False)
            request_path = directory / "request.json"
            request = {
                "schema": "MHRN_EVAL003_CONDITION_REQUEST_V1",
                "protocol": PROTOCOL,
                "experiment_id": experiment_id,
                "stage": stage,
                "plan_sha256": PLAN_SHA256,
                "preregistration_sha256": PREREG_SHA256,
                "seeds": list(SEEDS),
                "ticks": TICKS,
                "authorization": authorization,
                "prior_files": files,
            }
            write_json(request_path, request)
            request_sha = file_digest(request_path)
            # This exact worker command is built internally, never from HTTP body.
            result = supervise_eval003_condition(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    str(root / "src/research/eval003_precision_worker.py"),
                    str(request_path.resolve()),
                ],
                cwd=root,
                log_path=directory / "worker.log",
                environment=os.environ,
            )
            supervisors[stage] = result
            write_json(directory / "supervisor.json", result)
            recorder.record_artifact(
                f"supervisor_{stage}", f"execution/{stage}/supervisor.json"
            )
            recorder.manifest["condition_progress"] = {
                "completed": len(supervisors) - 1,
                "declared": len(STAGES),
                "last_stage": stage,
            }
            recorder.save()
            require(
                result.get("status") == "completed" and result.get("returncode") == 0,
                f"condition {stage} incomplete: {result.get('reason')}",
            )
            require(
                file_digest(request_path) == request_sha, "condition request changed"
            )
            raw, generated = _check_stage_receipt(
                directory, stage, request_sha, authorization
            )
            files.update(raw)
            code.update(generated)
            recorder.record_artifact(
                f"stage_{stage}", f"execution/{stage}/stage-receipt.json"
            )
            recorder.manifest["condition_progress"]["completed"] = len(supervisors)
            recorder.save()
        _check_sources(root, authorization)
        # Independent reducer performs no simulator calls.
        analysis_result = reduce_observations(
            execution, files, code, experiment_id, authorization["neuron_config_sha256"]
        )
        write_json(analysis / "statistics.json", analysis_result)
        write_json(
            data / "raw_index.json",
            {
                "schema_version": 1,
                "experiment_id": experiment_id,
                "raw_files": {
                    f"execution/{key}": value for key, value in files.items()
                },
                "generated_code_files": {
                    f"execution/{key}": value for key, value in code.items()
                },
                "analysis_sha256": file_digest(analysis / "statistics.json"),
                "scientific_evidence": False,
            },
        )
        data_sha = file_digest(data / "raw_index.json")
        recorder.record_provenance_digests(
            code_digest=authorization["source_sha256"],
            config_digest=authorization["neuron_config_sha256"],
            prompt_digest=digest(b"NO_RUNTIME_AI_PROMPT"),
            data_digest=data_sha,
        )
        recorder.record_artifact("data_index", "DATA/raw_index.json").record_artifact(
            "statistics", "analysis/statistics.json"
        ).record_artifact("report", "report.md").record_artifact(
            "summary", "summary.md"
        ).record_artifact(
            "review", "review_request.json"
        )
        recorder.record_results(
            status="COMPLETE_BOUNDED_DIAGNOSTIC_REVIEW_PENDING",
            protocol=PROTOCOL,
            run_count=len(files),
            hypothesis_results=analysis_result["results"],
            original_V1_disposition="PRESERVED_NEGATIVE_UNCHANGED",
            scientific_evidence=False,
            automatic_evidence_promotion=False,
        )
        recorder.manifest["resource_observation"] = {
            "schema_version": 1,
            "status": "supervised_condition_samples",
            "conditions": supervisors,
            "scope": "owned CPU worker process tree sampled RSS and wall time only",
            "scientific_evidence": False,
        }
        review = {
            "schema": "MHRN_HUMAN_REVIEW_REQUEST_V1",
            "experiment_id": experiment_id,
            "research_question_id": QUESTION,
            "hypotheses": list(HYPOTHESES),
            "human_review": "PENDING",
            "human_review_status": "PENDING",
            "human_review_required": True,
            "scientific_evidence": False,
            "evidence_readiness": "BLOCKED_HUMAN_REVIEW",
            "result_status": "COMPLETE_BOUNDED_DIAGNOSTIC_REVIEW_PENDING",
            "artifact_paths": [
                "report.md",
                "analysis/statistics.json",
                "DATA/raw_index.json",
                "preregistration.json",
            ],
        }
        write_json(output / "review_request.json", review)
        results = analysis_result["results"]
        text = f"# {experiment_id}: EVAL003-V2 numerical precision diagnosis\n\n- H-EVAL-007-A: {results[HYPOTHESES[0]]['decision']}\n- H-EVAL-007-B: {results[HYPOTHESES[1]]['decision']}\n- Free-running strict criterion: {json.dumps(results['strict_free_envelopes'],ensure_ascii=False)}\n- Original EVAL003-V1 remains rejected / negative.\n- No automatic EVID, no independent replication, no biological or generalized learning claim. Human review remains PENDING.\n\nRaw per-condition files and generated code: `DATA/raw_index.json`. Data-only reducer: `analysis/statistics.json`. Exact approved plan and source/environment receipts retained.\n"
        for file in (output / "report.md", output / "summary.md"):
            with file.open("x", encoding="utf-8") as out:
                out.write(text)
        recorder.record_runtime(perf_counter() - started).mark_completed().save()
        return {
            "experiment_id": experiment_id,
            "manifest": f"experiments/{experiment_id}/manifest.json",
            "report": f"experiments/{experiment_id}/report.md",
            "summary": f"experiments/{experiment_id}/summary.md",
            "workflow": f"experiments/{experiment_id}/workflow.json",
            "statistics": f"experiments/{experiment_id}/analysis/statistics.json",
            "raw_run_index": f"experiments/{experiment_id}/DATA/raw_index.json",
            "data_id": f"DATA-{experiment_id}",
            "ai_report": {
                "status": "unavailable",
                "reason": "No AI interpretation in this frozen diagnostic",
            },
            "result": {
                "run_count": len(files),
                "duration_seconds": perf_counter() - started,
                "runner": PROTOCOL,
                "seeds_executed": list(SEEDS),
                "ticks_requested": TICKS,
                "hypothesis_results": results,
            },
            "scientific_evidence": False,
        }
    except BaseException as exc:
        recorder.record_runtime_error(
            0,
            "precision_condition_or_validation",
            type(exc).__name__,
            str(exc),
            fatal=True,
        )
        recorder.record_runtime(perf_counter() - started)
        recorder.manifest["resource_observation"] = {
            "status": "incomplete_condition_samples",
            "conditions": supervisors,
            "scientific_evidence": False,
        }
        recorder.manifest["partial_raw_files"] = files
        recorder.manifest["partial_generated_code_files"] = code
        # All locally written partial files (including current failed-stage files)
        # remain in the unique experiment directory, never treated as accepted DATA.
        recorder.mark_failed().save()
        raise
