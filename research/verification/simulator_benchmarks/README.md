# Stage-1 Brian 2 engineering fixtures

The locked [`stage1_reference_v1.json`](stage1_reference_v1.json) describes two
bounded fixtures using the existing Stage-1 MHRN and Brian 2 calibration paths:

- an eight-tick isolated neuron trajectory, including a spike and reset;
- a three-tick, two-neuron, one-edge fixed-delay trajectory, comparing both
  spike streams, delivery counts and target state.

The manifest records the model, timestep, dimensionless numeric state/current
mapping, split-Euler update order, threshold/reset, homeostasis, integer-tick
delay and RNG boundary. The delay uses the existing host-managed queue, **not**
Brian 2 `Synapses`. This is not a general recurrent-network adapter.

Run from the repository root with the optional `empirical` dependency installed:

```text
python -m scripts.benchmark_brian2_reference
```

The runner requires Brian 2 version 2.10.1 and refuses a manifest whose
canonical digest differs from the runner's locked digest. It also checks the
manifest's selected fixture-source digests before execution, normalizing UTF-8
line endings to LF for cross-platform consistency. It compares exact, nonempty
spike events and four state variables at absolute tolerance `1e-12`;
the fixed-delay case additionally checks delivery timing. A mismatch exits
nonzero. The JSON report includes the manifest digest, selected source-file
digests and package versions. The selected hashes do not bind every dependency
and are not a complete source freeze or a clean-working-tree attestation.

The reported per-arm wall times combine setup and execution; Brian's time also
includes code generation. Build/codegen, initialization, simulation-only time
and memory are explicitly unavailable. They are **not** a fair framework
performance comparison. Plasticity, sparse scaling, general reference
workloads and separately measured phases remain future work.

These are engineering checks only, not a preregistered experiment, DATA,
independent replication or EVID. A scientific study needs its own prospectively
frozen source/configuration, protocol, authorization and review.

## Separate scaling phases

The bounded scaling ladder reports build, initialization and
simulation-only wall time separately. Memory peak remains a Python
`tracemalloc` measurement and code generation is `null` because this workload
does not compile or generate code. Semantic parity is explicitly
`not_applicable_scaling_workload`, because the ladder measures throughput and
resource characteristics rather than a reference-model trajectory.

## Early suite preparation

The locked [`early_suite_v1.json`](early_suite_v1.json) records six engineering
workload specifications. Run `python -m scripts.prepare_simulator_benchmark_suite`
to verify its mappings, the Stage-1 fixture source hashes and available adapter
paths. This command prepares a report only; it does not run the suite. The
scaling ladder uses seeded Python random connections with delays from one to
five ticks. Plastic and scaling specifications are not matched Brian 2 results.

## Bounded native engineering runs

Execute exactly one small native workload at a time:

```text
python -m scripts.run_early_simulator_benchmarks --workload bounded_recurrent
python -m scripts.run_early_simulator_benchmarks --workload bounded_plastic_network
python -m scripts.run_early_simulator_benchmarks --workload bounded_plastic_network_learning_on
```

All use the locked manifest parameters and verify the Stage-1 mapping and
selected fixture sources before running. The plasticity-off and asymmetric
learning-on workloads use the same seed, dimensions and activity profile,
retain the memory preflight and check sampled stability invariants. Off requires
zero learning and weight drift; on requires STDP and reward updates and finite
positive weight drift. The deterministic pair is an engineering control, not
independent biological samples. The recurrent workload checks reported
dimensions, timings and memory; its scaling adapter does not validate
neuron-state trajectories. The JSON report includes the workload, results,
checks, selected source hashes and limitations. Failed checks are retained in
the output and the command exits nonzero. These hashes are not a full source
freeze.

None of these runs compares frameworks or creates scientific DATA or EVID. The larger
sparse tiers and a matched general Brian 2 adapter are not run by this command.

## Restricted recurrent Synapses candidate (2027-01-01)

The opt-in `scripts.benchmark_restricted_brian2_recurrent` module adds a separate
fixed four-cell, four-edge, twelve-tick non-plastic engineering fixture. The
existing Stage-1 and early-suite manifest bytes are unchanged. The new fixture
has a locked canonical digest, explicit Izhikevich split-Euler/threshold/reset
order and dimensionless current/state mappings, no random graph/input,
1-ms ticks, and only the fixed integer 1/2-tick delays. Unlike the earlier
host-managed delay probe it uses actual Brian 2 `Synapses`: an event with
MHRN delay `d` is scheduled at Brian's synapses phase after `d-1` ticks, then
consumed before integration in the next start phase. Exact labeled spikes,
equal delivery counts, nonempty activity and all four finite state arrays must
pass at the fixed 1e-12 tolerance. A changed fixture, missing/incompatible Brian
2 version, incomplete observations, divergence or runtime failure cannot pass.

```text
python -m scripts.benchmark_restricted_brian2_recurrent --execute --output new-engineering-receipt.json
```

The reference requires Brian 2 2.10.1 in a dedicated main thread. The report
retains raw traces and measured build, initialization, zero-duration-run codegen
preparation, simulation/monitoring and Python allocation peak. Native codegen is
unavailable (`null`); the native simulation time includes capture. Neither is
an apples-to-apples speed claim. In a disposable engineering-only fixture test
both adapters passed the 12-tick comparator; this is neither a scientific rerun
nor independent replication or evidence. No general plasticity or arbitrary
model interface is claimed.

## Explicit sparse tier runner

The new runner uses the unchanged early-suite manifest and verifies the existing
mapping and selected fixture hashes. It defaults to preflight and accepts only
one listed tier (5k/25k/100k) and its fixed seed, ticks, connectivity. The memory
estimate reuses the conservative object graph estimate, adds a 25% margin and
checks a separate 2-GiB available RAM reserve. The estimate is not an OS allocation
limit; keep the local machine monitored, and no scientific work is scheduled by
this engineering command. Output is exclusive; existing receipts cannot be overwritten.

```text
python -m scripts.run_sparse_simulator_benchmark --tier 5000 --output new-preflight.json
python -m scripts.run_sparse_simulator_benchmark --tier 5000 --memory-budget-mib 2048 --execute --output new-engineering-result.json
```

No tier above the existing manifest limit is permitted, and no sparse-tier
measurements were run on the cloud for this candidate. Actual local execution
and review remain separate.

Native plastic benchmark reports now additionally distinguish network build,
topology/learning/diagnostic initialization, simulation including capture,
and setup-only Python allocation peak; legacy metric values and schema remain
available. The setup peak excludes subsequent diagnostic initialization and
simulation, and is not OS RSS. Comparable runtime memory and wider native
reference measurements remain open.
