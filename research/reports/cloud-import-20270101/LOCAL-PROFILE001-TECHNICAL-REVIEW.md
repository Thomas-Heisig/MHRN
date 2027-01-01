# Local PROFILE-001 technical review

Adaptive behavior profile 68/120 vs shuffled 73/120, fixed low 67/120, fixed high 53/120; no adaptive superiority over shuffled. Rule-based action selection, no SNN, no personality claim. Historical protocol had no requested ticks; UI 48 metadata only. Dirty manifest; no EVID or human review.

```json
{
  "experiment": "EXP-LOCAL-PROFILE001-20270101",
  "historical": "EXP-EMP-20260910-018",
  "manifest_status": "completed_valid",
  "source_runtime": "MATCH",
  "local_raw_sha_verified": 12,
  "historical_compressed_uncompressed_sha_verified": true,
  "metrics_exact": 12,
  "before_digest_exact": 12,
  "after_digest_exact": 12,
  "conditions": {
    "adaptive": {
      "correct": 68,
      "trials": 120,
      "updates": 120
    },
    "fixed_high_exploration": {
      "correct": 53,
      "trials": 120,
      "updates": 0
    },
    "fixed_low_exploration": {
      "correct": 67,
      "trials": 120,
      "updates": 0
    },
    "shuffled_profile": {
      "correct": 73,
      "trials": 120,
      "updates": 0
    }
  },
  "interpretation": "Adaptive behavior profile 68/120 vs shuffled 73/120, fixed low 67/120, fixed high 53/120; no adaptive superiority over shuffled. Rule-based action selection, no SNN, no personality claim. Historical protocol had no requested ticks; UI 48 metadata only. Dirty manifest; no EVID or human review."
}
```
