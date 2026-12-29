# Direct Boundary Measurement Contracts

This specification defines the direct measurement layer for selected
Stage-8, Stage-9 and coupled Stage-10 boundary questions. The contracts make
required interventions, endpoints, controls and claim limits explicit. They do
not authorize execution and do not promote implementation or DATA to EVID.

Canonical machine-readable definition:
`research/specifications/DIRECT_BOUNDARY_MEASUREMENT_CONTRACTS.json`

## DMC-LIFE-001 — Sequential retention

The primary experiment trains tasks A, B and C in a shared network without
resetting learning-relevant weights or structure between tasks. It directly
measures retention after later tasks, forward/backward transfer, forgetting,
weight/structure drift and resource cost. Single-task, frozen, learning-off,
shuffled-label and matched-compute replay controls are mandatory.

## DMC-CNS-105 — Working-memory integration

The primary experiment combines a typed workspace with delay and distractor
conditions. It measures delay accuracy, information decodability, distractor
resistance and restore-versus-recall separation. Memory read/write off,
shuffled-memory and state-reset controls prevent a working-memory label from
being inferred without a causal intervention.

## DMC-CNS-113 — Closed-loop causal contribution

The primary experiment compares closed-loop operation against open-loop,
yoked-replay and actuator-no-effect controls. It measures task loss, safe
recovery time and disturbance response. Pausing and stopping must remain
independently reachable; a functional result does not establish consciousness.

## DMC-LTM-001 — Long-horizon consolidation

The primary experiment measures recall and retention before and after ordered
replay, shuffled replay and no-write consolidation windows. It records
restore/recall provenance, replay/compute budget and deterministic restore
equivalence. Checkpoint existence alone is not sufficient.

## Shared gates

Every contract requires:

- a separate source-bound preregistration;
- frozen seeds, conditions and denominator;
- raw DATA and source/snapshot digests;
- explicit control results;
- technical-failure and exclusion logs;
- a narrow claim boundary;
- Human Review before scoped EVID promotion;
- independent replication before strong or external claims.

No contract creates EVID automatically. No result is permitted to escalate to
general cognition, consciousness, sentience or welfare claims.
