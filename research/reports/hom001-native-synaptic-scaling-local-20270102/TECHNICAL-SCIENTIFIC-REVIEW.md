# HOM001: native synaptic rate homeostasis — predeclared primary criteria met

2 January 2027, 06:10:58–06:11:13 CET; independently recounted 06:11:14. Thomas-PC CPU; source `0a929268c3031413fcf072aa2fa3b2ab85b78ac6`. 36/36 arms, 64,800 native ticks, 58,904 total spikes, 648 weight update windows and 62,208 edge-before/after/factor rows. 12 distinct seeds, collision audit 671 unique existing metadata entries; 32 native Izhikevich neurons, 96 excitatory synapses per arm. 2,990 passed/75 skipped local QA, all four static checks.

## Predeclared endpoint

Target 20 Hz. Equal per-target mean absolute rate error over last 300 ms of three 600-ms phases. Closed-Live uses own observed spikes; fixed-off factor 1; Open-Yoked replays factors of next prespecified distinct seed. All fixed equal wiring/stimuli within seeds; no reward, teacher, STDP, intrinsic homeostasis, intrinsic threshold adaptation, growth or pruning.

| Comparator | Closed error Hz | Control error Hz | Improvement | Holm p |
|---|---:|---:|---:|---:|
| off_fixed | 2.368827 | 10.131173 | 76.6184% | 0.00048828125 |
| open_yoked | 2.368827 | 6.057099 | 60.8917% | 0.00048828125 |

Both >=20% improvement thresholds met; both Holm-adjusted p=0.00048828125 (exact paired one-sided signflip p=0.000244140625 each). All 12 closed seeds non-silent in all three measured phases. Paired per-seed errors:

| Seed | Fixed off | Closed Live | Open Yoked |
|---:|---:|---:|---:|
| 42101 | 10.509259 | 2.685185 | 5.509259 |
| 42102 | 7.453704 | 2.314815 | 6.574074 |
| 42103 | 9.490741 | 2.361111 | 5.509259 |
| 42104 | 11.296296 | 2.314815 | 5.694444 |
| 42105 | 12.361111 | 2.407407 | 5.694444 |
| 42106 | 10.416667 | 2.546296 | 6.064815 |
| 42107 | 12.129630 | 2.824074 | 5.972222 |
| 42108 | 10.370370 | 2.500000 | 7.037037 |
| 42109 | 9.675926 | 2.175926 | 5.185185 |
| 42110 | 10.231481 | 2.083333 | 6.851852 |
| 42111 | 6.851852 | 1.712963 | 5.879630 |
| 42112 | 10.787037 | 2.500000 | 6.712963 |

## Interpretation boundary

Actual native synaptic weight control reduced the target-rate error in this small isolated feedforward circuit versus matched fixed weights and non-contingent replay. This is a genuine bounded positive DATA candidate; not an already accepted EVID, human review, biological validation, autonomous thought, general recurrent stability or CUDA parity. The newly implemented reference is not automatically attached to the canonical runtime; threshold/energy homeostasis and synaptic homeostasis remain distinct. The six old HOM001 audits remain preserved as non-measurements. Further fresh tests on larger/recurrent networks and engineering integration are necessary.

Freeze `c408f4c64d5c8da923aabca402c76d75437e30224f822e918f443d8c3866947a`; analysis `7e8da7da8dc0438e7b0117508d14a4d56c2845a0b057629387eabb73312377f3`; independent recount `258f079bb78464914a4562f8464e4267306c3706106ba0eb5b6ae99905107495`.
