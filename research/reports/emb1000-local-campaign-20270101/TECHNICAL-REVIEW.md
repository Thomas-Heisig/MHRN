# Six historical 1000-tick exploratory repetitions

All 6 actual protocols / 78 arms / 78,000 observed ticks passed documented scope. Historical failed and valid 600-tick results remain unchanged; no additional catalog IDs. All trace hashes and independently recalculated RMSE agree. Fixed engineered controller, synthetic graph; no learning or biological claims. Human review remains pending.

```json
{
  "campaign": "EXP-LOCAL-EMB1000-20270101",
  "plan_sha256": "edafec36b6fb7754e224b4b8504f1cd18870665a69202a2a5dc69eba8c3bdf50",
  "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
  "valid_protocol_repetitions": 6,
  "observed_arms": 78,
  "observed_ticks": 78000,
  "raw_trace_hashes_verified": 78,
  "rmse_recomputed": 78,
  "max_independent_rmse_error": 2.3314683517128287e-15,
  "original_historical_failed_preserved": true,
  "additional_catalog_protocol_ids": 0,
  "scientific_evidence": false,
  "human_review": "PENDING",
  "reviews": [
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-001",
      "protocol": "embodied_closed_loop_v1",
      "research_question": "RQ-EMB-001",
      "arms": 9,
      "observed_ticks": 9000,
      "max_independent_rmse_error": 3.3306690738754696e-16,
      "mean_tracking_rmse_rad_by_condition": {
        "closed_loop": 0.15956979060921073,
        "yoked_replay": 0.3591768229260457,
        "feedback_absent": 0.47695778669358946
      },
      "raw_trace_hashes_verified": 9,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-28",
      "original_historical_manifest_sha256": "52a0fc4e78c32477cbd8f40ff5eee2dc51a79fe529b0f2cc353ae1d63767adcd",
      "original_worker_manifest_sha256": "610b58297729f704c6cc37db603608aab480dc1787306901f3ea3125f3c1b796",
      "preregistration_sha256": "6d720a0a9cee725ac0896735054fafb625c19d98ab4821490c0865eaa4f88639",
      "batch_digest_identity_all": null,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    },
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-002",
      "protocol": "embodied_proprioception_v1",
      "research_question": "RQ-EMB-002",
      "arms": 12,
      "observed_ticks": 12000,
      "max_independent_rmse_error": 3.3306690738754696e-16,
      "mean_tracking_rmse_rad_by_condition": {
        "closed_loop": 0.15956979060921073,
        "feedback_absent": 0.47695778669358946,
        "delayed_proprioception": 0.15775177977423369,
        "timing_shuffle": 0.4780585413262864
      },
      "raw_trace_hashes_verified": 12,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-69",
      "original_historical_manifest_sha256": "65761979781b08cd40ab93b2ec8be226280ba7a31f32514b4fcb7b0895fc95a1",
      "original_worker_manifest_sha256": "5da827684d7debe68de65b7c22fb712a7dcc474f1ebf20096b29aaf059effcda",
      "preregistration_sha256": "be4ce4d116c7ba60335ad3e14ae04b6de091b8c2e3505f905dbad4eb4bf479ea",
      "batch_digest_identity_all": null,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    },
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-003",
      "protocol": "embodied_perturbation_screen_v1",
      "research_question": "RQ-EMB-004",
      "arms": 12,
      "observed_ticks": 12000,
      "max_independent_rmse_error": 2.3314683517128287e-15,
      "mean_tracking_rmse_rad_by_condition": {
        "closed_loop": 0.15956979060921073,
        "weak_actuator": 0.3649168634135446,
        "blocked_joint": 0.38929448752612245,
        "restored_actuator": 0.31239183107880303
      },
      "raw_trace_hashes_verified": 12,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-71",
      "original_historical_manifest_sha256": "28535960a45b94e92e9c03e9eca00582b2ef54ae145aed2317044c37de4135b9",
      "original_worker_manifest_sha256": "b02ca614485dbb381f5eab37dbe6d862cb128642eb35fc239168a4bbc9bf4392",
      "preregistration_sha256": "9de96b3bf305477dffeb9421bf7b6a985f810f5c0038a43228ecfebd76694955",
      "batch_digest_identity_all": null,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    },
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-004",
      "protocol": "connectome_topology_screen_v1",
      "research_question": "RQ-CONN-002",
      "arms": 12,
      "observed_ticks": 12000,
      "max_independent_rmse_error": 2.220446049250313e-16,
      "mean_tracking_rmse_rad_by_condition": {
        "structured": 0.15956979060921073,
        "degree_preserving": 0.5438202659467893,
        "weight_shuffle": 0.3834692947626977,
        "random_edges": 0.5659380112879225
      },
      "raw_trace_hashes_verified": 12,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-75",
      "original_historical_manifest_sha256": "a54eba38c9b90d56b0e30a87112d6c50e2ce4c956b8743eac2126894564e559b",
      "original_worker_manifest_sha256": "7cab0af3c685b39e3d53d51a981701a45896513a0b97e96160129c14b1f0d69f",
      "preregistration_sha256": "eba9705dc5e51771db42c338f1bb9a729404b8c5bbd0349ca0431940cdda7074",
      "batch_digest_identity_all": null,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    },
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-005",
      "protocol": "embodied_controller_attribution_v1",
      "research_question": "RQ-EMB-009",
      "arms": 12,
      "observed_ticks": 12000,
      "max_independent_rmse_error": 2.220446049250313e-16,
      "mean_tracking_rmse_rad_by_condition": {
        "closed_loop": 0.15956979060921073,
        "disconnected_motor": 0.467789770047349,
        "controller_only": 0.19943082092845446,
        "shuffled_motor": 0.3396987422037188
      },
      "raw_trace_hashes_verified": 12,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-76",
      "original_historical_manifest_sha256": "7e14a56ff536953afadcaa59c910aa6b9d86f452896210929df881c9036c2198",
      "original_worker_manifest_sha256": "8ab0dfdf7974ceaeb1ed3255d32f2fb26d26471053003e9329368495a1f70dcc",
      "preregistration_sha256": "0ad8f653fc763a8793c489cfe75b08c5d239c9209b2eb23c16f4527f3b04d12a",
      "batch_digest_identity_all": null,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    },
    {
      "experiment_id": "EXP-LOCAL-EMB1000-20270101-006",
      "protocol": "embodied_timing_v1",
      "research_question": "RQ-TIME-002",
      "arms": 21,
      "observed_ticks": 21000,
      "max_independent_rmse_error": 2.220446049250313e-16,
      "mean_tracking_rmse_rad_by_condition": {
        "batch_1": 0.15956979060921073,
        "batch_16": 0.15956979060921073,
        "batch_128": 0.15956979060921073,
        "physics_5ms": 0.15839177634036725,
        "physics_15ms": 0.15106162179495106,
        "sensor_5ms": 0.15993426656024587,
        "sensor_15ms": 0.15984492005365922
      },
      "raw_trace_hashes_verified": 21,
      "source_commit": "a83b5343be5d8e0d5f9031b91219eeacc371ab0d",
      "prior_failed_id": "EXP-BATCH-20260914074039-77",
      "original_historical_manifest_sha256": "10ae66af496c372e34e6947e942317bcd5de21839fefeed5045bd99d903de67a",
      "original_worker_manifest_sha256": "328caf2548aacd01e781a68ce592cec5ea845a37ac0f90428f0d14b377356759",
      "preregistration_sha256": "1844b214e647d291c1a9940941e9a56efb5e8416f8aeb1f72b0efd88896b4d7c",
      "batch_digest_identity_all": true,
      "scope": "AI technical review only; fixed synthetic six-neuron controller, no learning, no biological replication, no independent replication, no EVID. Human review pending.",
      "scientific_evidence": false,
      "human_review": "PENDING"
    }
  ]
}
```
