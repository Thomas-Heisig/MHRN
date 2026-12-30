# MHRN Current TODO

**Canonical active TODO for `develop`; `main` is release-only**
**Baseline:** `mhrn-core 0.6.0a9`
**Status review:** 2026-12-29
**Alpha.8 release-blocking backlog:** **0** (historical release baseline)

Status markers distinguish implementation work from scientific conclusions:

- `[x]` means the scoped engineering, implementation or preparation milestone
  is complete; it does not imply DATA, EVID or scientific promotion.
- `[ ]` means work or a separate authorization/review gate remains open.
- “Passed” means the named engineering acceptance passed for its declared
  bounded scope. Broader workload, hardware or scientific claims remain open.

Fully completed groups are retained in the
[historical completion archive](../07-changelog/2026-12-29_TODO_COMPLETED.md);
mixed groups below retain their completed milestones for context. Archiving
does not complete follow-on research, human review or production gates.

## Current actionable engineering priorities

The next work is bounded by separate freeze, authorization and review gates:

1. Complete the remaining simulator workloads and a restricted reference
   adapter without claiming cross-framework scientific parity.
2. Finish the canonical ExecutionBackend/learning/checkpoint state family
   before broader CUDA-1.6 or PAN-GPU promotion.
3. Resolve the remaining scientific and external-review gates before any
   DATA-to-EVID or replication-credit promotion.

## Next feasible engineering step

- [x] Prepare the early benchmark/reference suite with frozen workload
  manifests and explicit Brian 2 unit, integrator, delay and RNG mappings.
  Start with bounded workload and adapter design and tests; research execution
  remains subject to its own preregistration and authorization. This is a
  prerequisite in the [simulator capability order](MHRN_SIMULATOR_CAPABILITY_GAPS.md),
  rather than a claim that the full CUDA/PAN integration is complete.
  - [x] Add locked single-neuron and fixed-delay engineering fixtures reusing
    the existing Brian 2 calibration paths, with fail-closed D1/D2 checks:
    [fixture scope](../../research/verification/simulator_benchmarks/README.md).
    This is not a native Brian 2 `Synapses` adapter or a scientific freeze.
  - [x] Bind a five-workload engineering preparation manifest to the Stage-1
    fixture and verify existing adapter output shapes.
  - [x] Run the bounded recurrent and plasticity-off specifications through
    an explicit manifest-validated native engineering executor. These are not
    matched cross-framework comparisons or scientific DATA.
  - [x] Add a matched-seed, learning-on engineering workload and verify its
    topology and learning updates against the existing learning-off control.
    This deterministic pair is not an independent sample or scientific DATA.
  - [ ] Add the remaining recurrent/plastic/sparse workloads, an appropriate
    restricted adapter and separately measured build, initialization,
    simulation and memory phases before calling the full suite complete.

## Remaining gates from completed preparation groups

- [ ] Register the canonical RQ/H for memory compression, obtain scientific
  review, bind the required clean freeze and separately authorize execution:
  [R1 protocol](../../research/preregistrations/PREREG-MEM-COMPRESSION-R1.md).
  - [x] Register `RQ-MEM-COMP-001 / H-MEM-COMP-001-A` as the canonical
    review-ready R1 binding.
- [ ] Complete the 5D ablation executable runner and preflight, freeze the
  executable package and obtain execution authorization:
  [R2 design](../../research/preregistrations/PREREG-5D-MATCHED-R2.md).
  - [x] Add a dedicated fail-closed R2 runner and synthetic six-arm preflight.
- [ ] Obtain scientific review of the exploratory H-EMB-001-B V4 results and
  make any EVID decision separately:
  [report](../../research/experiments/EXP-EMB001B-UNSEEN-V4-20261024/report.md).
- [ ] Obtain genuine independent external assessment of the prior-art review:
  [review](../../research/reviews/PRIOR_ART_REVIEW_20261024.md).
  - [x] Complete the source-based assessment and record the external-review
    handoff with independence explicitly not established.
