# Native CPU deadline reference: Thomas-PC

2 January 2027, 05:58:40–06:05:19 CET. Source `d53a94f6d59db7bf22423b6d7139b0aedc87d0ba`; exact independent recount at 06:05:19. 18 isolated sequential arms, three seeds per size, 576 warmup + 4,608 measured native ticks, no dropped ticks. Four outgoing edges per neuron, no training or EVID.

## Raw wall interval metrics per seed

| Neurons | Seed | Achieved ticks/s | Mean ms | p50 ms | p95 ms | p99 ms | max ms | >20ms | Events | sampled RSS MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 42001 | 3379.47 | 0.296 | 0.286 | 0.333 | 0.492 | 0.765 | 0 | 2714 | 54.70 |
| 128 | 42002 | 3477.83 | 0.287 | 0.282 | 0.315 | 0.395 | 0.469 | 0 | 2350 | 54.66 |
| 128 | 42003 | 3386.82 | 0.295 | 0.288 | 0.342 | 0.468 | 0.711 | 0 | 2455 | 54.69 |
| 1024 | 42001 | 471.46 | 2.121 | 2.069 | 2.466 | 2.765 | 4.623 | 0 | 20195 | 58.22 |
| 1024 | 42002 | 474.20 | 2.109 | 2.086 | 2.277 | 2.793 | 3.672 | 0 | 19665 | 58.12 |
| 1024 | 42003 | 459.66 | 2.175 | 2.100 | 2.517 | 3.274 | 8.786 | 0 | 19442 | 58.00 |
| 5000 | 42001 | 89.45 | 11.180 | 10.857 | 11.886 | 19.123 | 28.292 | 2 | 97066 | 74.51 |
| 5000 | 42002 | 90.18 | 11.088 | 10.769 | 11.793 | 20.237 | 28.959 | 4 | 95493 | 74.61 |
| 5000 | 42003 | 89.34 | 11.193 | 10.893 | 11.853 | 15.812 | 29.041 | 2 | 99121 | 74.68 |
| 10000 | 42001 | 42.37 | 23.601 | 23.022 | 25.950 | 33.281 | 57.953 | 256 | 161089 | 90.48 |
| 10000 | 42002 | 42.82 | 23.355 | 22.811 | 25.335 | 33.167 | 56.927 | 256 | 158811 | 90.41 |
| 10000 | 42003 | 42.74 | 23.395 | 22.837 | 25.585 | 32.665 | 56.236 | 256 | 163622 | 90.58 |
| 25000 | 42001 | 15.74 | 63.524 | 62.634 | 67.736 | 81.153 | 147.867 | 256 | 207678 | 153.30 |
| 25000 | 42002 | 15.44 | 64.746 | 63.743 | 71.459 | 90.522 | 141.261 | 256 | 271439 | 153.67 |
| 25000 | 42003 | 15.65 | 63.905 | 63.150 | 69.307 | 85.685 | 142.400 | 256 | 216280 | 153.62 |
| 100000 | 42001 | 3.07 | 325.282 | 321.786 | 344.252 | 382.174 | 599.963 | 256 | 277414 | 450.80 |
| 100000 | 42002 | 3.08 | 324.414 | 321.832 | 338.301 | 365.423 | 597.065 | 256 | 338680 | 451.01 |
| 100000 | 42003 | 3.07 | 325.559 | 321.595 | 349.932 | 372.098 | 630.578 | 256 | 280230 | 449.87 |

## Decision

128 and 1,024 neurons pass the predeclared finite-window criterion on all 3 seeds, largest observed passing size 1,024. 5,000 has average 89.34–90.18 ticks/s but eight measured deadline violations (2+4+2) across 768 ticks, so fails strict zero-miss criterion. 10,000 achieves 42.37–42.82 ticks/s; 25,000 15.44–15.74; 100,000 3.07–3.08. All three of the latter sizes miss all 768 measured deadlines. This is a finite 256-tick window only; not a sustained real-time guarantee, hardware-independent throughput or neuron capacity statement. No energy or bandwidth measurement, CPU process time/RSS sampled, no CUDA or performance extrapolation.

Next optimization: profile per-stage native CPU step and recording/poststep overhead at 5k and 10k; maintain full state, exact spike semantics and all per-tick records. Use a fresh matched schedule and longer sustained runs with complete resource/gate records. Separate CUDA parity scope, no shortcut by silently dropping ticks.

Freeze `abcf81e8371241b91c120a3c63e7be9480844e167e3bb27cd38aeb99f5e7b97d`; analysis `3198dddc7cf66d200402c2004b75eeb3caae34700332b9e7eb66ef19311d109e`; recount `bdc4de5c22239b249be21d86e4c37c2b4b35ee7057173b365ba1c410e553736b`. Initial type-check and orchestration failure logs preserved.
