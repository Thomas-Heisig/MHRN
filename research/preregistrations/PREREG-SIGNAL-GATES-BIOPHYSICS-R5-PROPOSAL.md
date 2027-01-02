# R5: Signal gate hierarchy and biophysical extensions — proposal

Status: prospective, not frozen or executed as a research experiment. The
existing PAN CUDA compiler and canonical learning contracts are unchanged.
The new graph reference executes typed operations and records actual signals,
but is not a verified native-runtime or GPU lowering.

## RQ-BIO-001–007
1. Does a bounded astrocyte gain/recovery reference change stability versus an
   equally parameterized disabled control? Existing glia sidecars remain available.
2. Do four independently enabled signed modulator channels improve retention
   versus one matched channel, without introducing unmeasured reward information?
3. Do active dendritic branch models improve generalization versus linear
   branches at matched synapse and state budgets?
4. Which combinations and orderings of STDP, homeostasis and structural
   proposals are stable? Hold trigger policy and exposure fixed per arm.
5. Compare predictive coding, equilibrium propagation and surrogate-gradient
   approaches only after real training adapters exist; derivatives alone are not learning.
6. Population-code size, overlap and noise: generalization and costs compared
   against direct encoding, with train-only selection and held-out seeds.
7. Test actual round-trip interchange of models and parameters using PyNN and
   NeuroML only once adapters exist; current format selectors are proposals.

## RQ-GATE-001–004
1. Does an explicit, typed gate graph preserve CPU reference semantics under
   changes to stage order and delayed edges? Check causal latency and repeatability.
2. Does a five-neuron/nine-synapse scaffold with analog LUT values support
   measured functional learning after real STDP, signed reward and inhibition are
   integrated? Compare frozen, binary, analog interpolation and learning arms;
   never count hand-authored table output as learned behavior.
3. Test CPU/CUDA parity with matched fixed-point semantics, exact state hashes,
   explicit tick barriers and delayed edge deliveries. Block-local synchronization
   is not a grid barrier; floating exponential math does not imply bit-exact equality.
4. Measure throughput, memory (including metadata, alignment and delay buffers),
   calibration and accuracy across cluster counts. The supplied 110-gate / 194-byte
   estimate is an engineering hypothesis, not a measured resource budget.

Current sample graph contains causal delayed transfer, signed weight products,
thresholded channel bits and analog table readout. Magnitudes are visible but
the current binary-index path uses their signs, not full analog synaptic input.
No implicit learning, confidence updates, credit or CUDA execution is claimed.
Add these through explicit stateful gate IR and validate separately.

Benchmarks: compare R4 preregistration. The UI lists runtime-supported and
unresolved components separately; config source hash binds each gate trace.

## Executable adaptive gate reference (additional implementation)

The optional second sample lowers pair trace-based STDP, signed eligibility,
reward-gated weight proposals and clamped delayed weight writeback entirely
into typed CPU operations, including true continuous LUT indexing and linear
interpolation of an explicit 16-value table. This is a mechanistic reference,
not proof that any task is learned. No CUDA lowering or task experiment yet.
