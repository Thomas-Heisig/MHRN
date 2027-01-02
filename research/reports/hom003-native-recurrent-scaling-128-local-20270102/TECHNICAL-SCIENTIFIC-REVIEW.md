# HOM003: 128-neuron recurrent native synaptic rate homeostasis — predeclared primary criteria met

2 January 2027, 07:49:02–07:49:53 CET; independently recounted 07:49:58. Thomas-PC CPU; source `463816b415a60c3a1927723cf380c35e670fac49`. 36/36 arms, 64,800 native ticks, 237,858 total spikes; 198,989 recurrent delivered events, 648 weight update windows and 248,832 edge-before/after/factor rows. 12 fresh seeds (42601–42612), collision audit 688 unique existing metadata; 128 native Izhikevich neurons, 576 excitatory synapses (384 source afferents, 192 fixed recurrent ring edges) per arm. Full 3,007 passed/75 skipped, all four static and publication/governance checks.

## Predeclared endpoint

Target 20 Hz. Equal per-target mean absolute rate error over last 300 ms of three 600-ms phases. Closed-Live uses own observed spikes; fixed-off factor 1; Open-Yoked replays factors of next prespecified distinct seed. Matched wiring/stimuli within seeds; no reward, teacher, STDP, intrinsic homeostasis, intrinsic threshold adaptation, growth or pruning. Exact poststep native voltages/adaptation array hashes, actual spike IDs, edge weights and RSS per window preserved.

| Comparator | Closed error Hz | Control error Hz | Improvement | Holm p |
|---|---:|---:|---:|---:|
| off_fixed | 2.432485 | 9.009452 | 73.0007% | 0.00048828125 |
| open_yoked | 2.432485 | 5.920139 | 58.9117% | 0.00048828125 |

Both >=20% improvement thresholds met; both Holm-adjusted p=0.00048828125 (exact paired one-sided signflip p=0.000244140625 each). All 12 closed seeds non-silent in all three measured phases. Paired per-seed errors:

| Seed | Fixed off | Closed Live | Open Yoked |
|---:|---:|---:|---:|
| 42601 | 9.675926 | 2.500000 | 5.891204 |
| 42602 | 8.819444 | 2.256944 | 6.238426 |
| 42603 | 9.733796 | 2.766204 | 6.168981 |
| 42604 | 9.155093 | 2.488426 | 5.092593 |
| 42605 | 8.622685 | 2.349537 | 6.134259 |
| 42606 | 8.275463 | 2.280093 | 6.990741 |
| 42607 | 9.143519 | 2.581019 | 5.798611 |
| 42608 | 8.888889 | 2.303241 | 4.895833 |
| 42609 | 9.247685 | 2.534722 | 5.925926 |
| 42610 | 8.541667 | 2.407407 | 5.682870 |
| 42611 | 8.819444 | 2.268519 | 6.122685 |
| 42612 | 9.189815 | 2.453704 | 6.099537 |

## Interpretation boundary

HOM001/HOM002 feedforward results extended to this tested fixed bidirectional recurrent ring, with all 198,989 actual recurrent events reconstructed from observed spikes and delay. All 124,416 fixed recurrent weight rows match; recurrent delivery in every measured phase of each closed seed. This is not a matched causal feedforward/recurrent contrast; no general recurrent stability, biological truth, autonomous cognition, learning interaction, CUDA or external replication claim. No automatic canonical attachment or EVID, actual owner scientific review pending.

Freeze `9a991d54e5ef9cef79e8647ef6694fda53108fc78296f040021def1ebf69b17c`; analysis `0f0e13aca39ec970d6b4405d8d2fcb75f5dc93fde134a67f8dfb970ce7cfbc9a`; independent recount `4fc618b3272f55bec9ebea03ddd969c5132a1df46474738c90a62c067cbd01f9`.
