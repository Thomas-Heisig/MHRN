# R6 proposal: Memory tiers and 50 Hz real-time target

Status: prospective, unexecuted. Schedule only after native integration,
outstanding catalog experiments and independent result review. Select promising
models by held-out task performance and stability, not neuron count alone.

## RQ-TIER-001–005

1. Measure actual resident bytes per neuron, per synapse, per cluster and per
   gate state (including LUTs, eligibility, weights, adjacency, delay queues,
   allocator/alignment overhead, indexes, checkpoints and duplicate buffers).
2. At 50 Hz wall-clock target (20 ms per simulation tick), which validated
   configuration fits a sustained deadline on Thomas-PC? Report mean, p50,
   p95, p99 and max tick duration, missed deadlines, actual achieved rate,
   event count, energy where available, memory bandwidth and utilization.
   Do not silently drop ticks, compress logical time or omit state updates.
   The reported current rate below 40 Hz is an owner observation, not a
   measured benchmark here. At 40 Hz exactly, 50 Hz requires 25% more throughput.
3. Compare fully resident CPU, GPU and tiered GPU/CPU with matched seeds,
   initial state, graph, tick semantics and stimulus schedule. Compare
   100%, 10%, 5%, 1% active working sets; distinguish sparse events and
   state evolution of inactive neurons. No claim that sparse spikes
   automatically permit skipping membrane evolution or plasticity.
4. Evaluate asynchronous promotion, eviction and prefetch using measured
   PCIe and NVMe behavior, dirty-state writeback, bounded queues, hysteresis,
   activation latency, stalled ticks, cold lookup accuracy, lossless state
   and restart continuity. Storage-only dormant nodes are not processing.
5. Check whether scaling preserves self-organized activity, prediction,
   associative retrieval, compositional transfer and action selection on
   held-out tasks without answer leakage. Compare null/learning-off, matched
   small-network, shuffled feedback and oracle controls; no claim of thought.

## Sizing hypotheses, decimal units
GPU hot 10 GB, CPU warm 16 GB, SSD cold 900 GB are illustrative budgets,
not inspected free memory. For 115 B/neuron: 86.96M, 139.13M, 7.83B.
For 574 B/neuron: 17.42M, 27.87M, 1.57B. These are arithmetic upper bounds.
The two byte assumptions in the supplied note conflict; measure both
neuron-only and full graph footprint and publish the distinction.
Do not imply all stored states can execute at 50 Hz. 80M dense active
neurons at 50 Hz imply 4 billion neuron updates/second before synapses.

## Stage order
A. Complete native adapters, stable integration and all remaining existing
   experiments; independently review outcomes. No data loss or relabeling.
B. Freeze selection rule, workload, seeds, memory floors, runtime caps,
   matched references and expected outputs with owner review.
C. Run first promising candidates at 10k, 100k, 1M then 5M only when
   measured memory and sustained deadlines permit. Larger sizes conditional;
   abort at resource limits without destructive storage cleanup.
D. Add SSD cold tier only after lossless CPU/GPU state and replay parity,
   and measure cold state capacity separately from active working set.
E. Select the most capable stable topology and repeat on unseen stimuli/seeds;
   report negative outcomes and all missed deadlines. Training or autonomous
   behavior is not established by storage capacity or timing alone.

No formal launch or public release is authorized by this proposal.