- [ ] Before enabling online external-review collection, resolve storage,
  backup/restore, custom-domain DNS/TLS if used, study-specific legal/ethics
  and independent administration/review requirements. Collection remains
  disabled: [deployment readiness](../../research/external_review/deployment_readiness.json).
  - [x] Keep collection hard-disabled and document every production gate in
    machine-readable readiness and administration records.

## 2026-09-13 Stage 2 / Stage 3 development boundary

- [x] Close the scoped Stage-2 recurrent-SNN engineering contract with long-run,
  deterministic replay and restore verification.
- [x] Add a Stage-3 contract joining STDP, three-factor learning, homeostasis,
  structural plasticity and checkpointed adaptive state.
- [x] Add deterministic learning-on/off/sham controls and a generated
  verification artifact without automatic EVID promotion.
- [x] Close the R2 productive-learning evidence package with preregistered
  independent-seed execution, real held-out/validation episodes and a recorded
  Human Review gate. The 16-seed SNN005 holdout run and 20-seed GEN-001 runner
  contract are separate evidence states: neither automatically promotes EVID:
  [R2 closure contract](../../research/r2_productive_learning_closure.json).
- Historical audit 2026-10-04: `PREREG-GEN-001` is frozen/confirmatory and requires at
least 20 independent seeds, but `run_generalization` reports zero executed
validation and holdout episodes; declared partition counts are not executed
evaluation. Existing `EXP-STDP-0002` is a dirty, exploratory three-seed run
for `RQ-STDP-001`, not a substitute for `RQ-GEN-001`, and has no human review
or review request. Do not launch/promote this path until holdout execution is
protocol-faithful and auditable; human review remains a separate required gate.
The later [R2 closure contract](../../research/r2_productive_learning_closure.json)
records runner changes separately; the historical audit is not a current run.
- [x] Complete the separate plastic-network benchmark package and lower-bound
  Stage-3 stability/throughput point. The 10k-neuron/100k-synapse 100-epoch
  run, preflight, real LearningEngine hooks, snapshots and provenance are
  implemented and archived. The 100k-neuron/10M-synapse upper point remains
  intentionally blocked on a memory-appropriate host:
  [host authorization contract](../../research/stage3_upper_scale_host_authorization.json).
- Audit 2026-10-04 preserved: 100k-neuron/10M-synapse estimates
  20,889,600,000 bytes (about 19.45 GiB), above the 2 GiB default budget.
  The upper point cannot override preflight and requires an authorized
  host-specific execution record. This host state is not evidence of a failed
  benchmark or a failed mechanism.
- [x] Add a separate deterministic plastic-network benchmark with a preflight
memory estimate, real LearningEngine hooks, reward updates, weight-bound
snapshots, throughput and workload/hardware provenance.
- [x] Execute the 10k-neuron/100k-synapse lower bound (100 epochs) and
100k-neuron/1M-synapse point (20 epochs); both remained finite and within
configured weight bounds. The lower-bound run reached the minimum weight on
100% of synapses by epoch 100, an explicit saturation finding.
- [x] Add asymmetric-STDP, symmetric-STDP and learning-off profiles plus
deterministic heterogeneous cohorts; distinguish numeric bounds, active
weights, ongoing spikes and workload-dependent weight diversity.
- [x] Re-run matched 10k/100k profiles for 100 epochs. Asymmetric STDP ended
with 56.25% at the lower bound and 43.75% active; symmetric STDP ended with
43.75% at the lower bound and 18.75% at the upper bound; learning-off kept
all weights at 0.05. The earlier uniform-input run's all-zero result is kept
as a separate symmetry/saturation diagnostic, not generalized to all inputs.
- Audit: `a_minus > a_plus` is consistent with the 12.5-point increase in
lower-bound occupancy versus symmetric STDP, but symmetric STDP also saturates
18.75% of weights at the upper bound. The current profile does not isolate a
sole cause or identify a universally stable parameterization.
- [x] Re-run heterogeneous asymmetric STDP at 100k/1M for 20 epochs; all
weights remained finite/in bounds, 50% were active, and the estimated visit
rate was about 195k/s. These remain single-seed engineering observations.
- [x] Make functional stability fail when no active synapses remain, even if
numeric bound checks pass; report variance and saturation separately.
- [x] Re-run the uniform asymmetric 10k/100k profile with the V2 functional
gate: all weights reach zero, so `numeric_stability_passed=true` but
`functional_activity_passed=false` and
`stability_invariants_passed=false`. The old collapse is now directly
reproduced and correctly rejected as functional stability.
- [x] Make `seed` permute target-node order reproducibly and bind each receipt
to both benchmark-source SHA-256 and topology SHA-256.
- [x] Run a three-seed (42, 43, 44), three-mode, 20-epoch engineering sweep at
10k/100k. Every run passed functional checks; asymmetric active fraction was
50%, symmetric 62.5%, and learning-off 100%. This is seed/topology sensitivity,
not biological replication or inferential evidence.
- [x] Add verified literature and explicit framework-comparability limits in
[Related Work](../../research/RELATED_WORK.md) and the Stage-3 contract.
- [ ] Execute the 100k-neuron/10M-synapse upper point on a memory-appropriate
host. Its preflight estimate is about 19.45 GiB; it was not attempted on this
machine. These deterministic engineering profiles do not establish general
stability or scientific evidence.
  Current host gate: 31.16 GiB total and 4.18 GiB available, so authorization
  remains `NOT_AUTHORIZED`; the benchmark and dashboard expose this as blocked.
  Treat these numbers as the recorded host snapshot, not as a live assertion
  for any other machine or later session.

