# V11 reward-learned context-to-gain selection: negative composite, strong bounded partial result

Thomas-PC, native CPU, 2 January 2027, 10:33:26–10:34:47 CET; independently recounted at 10:34:59. Source e587701cc1bcd31dea76168183d70522437cca63. 12/12 seeds, 7,680 calibration + 3,456 probe + 10,368 holdout episodes; 322,560 native ticks, 21,504 gated transactions, 737,280 native eligibility pairs and 139,997 native weight updates. All seeds, outcomes and controls retained. No EVID or human scientific review.

| policy | split | correct /576 | lowest seed /48 | unique outputs /576 | silent |
|---|---|---:|---:|---:|---:|
| blind | A | 564 | 36 | 564 | 12 |
| blind | B | 564 | 36 | 564 | 12 |
| blind | C | 0 | 0 | 0 | 576 |
| fixed-high | A | 0 | 0 | 12 | 0 |
| fixed-high | B | 0 | 0 | 12 | 0 |
| fixed-high | C | 564 | 36 | 564 | 12 |
| learned | A | 564 | 36 | 564 | 12 |
| learned | B | 564 | 36 | 564 | 12 |
| learned | C | 561 | 36 | 561 | 15 |
| off | A | 564 | 36 | 564 | 12 |
| off | B | 564 | 36 | 564 | 12 |
| off | C | 0 | 0 | 0 | 576 |
| oracle | A | 564 | 36 | 564 | 12 |
| oracle | B | 564 | 36 | 564 | 12 |
| oracle | C | 564 | 36 | 564 | 12 |
| shuffled | A | 290 | 0 | 302 | 0 |
| shuffled | B | 420 | 0 | 420 | 12 |
| shuffled | C | 462 | 0 | 462 | 114 |

## Decision

Learned 1,689/1,728 = 97.74%, oracle 1,692/1,728 = 97.92%. Mean worst-split gains versus blind/off 46.75/48 and shuffled 27/48; Holm p=.000732421875, .000732421875, .00390625. These contrast criteria pass. Per-seed A and B thresholds (44/48) fail for both learned and oracle at seed 43501 (36/48), so the preregistered composite is negative. No exclusion, no retrospective correction or new EVID.

## Retrospective observation (not causal proof)

Seed 43501: all 36 missing outputs in each learned/oracle policy correspond to truth row (1,0). Oracle had four correct hidden-group spikes but no output in every one of those 36 holdouts. Readout failure is observed; cause not established. Seed 43502: three learned C misses (truth rows 00, 11, 01), context 2, learned gain 4/3 vs oracle 2, zero hidden and output spikes; matched oracle correct. In this seed the feedback table chooses the lower action on tied mean probe reward. That is a distinct generalization failure, not evidence that the gain table alone caused all failures. Test readout recruitment and tied-action robustness prospectively using fresh disjoint seeds and no holdout-driven selection.

The gain table is external discrete feedback-driven action selection from actually observed spike count; native weight learning follows an explicitly structured and calibrated output network. No endogenous native gain learning, general autonomous XOR, CUDA, sustained cognition, or external replication.

Freeze: 6628400633fbe3b8de5f3556365e79abf478c57252b1038f27dbe43d7c61c89c; analysis: 862d85a76ad8e584b70cce346a9251075d5d85e10204cb7426cb71ea7f6fbbf7; recount: f4f32693d7ce5500e73ba572cf4ef95e38bb6346426324ed2360257bf48c95a8; retrospective diagnosis: 7910ef9446e4c5c3aadae814e372b0556289cbd800b4bced5e12d679b240af8c.
