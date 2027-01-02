# V12 reward-learned gain: positive functional composite; secondary mechanisms not confirmed

Thomas-PC, native CPU, 2 January 2027, 11:48:40–11:52:11 CET; independently recounted at 11:52:46. Source b6edc395be7eb9115616701b99af6620066eec84. 12/12 seeds, 7,680 baseline, 6,912 diagnostic, 3,840 extra, 6,912 probe and 24,192 holdout episodes = 49,536. 743,040 native ticks, 49,536 transactions, 1,105,920 native eligibility pairs and 201,192 native weight updates. All seeds, outcomes and controls retained. No EVID or new human scientific review.

| calibration | policy | split | correct /576 | lowest seed /48 | unique outputs /576 | silent |
|---|---|---|---:|---:|---:|---:|
| adaptive | blind | A | 433 | 0 | 433 | 0 |
| adaptive | blind | B | 576 | 48 | 576 | 0 |
| adaptive | blind | C | 139 | 0 | 139 | 437 |
| adaptive | fixed-high | A | 0 | 0 | 0 | 0 |
| adaptive | fixed-high | B | 0 | 0 | 0 | 0 |
| adaptive | fixed-high | C | 576 | 48 | 576 | 0 |
| adaptive | learned-high | A | 576 | 48 | 576 | 0 |
| adaptive | learned-high | B | 576 | 48 | 576 | 0 |
| adaptive | learned-high | C | 576 | 48 | 576 | 0 |
| adaptive | learned-low | A | 576 | 48 | 576 | 0 |
| adaptive | learned-low | B | 576 | 48 | 576 | 0 |
| adaptive | learned-low | C | 573 | 46 | 573 | 3 |
| adaptive | off | A | 576 | 48 | 576 | 0 |
| adaptive | off | B | 576 | 48 | 576 | 0 |
| adaptive | off | C | 0 | 0 | 0 | 576 |
| adaptive | oracle | A | 576 | 48 | 576 | 0 |
| adaptive | oracle | B | 576 | 48 | 576 | 0 |
| adaptive | oracle | C | 576 | 48 | 576 | 0 |
| adaptive | shuffled | A | 144 | 0 | 144 | 0 |
| adaptive | shuffled | B | 384 | 0 | 384 | 0 |
| adaptive | shuffled | C | 425 | 0 | 425 | 151 |
| balanced | blind | A | 433 | 0 | 433 | 0 |
| balanced | blind | B | 576 | 48 | 576 | 0 |
| balanced | blind | C | 139 | 0 | 139 | 437 |
| balanced | fixed-high | A | 0 | 0 | 0 | 0 |
| balanced | fixed-high | B | 0 | 0 | 0 | 0 |
| balanced | fixed-high | C | 576 | 48 | 576 | 0 |
| balanced | learned-high | A | 576 | 48 | 576 | 0 |
| balanced | learned-high | B | 576 | 48 | 576 | 0 |
| balanced | learned-high | C | 576 | 48 | 576 | 0 |
| balanced | learned-low | A | 576 | 48 | 576 | 0 |
| balanced | learned-low | B | 576 | 48 | 576 | 0 |
| balanced | learned-low | C | 573 | 46 | 573 | 3 |
| balanced | off | A | 576 | 48 | 576 | 0 |
| balanced | off | B | 576 | 48 | 576 | 0 |
| balanced | off | C | 0 | 0 | 0 | 576 |
| balanced | oracle | A | 576 | 48 | 576 | 0 |
| balanced | oracle | B | 576 | 48 | 576 | 0 |
| balanced | oracle | C | 576 | 48 | 576 | 0 |
| balanced | shuffled | A | 144 | 0 | 144 | 0 |
| balanced | shuffled | B | 384 | 0 | 384 | 0 |
| balanced | shuffled | C | 425 | 0 | 425 | 151 |

## Decision

Both training variants learned-high 1,728/1,728 = 100.00%, no silent output, all twelve seeds and A/B/C per-seed thresholds met; oracle also 1,728/1,728 each. In both variants learned-low C 573/576 (three silent), A/B 576/576. Primary worst-split gains for adaptive learned-high over blind/shuffled/off 47.9167/40.1667/48.0 of 48, Holm p=.000732421875 each. Primary composite met.

## Prespecified secondary hypotheses not confirmed

Adaptive vs balanced oracle recruitment mean gain 0.0/48, p=1.0; high-vs-low action tie choice mean gain 0.25/48 in both variants, adjusted p=.5. Neither secondary threshold met. Do not claim adaptive allocation or high tie action as causal explanation for the V12 positive composite. Extra training budget shared; no no-extra matched arm for causal claim of budget size. V11 negative composite remains unchanged; fresh seeds, different protocol, not an identical replication.

The gain table uses external discrete feedback-driven action selection from actually observed spike count. Native synaptic output training uses engineered topology, scalar reward, probes and frozen holdout weights. No endogenous native gain learning, general autonomous XOR, CUDA, sustained cognition, external replication or EVID.

Freeze: 31fc44fc170de21e1af0b9ce4aca3140d9fb402ad603821703d51d92e1b6807a; analysis: b43901177267b84c47946cc929439f133b6bf841e539d84996ec137076f42de0; independent raw recount: 9d4f69d7da8be41cd65f943e4e00305b3f1dd3e4d0dd5f4c545a06234f99a1d7.
