# MHRN Canonical Runtime Checkpoint Contract v0.1

**Status:** canonical design contract extending the existing typed RuntimeCheckpoint/RuntimeBundle path  
**Scientific evidence:** none created by this document

## Purpose

Backend interchangeability requires more than serializing membrane voltages and weights. A checkpoint must preserve every continuation-critical state whose omission could change a future trajectory.

This document does not replace `src/storage/checkpoint.py` or `src/storage/runtime_bundle.py`; it defines the complete target surface they must expose before canonical CUDA execution.

## Implemented continuation slice

`ExperienceEngine.write_checkpoint_bundle()` binds the current network
checkpoint to memory/world-model state, optional behavior-profile and neural
episodic state, learning traces/rewards, and the complete active Experience
Engine continuation slice. RuntimeCheckpoint schema 5 records the exact core
topology signature; restore rejects a reconstructed network with different
neuron, edge/delay or input/output membership and rejects incomplete exact
neuron/synapse state. V5 currently rejects parallel source-target synapses,
because the persisted synapse record has no stable identity to distinguish
them during restore. RuntimeBundle schema 4 can additionally persist an
integrity-checked `CodecStreamState` bound to its stream and codec-contract
identity. RuntimeBundle schema 3 carries the deterministic Experience Engine
sidecar; schema 4 can carry both that sidecar and the codec state. The
Experience Engine refuses to overwrite an already-configured stream state
unless its stream and codec-contract identities match the saved state.
RuntimeBundle schema 5 can additionally bind a backend-neutral `BackendState`
and execution fingerprint to the same runtime tick and backend version.
For a bounded backend Neural-I/O session, the codec-stream sidecar can also
bind one frame's continuation cursor and output counts to the exact backend
state. The caller supplies the original frame and session parameters on
restore; RuntimeBundle checks the session/backend pair but does not itself
capture or restore the live session.
The experience sidecar integrity-binds the environment snapshot and RNG
fingerprint, stable sensor source identity, experience/decoder contract id,
task-outcome configuration, embodiment safety and dispatch state, last
step/receipt, and the hash-linked action audit trail.

Capture and restore fail closed unless the environment is simulated and
implements snapshot/restore/RNG-fingerprint contracts, the sensor is active
with a stable source identity, and the experience contract id matches.
Outstanding human overrides cannot be checkpointed; restore never clears an
already-active emergency stop. A continue-equivalence test compares the
uninterrupted suffix with restore-and-continue across environment feedback,
memory, learning rewards, profile, neural episodic memory, and audit actions.

These are bounded deterministic continuation slices. They do not implement
the complete canonical CUDA/PAN/Neural-I/O checkpoint or physical/hybrid
continuation and must not be used to claim those broader contracts.

## Contract id

```text
checkpoint_contract_id = mhrn-runtime-checkpoint-v5-target
```

RuntimeBundle schema 3 is the first schema carrying the deterministic
Experience Engine continuation sidecar. Schema 1 and 2 reading remains
supported; older bundles do not satisfy the full Experience Engine restore
contract.

## Required state families

### Network/core

- current tick and counters;
- canonical neuron state;
- canonical synapse state;
- stable neuron and edge identities;
- input/output population membership;
- topology signature over neuron IDs, directed edge IDs/delays, population
  membership and relevant topology limits; the restored core must match it.

### Pending causal state

- pending synaptic events;
- delay ring/queue contents including already emitted amplitudes;
- pending external currents;
- pending reward records;
- pending action/decoder outputs where they can affect continuation.

### Learning

- last pre/post spike times;
- eligibility traces;
- STP resource/facilitation state when enabled;
- learning parameter/contract hash;
- learning RNG state/counter contract;
- any episode-local learning state required for exact continuation.

### PAN/tissue sidecars

- all continuation-critical PAN/tissue fields;
- sidecar schema versions;
- mapping from logical identities to packed physical slots/edge slots.

### Neural I/O

- active BoundaryFrame/SpikeFrame causal references as required;
- CodecStreamState;
- scheduler/refractory state;
- PopulationLayout and CodecContract hashes;
- active readout window state where continuation depends on it.

### Environment/embodiment

For closed-loop checkpoints:

- world/body state;
- environment contract/config hash;
- world RNG state/counter fingerprint;
- episode/reset state;
- reward-function identity/config.

### Execution provenance

- backend id/version;
- kernel/module artifact hash;
- precision profile;
- schedule/reduction versions;
- compiler/runtime/driver/device fingerprint where required by the determinism class;
- topology generation;
- canonical contract hashes.

## Round-trip invariants

A pack/unpack cycle without simulation must satisfy:

```text
canonical_state_hash_before == canonical_state_hash_after
```

for every state family in scope.

A continuation test must additionally satisfy:

```text
uninterrupted_run_suffix == restore_then_continue_suffix
```

under the declared determinism contract.

## Backend-neutral checkpoint

A canonical checkpoint is not a dump of raw CUDA addresses or implementation-specific buffers.

Packed GPU layouts may be stored as optional cache/acceleration artifacts, but the authoritative checkpoint must reconstruct a valid canonical state for another conforming backend.

## Migration

Every breaking schema change requires:

- explicit source schema;
- explicit target schema;
- migration artifact/version;
- migration provenance;
- tests for idempotence where applicable;
- no silent defaulting of continuation-critical state.

## CUDA promotion gate

CUDA cannot be considered a normal canonical ExecutionBackend until checkpoint/restore covers the recurrent, learning, Neural-I/O and environment state actually active in the experiment.