## Future work is roadmap work, not an open release blocker

The following programmes remain intentionally **future research/engineering**, and are therefore maintained in [ROADMAP.md](ROADMAP.md) rather than as release-blocking TODO checkboxes:

- v0.7 knowledge/learning experiments, interference, retention, transfer and retrieval;
- v0.8 Embodiment / Neural Symbiosis / MSBA validation and governed peripheral adapters;
- v0.9 controlled memory, world model and operational self-model experiments;
- v1.0 stable reproducible research-platform APIs and artifact schemas;
- v1.1 independent replication, cross-hardware reproducibility and control families;
- v1.2 governed adaptive allocation, structural growth, peripheral plasticity, rollback and failure recovery;
- productive N-D core/storage migration beyond the current persisted 5D core;
- additional preregistered projection sweeps, large-scale dimensionality ablations and energy calibration;
- confirmatory follow-ups for exploratory or dirty historical runs;
- additional independent reviews before any future EVID promotion;
- branch-reference deletion when repository tooling exposes a supported delete-ref action.

These items are **not marked completed here**. Their implementation, controls, preregistration, replication and evidence requirements remain governed by the roadmap and research registry.

## Definition of done for future scientific milestones

A scientific milestone is complete only when all applicable requirements are satisfied:

- protocol is frozen/preregistered;
- implementation and controls are tested;
- runs are reproducible from manifests;
- data partitions and AI/peripheral-network treatments are explicit;
- runtime errors and provenance checks pass;
- source cleanliness requirements pass for promotion-eligible runs;
- mandatory human scientific review is recorded in the required schema;
- evidence artifacts are accepted by the evidence gate before RQ/H promotion;
- documentation distinguishes positive, negative and inconclusive outcomes;
- dashboard visualization, review completion or pipeline reachability is never substituted for empirical evidence.

## Current status

**Alpha.8:** source freeze and release record are published; this does not
verify the current working tree or a future release.
**Non-blocking integration:** the deterministic simulated cognition bundle is
covered by its scoped closure; physical/hybrid and remaining PAN, Neural-I/O
and execution-provenance continuation remain open.
**Scientific roadmap:** active; engineering completion does not imply EVID.

## Empirical evaluation, 2026-09-10

- [x] Execute the available protocol campaign with immutable raw observations, failures and source receipts.
- [x] Add real graph geometry ablations, frozen native association tests, Brian2 conformance and active scaling with explicit amendment.
- [x] Publish manuscript 1.4 and data-bound uncertainty analysis without automatic EVID promotion.
- [x] Diagnose Brian2 numerical divergence using separately frozen
  integrator/reset/synapse/topology interventions. Single-neuron conformance,
  R2 pre-freeze parity and R1 abort/R2 partial-replication boundaries are
  source-bound; Human Review and independent external replication remain open:
  [Brian2 divergence diagnosis](../../research/brian2_divergence_diagnosis.json).
