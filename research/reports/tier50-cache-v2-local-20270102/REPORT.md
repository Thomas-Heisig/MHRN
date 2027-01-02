# Native CPU ordered dirty adapter V2: Thomas-PC

Engineering verification; not EVID. V2 completed 07:00:43 CET, 2 January 2027. Source c1a1d2e4bc8234b419ac0f6689dade6dfeaa01c7. 24 arms, 6,144 measured ticks + 768 warmup; 6 untimed exact comparison pairs (1,728 semantic tick digests, 36 full-state digests). No training. Earlier V2 mypy failure preserved, before freeze.

| Neurons | Median paired wall-span reduction | >20ms off | >20ms on | Strict finite all-six criterion |
|---:|---:|---:|---:|---|
| 5000 | 17.9558% | 10 | 12 | neither |
| 10000 | 18.3052% | 1536 | 200 | neither |

Predeclared optimization criterion **not met**: 5,000-neuron deadline misses increased from 10 to 12 despite marked wall-span reduction. At 10,000, misses fell from 1,536 to 200 but remained nonzero. No canonical adoption, no sustained real-time claim; preserve experiment-only adapter branch. Exact state and spike parity are engineering results, not evidence of learning.

Freeze 77ac82b2b0303637c8c3867165378d8bccf007ea349efba24c0cd5d70fe941c2; analysis 537554c8cd66a73e0c56a135a30ee88b86b41868cea3518273e7300631e1bff8; independent recount a9b24b2016569106fc81a0f4be6305b83c86fc67f888070127eba7d62ded0784.
