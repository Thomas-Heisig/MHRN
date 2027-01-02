# FLUT003 reference credit locality and reversal: negative composite

Thomas-PC 2 January 2027 09:42:02-09:42:07 CET, 504/504 reference arms, 76,608 episodes, 12 fresh seeds, all states independently reconstructed. Logical delay argument only, no native SNN.

| arm | delay | phase 1 correct /4 | phase 1 false /4 | phase 2 correct /4 | phase 2 false /4 | phase 2 false credit (sum, mean across seeds) |
|---|---:|---:|---:|---:|---:|---:|
| frequency | 1 | 4.00 | 4.00 | 4.00 | 4.00 | -262140.00 |
| frequency | 5 | 4.00 | 4.00 | 4.00 | 4.00 | -262140.00 |
| frequency | 20 | 4.00 | 4.00 | 4.00 | 4.00 | -262140.00 |
| frequency | 50 | 4.00 | 4.00 | 4.00 | 4.00 | -262116.00 |
| frequency | 100 | 4.00 | 4.00 | 4.00 | 4.00 | 0.00 |
| frequency | 200 | 4.00 | 4.00 | 4.00 | 4.00 | 0.00 |
| frequency | 201 | 4.00 | 4.00 | 4.00 | 4.00 | 0.00 |
| intrinsic-proxy | 1 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| intrinsic-proxy | 5 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| intrinsic-proxy | 20 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| intrinsic-proxy | 50 | 4.00 | 0.00 | 4.00 | 4.00 | -262116.00 |
| intrinsic-proxy | 100 | 4.00 | 0.00 | 4.00 | 4.00 | 0.00 |
| intrinsic-proxy | 200 | 4.00 | 0.00 | 4.00 | 4.00 | 0.00 |
| intrinsic-proxy | 201 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 1 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 5 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 50 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 100 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 200 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| no-feedback | 201 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| positive-only | 1 | 4.00 | 0.00 | 4.00 | 4.00 | 262140.00 |
| positive-only | 5 | 4.00 | 0.00 | 4.00 | 4.00 | 262140.00 |
| positive-only | 20 | 4.00 | 0.00 | 4.00 | 4.00 | 262140.00 |
| positive-only | 50 | 4.00 | 0.00 | 4.00 | 4.00 | 262140.00 |
| positive-only | 100 | 4.00 | 0.00 | 4.00 | 4.00 | 65504.00 |
| positive-only | 200 | 4.00 | 0.00 | 4.00 | 4.00 | 2016.00 |
| positive-only | 201 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| shuffled | 1 | 3.50 | 3.50 | 4.00 | 4.00 | 0.00 |
| shuffled | 5 | 3.50 | 3.50 | 4.00 | 4.00 | 0.00 |
| shuffled | 20 | 3.50 | 3.50 | 4.00 | 4.00 | -2730.08 |
| shuffled | 50 | 3.50 | 3.50 | 4.00 | 4.00 | 17748.50 |
| shuffled | 100 | 3.50 | 3.50 | 4.00 | 4.00 | 3411.67 |
| shuffled | 200 | 3.50 | 3.50 | 4.00 | 4.00 | 105.00 |
| shuffled | 201 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| signed | 1 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| signed | 5 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| signed | 20 | 4.00 | 0.00 | 4.00 | 4.00 | -262140.00 |
| signed | 50 | 4.00 | 0.00 | 4.00 | 4.00 | -262116.00 |
| signed | 100 | 4.00 | 0.00 | 4.00 | 4.00 | 0.00 |
| signed | 200 | 4.00 | 0.00 | 4.00 | 4.00 | 0.00 |
| signed | 201 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## Decision

All signed arms at logical delays 1 to 200 initially promote 4/4 relevant and 0/4 distractors. After reversal they promote 4/4 new and retain 4/4 obsolete, hence all 72 in-window composite tests fail; 12/12 expired (201) pass zero-credit/zero-promotion. no-feedback 0 and frequency-only promotes all eight from phase 1. Shuffled and externally supplied prediction errors reported as controls; proxy is not endogenous. Negative credit was computed locally within the registered expiry and decay, but promotion depends on historical positive episode counts, not present signed credit. This is a separate controlled reference failure, not a proof of causal loss in native SNN, real asynchronous transport, inhibition, pruning, or general binding. Next independently test reversible policy with retention of unrelated associations and frozen controls. No EVID or human review.

Freeze: 0a93fab0e193de6461dcfc641ae49091c2089735fa5f76fd393b253ffd5b7ce8; raw: 540313cac509b283675368ad874f03bb73a277cab39878f0f377e118764118e2; recount: e5088435fc7d60d050860a7d361c9016a16005c0dc649ceeb205633a0651f766; receipt: 2438ea23e18bf04c38feead2c8dc2a2a48c1a448e0f1d693e1dc48386b4fcbef.
