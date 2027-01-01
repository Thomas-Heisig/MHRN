# Local EMB-001 technical review

Closed-loop error lower than both controls on each of three seeds; fixed designed error encoding and spike-to-torque readout with learning disabled, no learned body schema, no inferential claim. Synthetic joint model, not biological evidence. Dirty manifest; no EVID/human review.

```json
{
  "experiment": "EXP-LOCAL-EMB001-20270101",
  "historical": "EXP-EMP-20260910-019",
  "manifest_status": "completed_valid",
  "source_runtime": "MATCH",
  "local_raw_sha_verified": 9,
  "historical_compressed_uncompressed_sha_verified": true,
  "metrics_exact": 0,
  "before_digest_exact": 9,
  "after_digest_exact": 0,
  "changed_metric_keys": [
    "closed_loop_state_sha256",
    "gateway_state_after",
    "proprioceptive_delay_ticks"
  ],
  "tracking_rmse_by_seed": {
    "closed_loop": {
      "101": 0.1945298850303754,
      "102": 0.1967980588275751,
      "103": 0.19344162195906173
    },
    "feedback_absent": {
      "101": 0.5213358415432612,
      "102": 0.5196926966926011,
      "103": 0.5242175233106423
    },
    "yoked_replay": {
      "101": 0.2988768660635168,
      "102": 0.30793087801437136,
      "103": 0.30383596150814873
    }
  },
  "paired_rmse_reduction": {
    "feedback_absent": {
      "101": 0.3268059565128858,
      "102": 0.32289463786502604,
      "103": 0.3307759013515806
    },
    "yoked_replay": {
      "101": 0.10434698103314141,
      "102": 0.11113281918679627,
      "103": 0.110394339549087
    }
  },
  "registered_native_ticks": 5400,
  "donor_native_ticks": 1800,
  "interpretation": "Closed-loop error lower than both controls on each of three seeds; fixed designed error encoding and spike-to-torque readout with learning disabled, no learned body schema, no inferential claim. Synthetic joint model, not biological evidence. Dirty manifest; no EVID/human review."
}
```
