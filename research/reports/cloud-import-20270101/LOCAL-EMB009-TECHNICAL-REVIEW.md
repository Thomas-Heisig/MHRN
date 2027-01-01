# Local EMB009 technical review

Hand-designed controller and decoder; SNN activity alone cannot prove learning. Dirty manifest, no EVID/human review.

```json
{
  "experiment": "EXP-LOCAL-EMB009-20270101",
  "historical": "EXP-EMP-20260910-023",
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
    "proprioceptive_delay_ticks",
    "trace",
    "trace_sha256"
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
    "controller_only": {
      "101": {
        "tracking_rmse_rad": 0.22980761571940778,
        "closed_loop_state_sha256": "90f2004ff0df30294abf67c7ad890c7c8b4a1075a10b5aa7b2a33eb5821fc090",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.23423368686949236,
        "closed_loop_state_sha256": "d52c45a6c902132c97f49f8d01d24741494c448117c64ce896c5cac4844131c2",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.22692446020855628,
        "closed_loop_state_sha256": "2af46fafbd89c8c53637490e37210f36e3c5150a22485cefd54e384325172152",
        "ticks_executed": 600
      }
    },
    "disconnected_motor": {
      "101": {
        "tracking_rmse_rad": 0.3703081883309101,
        "closed_loop_state_sha256": "aa08f4af9d35de7c6b16e6f213191bba8e0c3e4c53c2f725c5201b77209dd3a9",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.35621015201251843,
        "closed_loop_state_sha256": "70eb453b87690d7f74569524d2c6a92a03c4136fde23f585a4d73d01618f56f2",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.38710047026646255,
        "closed_loop_state_sha256": "bcb8276bf674095356cc2ec25cc767c9d8e949c43ef2150e0523382b61de81d0",
        "ticks_executed": 600
      }
    },
    "shuffled_motor": {
      "101": {
        "tracking_rmse_rad": 0.2962640192291414,
        "closed_loop_state_sha256": "485e0908708772a413e562d39c0be00c2ad292fa4f9c303ee599f16d8b256d44",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.3043909955877693,
        "closed_loop_state_sha256": "eef3ee9b1adb4c0975fe7d561963850b9797b21f6b48a109bb2f0f55ea5dc0d4",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.25836360222235044,
        "closed_loop_state_sha256": "efd50cf4d122d25bbee6eb93e995f1686c29e1ea620551074191ea9997cea2de",
        "ticks_executed": 600
      }
    }
  },
  "registered_native_ticks": 7200,
  "interpretation_limit": "Hand-designed controller and decoder; SNN activity alone cannot prove learning. Dirty manifest, no EVID/human review."
}
```