- [x] Register operational contracts for the remaining registered RQs:
  directly instrumentable questions resolve to dedicated runners;
  non-instrumented or non-causal questions resolve to explicit
  `boundary_audit` contracts with `direct_test_of_hypothesis=false`.
- [x] Replace boundary-audit contracts where validated native causal
  instruments exist and preserve bounded blocks elsewhere. Six Connectome/
  Embodiment screens are native exploratory instruments with matched controls;
  six protected designs remain blocked until adapter/reference requirements
  are met. No boundary audit or exploratory screen is promoted to EVID:
  [Causal instrument boundary status](../../research/causal_instrument_boundary_status.json).
- [ ] Obtain independent replication, human EVID review and required external
  ethics decisions. Existing internal reviews and EVID records remain scoped
  project evidence; genuine external gates are documented as incomplete:
  [External evidence gate](../../research/external_evidence_gate.json).
- [x] Add a bounded NEST/Lava task-matched benchmark contract with matched
  topology/weight/delay/input/dt/holdout controls, framework dependency detection
  and long-horizon metrics. Execution remains blocked until both native adapters
  are installed and preregistered; no framework result is scientific EVID:
  [External SNN benchmark](../../scripts/benchmark_external_snn_frameworks.py).

## Stage-1 reference replication R2

- [x] Preserve R1 freeze and pre-DATA abort provenance.
- [x] Create corrected `PREREG-S1-TOPO-REFERENCE-R2`.
- [x] Make canonical coordinate-to-label ordering executable.
- [x] Add exact topology/edge mapping parity as a mandatory pre-freeze gate.
- [x] Keep runner blind to MHRN effects and verifier separate.
- [x] Define explicit execution-authorization criteria.
- [x] Freeze R2 only after every automated pre-freeze gate is green. Exact freeze source: `e5d2fe71`.
- [x] Record the user execution instruction separately after freeze and before Reference DATA, binding source and runner; no scientific Human Review is implied.
- [x] Execute and analyze all 120 R2 reference runs: `PARTIAL_REPLICATION` at DATA-analysis level; five primary criteria and five secondary directions pass. See [report](../../research/experiments/EXP-S1-TOPO-REFERENCE-R2-20261024/report.md).
- [ ] Complete the separate scientific Human Review of R2 before EVID or replication-credit changes.

## 2026-09-28 CUDA/PAN canonicalization and simulator capability gaps

Canonical research registration:

- [x] Register dedicated CUDA/PAN/Gate/interop research-question fragment without creating EVID.
- [x] Register untested hypotheses for determinism, backend parity, scaling, Gate-IR, PAN semantics/GPU, structural barriers, closed-loop parity and simulator interoperability.
- [x] Register current Brian 2/Brian2CUDA/Brian2GeNN/Brian2Lava and GPU structural-plasticity comparison sources with explicit limitations.
- [x] Document that existing Playground/RTX 3060 results remain engineering verification and are not retroactively promoted to DATA/EVID.

Mandatory canonicalization:

- [ ] Introduce a canonical `ExecutionBackend` boundary; RuntimeController decides when to run, backend decides how state advances. An optional backend path exists, but native execution does not yet implement the complete backend contract, and external backend/network state and homeostasis are not integrated. (`src/runtime/backend.py`, `src/controller/runtime.py`, `tests/test_execution_backend_contract.py`)
  - [x] Route native tick advancement through a transitional execution boundary while preserving native results, attached hooks and homeostasis, batch behavior, and network replacement on restore. This boundary is not yet an `ExecutionBackend` and has no backend snapshot/restore.
- [ ] Freeze one canonical neuron/synapse state and identity contract consumed by CPU and CUDA.
  - [x] Add an optional versioned fixed-topology neuron/edge ID mapping to the bounded CPU/CUDA replay backends, including parallel-edge labels and logical spike IDs. Dynamic identity, productive CPU integration and pending-event continuation remain open.
