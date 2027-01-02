# FLUT002 reference stability/plasticity: adaptive radius composite negative

Thomas-PC 2 January 2027 09:25:47-09:25:57 CET, 288/288 full factorial arms; 55,296 training observations, 82,944 holdout queries, 138,240 raw rows. Twelve fresh seeds, 24 variants (3 metrics,2 formation,2 radius policies,2 membership thresholds), all independently reconstructed including every prototype assignment and state transition. CPU reference only, no native SNN.

| distance | formation | radius | min membership | old before accuracy | old after accuracy | new accuracy | final categories | mixed categories |
|---|---|---|---:|---:|---:|---:|---:|---:|
| chebyshev | centroid | adaptive | 1 | 100.000% | 99.045% | 87.413% | 17.333 | 4.083 |
| chebyshev | centroid | adaptive | 16384 | 100.000% | 99.740% | 96.181% | 20.500 | 2.500 |
| chebyshev | centroid | fixed | 1 | 100.000% | 100.000% | 94.184% | 23.333 | 1.000 |
| chebyshev | centroid | fixed | 16384 | 100.000% | 99.826% | 96.701% | 26.083 | 1.083 |
| chebyshev | ema | adaptive | 1 | 100.000% | 89.149% | 79.340% | 16.333 | 3.750 |
| chebyshev | ema | adaptive | 16384 | 100.000% | 94.965% | 94.444% | 20.417 | 2.000 |
| chebyshev | ema | fixed | 1 | 100.000% | 97.483% | 95.226% | 22.833 | 0.917 |
| chebyshev | ema | fixed | 16384 | 100.000% | 99.826% | 97.135% | 26.000 | 1.083 |
| manhattan | centroid | adaptive | 1 | 99.045% | 99.479% | 70.573% | 14.167 | 5.167 |
| manhattan | centroid | adaptive | 16384 | 100.000% | 98.177% | 87.760% | 17.833 | 4.167 |
| manhattan | centroid | fixed | 1 | 100.000% | 99.913% | 91.493% | 20.417 | 1.583 |
| manhattan | centroid | fixed | 16384 | 100.000% | 100.000% | 93.056% | 23.250 | 1.417 |
| manhattan | ema | adaptive | 1 | 99.219% | 91.493% | 65.972% | 14.500 | 5.167 |
| manhattan | ema | adaptive | 16384 | 100.000% | 85.503% | 76.997% | 16.667 | 3.917 |
| manhattan | ema | fixed | 1 | 100.000% | 87.760% | 91.146% | 19.000 | 1.750 |
| manhattan | ema | fixed | 16384 | 100.000% | 99.479% | 92.448% | 23.167 | 1.333 |
| rms | centroid | adaptive | 1 | 100.000% | 99.566% | 76.128% | 14.917 | 5.167 |
| rms | centroid | adaptive | 16384 | 100.000% | 99.045% | 91.667% | 18.250 | 3.750 |
| rms | centroid | fixed | 1 | 100.000% | 100.000% | 93.750% | 21.333 | 1.333 |
| rms | centroid | fixed | 16384 | 100.000% | 100.000% | 94.010% | 23.417 | 1.250 |
| rms | ema | adaptive | 1 | 100.000% | 92.014% | 70.660% | 15.000 | 4.917 |
| rms | ema | adaptive | 16384 | 100.000% | 88.281% | 80.729% | 17.083 | 3.417 |
| rms | ema | fixed | 1 | 100.000% | 89.410% | 94.184% | 19.833 | 1.167 |
| rms | ema | fixed | 16384 | 100.000% | 99.479% | 93.924% | 23.333 | 1.167 |

## Decision

Adaptive radius marginal new accuracy -12.4494 percentage points versus fixed, every seed below fixed, one-sided superiority p=1. Old-after marginal -3.0599 points; old noninferiority fails in several seeds. Adaptive uses fewer final categories (16.92 vs 22.67) but more mixed categories (4.00 vs 1.26), descriptive trade-off. Composite negative; no post-data selection of winning config. Scope limited to this checkerboard drift, not universal rejection of adaptive novelty. No human review, native SNN, EVID or publication.

Freeze: fde9e4e338a0523610027ff7fdd05421da2a04ae61df67295cfa6dff2529911d; raw: 69a1c434436d3741eac2df75b92b334f0cac32d22289ae52049443ee75d55b90; independent recount: f6c1c4edde6c2bf536a8b03ca987d20684541ff6de2e81eb2b074492cc2553b5; run receipt: 7a75da34b01bf4f006e616621362a56d8bed3b1a0f2296ef7962f06dc37458c1.
