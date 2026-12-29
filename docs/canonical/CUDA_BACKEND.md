# Canonical CUDA Backend Contract

Status: canonical engineering contract, Wave 4  
Date: 2026-09-29  
Scientific evidence: none created by this document  
Implementation: `src/acceleration/cuda/`

## Scope

Wave 4 moves the hardware-tested CUDA execution infrastructure out of
Playground ownership and behind the Wave-3 `ExecutionBackend` contract.

Canonical ownership now covers:

- CUDA Driver API wrapper, allocation/copy guards, NVRTC and ptxas/preflight;
- bounded recurrent LIF/AdEx/PAN-AdEx membrane execution;
- static recurrent delays and the existing CUDA-1.4 reference kernel;
- the existing CUDA-1.5 STP/STDP/eligibility/frozen-reward engineering kernels;
- a backend-neutral `CUDABackend` facade;
- an explicit CPU scalar reference backend for D1/D2 acceptance;
- Playground compatibility shims that import canonical acceleration code.

The dependency direction is normative:

```text
Playground -> src.acceleration.cuda
src.acceleration.cuda -X-> src.playground
```

## Kernel freeze

Wave 4 is an ownership/interface extraction, not a kernel rewrite.

The canonical recurrent kernel is byte-identical to the previously verified
`src/playground/cuda/recurrent.cu`. The canonical plasticity kernel is
byte-identical to `src/playground/cuda/builder_synapses.cu`.

CI executes a kernel-freeze gate and fails if either pair diverges.

Any future semantic kernel change requires a new engineering verification
baseline and cannot inherit the old RTX-3060 parity observations unchanged.

## Execution mode

The first canonical facade declares:

```text
execution_mode = BOUNDED_REPLAY_REFERENCE
```

Its snapshot is backend-neutral and contains canonical configuration, seed,
continuation tick and digest data only. It contains no CUDA pointer, context,
module, stream or kernel handle.

The facade currently reconstructs continuation by deterministic prefix replay.
This satisfies the data-only state boundary for the bounded reference scope but
is not claimed to be the final resident high-performance checkpoint design.

A later wave must promote continuation-critical resident delay/plasticity/PAN
state into the canonical RuntimeCheckpoint contract.

For the bounded replay backends, `capture_replay_backend_checkpoint(backend)`
produces a `BackendCheckpoint` suitable for the existing RuntimeBundle V5.
`restore_replay_backend_checkpoint(backend, checkpoint)` validates backend
name/version, replay state, canonical configuration and the execution
fingerprint before restoring. The fingerprint describes the saved full
configuration, seed, backend identity and completed tick count; it is not a
hardware/software inventory or proof that a run occurred. Capture requires at
least one completed tick because the current fingerprint contract excludes
zero-tick runs. Callers must serialize capture and restore with execution and
other backend mutation.

RuntimeBundle binds the backend checkpoint to the runtime checkpoint by tick
and file integrity, but does not establish that their neuron state or topology
match. Restore through the helper, not the backend's bare `restore`, when the
checkpoint identity and fingerprint must also be checked. Delayed emissions
and learning state in this mode are still reconstructed by replay; this is
not resident CUDA state, PAN state, a structural journal binding or a complete
execution-provenance record.

CPU and CUDA replay backends validate the complete voltage, adaptation and
spike output shapes and values before advancing their continuation cursor.
Invalid output raises an error and leaves the cursor unchanged.

The optional `LiveRewardExecutionBackend` extension sets and reads back the
reward for the current continuation tick. Both bounded replay backends
declare this capability, but require a configured reward-modulated synapse
rule. Invalid ticks, non-finite/out-of-range values and disabled plasticity
are rejected before changing the configuration. The reward row is included
in replay snapshots and fingerprints. The bounded Neural-I/O session can
explicitly prepare current and reward together, with validation before either
changes and readback before stepping. A `None` reward preserves the configured
row. Callers must serialize these operations with backend execution; this does
not schedule world rewards or inject them into the productive LearningEngine.

## Fixed-topology identity mapping

The bounded CPU and CUDA replay backends accept an optional version-1 topology
identity mapping: `topology_identity_version: 1`, `neuron_ids`, and `edge_ids`
must be supplied together. IDs are unique uint64 values. The neuron array maps
dense neuron positions to logical IDs, and the edge array maps incoming-CSR
edge positions to logical IDs, including distinct IDs for parallel edges.
Counts must match the corresponding CSR state. The mapping is retained in
snapshots and execution configuration fingerprints. Reported backend spikes
use ascending logical neuron IDs; voltage and adaptation vectors remain in
dense neuron order. Existing configurations without the mapping retain their
original dense IDs and fingerprints.

