# D01-V3: fixed-topology transfer and fresh-seed replication

02 January 2027, local Thomas-PC. AI technical/scientific recount; human scientific review outstanding. DATA, not EVID.

## Conclusion

**Prespecified composite primary endpoint FAILED.** One AND seed (41308) reached only 36/48 (75%), below 44/48; no exclusion, rerun or threshold change. OR and XOR reached 576/576 in both holdouts; the other 35 of 36 task/seed learner arms passed the original numeric accuracy threshold. All primary XOR contrasts passed Holm (p=0.0009765625). The independently verified prespecified secondary family supports a bounded topology effect and strong-holdout transfer for XOR: original versus degree-matched random 576/576 vs 1/576 (A), Holm p=0.00146484375; strong B XOR 576/576 versus yoked 132/576 and learning-off, zero and random-label 0/576 each, Holm p=0.00146484375 each. Random/all vs Random/output-only not distinguished (Holm p=1). This is a new-seed internal replication of a fixed engineered feature architecture for XOR and OR, not a successful composite replication.

## Frozen run and provenance

- Source: `21a367ced3f65f9984f39b891a15b4e2fd44d248`; exact frozen bytes SHA-256 `b750e41f50964b085620753df85282b7f0bc07a3915627e8ed721f7db8ffdbd8`.
- Analysis bytes SHA-256 `17d5646963ab8a4cb524fcfbdd801b9e2496b3707140875dfd3782055706c9dd`; independent recount SHA-256 `470dffe7d4bcb6ea8d4a268d856f7360b43770dfdf5e995868aa7234bd3bd268`.
- 720/720 arms, 299,520 episodes (230,400 training + 69,120 holdouts), 3,594,240 native ticks at 12 ticks/episode, 1,440 holdout scores. Seeds 41301-41312. Exact independent recount replays weights, actual spike decisions, bound schedules, graph wiring and reward controls from the original files. All original bytes archived; no missing, invalid or excluded arm.
- The earlier design draft mentioned a different seed range. The final protocol/freeze and seed collision report are authoritative; finalized seeds changed before the first launch, not after seeing results.
- A: new temporal/partial-stimulus realizations of known truth rows. B: exactly one omitted cell per rail in each probe; not a new task, real-world dataset or unseen truth row. Both inference splits disable learning and reward.

## All aggregate outcomes

| Topology / plasticity | Holdout | Task | Learn | Off | Random labels | Yoked | Zero |
|---|---|---|---:|---:|---:|---:|---:|
| degree_matched/all | A | AND | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/all | A | OR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/all | A | XOR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/all | B | AND | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/all | B | OR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/all | B | XOR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/output_only | A | AND | 18/576 (coverage 18) | 0/576 (coverage 0) | 0/576 (coverage 0) | 1/576 (coverage 9) | 0/576 (coverage 0) |
| degree_matched/output_only | A | OR | 8/576 (coverage 8) | 0/576 (coverage 0) | 0/576 (coverage 0) | 3/576 (coverage 6) | 0/576 (coverage 0) |
| degree_matched/output_only | A | XOR | 1/576 (coverage 1) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/output_only | B | AND | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/output_only | B | OR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| degree_matched/output_only | B | XOR | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| original/all | A | AND | 336/576 (coverage 340) | 0/576 (coverage 0) | 0/576 (coverage 0) | 12/576 (coverage 24) | 0/576 (coverage 0) |
| original/all | A | OR | 372/576 (coverage 379) | 0/576 (coverage 0) | 0/576 (coverage 0) | 31/576 (coverage 31) | 0/576 (coverage 0) |
| original/all | A | XOR | 12/576 (coverage 12) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| original/all | B | AND | 336/576 (coverage 336) | 0/576 (coverage 0) | 0/576 (coverage 0) | 12/576 (coverage 24) | 0/576 (coverage 0) |
| original/all | B | OR | 372/576 (coverage 372) | 0/576 (coverage 0) | 0/576 (coverage 0) | 36/576 (coverage 36) | 0/576 (coverage 0) |
| original/all | B | XOR | 12/576 (coverage 12) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) | 0/576 (coverage 0) |
| original/output_only | A | AND | 564/576 (coverage 564) | 0/576 (coverage 0) | 0/576 (coverage 0) | 36/576 (coverage 192) | 0/576 (coverage 0) |
| original/output_only | A | OR | 576/576 (coverage 576) | 0/576 (coverage 0) | 0/576 (coverage 0) | 144/576 (coverage 228) | 0/576 (coverage 0) |
| original/output_only | A | XOR | 576/576 (coverage 576) | 0/576 (coverage 0) | 0/576 (coverage 0) | 132/576 (coverage 204) | 0/576 (coverage 0) |
| original/output_only | B | AND | 564/576 (coverage 564) | 0/576 (coverage 0) | 0/576 (coverage 0) | 36/576 (coverage 192) | 0/576 (coverage 0) |
| original/output_only | B | OR | 576/576 (coverage 576) | 0/576 (coverage 0) | 0/576 (coverage 0) | 144/576 (coverage 228) | 0/576 (coverage 0) |
| original/output_only | B | XOR | 576/576 (coverage 576) | 0/576 (coverage 0) | 0/576 (coverage 0) | 132/576 (coverage 204) | 0/576 (coverage 0) |

## Limits and next diagnostic

Fixed coincidence features are a substantial prior; the random graph keeps node degrees but disrupts feature organization. The comparison does not isolate a particular motif or rule out other random architectures. Plasticity on every edge was descriptively detrimental on the original topology. Learning is native reward-modulated but the environment supplies a scalar consequence for known target rows; neither self-formed prototypes, autonomy, cognition, general-purpose learning, biology nor CUDA parity follows. All-zero controls are abstentions counted as incorrect rather than evidence of below-chance forced classification. No human or external review has occurred.

Prospective follow-up: diagnose the AND seed sensitivity and motif dependence using development-only forensic inspection (do not recategorize V3); preregister new unseen seed ranges, balanced holdouts, an explicit fixed-budget feature-motif control, a positive control for readout opportunity, and a negative shuffled-reward control. Freeze an unchanged reference plus prospective training-budget or threshold intervention before its first measurement. Any new experiment is separate, not a repair or repeat of the consumed V3 freeze.
