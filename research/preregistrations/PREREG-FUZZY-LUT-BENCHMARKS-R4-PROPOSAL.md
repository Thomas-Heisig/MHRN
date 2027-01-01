# Fuzzy-LUT architecture: research gaps and benchmark programme R4

**UNLOCKED PROPOSAL — no formal measurements, no EVID.** Additive to A0,
PAN, GEN001-V2, R1 binary LUT and the R2/R3 local references. A novel
combination of components is not evidence that no other benchmark exists
or that its architecture is solved. Search and document prior art before
claiming novelty. A single ablation can establish a conditional contribution
on a named task, not universal necessity.

## Additional research questions and engineering gaps

| ID | Priority | Research question | Comparison and measurement |
|---|---|---|---|
| RQ-FLUT-008 | P0 | What feedback signals make negative credit causally useful? | explicit teacher, environment reward, prediction-error proxy, positive-only, no-feedback, confirmed omission, shuffled reward; signed eligibility and reversal |
| RQ-FLUT-009 | P0 | How far can reward reach across levels and delays? | 1/5/20/50/100/200 logical ticks; matched reward schedule, local eligibility, explicit causal routing, TD/lambda adapter; old A→X reversal to A→Y with unrelated B→Z retained |
| RQ-FLUT-010 | P1 | Which coactivations represent binding rather than background coincidence? | true pair controls, independent frequency-matched distractors, shuffled timing, frequency-only, relevance-weighted, sparse attention; false bind rate, precision/recall, category growth |
| RQ-FLUT-011 | P1 | Does adaptive novelty improve acquisition under controlled memory budgets? | fixed versus resource-adaptive threshold/radius, identical data, no holdout tuning; fragmentation, false merge, retention, capacity |
| RQ-FLUT-012 | P2 | Can inactive prototypes and references be retired without losing observations or leaving invalid pointers? | append-only journal, stable ID tombstones, reference audit, replay, reclamation with reachability and no ID reuse |
| RQ-FLUT-013 | P1 | How do sparse binding/candidate budgets affect cost and quality? | full vs bounded active-set, spatial adjacency, temporal persistence, observed connectivity; candidate counts, memory, wall time, false binding |
| RQ-FLUT-014 | P0 | Does the hybrid architecture beat matched simple and external baselines on a bounded task? | matched capacity, optimization budget, dataset, splits, metric; report uncertainty and negative results |

Missing or unknown feedback is never automatically negative. Lack of
postsynaptic activity alone does not establish a functional error; timing,
expected outcome and attribution matter. Long eligibility windows can cause
misassignment; no generic 20-tick biological constant is presumed.
Reference-only signed feedback, local inhibition and candidate depression
already exist in the R3 draft; native STDP/TD/intrinsic feedback adapters and
actual causal attribution must be verified before an operational claim.

## Stage B0 — component fixtures and invariants (P0)

1. Analog interpolation and guarded extrapolation: fixed-point 1D smooth,
   monotone and discontinuous mappings; evaluate interior and outside-range
   points separately. Baselines binary LUT, exact analog LUT, nearest neighbor,
   weighted-average fuzzy, bounded local slope, abstention. Report coverage,
   MAE conditional and unconditional, false certainty and calibration.
2. Growth and binding: recurring unlabeled families plus rare singletons,
   frequency-matched unrelated patterns, reversed and omitted sequences.
   Flat memory vs unsupervised evolving categories vs frequency/relevance
   hierarchy. ARI/purity computed only by evaluator, not passed into learning.
3. Reversal and delayed credit: explicit positive/negative, absent feedback,
   decay-only, shuffled delay, signed eligible, positive-only. Measure new
   acquisition, old suppression and preservation of unaffected associations.
4. Resource validity: raw-first append, no silent drops, stable references,
   temporal order, checkpoint/replay parity, caps; no DATA from tests.
5. Formal component tests before external variants: Iris/Wine (clustering)
   with labels reserved for evaluation, same preprocessing learned only on
   training. GNG, SOM and Fuzzy ART require their own faithful adapters.
   Analog confidence is not calibrated by definition.

