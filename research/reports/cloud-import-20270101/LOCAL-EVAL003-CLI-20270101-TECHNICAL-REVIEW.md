# EVAL-003: Local isolated reference rerun (DATA only)

The native registered exploratory protocol `brian2_single_neuron_v1` (RQ-EVAL-003) ran on Thomas-PC in a clean detached worktree at b29020a7bbb47a0debb3812cd59c00a281464194, Windows Python 3.13.14, Brian2 2.10.1 numpy backend. The implemented original CLI worker ran in a fresh main-thread process, not the dashboard background thread. The full campaign planner failed before any experiment because unrelated `run_sustained_stability_v2` is missing; a single-protocol plan was explicitly frozen using the unmodified registry validator, fixed seeds 20001–20003, exact config and source hashes. No newly formal experiment, no source changes or installation. Original failed dashboard attempt retained.

All 3/3 expected runs completed, five cells x 1000 ticks x three seeds = 15,000 native single-neuron updates. The worker and supervisor completed successfully; minimum free physical RAM 4.76 GiB. Raw and compressed receipts verified; all source files matched before/after. The exact raw execution output was copied and hash-checked into `research/experiments/EXP-LOCAL-EVAL003-CLI-20270101` with its manifest, plan, receipt, raw data, worker log and process receipt.

| Seed | Max abs v error | Max abs u error | Native spikes | Brian2 spikes | Conformant |
|---|---:|---:|---:|---:|---|
| 20001 | 99.581067698951 | 13.995956927876 | 131 | 130 | No |
| 20002 | 99.581067698951 | 13.995956927876 | 130 | 129 | No |
| 20003 | 99.581067698951 | 13.995956927876 | 134 | 133 | No |

Independent recalculation from every raw voltage/recovery array and spike list confirms all values. Both historical runs (EXP-EMP-20260910/027 and EXP-EMP-20260913-A3/068) have verified gzip SHA-256 receipts; all 3/3 matching seed metric sets are numerically identical excluding timing, including full traces, input and before/after digests. The observed error is therefore reproduced, not solved. It does not demonstrate framework equivalence, intelligent learning, or an external replication. No human review, EVID, or automatic acceptance; the dashboard background-thread bug remains open. Next isolate one-neuron state/update/threshold/reset divergence against the agreed matched split-Euler reference and retain this negative finding.
