# Fuzzy LUT hierarchy R2 - prospective extension

**Status: engineering proposal, not frozen or authorized for a formal run.**
Keep R1 exact binary LUT as comparator. Do not alter A0, PAN or GEN001-V2.

## Owner design

- Analog fixed-point input and output (0..65535), distinct activation,
  confidence and signed credit. Unknown is not output zero.
- First area: retain every accepted observation including zero labels,
  failures, novelty, context and sequence. Raw observation is recorded first;
  the optional exclusive, append-only fsynced JSONL journal writes before
  categorization. Category capacity exhaustion leaves the whole raw episode
  pending, retried in order without duplicate journal entries. Raw capacity
  exhaustion rejects explicitly and requires upstream retention/retry. Durable
  replay/recovery and bounded production storage remain to be verified. No
  silent loss/pruning of original knowledge.
- No predefined prototypes. New unmatched input creates a local category;
  recurrence across distinct episodes promotes a category to higher memory.
  Ordered consecutive coactivations form candidate composite categories
  directly from observations; recurrence promotes these too. These are learned
  pairs in the prototype implementation, not proven arbitrary composition.
- Extrapolation: distinguish distant unsupported input, novelty storage and
  subsequently learned response. Abstain until learned; an unseen combination
  must be evaluated before adaptation and separately after learning.
- Credit: correct positive AND correct negative output support predictions;
  false positive and false negative are negative prediction evidence. Unknown
  is not true negative. Separate feedback reward/punishment is signed, bounded,
  delayed, episode-local and eligibility-decayed; it must not punish unrelated
  silent neurons. Existing native eligibility and reward/STDP code requires
  a matched adapter and comparison; this reference is not native STDP.
- Labels are explicit supervised feedback only; unlabeled observations form
  categories but cannot establish analog targets. Prototype formation is
  unsupervised with respect to targets. The analog output table is the
  empirical target mean, separated from support/opposition/confidence.
  Confidence is not calibrated merely because it has a numeric representation.

## Prospective comparisons

Same training/validation/held-out partitions and seeds across all arms.
Separate acquisition, interpolation, noise, discrimination, extrapolation,
retention and novel composition. Binary R1, analog exact lookup, fuzzy
flat, fuzzy hierarchical, no-negative-evidence, no-promotion, no-composition,
reward-only vs signed feedback, shuffled temporal assignment, and matched
native control. Observe raw storage size, category count, promotion delay,
coverage, analog error, unknown/abstention, calibration, TP/TN/FP/FN,
generalization before any held-out adaptation, sequence specificity, positive
and negative credit locality and reversal retention, memory/runtime.
Use deterministic integer CPU reference first; independent checks include
partition isolation, no unintended updates during recall, capacity handling,
pure novelty, repeated distinct episodes, sequence reversal, pending feedback,
checkpoint/restore and delayed credit. The current prototype uses adjacent
ordered pairs; multi-level recursive composition, structural support for novel
combinations, causal attribution across long chains, archive replay/recovery and
native eligibility integration remain separate engineering/research tasks.

GPU: compare matched fixed-point state and event delivery against CPU, then
measure actual utilization, memory, latency and bandwidth. CUDA block barriers
alone do not assure cross-block synchronization. Cache capacity and floating
point exactness claims from the supplied discussion are not established.
No scientific result, external validation or EVID from unit tests.
