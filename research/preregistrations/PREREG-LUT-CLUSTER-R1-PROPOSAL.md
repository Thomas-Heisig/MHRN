# LUT / Cluster tick-synchronization R1 - unlocked proposal

**Status: prospective, not frozen or authorized; no operational result.**
Separate experimental project branch, not the existing A0/PAN frozen run.
Primary question: can bounded lookup-based adaptation retain associations and
generalize to genuinely unseen input patterns, and can a later equivalent CUDA
scheduler preserve exact logical-tick semantics at lower measured cost?

## Corrected premises

The supplied critique suggests cluster partitioning, persistent GPU kernels,
integer confidence, lookup compression and tiered storage. These are hypotheses.
A single kernel launch every 1 ms at 5-10 microseconds costs **5-10 ms** per
simulated second, not 5-10 s. Extra launches, synchronization and transfers
must be measured on the actual RTX 3060, not inferred from neuron count or
A100 bandwidth. An ordinary CUDA block barrier synchronizes only its block.
A one- or two-tick delay does not itself establish cross-block readiness or
memory ordering. Compare CUDA Graphs and a conservative multi-kernel baseline;
only test persistent cooperative grid synchronization when device support,
residency, occupancy, deadlock avoidance and queue capacity are verified.
No 90% utilization, million-neuron throughput, biological equivalence or
generalization is established.

Primary documentation:
- https://docs.nvidia.com/cuda/cuda-programming-guide/04-special-topics/cooperative-groups.html
- https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/cpp-language-extensions.html
- https://developer.nvidia.com/blog/cuda-graphs/

## Phase L0 - reference and invariants

The experimental CPU reference implements 4-8 input bits, compact fixed input
projection, byte confidence with saturating arithmetic, explicit binary teacher
updates, optional decay toward neutral, and integer spike output. Output is
read before any update. It is not native STDP or autonomous learning.
Delayed-edge semantics: events produced at t become visible at t+1 or t+2.
All neurons read the same tick input snapshot before output dispatch; canonical
state and pending queues are hashed. Compare forward, reverse and permuted
iteration, checkpoint/restore once implemented, repeated exact seed runs and
overflow/error handling. A separate GPU implementation must match outputs and
full-state digests before its performance is interpreted.

## Phase L1 - learned association versus generalization

Use synthetic tasks with a two-bit XOR signal and nuisance bits in 4- and
8-bit patterns; later include AND, OR, parity and distribution shift. For
each integer seed 2027010101 through 2027010120 (inclusive), use disjoint
balanced 50/25/25 percent train/validation/holdout
sets and freeze exact partitions and task definitions. Freeze a train-only
selection strategy; never use holdout labels for projection, thresholds,
compression, tuning or stopping.

Arms:
1. exact full LUT; local teacher active;
2. same full LUT, learning off;
3. same full LUT, teacher labels shuffled within training partition;
4. fixed random 2-bit projection with identical capacity;
5. fixed true-feature projection, labelled oracle/positive control, not learned;
6. projection selected using training/internal validation only; selection
   algorithm: evaluate every unordered two-bit projection on validation, choose highest balanced accuracy with lexicographic ties; 5 epochs in every CPU arm;
7. majority baseline; matched weight-based SNN comparator with identical
   inputs, teacher information and test partition (adapter pending).

Record seen-pattern accuracy separately from disjoint holdout balanced accuracy,
confusion matrix, spike rates, collisions, occupancy, changed entries, and
memory. The exact LUT may memorize seen patterns while failing unseen patterns;
success on the oracle arm only proves that the known projection preserves
information. Compare learning-on against learning-off, shuffled and majority;
compare train-only projection against matched random projection and exact LUT.
Define minimum useful effect, uncertainty and multiplicity correction before
freezing. Repeat retention and reversal tasks with and without explicit decay;
measure interference rather than claiming forgetting solved. Teacher-free
reward/eligibility and timing-dependent STDP/credit assignment are subsequent
separate experimental arms, not relabelled teacher updates.

## Phase L2 - CPU/GPU engineering performance

Use identical edge graph, exact delays, neuron state, event ordering, input
sequence, tick count and seeds for CPU scalar reference, CPU clustered,
GPU conservative launches, GPU Graph and conditional cooperative persistent kernel.
Test cluster sizes 32, 128, 512 and 1024; intra/inter links 0, 1, 5 and 20%;
cross-cluster delays 1 and 2; 1, 8 and 20 independent networks; 1k, 5k, 50k,
100k neurons, escalating toward 1M only after successful smaller tiers,
memory and runtime guards. Measure wall-clock tick rate, compute/launch/
transfer/barrier time, memory, utilization, event loss/duplicates, exact
CPU/GPU digest and variance. Record physical dt separately from computation
throughput. GPU tests are blocked until parity and verified hardware safe
launch preconditions exist. SSD tiering is separate and must measure actual
misses, fetched bytes, latency, degradation and overflow; never silently
approximate the model.

## Governance

Do not change source or protocols of already approved A0/PAN/GEN runs. First
review CPU engineering invariants; implement missing majority and weight-based baselines,
baseline and adapter; then freeze configuration, seeds, partitions, sources,
controls and tolerances and obtain exact one-use formal-run authorization.
Store all raw failures, negative outcomes and review separately. Do not
promote DATA to EVID without the existing review process.

### Proposed first formal CPU comparison (L1a)

Twenty exact seeds x two widths x seven arms (six LUT arms plus majority) =
280 observations, all paired by seed and width. A matched weight-based SNN
is L1b, blocked until its adapter is available. For L1a, report each width
separately. Primary contrast: validation-selected projection minus exact LUT
and random 2-bit projection on held-out balanced accuracy, plus comparison
against majority and shuffled-label control. Candidate minimum useful
improvement +0.10 balanced-accuracy points and Holm correction over eight
primary comparisons (four per width); paired sign-flip permutation test
with exhaustive signs if feasible, otherwise a fixed preregistered seed and
iteration count. Report paired effect sizes and confidence intervals as well.
Predefine invalid/incomplete runs and retain their raw artifacts; no selective
reruns or promotion. Oracle positive and learning-off negative are adequacy
checks, not a basis for a claim of learned generalization. Native weight-based
comparator, temporal learning and CUDA remain separate subsequent arms.

The byte tables are packed; Python timestamp lists and interpreter overhead
are not packed. The proposal's 97/1537-byte estimates are not measurements of
this reference implementation. Bit-exact results require measured parity,
not merely integer operations. No performance number or learning claim has
been produced by the engineering unit tests.
