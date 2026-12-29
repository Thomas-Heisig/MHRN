# Canonical ExecutionBackend Contract

Status: canonical engineering contract, Wave 3  
Date: 2026-09-29  
Scientific evidence: none created by this document

## Purpose

MHRN separates runtime control from the mechanism that advances neural state. The canonical ExecutionBackend protocol is defined in src/runtime/backend.py. RuntimeController decides when bounded work is allowed; an ExecutionBackend decides how that work is executed.

RuntimeController accepts an optional, already initialized ExecutionBackend. It uses
per-tick `step(tick)` when hooks are registered and `run(ticks)` otherwise.
Backend initialization and restoration require a stopped controller; snapshots
are serialized with execution. Network homeostasis cannot be combined with this
backend path because the network and backend state are not yet integrated.
For the productive native network, the controller now delegates tick advancement
to `NativeNetworkExecution`. This boundary retains the original native
`StepResult` and network object, including attached learning and homeostasis
hooks. It rejects incomplete batches or incorrect tick advancement, and follows
network replacement during runtime restore. Native batching is used only when
no controller hooks or controller-managed homeostasis require per-tick
observation and feedback.

`NativeNetworkExecution` is a transitional execution boundary, not a conforming
`ExecutionBackend`: it does not yet implement data-only initialization,
snapshot/restore, or backend capabilities. The productive runtime therefore
remains incomplete until those lifecycle operations and the full native result
contract are integrated without disconnecting the network or its engines.

Wave 3 defined semantics before a canonical CUDA backend existed. Wave 4 now provides a bounded canonical CUDA reference under `src/acceleration/cuda/` while preserving this contract. The first facade is explicitly `BOUNDED_REPLAY_REFERENCE`; resident continuation state remains a later step.

## Required interface

Every conforming backend provides:

- initialize(config, seed)
- step(tick)
- run(ticks)
- snapshot()
- restore(state)
- capabilities()

The canonical value types are BackendCapabilities, BackendState, StepResult and RunResult.

## BackendState invariant

BackendState is backend-neutral continuation state.

It may contain canonical data such as:

- logical neuron and edge identities;
- scalar and array-like numeric state represented as serializable data;
- pending events, rewards and delay state;
- topology generation identifiers;
- deterministic RNG state or counter contract references;
- contract and state digests.

It must not contain:

- CUDA device pointers;
- CUDA contexts, modules, streams or kernel handles;
- Python object identities;
- wall-clock timestamps used as continuation state;
- UI state;
- Playground-only session identifiers.

The current contract enforces canonical JSON serializability at the boundary. Later binary storage may optimize representation, but the authoritative logical state must remain reconstructable without backend-local pointers.

## Bounded neural I/O

`NeuralIOExecutionBackend` extends the optional live-input contract with the
current dense-to-logical neuron order, tick duration and remaining tick count.
The bounded CPU and CUDA replay backends implement this extension.
`BackendNeuralIOSession` in `src/embodiment/neural_io_backend.py` encodes one
canonical `BoundaryFrame`, projects its spike events to backend current-vector
positions using logical neuron IDs, observes actual output spikes and applies a
canonical decoder. The caller requests each tick and must serialize access to
the backend. Each tick replaces the entire external-current row, rather than
adding to previously configured currents.

For a backend with `AtomicLiveRewardExecutionBackend`, the caller may pass a
reward to `session.step(reward=...)`. Currents and reward are validated before
either row is changed, and reward readback is checked before stepping. Passing
`None` leaves that tick's configured reward unchanged; it does not mean zero.
This is validation atomicity, not concurrency protection or rollback. The
caller schedules rewards explicitly; no world-reward timing is inferred.

The session can optionally use a `RuntimeController` attached to the same
backend. `run_live_input_tick` applies the current row and runs one backend
`step` under the controller execution lock, preserving pre-/post-tick hooks,
tick accounting and telemetry. It rejects a different backend, an incorrect
cursor and continuous or paused execution. Pre-tick hooks run after the row is
set and can still alter it; an explicitly supplied reward is checked again
after those hooks and a change aborts before the backend step. Callers must
serialize the complete session operation against other backend and controller access; session validation and
decoding are not covered by the controller lock. Telemetry counts based on the
separate native network are not synchronized with replay backend state.

After at least one successful tick, `snapshot()` captures the bounded session
cursor and output counts in a `CodecStreamState`. It binds the original frame
metadata and payload digest, codec, layouts, input current, tick duration,
backend neuron order and exact backend snapshot. It does not store raw frame
payload bytes. The caller must serialize session and backend access while
capturing the session and `BackendCheckpoint`; RuntimeBundle V5 checks that
the two match before writing and after reading. Restore the backend using its
provenance-checking helper, then construct the session with `continuation`
and the original frame and parameters. Same-tick external backend changes
invalidate the session as well as a mismatched continuation.

This covers only one bounded reference frame. It does not persist controller
telemetry or hooks, run the Playground gateway state machine, execute actions,
integrate the productive native network or schedule live world rewards.
Backend errors and hook side effects are not transactionally rolled back.
Existing controller hook error isolation is unchanged. This does not close
the complete gateway/session or closed-loop contract.

## Capability declaration

BackendCapabilities declares bounded support for:

- recurrence;
- plasticity;
- PAN hyperstate;
- structural plasticity;
- maximum neuron count;
- maximum tick count;
- determinism under the declared contract.

Capability flags are declarations, not scientific validation. Optional capability metadata includes `max_edges`, `plasticity_semantics` and `execution_mode`; these fields make bounded or draft support explicit rather than implying full canonical semantics.

`LiveRewardExecutionBackend` optionally supports setting and reading the
reward at the current continuation tick. Bounded replay advertises
`supports_live_reward_input`, subject to a reward-modulated plasticity
configuration; this extension alone does not specify when a world reward is
due or align the productive learning engines.

## Runtime relationship

The intended dependency direction is:

~~~text
RuntimeController
      |
ExecutionBackend protocol
   /        \
CPU         CUDA
   \        /
canonical state / parity / checkpoint contracts
~~~

MHRN core and runtime must not import Playground to satisfy this interface.

## Wave 4 implementation

Wave 4 extracts CUDA infrastructure without weakening the state, determinism, checkpoint or parity contracts. The detailed bounded backend contract is defined in [CUDA_BACKEND.md](CUDA_BACKEND.md).

Acceptance for a canonical CUDA backend requires at minimum:

1. backend-neutral snapshot and restore;
2. declared bounded capabilities;
3. canonical execution fingerprint;
4. D1/D2 parity using the canonical verifier;
5. D3a before D3b/D3c closed-loop work;
6. no silent CPU fallback labeled as CUDA execution.

## Evidence boundary

A backend satisfying this protocol demonstrates software-contract conformance only. It does not establish performance superiority, scientific equivalence, PAN validity or EVID.
