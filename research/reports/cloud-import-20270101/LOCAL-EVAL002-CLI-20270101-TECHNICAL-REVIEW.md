# EVAL-002: Local isolated association generalization rerun (DATA only)

Registered exploratory native protocol `native_association_holdout_v1`, fixed 10 seeds 20001–20010 and all five declared conditions, with 40 balanced novel episodes per condition. In a clean detached worktree at b29020a7bbb47a0debb3812cd59c00a281464194, Windows Python 3.13.14, the original CLI worker completed successfully; no source or active runtime modifications. The earlier failed dashboard manifest remains invalid due to its AI packet limit; the CLI independently records all raw measurements without that UI packet. Global make_plan remained blocked by an unrelated missing adapter; scoped plan used the original validator and exact source/config/preregistration hashes.

50/50 run arms and 2,000 observed evaluations, 400 distinct held-out test stimuli reused identically across five conditions, 12 ticks per episode = 24,000 native test steps, excluding acquisition. All original raw file hashes and all seven copied files verified. True positives 114/200 and false positives 0/200 in learning_on. Controls give no positive responses; 200/400 correct by rejecting everything. No teacher or learning updates during test; engineered disjoint population task, not autonomous Boolean learning.

| Condition | Correct | Accuracy | TPR | FPR |
|---|---:|---:|---:|---:|
| learning_on | 314/400 | 78.5% | 0.57 | 0.00 |
| learning_off | 200/400 | 50.0% | 0.00 | 0.00 |
| sham_replay | 200/400 | 50.0% | 0.00 | 0.00 |
| weight_reset | 200/400 | 50.0% | 0.00 | 0.00 |
| weight_shuffle | 200/400 | 50.0% | 0.00 | 0.00 |

Learning_on improves by 28.5 percentage points against each of four controls, every seed improves. Exact two-sided paired sign flips p=0.001953125, Holm-adjusted p=0.0078125 across four comparisons. Seed-paired bootstrap 2,000 samples (RNG910, interpolated percentiles), 95% CI [0.2000, 0.3700]. Paired seed n=10, not n=2,000. All 50/50 complete metric sets and before/after state digests match the earlier invalid dashboard raw data and each of the two historical completed series byte-verified at gzip/raw receipt level. This is a repeatable, limited positive result, not a new independent discovery; no EVID or human peer review. Raw receipts stored in `research/experiments/EXP-LOCAL-EVAL002-CLI-20270101`. Dashboard packet fix still not installed.
