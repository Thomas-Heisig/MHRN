# V6 episodic afferent homeostasis: composite criterion not met

Thomas-PC, native CPU, 2 January 2027, 08:21:33–08:25:56 CET; independent raw recount at 08:26:26. Source 20d5bfa34d54f91974195e004c8c09e03e005077. 84/84 arms; 53,760 training and 12,096 holdout episodes; 790,272 native ticks; 5,160,960 independently recounted eligibility traces; 749,807 native output weight updates; 6,720 scaling windows, 860,160 edge rows and 2,160 actual afferent weight changes. Every closed seed changed afferent weights. All 12 seeds and all controls retained. No EVID or human review.

| topology | arm | split | correct /576 | lowest seed /48 | silent |
|---|---|---|---:|---:|---:|
| original | native | A | 576 | 48 | 0 |
| original | native | B | 576 | 48 | 0 |
| original | native | C | 0 | 0 | 576 |
| partial-1 | closed | A | 576 | 48 | 0 |
| partial-1 | closed | B | 576 | 48 | 0 |
| partial-1 | closed | C | 0 | 0 | 576 |
| partial-1 | learning-off | A | 0 | 0 | 576 |
| partial-1 | learning-off | B | 0 | 0 | 576 |
| partial-1 | learning-off | C | 0 | 0 | 576 |
| partial-1 | native | A | 576 | 48 | 0 |
| partial-1 | native | B | 576 | 48 | 0 |
| partial-1 | native | C | 0 | 0 | 576 |
| partial-1 | open-yoked | A | 576 | 48 | 0 |
| partial-1 | open-yoked | B | 576 | 48 | 0 |
| partial-1 | open-yoked | C | 0 | 0 | 576 |
| partial-1 | random-label | A | 0 | 0 | 576 |
| partial-1 | random-label | B | 0 | 0 | 576 |
| partial-1 | random-label | C | 0 | 0 | 576 |
| partial-1 | reward-yoked | A | 0 | 0 | 0 |
| partial-1 | reward-yoked | B | 0 | 0 | 0 |
| partial-1 | reward-yoked | C | 0 | 0 | 576 |

## Decision

Original/native, partial/native, partial/closed and partial/open-yoked each achieve 576/576 in A and B. All seven arms score 0/576 in C, all outputs silent. Both paired C contrasts have mean gain 0 and Holm p=1. The frozen composite and superiority criteria fail. Controlled XOR learning on the engineered minimal rewiring under A/B is replicated, not self-organized logic or autonomous learning. Afferent scaling is active but no benefit in the held-out stronger dropout condition.

## Retrospective signal localization

Across **all 4,032 C holdouts**, exactly four sensory spikes per episode are observed (two active cells per input rail); the first silent layer is hidden: zero hidden and zero output spikes in every arm. This descriptively localizes the missing activity to hidden transmission/activation; no intervention or cause is asserted. C was not included in training. In A/B the four trained arms transmitted hidden spikes and achieved perfect output; learning-off and random labels are silent at readout despite hidden activity. A separate prospective severe-drop exposure and controlled homeostasis experiment is justified, without changing the existing V6 design or treating retrospective analysis as replication.

DATA candidate for bounded negative interpretation, no human review, no new EVID. All original native arrays, spike IDs, committed states, reward deltas and scaling edge rows intact.

Freeze: c17072ef68cb9a0a3472bc108fd93ebbe4ff92976704efd68af8a7d0badc6d8c; analysis: 6bf047d6ba06adda64ee287010ef98cbc50324a59ec84d0ce644f04ffa845e27; recount: 95296359b60f6507209ee3ef4cbc3147bbdc05704f9098a885babd87f64ee0c6; descriptive diagnosis: fb4bcfbc3854ace90eade9ec87432af9579dfc0c8ef709904419c86ef0421c0d.