This mapping is only a fixed-topology replay boundary. IDs are supplied by the
caller; it does not allocate or verify their identity across topology changes.
The plasticity kernel still uses CSR positions for ordering and random
counters, not logical edge IDs. Pending delayed emissions are reconstructed by
prefix replay, not exported as independently identified events. The productive
CPU network, dynamic topology, edge-ID persistence and full neuron/synapse
continuation state remain outside this mapping.

## Capabilities

Wave-4 capabilities are bounded declarations:

- recurrent: supported;
- technical plasticity kernels: available;
- PAN hyperstate: not supported by the canonical backend;
- structural plasticity: not supported by the canonical backend;
- max neurons: 4096;
- max ticks: 2000;
- max edges: 65536;
- deterministic under the declared bounded reference contract.

Capability declarations are engineering metadata, not scientific validation.

## Plasticity semantic boundary

The CUDA plasticity implementation is physically canonicalized as reusable
acceleration infrastructure but its scientific/learning semantics remain:

```text
plasticity_semantics = NON_CANONICAL_DRAFT
learning_contract_id = mhrn-learning-synapse-v1
learning_contract_status = ALIGNMENT_PENDING
```

This is required because the canonical CPU LearningEngine and the CUDA-1.5
reference are not yet semantically identical for every STDP/STP/eligibility/
reward rule. `supports_plasticity=True` means the technical kernel path exists;
it does not mean the canonical Learning/Synapse contract has been satisfied.

## Parity acceptance

Wave 4 adds an explicit CPU-reference-vs-CUDA D1/D2 hardware acceptance test:

- D1: exact ordered spike/event parity;
- D2: continuous state within the registered 1e-4 compatibility tolerance.

The hardware test remains opt-in through `MHRN_TEST_CUDA_HARDWARE=1`.

D3 is **not** declared complete by Wave 4. D3b/D3c require the Frozen
Environment contract and causal live environment trajectory comparison.

Execution fingerprints are intentionally backend-specific because backend name
and version are fingerprint inputs. Cross-backend equivalence is therefore
tested with D1/D2/D3, while the canonical configuration fingerprint remains the
shared configuration identity.

## Fail-closed CI gates

Wave 4 adds four durable gates:

1. canonical acceleration/verification code may not import Playground;
2. extracted CUDA kernel bytes must match their frozen Playground reference;
3. plasticity capability must expose its non-canonical draft semantics;
4. CPU-vs-CUDA D1/D2 parity is a named standalone hardware acceptance test.

## Evidence boundary

Wave 4 is Engineering Verification and architecture integration. It creates no
DATA, EVID, CPU/CUDA scientific-equivalence claim, performance-superiority
claim, PAN-validity claim or learning-validity claim.

## Post-extraction hardware reacceptance

Wave 4 separates kernel preservation from physical backend reacceptance.

- **Kernel preservation:** PASS. The canonical recurrent and plasticity kernels
  are byte-identical to their frozen Playground source files.
- **Post-extraction physical backend reacceptance:** PASS for the bounded
  D1/D2 selection on RTX 3060, recorded in
  [the 2026-12-29 report](HARDWARE_ACCEPTANCE_2026-12-29.json). The optional
  full recurrent/plasticity hardware matrix was not run in that acceptance.

Hosted CI must not report the hardware item as passed without an actual CUDA
device. The canonical RTX-3060 acceptance command is:

```bash
python scripts/run_cuda_hardware_acceptance.py --require-gpu "RTX 3060" --full
```

The runner enables `MHRN_TEST_CUDA_HARDWARE=1`, executes the canonical
CPU-vs-CUDA D1/D2 test and, with `--full`, reruns the historical recurrent
and plasticity hardware matrix through the compatibility paths.

A successful Wave-4 run remains Engineering Verification. It creates no DATA
or EVID and, by itself, does not establish D3 closed-loop equivalence.

## Dedicated Wave-4 CI gate

The standard CI contains a separate `wave4-contracts` job that fail-closes on:

1. canonical Acceleration/Verification importing Playground;
2. CUDA kernel byte drift;
3. loss of the `NON_CANONICAL_DRAFT / ALIGNMENT_PENDING` plasticity boundary;
4. loss or rewiring of the named canonical CPU-vs-CUDA parity acceptance
   contract.

Gate 4 validates the acceptance wiring without pretending that hosted CI
executed physical CUDA.
