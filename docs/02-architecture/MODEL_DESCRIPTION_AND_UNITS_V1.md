# Optional model-description and units contract v1

**Status:** validation-only engineering prerequisite for WP-MODEL-1 and
WP-UNITS-1. It is not a simulator backend, registered experiment, evidence,
replacement for the native point-neuron registry, or completed CUDA/PAN feature.
The existing `NeuronModelDescriptor` and canonical equations, defaults,
selection, learning, checkpoints, and runtime are unchanged.

## Restricted declarative model boundary

The JSON artifact (schema version 1, semantic model version) declares up to
16 state variables, 32 parameters, 16 inputs, their explicit units and finite
ordered bounds; state initial values/parameter values must lie inside them.
Each state has exactly one derivative. No other assignment, reset rule, event
rule, arbitrary Python, expression string, eval, import, callback, dynamic
operator, filesystem access, or runtime activation is accepted. The JSON
schema describes the closed shape; the Python validator further checks symbols,
range, units, dimensional consistency and complexity. The artifact receives a
canonical SHA-256 receipt, with `execution_allowed=false` and
`scientific_evidence=false`. The validator never evaluates an equation.

The AST accepts only constants with units, declared references, add/subtract,
multiply/divide, negation, bounded integer power (-3..3), and exp/log of a
dimensionless input. It rejects duplicate keys, unknown names, incompatible
addition/subtraction and derivative units, non-finite/out-of-range values,
literal division by zero, more than 512 AST nodes, nesting over 16, and JSON
files above 128 KiB. Validation of dimensions does **not** prove numerical
stability, dynamical behavior, nonzero symbolic denominators, biological
plausibility, or deterministic integration. Before an execution contract can
exist, it requires explicit integration/event/reset semantics, lowering into a
reviewed backend, runtime finite/domain checks, budgets and source-bound parity
fixtures; arbitrary code remains disallowed.

The v1 electrical unit system represents voltage, current, time, and discrete
simulation ticks as separate axes. Voltage/current/time yield resistance,
capacitance and conductance dimensions. The declared unit has a scale relative
to SI (tick is native, nonphysical and never silently convertible to time).
Dimensional equality does not imply numeric equality between mV and V: no
numeric expression evaluation is provided. Example `declarative-lif-example`
is a unit-consistent teaching description, **not** the canonical MHRN LIF or an
experiment reproducing it. Native Izhikevich/LIF have conventionally scaled raw
values; this optional model must not retroactively label their unverified
current, gain, weights or other raw numbers as physical SI quantities.

## Optional configuration boundary

Physical/configuration units are explicitly declared in a separate JSON
sidecar, never by altering the normal YAML loader. Only existing documented
fields are supported: `simulation.dt_ms` and `neuron.lif_tau_m_ms` in physical
milliseconds; `simulation.max_delay`, `neuron.refractory_ticks`,
`stdp.tau_plus`, `stdp.tau_minus`, `reward.delay_ticks` in native ticks. These
are deliberately distinct dimensions. Unknown fields (e.g. a model gain) are
rejected rather than assigned speculative units. Declared units must match,
real quantities are converted solely to compare against the raw configured
number (relative tolerance 1e-12); finite bounds and existing positive,
integer or fixed-dt constraints are checked. Inputs that would be silently
coerced (such as boolean or fractional ticks) are rejected before normal
load. Every declared field must be explicitly present; ambiguous duplicate YAML keys are rejected at this optional boundary. The optional helper
validates the raw file first, calls the existing loader and checks the same
fields again after normalization. The ordinary loader is unchanged.

Usage from the repo root (only reads and validates):

```text
python -m scripts.validate_model_description configs/examples/model-description-lif-v1.json
python -m scripts.validate_model_description configs/examples/model-description-lif-v1.json --config configs/poc_config.yaml --units configs/examples/configuration-units-v1.json
```

A successful result shows canonical model hash, declared units, equation/AST
counts, checked configuration fields, and explicitly denies authorization to
execute. A failure returns a nonzero exit; no model or configuration is written.
Schema files live under `research/schemas` for machine-readable tooling.

## Acceptance and open work

Tests validate structural shape, hashes, correct electrical dimensions,
strict finite/size/range checks, malformed expressions, unknown/duplicate
symbols, derivative completeness, JSON duplicate keys, discrete-vs-physical
units, and raw/merged configuration consistency without changing existing YAML
or runtime. This is a bounded partial prerequisite only: model descriptions are
not yet executable; generalized learning rules, native CUDA/PAN parity,
external model equivalence, production configuration/UI integration and
independent scientific evidence remain open. No automatic TODO promotion or
release activation follows from passing these engineering tests.