- [ ] Freeze one canonical Learning/Synapse contract for STDP, STP, eligibility, reward timing, update ordering, delayed emission, decay and clamping.
  - [x] Add an optional version identifier and fail-closed learning configuration validation to the existing bounded CPU/CUDA replay reference. This does not align the productive CPU `LearningEngine` or freeze the canonical learning contract.
- [ ] Move D1/D2/D3, fail-closed numeric checks, execution fingerprint and replay contracts out of Playground-specific ownership.
  - [x] Harden canonical D1/D2 backend comparisons against missing events, incomplete or nonconsecutive runs, and empty per-tick state metrics; retain support for valid continuation and matched changing shapes.
- [ ] Bind CUDA execution to canonical RuntimeCheckpoint/RuntimeBundle/StructuralJournal storage rather than Playground session persistence.
  - [x] Add provenance-checked bounded CPU/CUDA replay checkpoint capture and restore for RuntimeBundle V5, including a physical CUDA delayed-plasticity continuation test. Runtime/network state agreement, resident state and journal binding remain open.
- [ ] Canonicalize BoundaryFrame/codec/gateway contracts for backend-neutral Neural I/O.
  - [x] Add a bounded backend-neutral BoundaryFrame/codec session for live CPU/CUDA replay, with logical-to-dense neuron mapping and actual spike readout. Full Playground gateway lifecycle and native-network integration remain open.
  - [x] Allow synchronous bounded Neural-I/O ticks through the attached RuntimeController, retaining controller hooks and telemetry and checking backend identity and tick.
  - [x] Persist a single bounded session's output counts and cursor in CodecStreamState, bound to its exact backend checkpoint in RuntimeBundle V5; verify CPU and physical CUDA continuation. Multi-frame gateway lifecycle, productive integration and complete runtime/backend state agreement remain open.
  - [x] Allow explicit per-tick reward with validated current/reward preparation, reward readback, controller hooks and bounded RuntimeBundle continuation. This neither schedules world rewards nor aligns productive learning semantics.
- [ ] Execute CUDA-1.6 as frozen-boundary parity first, then deterministic live closed-loop parity.
  - [x] Record physical RTX 3060 Wave-4 D1/D2, three-seed Builder D3c and three-tick deterministic-target FE-3 CPU/CUDA D3c acceptance; the broader CUDA-1.6 workload and optional full hardware matrix remain open.
  - [x] Add opt-in bounded FE-3 live reward feedback with explicit next-tick timing, reward readback, pending-final-reward reporting and CPU/physical-CUDA tests. This uses the noncanonical reference learning rule and does not complete CUDA-1.6.
  - [x] Use combined current/reward preparation for capable FE-3 backends and verify reward after preparation; retain the non-atomic legacy backend path.
- [ ] Freeze PAN hyperstate semantics before porting Health/Energy/Consolidation/Apoptosis/Growth to CUDA.
- [ ] Route CUDA structural mutation through deterministic host barriers and canonical Proposal -> Approval -> StructuralPlasticityEngine -> Journal/Undo.

Simulator capability backlog:

- [ ] Design a versioned restricted model-description/equation contract; do not begin with unrestricted user code.
- [ ] Add explicit physical-unit metadata and dimensional validation at model/configuration boundaries.
- [ ] Design a generalized versioned synapse-rule interface that first reproduces the canonical MHRN learning contract.
- [x] Create a stable benchmark suite separating codegen/build, initialization, simulation, memory and semantic parity.
- [ ] Implement a restricted Brian 2 reference adapter for preregistered comparisons with explicit units/integrator/delay/RNG mapping.
- [ ] Evaluate multicompartment neurons as a separate optional model family.
- [ ] Evaluate electrical/gap-junction synapses only after spike-event and continuous-current edge semantics are separated.
- [ ] Evaluate broader stochastic/SDE model support only where required by registered research protocols.
- [ ] Treat Brian2GeNN/Brian2Lava/Loihi/SpiNNaker-class targets as optional interoperability adapters, not hidden MHRN core dependencies.
- [ ] Evaluate multi-GPU only after single-GPU canonical semantics, checkpointing and parity are closed.

