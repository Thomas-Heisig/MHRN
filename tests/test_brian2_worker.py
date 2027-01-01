"""Engineering-only tests for the registered main-thread process transport."""

from __future__ import annotations

import hashlib
import json
import shutil
import signal
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from src.research import brian2_worker


def _fixture(root: Path, *, fail: bool = False) -> Path:
    """Use a tiny fake runner, not any scientific experiment or Brian2 import."""
    for name in ("src", "src/research", "src/core", "src/dashboard"):
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "__init__.py").touch()
    shutil.copyfile(
        Path(brian2_worker.__file__), root / "src/research/brian2_worker.py"
    )
    (root / "src/research/followup_experiments.py").write_text(
        "from src.research.empirical_evaluation import run_brian2_conformance\n"
        "def run_eval_brian2(config, *, seeds):\n"
        "    return run_brian2_conformance(config, seeds=seeds)\n"
    )
    (root / "src/core/neuron.py").write_text(
        "class Neuron:\n    def step(self):\n        pass\n"
    )
    (root / "src/dashboard/experiment_workflow.py").write_text(
        "def _assert_loaded_callable_matches_source(fn, path, name):\n"
        "    assert fn.__code__.co_filename == str(path)\n"
        "    return 'a' * 64, 'a' * 64\n"
    )
    empirical = root / "src/research/empirical_evaluation.py"
    empirical.write_text(
        "import signal\n"
        "from dataclasses import dataclass\n"
        "@dataclass\n"
        "class Run:\n"
        "    experiment_id: str\n"
        "    condition: str\n"
        "    seed: int\n"
        "    metrics: dict\n"
        "    state_digest_before: str\n"
        "    state_digest_after: str\n"
        "    runtime_error: str | None = None\n"
        "def run_brian2_conformance(config, *, seeds):\n"
        "    signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
        + (
            "    raise RuntimeError('synthetic child failure')\n"
            if fail
            else "    metrics = dict(ticks_executed=1000, cells=5, dt_ms=1.0, backend='numpy', brian2_version='2.10.1', spike_events_equal=False, conformance_within_1e_8=False)\n"
            "    for field in ('native_voltages','brian2_voltages','native_recovery','brian2_recovery','input_currents'):\n"
            "        metrics[field] = [[0.0] * 5 for _ in range(1000)]\n"
            "    metrics.update(native_spikes=[[1, 0]], brian2_spikes=[[2, 0]])\n"
            "    return [Run('fixture', 'matched_split_euler', seed, metrics, 'before', 'after') for seed in seeds]\n"
        )
    )
    config = root / "fixture.yaml"
    config.write_text("fixture: true\n")
    return config