## Stage B1 — SHD external task and ablations (P0)

SHD is a supervised auditory spike classification benchmark with 20 classes
and 700 spike channels. The existing project-side **training-only ingestion**
(8,156 samples, historically verified) is not learned performance. Revalidate
the exact dataset version/digest and train split; preserve official test as
untouched until source/config/readout/metrics and candidate selection freeze.
Use speaker/group-aware internal train/validation where metadata permits,
document any unavailable grouping. Use identical input time binning, window,
normalization, features, training observations and label access, fixed seed
inventory, training budget and disjoint tests across matched arms.

Candidate A/B/C/D/E/F:
- A: complete fuzzy hierarchy, promotion, signed evidence/reward and
  configured inhibition, prerequisites actually implemented.
- B: negative-evidence/opposition and signed-punishment ablation, same positive
  feedback schedule. Distinguish no reward from positive-only.
- C: flat First Area only; capacity matched both by bytes and entries where
  feasible; report tradeoffs.
- D: hierarchy implementation enabled but promotion disabled.
- E: exact binary LUT R1 / exact analog LUT with matched information budget.
- F: lateral inhibition disabled; otherwise A.
Additional comparators: majority, nearest centroid, bounded MLP, independent
standard SNN (snnTorch surrogate-gradient reference or another explicitly
pinned implementation), native SNN with equivalent readout. Separate native
SNN and external supervised readout claims. If a method cannot consume the
same representation or needs a different label budget, declare the difference
and report that as a different comparison. No baseline is considered run yet.

Primary: held-out balanced accuracy with class-wise confusion and ordinary
accuracy; secondary: abstention/coverage, calibration, energy proxy (not
physical energy), raw events, wall clock, peak memory, convergence and
reversal retention. Freeze a minimum useful effect, confidence interval,
paired seeds, correction family and all stopping/invalidity rules before
the first formal outcome. A published leaderboard score is context, not a
matched comparison; do not assert superiority from cross-paper figures.

## Stage B2 — adjacent tasks and transfer

- Sequential/permuted MNIST: task-order retention, backward transfer and
  interference with a genuinely matched continual-learning protocol.
- Few-shot: disjoint class/task train-validation-test; sample efficiency and
  coverage rather than hidden holdout adaptation.
- N-MNIST / DVS Gesture: optional independent neuromorphic modality,
  dataset licensing and ingestion verified before use.
- Novelty/OOD: anomaly detection with time-series or tabular benchmarks
  when appropriate, declared novelty distribution and false alarm/coverage.
- CartPole/Gridworld or sandbox: reward provenance, delayed credit assignment,
  no outcome leakage and actual closed-loop control baselines.
- SCAN/COGS or analogous held-composition task: all primitives observed in
  training; specific ordered compositions absent; first test prediction
  before any consolidation. Compare flat/prototype and symbolic operator
  controls; do not label a provided composition rule as emergent learning.

## Stage B3 — new task only after baseline evidence

Construct a small, auditable task with latent recurring components, analog
noise, rare novel combinations, reversed order, irrelevant coactivations and
delayed signed feedback. Publish task generator/source/splits and exact baseline
code only after rights, frozen run and owner release review. Define falsifiable
failure criteria; a task being easy for a baseline is useful, not grounds for
redesigning after outcomes. This task complements rather than replaces
established benchmarks.

## Primary references (source verification 01.01.2027)

- SHD/SSC project and data specification:
  https://zenkelab.org/resources/spiking-heidelberg-datasets-shd/
- Lake & Baroni, systematic compositional generalization, SCAN:
  https://proceedings.mlr.press/v80/lake18a.html
- UCI Iris dataset:
  https://archive.ics.uci.edu/dataset/53/iris
- snnTorch official surrogate-gradient reference tutorial:
  https://snntorch.readthedocs.io/en/stable/tutorials/tutorial_6.html

These are candidate datasets/method precedents, not independent evidence for
MHRN. Other dataset choices remain proposals until primary manifests,
license, versions, adapters and frozen splits are verified.
