# Fuzzy LUT hierarchy R3 - central configuration and research programme

**Prospective engineering extension, not a frozen experiment.** All old
binary and fuzzy versions remain comparison baselines. Do not alter A0/PAN.

The central contract `src/playground/fuzzy_lut_config.py` and example
`configs/examples/fuzzy_lut_hierarchy.json` govern the experimental memory
model. Unknown names, invalid types, unsupported algorithms, and impossible
limits fail closed. An exact configuration and SHA-256 are required for
future experimental manifests. This is the experimental configuration
boundary, not yet a replacement for the existing MHRN global loader/dashboard.

## Research questions (proposed IDs, no claims or EVID)

| ID | Question | Controls / outcome |
|---|---|---|
| RQ-FLUT-001 | Does analog graded recall improve interpolation and calibrated abstention over binary and exact analog tables? | matched teacher, same holdout; MAE, coverage, calibration and false activation |
| RQ-FLUT-002 | How do novelty threshold, distance, center update and radius adaptation affect stability/plasticity? | centroid vs EMA, Manhattan/Chebyshev/RMS, fixed adaptive radius; category count, interference, retention |
| RQ-FLUT-003 | Can raw-first recurrence-based promotion produce reusable higher representations without copying raw vectors? | promotion off, fixed categories, thresholds; unique IDs, references, storage bytes and recurrence |
| RQ-FLUT-004 | Can simultaneous coactivation and ordered temporal composition emerge without preset features and generalize to held-out combinations? | coactivation/sequence off, shuffled timing, reordered sequences; held-out prediction prior to adaptation and after acquisition separately |
| RQ-FLUT-005 | Can explicitly negative credit, true-negative evidence, local inhibition and anti-Hebbian feedback improve boundaries without suppressing valid learning? | positive-only, signed, inhibition disabled, confirmed omission vs unknown, time-shuffled rewards; TP/TN/FP/FN, credit locality, reversal and forgetting |
| RQ-FLUT-006 | Can far-out-of-support inputs be acquired through First Area without treating novelty storage as successful extrapolation? | zero/unknown outputs, no update at holdout; novelty rate, recovery, transfer, storage pressure |
| RQ-FLUT-007 | Can config-selected strategies retain parity under repeated CPU/CUDA runs, checkpoint/replay and resource escalation? | matched integer semantics, timing and queues; exact digest, lost events, memory, latency/utilization |

## Approach inventory

Centroid and EMA online growth are implemented reference strategies, not exact
GNG, SOM or Fuzzy ART algorithms. Full GNG neighbor updates, SOM topology,
Fuzzy ART complement coding/resonance, native reward-STDP and native CUDA
require dedicated validated adapters before selection. No unsupported choice
silently maps to a different implemented algorithm. Analog fixed-point scale
is versioned, not a freely interchangeable floating-point representation.

Higher memory uses reference IDs. Simultaneous combinations and temporal
sequences are distinct, and the respective thresholds and capacity are
configurable. The number of combinations may grow quadratically or worse;
index references reduce duplicate payload storage but do not establish linear
overall memory scaling. The raw journal and timestamps also count in memory
and disk budgets.

Absence of reward is not failure unless an explicit expected feedback window
has closed and the protocol marks failure. Anti-Hebbian and lateral inhibition
are separate configurable ablations, not automatic depression of every
nonwinning or inactive cell. Positive feedback and negative feedback must
both be attributable to an eligible episode. Negative evidence, reward,
inhibition and correct negative output are conceptually distinct.

Future formal execution: freeze exact configs, seeds, splits, resource bounds,
metrics and statistical contrasts first. Run only on owner-PC with the agreed
authorization. No asserted GEN001-V2 improvement, cache fit or CUDA speedup.

## Config discovery and candidate profiles

The local CLI `python -m src.playground.fuzzy_lut_config --schema` emits the
complete machine-readable contract; `--validate configs/examples/fuzzy_lut_hierarchy.json`
resolves effective values, inactive fields and the canonical settings hash;
`--presets` on the same JSON previews distinct comparison configurations.
No CLI action starts a run. Reuse this schema in the MHRN editor and actual
runner/manifest rather than creating duplicate config definitions.
The R1 configuration and behavior are unaffected.

Extrapolation is a separate readout: a nonnegative normalized weighted
average cannot exceed the observed output range. The default abstains when
unsupported; a separately selected bounded 1D local-slope candidate may
predict beyond the observed values, only within a frozen distance and slope
bound. Unknown remains distinct from zero and extrapolated is flagged with
no inferred confidence. Measure interpolation, out-of-range points, and
discontinuous/reversal cases separately. A learned composition must be judged
on its **first** held-out prediction before any observation/update. Recurrence
after adaptation is a separate endpoint, not proof of initial generalization.
