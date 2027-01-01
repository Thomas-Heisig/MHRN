# Local EMB002 technical review

Temporal shuffle uses declared donor tape, not future online observations; learning disabled. Dirty manifest, no EVID/human review.

```json
{
  "experiment": "EXP-LOCAL-EMB002-20270101",
  "historical": "EXP-EMP-20260910-020",
  "manifest_status": "completed_valid",
  "source_runtime": "MATCH",
  "learning_enabled": false,
  "local_raw_sha_verified": 12,
  "historical_compressed_uncompressed_sha_verified": true,
  "metrics_exact": 0,
  "before_digest_exact": 12,
  "after_digest_exact": 0,
  "changed_metric_keys": [
    "closed_loop_state_sha256",
    "gateway_state_after",
    "modelled_absolute_work_j",
    "proprioceptive_delay_ticks",
    "synaptic_events_delivered",
    "torque_saturation_count",
    "trace",
    "trace_sha256",
    "tracking_rmse_rad"
  ],
  "conditions": {
    "closed_loop": {
      "101": {
        "tracking_rmse_rad": 0.1945298850303754,
        "closed_loop_state_sha256": "e0d07848e6939e176acb0b7cfa1bdacc77d9c8eb97d5b0840b2d11dba0c693e5",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.1967980588275751,
        "closed_loop_state_sha256": "482a70c04791d1679940996850679306048d28d34d8e0734d0b7de47f38207b6",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19344162195906173,
        "closed_loop_state_sha256": "fe9715fcfebe30fd4b3eb626dd9537f1241be44df55f8733fbaf456b1ea9bf04",
        "ticks_executed": 600
      }
    },
    "delayed_proprioception": {
      "101": {
        "tracking_rmse_rad": 0.1933323608636113,
        "closed_loop_state_sha256": "e420af2225c537d5b65abd36221c5d1afc7343c2fdcd455afe527d77d4e0104e",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.20390207567207486,
        "closed_loop_state_sha256": "c3b72eaa9c6562ced62bb6e770806edfa982317d28b2d3099514c2da84d10d45",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19062977311066173,
        "closed_loop_state_sha256": "43e9480cbec5eef192c14a58480d91ad4ca9c8d06890fecbaab6ccd63c979a43",
        "ticks_executed": 600
      }
    },
    "feedback_absent": {
      "101": {
        "tracking_rmse_rad": 0.5213358415432612,
        "closed_loop_state_sha256": "8681391c2f3432a68688abcba130e07fcc560408afbbbdac5a8fcb9f10c2cb14",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.5196926966926011,
        "closed_loop_state_sha256": "de1739591c5778df4f4b1e49dc95d177cdbf600e610b55c7750e78b8a760ea28",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.5242175233106423,
        "closed_loop_state_sha256": "2c6b0abf294f983a8c2753ce4b64d9b56940408922da6998aad82e7dcdc16d52",
        "ticks_executed": 600
      }
    },
    "timing_shuffle": {
      "101": {
        "tracking_rmse_rad": 0.47160114995958086,
        "closed_loop_state_sha256": "ae39db9de8595c4da1e4963c918b7b86abda0c2a44772cd9d7599a77ab4cc350",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.5080171697469651,
        "closed_loop_state_sha256": "0a3b7bea754067e020badb29e21fe4f16477f370eb102ac96d348ebdbe9b2383",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.47679921748298715,
        "closed_loop_state_sha256": "1874614be99bf4cbbb169c1acbf80aaa5f84591841c44629a8765d08eb613d0b",
        "ticks_executed": 600
      }
    }
  },
  "registered_native_ticks": 7200,
  "interpretation_limit": "Temporal shuffle uses declared donor tape, not future online observations; learning disabled. Dirty manifest, no EVID/human review."
}
```