Reference: [MHRN simulator capability gaps](MHRN_SIMULATOR_CAPABILITY_GAPS.md).

### Contract refinements from PR #249 review

- [x] Specify the canonical Learning/Synapse contract and make its alignment a prerequisite for plastic CUDA-1.6.
- [x] Specify Frozen-Environment modes and replay/trajectory hashes before live closed-loop parity.
- [x] Specify complete target RuntimeCheckpoint contents for backend-neutral continuation.
- [x] Bind CUDA-1.6 explicitly to the existing canonical Neural-I/O type family: BoundaryFrame, CodecContract, PopulationLayout, SpikeFrame, DecodeResult and CodecStreamState.
- [x] Clarify structural approval into proposal eligibility, safety/policy approval and optional human authorization; prohibit direct in-kernel structural mutation.
- [x] Move the benchmark/restricted Brian 2 reference stage before live CUDA-1.6/PAN-GPU in the integration order.
- [ ] Implement and test `mhrn-learning-synapse-v1` on both CPU and CUDA backends.
- [ ] Extend RuntimeCheckpoint/RuntimeBundle to every active
continuation-critical field listed in the canonical checkpoint contract.
RuntimeCheckpoint V5 now binds the core topology signature and verifies it
after reconstruction, and rejects incomplete exact core state and ambiguous
parallel synapses. RuntimeBundle V4 now persists a typed, digest-validated
CodecStreamState; the Experience Engine requires stream and codec-contract
identity equality when restoring over an already configured stream. PAN/tissue,
Neural-I/O scheduler/refractory and hardware-level execution provenance remain
open. RuntimeBundle V5 also persists a backend-neutral BackendState and its
execution fingerprint, requiring the backend tick to match the core checkpoint;
compiler, kernel, precision and device/driver provenance are not yet bound.
- [ ] Complete the broader FE-1/FE-2/FE-3 trajectory-capture matrix and
  fail-closed physical replay validation. The bounded FE-1/FE-2/FE-3
  implementations and three-tick deterministic-target D3c acceptance exist,
  but broader workload and resident-state coverage remain open.
- [ ] Add canonical approval-policy artifact hashing and structural-barrier execution-segment tests.
- [x] Add the early benchmark/reference suite with frozen workload manifests and explicit Brian 2 unit/integrator/delay/RNG mappings.

## 2026-09-29 Playground -> MHRN integration

- [x] Promote BoundaryFrame/CodecContract/PopulationLayout/SpikeFrame/DecodeResult
  into canonical `src/embodiment` ownership.
- [x] Keep the Playground neural-I/O contract path as a compatibility re-export.
- [x] Expose Playground -> MHRN integration status and transfer verification in
  the Playground Builder.
- [x] Expose GET integration catalog and POST transfer-verification API routes.
- [x] Keep OLD frontend routes visible in the integration catalog without
  promoting them into core.
- [x] Record wave 1 in a canonical research decision and the research-software
  paper without creating DATA/EVID.
- [x] Promote deterministic neural-I/O codecs after codec/frame-ID semantics
  are frozen.
- [x] Promote a framework-neutral NeuralIOAreaAdapter and keep the Playground
  adapter as an identity wrapper.
- [x] Extract CUDA Driver/NVRTC/recurrent launch infrastructure behind the
  canonical acceleration/ExecutionBackend direction.
- [ ] Complete the remaining native parity and resident-state promotion; the
  extraction itself does not complete productive backend integration.
- [ ] Align Playground CUDA plasticity with the canonical Learning/Synapse
  contract before promotion.
- [ ] Promote closed-loop environment pieces only after Frozen-Environment
  FE-1/FE-2/FE-3 contracts are executable.
- [ ] Promote PAN hyperstate only after RQ-PAN-SEM-001 semantic freeze.

## 2026-09-29 Playground -> MHRN integration wave 3

