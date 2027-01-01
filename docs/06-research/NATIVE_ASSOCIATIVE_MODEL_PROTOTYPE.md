# Native associative model prototype

**Status:** optional engineering candidate, not scientific EVID, not a released
or independently replicated model. This module does not activate or change the
dashboard/core runtime.

## Implemented functional blocks

| Block | Actual mechanism |
|---|---|
| Input coding | Sparse, bounded unique binary indices in [0,191] |
| Native network | 192 input neurons, four spiking outputs, 768 bounded input-to-output edges; initial weight 0.05, delay one tick |
| Teaching | Native input current 100 at tick zero, selected teacher output current 100 at tick five, six native ticks; attached `LearningEngine`, reward 1 after the episode |
| Weight carry | Native weights carried into a fresh dynamical state; source/config/checksum-bound episode checkpoint |
| Probe | Same input pulse and six native ticks, no teacher, no reward, no learning engine |
| Decision | Exactly one observed output index gives a class via the declared fixed class permutation. Zero or multiple distinct output indices abstain. No external classifier, forced winner, or argmax |
| Diagnostics | Actual native reward updates, changed-weight count, weight hashes, trace per probe tick, and observed abstention status |
| Controls | Learning-off and sham (reset traces before reward) preserve weights; no claim that these fixtures constitute scientific controls by themselves |

The model is deliberately **episode-boundary state** only. The underlying core
supports richer checkpoints elsewhere, but here no live voltage, queue, RNG,
or eligibility continuation is being claimed.

## Local use

Source checkout with the repository's verified Python environment; no additional
installation by this prototype. Use new paths, not existing campaign files.

```text
python -m scripts.associative_model new --output local-initial.json
python -m scripts.associative_model train --model local-initial.json --input-indices 0,1,2,3 --teacher-class 2 --output local-taught.json
python -m scripts.associative_model inspect --model local-taught.json
python -m scripts.associative_model predict --model local-taught.json --input-indices 0,1,2
```

These example input lists illustrate the caller interface, not a trained model's
performance. Use the actual 48-index training and 36-index partial cue
conditions of the existing V84 design for any explicitly authorised scientific
comparison; do not treat UI examples or unit tests as scientific measurements.

Checkpoints refuse overwrite; the canonical payload and weight checksums are
verified on load, as are the current source fingerprint and fixed configuration.
Checksums detect corruption, not authenticity. A changed source checkout is not
silently treated as compatible.

The operator's schema-version-1 exported V84 weight artifact can be imported with
`import-v84 --artifact MODEL --artifact-sha256 EXPECTED --source-lock LOCK
--output CHECKPOINT`. The expected artifact digest must come from the already
verified local receipt, not the file itself. Source-lock JSON must be a mapping
of relative source paths to SHA-256 digests; its canonical digest, required
native component coverage, and each actual file are verified. Model constants,
class mapping, weights, overlap and training patterns must conform to the fixed
V84 version. Training patterns are only provenance checks, not a decoder.
This is strict by design: if Developing source differs from the frozen V84
source, import refuses; retain the operator's standalone frozen-source runner.
A future compatibility review must compare source/runtime and actual trace
parity before releasing a migration. No real operator weights ship in this
candidate.

## Scientific boundaries and next prospective work

- V82b/V84 investigated supervised associational retrieval. With 25% shared
  inputs V84 had successful unseen partial cue retrieval on its specified
  patterns; with 50% overlap output multiplicity prevented exclusive recall.
  The prior test vectors remain distinct. This is not yet a generalisation,
  autonomous gating, 5D advantage, biological, or CUDA-equivalence claim.
- **No native inhibitory competition currently exists here.** The current
  Synapse primitive uses nonnegative weights and Network.step queues raw
  positive amplitudes. An inhibitory/FAST_SPIKING label is not proof of signed
  delivery. The optional competition interface rejects unsupported modes.
  Do not hide co-spiking with argmax or synthetic output selection.
- Prepare an opt-in signed-transmission/competition semantics contract; tests
  must prove negative postsynaptic current, stable sign/edge identity,
  deterministic event order, exact checkpoint restore, and unchanged default
  excitatory behavior. Compare inhibition/competition against update-specificity
  and homeostasis under equal graph, spike, training, and evaluation budgets.
  Use predeclared pulse/threshold settings, disjoint development and evaluation
  seeds, equal overlap masks, original matched controls (off/sham/initial/
  permuted), and transparent simple template comparator. Measure native unique
  correct, silent, multi-output and wrong outcomes separately, not after
  discarding failed/ambiguous trials.
- A later label-blind reward-only AND/OR and then XOR experiment needs a new,
  independently reviewed prospective protocol with fixed train/test split,
  equal budget controls, and a native commitment before learning feedback.
  No teacher on inference and no correct-class decoder during learning. Do not
  revise existing frozen protocols or reinterpret old results.
- Real learning/statistical runs and independent review remain separate tasks;
  this change adds engineering functionality and bounded fixture tests only.
