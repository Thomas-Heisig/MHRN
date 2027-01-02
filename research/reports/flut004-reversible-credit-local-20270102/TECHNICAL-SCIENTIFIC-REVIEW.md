# FLUT004 reversible binding: positive fixed-point CPU reference

Thomas-PC, 2 January 2027, independently reconstructed. 504 cells (12 seeds x 7 delays x 6 arms), 124,992 episodes, 237,888 observations. Every episode state, credit, eligible identity, raw episode hash and binding selection exactly matched the independent checker. CPU reference only; not native SNN.

| arm | legal cells | phase 1 exact truth | phase 2 exact partial reversal | phase 3 exact truth (descriptive) |
|---|---:|---:|---:|---:|
| absent_hysteresis | 72 | 0 | 0 | 0 |
| credit_gate | 72 | 72 | 72 | 36 |
| frequency | 72 | 0 | 0 | 0 |
| historical | 72 | 72 | 0 | 0 |
| hysteresis | 72 | 72 | 72 | 72 |
| shuffled_hysteresis | 72 | 0 | 0 | 0 |

## Decision

All 84 primary instances pass (72 in-window exact phase1 and phase2 truth sets, 12 expiry controls). All 72 phase3 prespecified noisy/missing feedback retention tests pass; exact truth also retained in all 72. Historical positive-only count: 72/72 exact initially, 0/72 after partial reversal. Current signed-credit gate: 72/72 phase2 but 36/72 exact phase3, hysteresis 72/72. Control outcomes and raw identity retention preserved.

## Boundaries

The threshold design used 8 phase1 / 12 phase2 observations per pair prospectively, exactly 5 correct, 1 flipped and 2 absent phase3 per pair; not equal-evidence reversal. Logical delays 1..201, no asynchronous hardware/transport. Reversible selection in fixed-point fuzzy CPU memory using supplied signed feedback; not endogenous learning, native synapses, SNN or CUDA. No statistical claim across untested schedules or learning topology. Earlier FLUT003 negative composite remains unchanged; no independent external peer review or EVID.

Freeze: 1e0421978ff66a64a8fd8069440e8667ce0a6103466220f0fa6abbf6ac0d02d2; raw: 0c2f4acf6a7ff131a9753ede652c0ddcc3fe6326e91be06f03c81e9649416e3e; independent raw recount: 95dedcf32fdf111c9a1d0b33daae064ce2e1c8dc2b0e33f6b1341eb1bf54668d.