- [x] Define canonical ExecutionBackend, BackendState, StepResult, RunResult and BackendCapabilities.
- [x] Require backend-neutral serializable continuation state.
- [x] Canonicalize D1/D2/D3 parity and fail-closed non-finite handling.
- [x] Add stable execution/config fingerprints independent of mapping insertion order and wall-clock state.
- [x] Canonicalize Counter-RNG, same-tick ordering and delay-ring semantics.
- [x] Convert Playground builder parity and CUDA plasticity determinism into canonical consumers.
- [x] Expose Wave-3 integration state in the Playground transfer panel.
- [x] Register RQ-CUDA-PAR-002 and untested methodology hypotheses without DATA/EVID promotion.
- [x] Add canonical ExecutionBackend and Parity contract documents.
- [x] Wave 4: extract CUDA Driver/NVRTC/recurrent launch ABI into src/acceleration/cuda.
- [x] Wave 4: implement a canonical CUDABackend against ExecutionBackend.
- [x] Wave 4: run bounded canonical CPU-vs-CUDA D1/D2 parity through the new
  framework. The bounded RTX 3060 D1/D2 acceptance passed on 2026-12-29.
- [ ] Extend canonical D1/D2 parity beyond the bounded passing workload.
  The optional full hardware matrix remains open:
  [hardware acceptance](../canonical/HARDWARE_ACCEPTANCE_2026-12-29.md).
- Playground CUDA-1 gate and Builder-specific launch ABIs remain explicitly
  non-canonical and are not covered by the Wave-4 recurrent backend extraction.
- [ ] Keep learning/plasticity promotion blocked until the canonical Learning/Synapse contract is implemented by both compared backends.

## Wave 4 CUDA extraction verification

- [x] Canonical import-direction gate.
- [x] Byte-identical CUDA kernel-freeze gate.
- [x] Plasticity semantic boundary gate:
  `NON_CANONICAL_DRAFT / ALIGNMENT_PENDING`.
- [x] Canonical cross-backend parity-contract gate.
- [x] Physical CUDA hardware acceptance runner.
- [ ] Execute the optional post-extraction full recurrent/plasticity matrix on RTX 3060 with
  `python scripts/run_cuda_hardware_acceptance.py --require-gpu "RTX 3060" --full`.
  The standalone bounded D1/D2 acceptance and canonical Frozen-Environment
  FE-3 test already passed on 2026-12-29; this checkbox is for the broader
  optional matrix, not for those bounded acceptance results.
- [ ] Keep D3 incomplete until Frozen-Environment FE-2/FE-3 causal trajectory
  parity exists.
- [ ] Keep plasticity non-canonical until the CPU/CUDA learning-contract
  alignment is complete.

## 2026-09-30 Frozen-Environment executable contract

- [x] Implement canonical frozen manifest, RNG provenance and exact BoundaryFrame freeze.
- [x] Add stable artifact serialization and fail-closed manifest hash verification.
- [x] Add FE-1 ordered BoundaryFrame integrity acceptance.
- [x] Add FE-2 deterministic replay acceptance with a default ten repetitions.
- [x] Add FE-3 CPU/self D3c control through the canonical parity framework.
- [x] Add `build_frozen_environment.py` and `run_fe_acceptance.py`.
- [x] Add a dedicated `fe-contracts` CI job to the global CI summary.
- [x] Keep `src/verification/frozen_environment` free of Playground imports.
- [x] Register `RQ-FE-001` and untested FE-method hypotheses without DATA/EVID promotion.
- [ ] Extend the bounded physical CPU/CUDA closed-loop binding to every
  continuation-critical field in the broader FE-3 workload.
- [ ] Execute broader physical CPU-vs-CUDA D1/D2/D3 acceptance on RTX 3060.
- [ ] Preserve the result as Engineering Verification until a separately preregistered study exists.

The bounded three-tick deterministic-target FE-3 CPU/CUDA D3c acceptance and
separate Wave-4 D1/D2 acceptance passed on 2026-12-29. They do not close the
broader closed-loop workload or establish scientific DATA/EVID:
[hardware acceptance](../canonical/HARDWARE_ACCEPTANCE_2026-12-29.md).

