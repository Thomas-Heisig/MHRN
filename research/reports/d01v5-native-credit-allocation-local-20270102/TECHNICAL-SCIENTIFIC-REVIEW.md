# V5 native credit allocation: preregistered composite not met

Thomas-PC, native CPU, 2 January 2027, 07:06:10–07:14:29 CET; independent raw recount at 07:15:24 CET. Source 74dc22717f12db92717a6db1d7736444fe0f5cf8. 168/168 arms; 107,520 training episodes, 16,128 holdout episodes; 2,304 pretraining guard probes (passed; maximum mean difference 0.416667, zero silence difference, equal median four). Full 1,511,424 native ticks including guard; 10,321,920 native eligibility trace pairs and 1,290,581 native weight updates independently recounted. No EVID or human review.

| topology | arm | split | correct /576 | lowest seed /48 | silent | row11 correct /144 |
|---|---|---|---:|---:|---:|---:|
| original | activity | A | 576 | 48 | 0 | 144 |
| original | activity | B | 576 | 48 | 0 | 144 |
| original | learning-off | A | 0 | 0 | 576 | 0 |
| original | learning-off | B | 0 | 0 | 576 | 0 |
| original | native | A | 576 | 48 | 0 | 144 |
| original | native | B | 576 | 48 | 0 | 144 |
| original | random-label | A | 0 | 0 | 576 | 0 |
| original | random-label | B | 0 | 0 | 576 | 0 |
| original | shuffled | A | 576 | 48 | 0 | 144 |
| original | shuffled | B | 576 | 48 | 0 | 144 |
| original | yoked | A | 0 | 0 | 0 | 0 |
| original | yoked | B | 0 | 0 | 0 | 0 |
| original | zero | A | 0 | 0 | 576 | 0 |
| original | zero | B | 0 | 0 | 576 | 0 |
| partial-1 | activity | A | 552 | 36 | 24 | 144 |
| partial-1 | activity | B | 552 | 36 | 24 | 144 |
| partial-1 | learning-off | A | 0 | 0 | 576 | 0 |
| partial-1 | learning-off | B | 0 | 0 | 576 | 0 |
| partial-1 | native | A | 574 | 46 | 2 | 144 |
| partial-1 | native | B | 566 | 38 | 10 | 144 |
| partial-1 | random-label | A | 0 | 0 | 576 | 0 |
| partial-1 | random-label | B | 0 | 0 | 576 | 0 |
| partial-1 | shuffled | A | 564 | 36 | 12 | 144 |
| partial-1 | shuffled | B | 564 | 36 | 12 | 144 |
| partial-1 | yoked | A | 24 | 0 | 12 | 12 |
| partial-1 | yoked | B | 33 | 0 | 12 | 21 |
| partial-1 | zero | A | 0 | 0 | 576 | 0 |
| partial-1 | zero | B | 0 | 0 | 576 | 0 |

## Decision

Original: native, activity and shuffled each 576/576 in A and B. Partial-1: activity 552/576 both (95.8333%), native 574/576 A and 566/576 B, shuffled 564/576 both. Activity seeds 42205 and 42206 yield 36/48 both splits; shuffled 42205 36/48; native42208 46/48 A and38/48 B. All partial row11 instances correct in these three arms; missing accuracy is not the earlier V4c2 row11 failure. Four primary Holm p=1; per-seed threshold fails. Off/zero/random-label zero correct; partial yoked 24/576 and33/576. The activity-dependent allocation did not improve robustness against native or shuffled under this frozen design; no general claim about all local credit rules, and no canonical integration. The full fixed graph learning result remains positive. Divergent training histories imply differing actual dose; matched candidate factors budget within each state only.

DATA candidate for bounded negative interpretation, no human review, no new EVID. All original native arrays, spike IDs, weight deltas, hashes, guard and progress retained.

Freeze `fd6cee5ac7290e640a287fe3ecd8ce9847bd5e6e11c5564017d8167525def571`; analysis `f66a1e3bff71abddc3140772a6cdc6fec750037e60f8f4b3da367dbb32e3718b`; recount `23d03741f3fc763d5dba9977186a4e8ab7e2b504f7823cd8451d1de7b9a1ff21`.
