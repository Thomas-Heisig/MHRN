# Local Embodiment and Connectome series

All six registered exploratory simulations completed on local dashboard; direct feedback/structured graph outperform controls within this specific engineered fixture. Proprioception delay not consistently worse. Fixed controller and learning disabled throughout; no proof of learned motor skill, biological replication, or independent publication.

```json
{
  "local_arms": 78,
  "registered_native_ticks": 46800,
  "rmse_recomputed": 78,
  "max_rmse_difference": 1.27675647831893e-15,
  "raw_trace_hashes_verified": 78,
  "groups": {
    "EMB001": {
      "means": {
        "closed_loop": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "yoked_replay": {
          "local": 0.30354790186201236,
          "historical": 0.3035479018620123
        },
        "feedback_absent": {
          "local": 0.5217486871821683,
          "historical": 0.5217486871821682
        }
      },
      "exact_rmse": 1,
      "n": 9,
      "meanings": "exploratory fixed controller, no learning or biological model"
    },
    "EMB002": {
      "means": {
        "closed_loop": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "feedback_absent": {
          "local": 0.5217486871821683,
          "historical": 0.5217486871821682
        },
        "delayed_proprioception": {
          "local": 0.19595473654878262,
          "historical": 0.19595473654878262
        },
        "timing_shuffle": {
          "local": 0.4854725123965109,
          "historical": 0.485493665450786
        }
      },
      "exact_rmse": 3,
      "n": 12,
      "meanings": "exploratory fixed controller, no learning or biological model"
    },
    "EMB004": {
      "means": {
        "closed_loop": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "weak_actuator": {
          "local": 0.3691669950308448,
          "historical": 0.3686355371037111
        },
        "blocked_joint": {
          "local": 0.37223552734498866,
          "historical": 0.37223552734498905
        },
        "restored_actuator": {
          "local": 0.31772995579044067,
          "historical": 0.31707000863525975
        }
      },
      "exact_rmse": 1,
      "n": 12,
      "meanings": "exploratory fixed controller, no learning or biological model"
    },
    "CONN002": {
      "means": {
        "structured": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "degree_preserving": {
          "local": 0.5369006151358524,
          "historical": 0.536919011634813
        },
        "weight_shuffle": {
          "local": 0.39280239543148,
          "historical": 0.39280239543148004
        },
        "random_edges": {
          "local": 0.49416720295518934,
          "historical": 0.4941672029551893
        }
      },
      "exact_rmse": 2,
      "n": 12,
      "meanings": "exploratory fixed controller, no learning or biological model"
    },
    "EMB009": {
      "means": {
        "closed_loop": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "disconnected_motor": {
          "local": 0.37120627020329705,
          "historical": 0.37120627020329705
        },
        "controller_only": {
          "local": 0.23032192093248555,
          "historical": 0.23032192093248546
        },
        "shuffled_motor": {
          "local": 0.2863395390130871,
          "historical": 0.28633953901308706
        }
      },
      "exact_rmse": 2,
      "n": 12,
      "meanings": "exploratory fixed controller, no learning or biological model"
    },
    "TIME002": {
      "means": {
        "batch_1": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "batch_16": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "batch_128": {
          "local": 0.19492318860567073,
          "historical": 0.19492318860567073
        },
        "physics_5ms": {
          "local": 0.192130399536206,
          "historical": 0.192130399536206
        },
        "physics_15ms": {
          "local": 0.18635346185400187,
          "historical": 0.18635346185400187
        },
        "sensor_5ms": {
          "local": 0.19729416780759657,
          "historical": 0.1972941678075965
        },
        "sensor_15ms": {
          "local": 0.19969714148946524,
          "historical": 0.19969714148946524
        }
      },
      "exact_rmse": 4,
      "n": 21,
      "meanings": "exploratory fixed controller, no learning or biological model",
      "batch_state_trace_identity": {
        "101": true,
        "102": true,
        "103": true
      }
    }
  },
  "conclusion": "All six registered exploratory simulations completed on local dashboard; direct feedback/structured graph outperform controls within this specific engineered fixture. Proprioception delay not consistently worse. Fixed controller and learning disabled throughout; no proof of learned motor skill, biological replication, or independent publication."
}
```
