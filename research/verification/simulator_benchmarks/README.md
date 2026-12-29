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
