# HOM002: 128-neuron native synaptic rate homeostasis — predeclared primary criteria met

2 January 2027, 07:29:26–07:30:14 CET; independently recounted 07:30:19. Thomas-PC CPU; source `d5a16b078eb85cb21cf99ac7d7a68476adc10efc`. 36/36 arms, 64,800 native ticks, 236,299 total spikes, 648 weight update windows and 248,832 edge-before/after/factor rows. 12 fresh seeds (42501–42512), collision audit 684 unique existing metadata; 128 native Izhikevich neurons, 384 excitatory synapses per arm. Full 3,003 passed/75 skipped, all four static and publication/governance checks.

## Predeclared endpoint

Target 20 Hz. Equal per-target mean absolute rate error over last 300 ms of three 600-ms phases. Closed-Live uses own observed spikes; fixed-off factor 1; Open-Yoked replays factors of next prespecified distinct seed. Matched wiring/stimuli within seeds; no reward, teacher, STDP, intrinsic homeostasis, intrinsic threshold adaptation, growth or pruning. Exact poststep native voltages/adaptation array hashes, actual spike IDs, edge weights and RSS per window preserved.

| Comparator | Closed error Hz | Control error Hz | Improvement | Holm p |
|---|---:|---:|---:|---:|
| off_fixed | 2.458526 | 9.766590 | 74.8272% | 0.00048828125 |
| open_yoked | 2.458526 | 6.125579 | 59.8646% | 0.00048828125 |

Both >=20% improvement thresholds met; both Holm-adjusted p=0.00048828125 (exact paired one-sided signflip p=0.000244140625 each). All 12 closed seeds non-silent in all three measured phases. Paired per-seed errors:

| Seed | Fixed off | Closed Live | Open Yoked |
|---:|---:|---:|---:|
| 42501 | 9.386574 | 2.384259 | 6.076389 |
| 42502 | 9.942130 | 2.465278 | 6.226852 |
| 42503 | 9.398148 | 2.465278 | 6.087963 |
| 42504 | 8.738426 | 2.164352 | 5.972222 |
| 42505 | 9.467593 | 2.361111 | 6.458333 |
| 42506 | 10.104167 | 2.453704 | 5.914352 |
| 42507 | 10.659722 | 2.685185 | 5.810185 |
| 42508 | 9.849537 | 2.465278 | 5.671296 |
| 42509 | 9.930556 | 2.604167 | 6.435185 |
| 42510 | 10.046296 | 2.303241 | 5.983796 |
| 42511 | 9.652778 | 2.534722 | 6.678241 |
| 42512 | 10.023148 | 2.615741 | 6.192130 |

## Interpretation boundary

HOM001 (32 cells) positive result confirmed at fourfold size with fresh seeds. This study is not a matched causal size contrast, and feedforward only; no general recurrent stability, biological truth, autonomous cognition, learning interaction, CUDA or external replication claim. No automatic canonical attachment or EVID, actual owner scientific review pending.

Freeze `f84d9839be299d7f7ec474ac698cdd898cf173f2466c5240da14e00a23ae65cc`; analysis `8d2e07c7a412609fbae0c2f62aeab44854a549f7bf21a66de3e770b8098cd420`; independent recount `e2e0c3c249e85c133ba0d47d7d414dfad58789f699699d9b1d73ed05b17d596f`.