def test_child_main_thread_isolation_and_full_negative_response(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "checkout"
    config = _fixture(root)
    monkeypatch.setattr(brian2_worker, "_package_root", lambda: root)
    output = tmp_path / "experiment"
    output.mkdir()
    config_sha = hashlib.sha256(config.read_bytes()).hexdigest()
    before = signal.getsignal(signal.SIGINT)
    with ThreadPoolExecutor(max_workers=1) as pool:
        runs, receipt = pool.submit(
            brian2_worker.run_brian2_child, output, config, config_sha, (7, 9)
        ).result()
    assert signal.getsignal(signal.SIGINT) == before
    assert receipt["status"] == "completed"
    assert receipt["run_count"] == 2
    assert [run.seed for run in runs] == [7, 9]
    assert all(not run.metrics["conformance_within_1e_8"] for run in runs)
    assert len(runs[0].metrics["native_voltages"]) == 1000
    execution = output / "execution"
    stored = json.loads((execution / brian2_worker.RECEIPT_NAME).read_text())
    assert stored == receipt
    assert (
        stored["response_sha256"]
        == hashlib.sha256(
            (execution / brian2_worker.RESPONSE_NAME).read_bytes()
        ).hexdigest()
    )


def test_worker_failure_is_retained_and_never_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "checkout"
    config = _fixture(root, fail=True)
    monkeypatch.setattr(brian2_worker, "_package_root", lambda: root)
    output = tmp_path / "experiment"
    output.mkdir()
    config_sha = hashlib.sha256(config.read_bytes()).hexdigest()
    with pytest.raises(RuntimeError, match="synthetic child failure"):
        brian2_worker.run_brian2_child(output, config, config_sha, (7,))
    execution = output / "execution"
    stored = json.loads((execution / brian2_worker.RECEIPT_NAME).read_text())
    assert stored["status"] == "failed"
    assert stored["returncode"] != 0
    assert (execution / brian2_worker.REQUEST_NAME).is_file()
    assert not (execution / brian2_worker.RESPONSE_NAME).exists()


def test_worker_rejects_stale_response_binding() -> None:
    with pytest.raises(ValueError, match="receipt mismatch"):
        brian2_worker._validated_runs(  # pyright: ignore[reportPrivateUsage]
            {"schema": brian2_worker.SCHEMA, "request_sha256": "stale"},
            request_sha256="current",
            source_sha256="source",
            config_sha256="config",
            seeds=(7,),
        )


@pytest.mark.parametrize("fail", [False, True])
def test_dashboard_evaluation_dispatch_retains_worker_artifacts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fail: bool
) -> None:
    from src.dashboard.experiment_workflow import ExperimentWorkflowService

    fixture = tmp_path / "checkout"
    _fixture(fixture, fail=fail)
    monkeypatch.setattr(brian2_worker, "_package_root", lambda: fixture)
    root = tmp_path / "research"
    registry = root / "registry"
    registry.mkdir(parents=True)
    (registry / "questions.yaml").write_text(
        "- id: RQ-EVAL-003\n  domain: evaluation\n  question: Is there conformance?\n  relevance: fixture\n"
    )
    (registry / "hypotheses.yaml").write_text(
        "- id: H-EVAL-003-A\n  research_question: RQ-EVAL-003\n  hypothesis: Matching integration.\n"
    )
    (registry / "claims.yaml").write_text("[]\n")
    checkout = Path(__file__).resolve().parents[1]
    path = "preregistrations/operational/brian2_single_neuron_v1.json"
    (root / path).parent.mkdir(parents=True)
    shutil.copyfile(checkout / "research" / path, root / path)
    protocols = json.loads(
        (checkout / "research/protocols/empirical.operational.json").read_text()
    )
    selected = next(
        p for p in protocols["protocols"] if p["id"] == "brian2_single_neuron_v1"
    )
    (root / "protocols").mkdir()
    (root / "protocols/empirical.operational.json").write_text(
        json.dumps({"protocols": [selected]})
    )
    payload = {
        "experiment_id": "EXP-EVAL-TRANSPORT-FIXTURE",
        "question_id": "RQ-EVAL-003",
        "hypothesis_id": "H-EVAL-003-A",
        "title": "Main thread transport fixture",
        "conditions": "registered fixture",
        "ticks": 1000,
        "seeds": "20001-20003",
        "protocol": "brian2_single_neuron_v1",
    }
    service = ExperimentWorkflowService(root)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(service.run_science, payload)
        if fail:
            with pytest.raises(RuntimeError, match="synthetic child failure"):
                future.result()
        else:
            result = future.result()
            assert result["epistemic_layers"]["evid"].startswith("not_created")
    directory = root / "experiments/EXP-EVAL-TRANSPORT-FIXTURE"
    manifest = json.loads((directory / "manifest.json").read_text())
    assert manifest["experiment_status"] == ("failed" if fail else "completed")
    assert (
        manifest["artifacts"]["brian2_worker_receipt"]
        == "execution/brian2_receipt.json"
    )
    if not fail:
        receipt = manifest["execution_contract"]["brian2_worker"]
        assert receipt["run_count"] == 3
        assert manifest["provenance_digests"]["code"] == receipt["source_sha256"]
        assert (
            manifest["artifacts"]["brian2_worker_response"]
            == "execution/brian2_response.json.gz"
        )
