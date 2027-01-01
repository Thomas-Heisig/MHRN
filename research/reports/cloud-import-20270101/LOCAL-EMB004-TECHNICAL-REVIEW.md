# Local EMB004 technical review

Diagnostic fixed-network perturbation; recovery is not learned competence. Dirty manifest, no EVID/human review.

```json
{
  "experiment": "EXP-LOCAL-EMB004-20270101",
  "historical": "EXP-EMP-20260910-021",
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
    "total_spikes",
    "trace",
    "trace_sha256",
    "tracking_rmse_rad"
  ],
  "conditions": {
    "blocked_joint": {
      "101": {
        "tracking_rmse_rad": 0.3742496565396624,
        "closed_loop_state_sha256": "b85d828161e484d6974faaa35bd613653ea8f199c0fd18fbf12c93a941ed6914",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.36180966985589647,
        "closed_loop_state_sha256": "78b22db3b8601d5a43f5fc0c87c4997ec3e1367ae7a6adda5352a2f1e41005c7",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.3806472556394083,
        "closed_loop_state_sha256": "b6889c1eebb0b6ac51059d8976c3539ac9f46f151e43d2ffec872d85b8b4b63a",
        "ticks_executed": 600
      }
    },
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
    "restored_actuator": {
      "101": {
        "tracking_rmse_rad": 0.311999446268051,
        "closed_loop_state_sha256": "e68e0a414e3e7a652476b25af73c2bb0cc511e41e65cf7c54d70641f9324b396",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.31931272467674776,
        "closed_loop_state_sha256": "26c28ab40c936ae69f9e9033c4f68cd3360b0d4607411e36de739a354d0fb84a",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.3218776964265233,
        "closed_loop_state_sha256": "305313405feee0f5ed8eca516dd20b7270a4731a6a878a58bd105818a00d61d3",
        "ticks_executed": 600
      }
    },
    "weak_actuator": {
      "101": {
        "tracking_rmse_rad": 0.3633037480692729,
        "closed_loop_state_sha256": "d59da3760d76fd83339bfe85fdda8606bb99c4751f7672b3eb3cbfa728ff7ec0",
        "ticks_executed": 600
      },
      "102": {
        "tracking_rmse_rad": 0.36896420808445135,
        "closed_loop_state_sha256": "a693485a51421a346c26985630227e48734677bf955014db55f4c69acd4d7fcb",
        "ticks_executed": 600
      },
      "103": {
        "tracking_rmse_rad": 0.37523302893881005,
        "closed_loop_state_sha256": "5db33b5fd6f3345eb75bc8fa9ba5263ac0530ede4d2d734f2bedf3bc3fe10552",
        "ticks_executed": 600
      }
    }
  },
  "registered_native_ticks": 7200,
  "interpretation_limit": "Diagnostic fixed-network perturbation; recovery is not learned competence. Dirty manifest, no EVID/human review."
}
```
