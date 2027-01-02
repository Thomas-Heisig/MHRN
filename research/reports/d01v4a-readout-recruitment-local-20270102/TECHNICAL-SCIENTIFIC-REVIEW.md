# D01-V4a – paired readout recruitment, native CPU SNN

02 January 2027, local Thomas-PC. AI technical/scientific independent raw recount; human scientific review outstanding. DATA candidate, not EVID.

## Conclusion

**Prespecified composite primary endpoint PASSED.** All 36 learner seed/task arms at 160 epochs reached 48/48 in A and independently 48/48 in B. AND, OR and XOR each 576/576 per split (3,456/3,456 overall). Learning-off, zero-reward and random-label all yielded zero correct because the output abstained. 160-epoch XOR yoked control 12/576 per split; all four primary XOR contrasts Holm p=0.0009765625. This is bounded new-seed internal replication of a fixed engineered feature architecture with native reward-modulated readout, not autonomous feature formation.

**Prespecified AND recruitment secondary endpoints did NOT improve (both Holm p=1).** AND was already 576/576 in both 80-epoch splits. For seed 41403, 80-epoch OR and XOR each 36/48 (12 silent) in A and B; both reached 48/48 at 160 epochs. The latter is a descriptive non-primary budget comparison, not a proof of a statistically established benefit for AND or a general optimal training budget.

## Frozen run and provenance

- Source `4c2391012fcc219810d7a1d4e2141c8e13b3da4f`, freeze `f72db219f2560283b761cadd07ca355b242d922dc70b742c8b1d2eb311e819f3`; canonical plan `ebece0554e138ed134113c3faa68b28957a3c06d5bdd3a976cb61fc7b4350648`.
- Original analysis `b2dc157a9bba39a4c8f45b113ba95a2a8c3b2032add789a0b8f05c0f877702f3`, independent raw/statistical recount `458e3ce442e71df6c41eabb17be3df2cb7924a88cef5a2298fa7e9bd91c85a00`.
- 360/360 arms, 207,360 episodes (172,800 training + 34,560 holdout), 2,488,320 native ticks; 720 scores and 108 exact paired raw training-prefix matches. No invalid or excluded arm. Seed 41401–41412 fixed before run.
- Full local suite 2978 passed, 75 conditional skips. Configured local black/ruff/mypy/pyright and nine contract checks passed. Broad non-CI pyright src returned 902 original diagnostics identical to Main; preserved as separate technical debt, not hidden.
- Both holdouts use known Boolean truth rows with novel timing/dropout; B exactly one omitted cell per rail. Both freeze learning, reward, and exploration. No unseen truth-table or real-world data task.

## All aggregate outcomes

| Epochs | Split | Task | Learn | Off | Random labels | Yoked | Zero |
|---:|:---:|---|---:|---:|---:|---:|---:|
| 80 | A | AND | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 96/576 (silent 24) | 0/576 (silent 576) |
| 80 | A | OR | 564/576 (silent 12) | 0/576 (silent 576) | 0/576 (silent 576) | 108/576 (silent 24) | 0/576 (silent 576) |
| 80 | A | XOR | 564/576 (silent 12) | 0/576 (silent 576) | 0/576 (silent 576) | 60/576 (silent 60) | 0/576 (silent 576) |
| 80 | B | AND | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 96/576 (silent 24) | 0/576 (silent 576) |
| 80 | B | OR | 564/576 (silent 12) | 0/576 (silent 576) | 0/576 (silent 576) | 108/576 (silent 24) | 0/576 (silent 576) |
| 80 | B | XOR | 564/576 (silent 12) | 0/576 (silent 576) | 0/576 (silent 576) | 60/576 (silent 60) | 0/576 (silent 576) |
| 160 | A | AND | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 12/576 (silent 0) | 0/576 (silent 576) |
| 160 | A | OR | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 0/576 (silent 0) | 0/576 (silent 576) |
| 160 | A | XOR | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 12/576 (silent 0) | 0/576 (silent 576) |
| 160 | B | AND | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 12/576 (silent 0) | 0/576 (silent 576) |
| 160 | B | OR | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 0/576 (silent 0) | 0/576 (silent 576) |
| 160 | B | XOR | 576/576 (silent 0) | 0/576 (silent 576) | 0/576 (silent 576) | 12/576 (silent 0) | 0/576 (silent 576) |

## Limits and next diagnostic

This run used only original topology and output-only plasticity; it does not resolve the V3 activation-opportunity confound. Secondary AND endpoints are null and must not be relabelled; a distinct activity-normalized topology comparison V4b is still needed. The fixed coincidence features constitute a substantial prior, the external environment supplies scalar reward, and classifies known truth rows. No general learning, autonomous thinking, biological cognition, GPU learning parity, external replication or human review inferred. All data, including controls and failed/partial prior runs, preserved.