## 2026-10-01 Playground -> MHRN Wave 5A

- [x] Add `mhrn-pan-hyperstate-v0.1-draft` as a backend-neutral draft state
  contract.
- [x] Move current PAN reference coefficients into the canonical Homeostasis
  layer without changing Playground behavior.
- [x] Validate PAN state width, finite values, normalized bounds and stable
  neuron identity fail-closed.
- [x] Show Wave 5 in the frontend as **Semantikvertrag in Arbeit**, not as
  integrated/accepted.
- [x] Record the engineering boundary in the research-software paper.
- [ ] Review/freeze RQ-PAN-SEM-001 contract semantics.
- [ ] Canonicalize feedback projection semantics.
- [ ] Canonicalize PAN checkpoint/restore continuation state.
- [ ] Move PAN execution to canonical CUDA only after semantic freeze and
  physical FE-3 acceptance.
- [ ] Keep structural Growth/Pruning/Apoptosis behind the separate
  Proposal/Approval/Journal barrier contract.

## Wave 6 / Wave 7 contract gates — 2026-10-01

### Wave 6

- [x] Implement deterministic Structural Approval descriptor/hash.
- [x] Make MANUAL_ONLY require explicit manual authorization.
- [x] Make POLICY_AUTO require enabled non-dry-run auto policy.
- [x] Make PREREGISTERED_AUTO additionally require frozen policy artifact.
- [x] Document journal commit/undo and the target host-barrier sequence.
- [ ] Wire every structural mutation through the canonical execution barrier.
- [ ] Verify topology-generation/CSR/schedule rebuild before resume.
- [ ] Review and freeze the contract.

### Wave 7

- [x] Add executable Learning/Synapse draft descriptor.
- [x] Record CPU nearest-neighbour STDP, same-tick zero rule, eligibility and
  delayed-reward semantics.
- [x] Record CUDA STP candidate semantics without promoting them.
- [x] Expose real CPU/CUDA mismatches as fail-closed blockers.
- [ ] Decide canonical edge identity for parallel synapses.
- [ ] Decide STP contract semantics.
- [ ] Align credit-window/delayed-reward semantics.
- [ ] Align weight-decay semantics and pair parameters.
- [ ] Freeze contract and implement both CPU/CUDA against the same version.
- [ ] Run learning D2/checkpoint parity and only then preregister learning studies.

## 2026-10-01 Wave 6/7 governance closeout

- [x] Classify the structural-approval and learning-contract drafts explicitly in document governance.
- [x] Select `MANUAL_ONLY` for the first future governed structural run while retaining global `DISABLED` as the safe default.
- [x] Record the five Wave-7 CPU/CUDA learning divergences as machine-readable open blockers.
- [x] Register `RQ-CPU-PAR-001` / `H-CPU-PAR-001-A`.
- [x] Freeze `PREREG-CPU-PAR-001` with seeds 910001..910020.
- [ ] Bind an exact post-merge source/config digest and separately authorize execution of `cpu_self_parity_v1`.
- [ ] Perform the physical RTX-3060 Wave-5B acceptance separately; it remains Engineering Verification and is not substituted by this CPU study.
- [ ] Resolve all five Wave-7 learning divergences before freezing a common CPU/CUDA learning contract.

## 2026-10-01 Sequential conceptual audits and review

- [x] Execute all 22 previously unrun registered cognition/epistemic/welfare conceptual-audit protocols in registered seed order (`101-103`).
- [x] Preserve each audit as completed `EXPLORATORY` DATA with `direct_test_of_hypothesis=false`, `scientific_evidence=false` and no
 automatic DATA-to-EVID promotion.
- [x] Add a direct `review_request.json` for each new audit and verify all 18 newly generated requests appear in the Human Review Inbox; earlier audit records remain reviewable through their AIRR artifacts.
- [ ] Complete the resulting human reviews; execution and review requests do not substitute for reviewer decisions.
- [ ] Keep gateway Plastic and confirmatory executions blocked until their own frozen, registered preregistration and execution authorization exist.
