"""Mechanism contract tests, not registered experimental runs or evidence."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from src.core.neuron import NeuronConfig
from src.embodiment.joint_world import JointParameters, JointWorld
from src.research.connectome_candidate_reference import (
    _compare,
    _parameters,
    reference_candidate,
)
from src.research.connectome_candidate_registry import (
    CANDIDATES,
    require_operational_registration,
)
from src.research.connectome_governance import ConnectomeGovernanceError
from src.research.connectome_reference import synthetic_graph
from src.research.embodied_candidate import (
    BodyPlan,
    Controller,
    Gateway,
    _episode,
    _prediction_rows,
    efference_candidate,
    mapping_candidate,
    morphology_candidate,
    regulation_candidate,
    sensor_candidate,
)

ROOT = Path(__file__).resolve().parents[1] / "research"


class CandidateContractTests(unittest.TestCase):
    def test_six_candidates_still_blocked_in_locked_registry(self) -> None:
        catalog = json.loads(
            (ROOT / "protocols/CONNECTOME_EMBODIMENT_V1.json").read_text()
        )
        rows = [r for r in catalog["protocols"] if r["id"] in CANDIDATES]
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertIsNone(row["runner"])
            with self.assertRaises(ConnectomeGovernanceError):
                require_operational_registration(
                    ROOT, row["research_question"], row["hypothesis"], row["id"]
                )

    def test_gateway_roundtrip_and_bounds(self) -> None:
        gateway = Gateway()
        gateway.update(0.7, (0.1, -0.2), 0.4)
        self.assertNotEqual(gateway.gains[0], gateway.gains[1])
        self.assertEqual(
            gateway, Gateway.restore(json.loads(json.dumps(gateway.snapshot())))
        )
        with self.assertRaises(ValueError):
            Gateway.restore({"schema": 1, "gains": [1.0, float("nan")]})

    def test_native_checkpoint_and_continuation(self) -> None:
        controller = Controller(9)
        for i in range(10):
            controller.step((0.4, -0.2))
            controller.engine.set_reward(0.1, controller.net.current_tick - 1)
        clone = controller.clone_checkpoint()
        self.assertEqual(controller.state_digest(), clone.state_digest())
        self.assertEqual(controller.step((0.1, 0.2)), clone.step((0.1, 0.2)))
        self.assertEqual(controller.state_digest(), clone.state_digest())

    def test_mapping_frozen_controls_holdout_no_reward_updates(self) -> None:
        plan = BodyPlan(8, 9)
        for arm in (
            "plasticity_on",
            "frozen_snn",
            "frozen_gateway",
            "random_gateway",
            "shuffled_reward",
        ):
            result = mapping_candidate(7, plan, arm)
            self.assertEqual(len(result["train"]["trace"]), 8)
            self.assertEqual(len(result["holdout"]["trace"]), 9)
            self.assertEqual(result["holdout"]["native_reward_updates"], 0)
            if arm == "frozen_snn":
                self.assertEqual(result["train"]["native_reward_updates"], 0)
            if arm == "frozen_gateway":
                self.assertEqual(
                    tuple(result["train"]["transfer"]["gains"]), (1.0, 1.0)
                )
            if arm == "shuffled_reward":
                self.assertCountEqual(
                    [row["used_reward"] for row in result["train"]["trace"]],
                    [row["reward"] for row in result["donor"]["trace"]],
                )

    def test_efference_controls_and_independent_fit(self) -> None:
        plan = BodyPlan(8, 9)
        for arm in ("efference_copy", "no_copy", "shuffled_copy", "delayed_copy"):
            result = efference_candidate(7, plan, arm)
            self.assertEqual(len(result["holdout_predictions"]), 9)
            self.assertGreaterEqual(result["holdout_prediction_rmse_rad"], 0)
            self.assertNotEqual(
                result["train"]["trace"][0]["q_before"],
                result["holdout"]["trace"][0]["q_before"],
            )
        trace = [
            {"q_before": 0.0, "omega_before": 0.0, "q_after": 0.1, "command_nm": v}
            for v in (0.01, 0.02, 0.03)
        ]
        features, _ = _prediction_rows(trace, "delayed_copy", 7)
        self.assertEqual(list(features[:, -1]), [0.0, 0.01, 0.02])

    def test_morphology_shared_checkpoint_and_censor(self) -> None:
        results = [
            morphology_candidate(7, BodyPlan(8, 9), arm)
            for arm in ("adaptive", "frozen", "reinitialized", "random_gateway")
        ]
        self.assertEqual(
            len({result["source_checkpoint_sha256"] for result in results}), 1
        )
        for result in results:
            self.assertEqual(
                result["holdout"]["body"]["parameters"]["inertia_kg_m2"], 0.00009
            )
            self.assertEqual(result["censor_ticks"], 9)
            self.assertEqual(result["right_censored"], result["recovery_ticks"] is None)

    def test_regulation_and_sensor_donor_matching(self) -> None:
        plan = BodyPlan(8, 9)
        for arm in (
            "body_modulation",
            "frozen_modulation",
            "shuffled_modulation",
            "task_reward_baseline",
        ):
            result = regulation_candidate(7, plan, arm)
            self.assertEqual(len(result["trajectory"]["trace"]), 8)
            if arm == "shuffled_modulation":
                self.assertCountEqual(
                    [r["modulation"] for r in result["trajectory"]["trace"]],
                    [r["modulation"] for r in result["donor"]["trace"]],
                )
        for arm in (
            "adaptive",
            "fixed",
            "shuffled_compensation",
            "no_compensation",
            "noisy_area_suppression",
        ):
            result = sensor_candidate(7, plan, arm)
            self.assertEqual(len(result["holdout"]["trace"]), 9)
            if arm == "shuffled_compensation":
                self.assertCountEqual(
                    [tuple(r["effective"]) for r in result["holdout"]["trace"]],
                    [tuple(r["effective"]) for r in result["donor"]["trace"]],
                )

    def test_incomplete_tape_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            _episode(
                Controller(5),
                JointWorld(JointParameters()),
                0.1,
                4,
                5,
                reward_tape=[0.0],
            )

    def test_reference_comparison_undefined_silence_and_signed_rejection(self) -> None:
        graph = synthetic_graph(7)
        params = _parameters(NeuronConfig.isolated_reference("lif").to_dict(), "lif")
        trial = {
            "seed": 7,
            "split": "heldout",
            "currents": [{}, {}],
            "spikes": [[], []],
        }
        result = _compare(graph, trial, params, [0.0] * len(graph.edges), 7)
        self.assertIsNone(result["heldout_reference_agreement"])
        with self.assertRaises(ValueError):
            _compare(graph, trial, params, [-1.0] * len(graph.edges), 7)
        with self.assertRaises(ValueError):
            _parameters({}, "lif")

    def test_reference_requires_biological_provenance(self) -> None:
        graph = synthetic_graph(7)
        fields = (
            "source_id",
            "source_url",
            "dataset_version",
            "license",
            "retrieved_on",
            "selection_rule",
            "transformations",
            "neuron_model",
            "weight_interpretation",
            "delay_interpretation",
            "transmitter_uncertainty",
            "adapter_version",
        )
        fixture = {
            "schema_version": "1.0",
            "node_ids": list(graph.node_ids),
            "edges": [],
            "provenance": dict.fromkeys(fields, "unit-test-only"),
        }
        fixture["provenance"]["data_kind"] = "SYNTHETIC"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            payload = json.dumps(fixture).encode()
            path.write_bytes(payload)
            with self.assertRaisesRegex(ValueError, "Synthetic graph"):
                reference_candidate(
                    path,
                    hashlib.sha256(payload).hexdigest(),
                    path,
                    "",
                    7,
                    "matched_lif_reference",
                )


if __name__ == "__main__":
    unittest.main()
