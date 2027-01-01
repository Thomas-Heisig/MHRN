# Local TIME002 technical review

Batching does not change neural dt; no cross-hardware reproducibility claim. Dirty manifest, no EVID/human review.

```json
{
  "experiment": "EXP-LOCAL-TIME002-20270101",
  "historical": "EXP-EMP-20260910-024",
  "manifest_status": "completed_valid",
  "source_runtime": "MATCH",
  "learning_enabled": false,
  "local_raw_sha_verified": 21,
  "historical_compressed_uncompressed_sha_verified": true,
  "metrics_exact": 0,
  "before_digest_exact": 21,
  "after_digest_exact": 0,
  "changed_metric_keys": [
    "closed_loop_state_sha256",
    "gateway_state_after",
    "proprioceptive_delay_ticks"
  ],
  "conditions": {
    "batch_1": {
      "101": {
        "tracking_rmse_rad": 0.1945298850303754,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "e0d07848e6939e176acb0b7cfa1bdacc77d9c8eb97d5b0840b2d11dba0c693e5",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.1967980588275751,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "482a70c04791d1679940996850679306048d28d34d8e0734d0b7de47f38207b6",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19344162195906173,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "fe9715fcfebe30fd4b3eb626dd9537f1241be44df55f8733fbaf456b1ea9bf04",
        "ticks_executed": 600
      }
    },
    "batch_128": {
      "101": {
        "tracking_rmse_rad": 0.1945298850303754,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "e0d07848e6939e176acb0b7cfa1bdacc77d9c8eb97d5b0840b2d11dba0c693e5",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.1967980588275751,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "482a70c04791d1679940996850679306048d28d34d8e0734d0b7de47f38207b6",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19344162195906173,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "fe9715fcfebe30fd4b3eb626dd9537f1241be44df55f8733fbaf456b1ea9bf04",
        "ticks_executed": 600
      }
    },
    "batch_16": {
      "101": {
        "tracking_rmse_rad": 0.1945298850303754,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "e0d07848e6939e176acb0b7cfa1bdacc77d9c8eb97d5b0840b2d11dba0c693e5",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.1967980588275751,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "482a70c04791d1679940996850679306048d28d34d8e0734d0b7de47f38207b6",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19344162195906173,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "fe9715fcfebe30fd4b3eb626dd9537f1241be44df55f8733fbaf456b1ea9bf04",
        "ticks_executed": 600
      }
    },
    "physics_15ms": {
      "101": {
        "tracking_rmse_rad": 0.18724885527841242,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "871741627cdef3726cbea22a8d66d2907373d0ccaa3c4c0679496583b6b7a380",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.18695465142049247,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "00989513b6248aeaf7cc5452e564b612f073d66a94fc6918dd93f48a507e65dc",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.1848568788631007,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "0b2237529742e53c48858dffd828652abe3bfe8dec5939efb736166b11ff5844",
        "ticks_executed": 600
      }
    },
    "physics_5ms": {
      "101": {
        "tracking_rmse_rad": 0.1924211220631274,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "6a1125aa1f20ea7c1e8760ca339d2bfb1b81b6c92e330c32d33d7c12ded74471",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.19327150573844662,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "19a4a8038d088c67c567012134e2df302dd34ebf373320c15e3ffc834cd967fb",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19069857080704403,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "83ce5fa1e0a10f0888eb6e15e625455fcd0c90c762681f65acef03592c1fcb4a",
        "ticks_executed": 600
      }
    },
    "sensor_15ms": {
      "101": {
        "tracking_rmse_rad": 0.19538521707833095,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "070424aea68b54e23e0a4e7f807dbb16808f6f6b73bb8025347c54dd1c75a309",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.20664299858490115,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "ef7d81129e8e032d3abe32ee7e95d677e7d62d75b6d117cff679c8e4609e3b59",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19706320880516365,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "228b4822670317bc5ad160940f181c15512b6e84513a89ef6c567e8f864b39ba",
        "ticks_executed": 600
      }
    },
    "sensor_5ms": {
      "101": {
        "tracking_rmse_rad": 0.19444913765910618,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "6bc7545021e0c3478b9ff9dfa8b4f90d8081e9442a18ea56fb5634e5759a211e",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.19822646514636075,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "67b450cf950106b51273001970cb08dedb12319a779cac88ac1e940bb2381622",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.19920690061732257,
        "batch_digest_identity": true,
        "closed_loop_state_sha256": "598c7fecc34bd6f62be740b944b8be774196b779617180945b9fa125767548c3",
        "ticks_executed": 600
      }
    }
  },
  "registered_native_ticks": 12600,
  "interpretation_limit": "Batching does not change neural dt; no cross-hardware reproducibility claim. Dirty manifest, no EVID/human review."
}
```
