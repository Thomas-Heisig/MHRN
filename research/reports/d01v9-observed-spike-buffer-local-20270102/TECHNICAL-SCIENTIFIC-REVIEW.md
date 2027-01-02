# V9 observed-spike buffer: strong partial result, primary composite negative

Thomas-PC, native CPU, 2 January 2027, 09:18:12-09:25:04 CET; independent raw recount at 09:25:45. Source 6cc67715c09469e9e048d1ef7bf981789df6e442. 96/96 arms, 61,440 train + 13,824 holdout, 1,128,960 native ticks, 225,792 observation +903,168 replay, 75,264 observed/replayed pairs exact. 5,898,240 native eligibility pairs; 893,494 output weight updates; 26,880 transient gains. All 12 seeds and all controls retained. No EVID or human scientific review.

| topology | arm | split | correct /576 | lowest seed /48 | unique output coverage /576 | conditional accuracy | silent |
|---|---|---|---:|---:|---:|---:|---:|
| original | native | A | 576 | 48 | 576 | 100.000% | 0 |
| original | native | B | 576 | 48 | 576 | 100.000% | 0 |
| original | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | fixed-high | A | 192 | 0 | 250 | 76.800% | 322 |
| partial-1 | fixed-high | B | 192 | 0 | 252 | 76.190% | 323 |
| partial-1 | fixed-high | C | 30 | 0 | 30 | 100.000% | 546 |
| partial-1 | learning-off | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | matched | A | 564 | 36 | 564 | 100.000% | 12 |
| partial-1 | matched | B | 564 | 36 | 564 | 100.000% | 12 |
| partial-1 | matched | C | 564 | 36 | 564 | 100.000% | 12 |
| partial-1 | native | A | 564 | 36 | 564 | 100.000% | 12 |
| partial-1 | native | B | 554 | 36 | 554 | 100.000% | 22 |
| partial-1 | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | reward-yoked | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | reward-yoked | B | 0 | 0 | 0 | undefined | 0 |
| partial-1 | reward-yoked | C | 0 | 0 | 0 | undefined | 0 |
| partial-1 | shuffled-dose | A | 0 | 0 | 7 | 0.000% | 569 |
| partial-1 | shuffled-dose | B | 0 | 0 | 3 | 0.000% | 573 |
| partial-1 | shuffled-dose | C | 0 | 0 | 0 | undefined | 576 |

## Decision

Matched observed-spike gain 564/576 each A/B/C, 1,692/1,728 (97.92%); eleven seeds perfect, seed43108 36/48 in A/B/C (A/B per-seed prereg threshold 44, C threshold36). All actual input-spike replay pairs exact, no availability mask to gain, negative controls 0/1,728 each. Worst-split mean gains 47,44.5833,47/48 vs native, fixed-high and shuffled-dose; all Holm p=.000732421875. Composite negative, no selective exclusion. Causal buffered acquisition/replay, not autonomous or continuous-state control. V8 positive result separate, not overturned.

## Retrospective signal diagnostic

Source-bound descriptive observations only. Seed43108 fails all 36 instances of truth row (0,1), across every dropout split; native hidden correct feature has four spikes (occasionally one other group), output completely silent. All others correct, no absent hidden feature. Last-stage readout failure observed, causal origin not tested. No new experiment on failed seed.

| topology | arm | split | mean input spikes | mean hidden spikes | mean output spikes | first silent stage counts |
|---|---|---|---:|---:|---:|---|
| original | native | A | 8.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | B | 6.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | fixed-high | A | 8.000 | 12.000 | 1.552 | {'output': 322, 'none': 254} |
| partial-1 | fixed-high | B | 6.000 | 11.734 | 1.545 | {'output': 323, 'none': 253} |
| partial-1 | fixed-high | C | 4.000 | 4.215 | 0.115 | {'output': 546, 'none': 30} |
| partial-1 | learning-off | A | 8.000 | 4.003 | 0.000 | {'output': 576} |
| partial-1 | learning-off | B | 6.000 | 4.252 | 0.000 | {'output': 576} |
| partial-1 | learning-off | C | 4.000 | 4.215 | 0.000 | {'output': 576} |
| partial-1 | matched | A | 8.000 | 4.003 | 4.333 | {'none': 564, 'output': 12} |
| partial-1 | matched | B | 6.000 | 4.252 | 4.396 | {'none': 564, 'output': 12} |
| partial-1 | matched | C | 4.000 | 4.215 | 4.384 | {'none': 564, 'output': 12} |
| partial-1 | native | A | 8.000 | 4.003 | 3.995 | {'none': 564, 'output': 12} |
| partial-1 | native | B | 6.000 | 3.642 | 3.807 | {'none': 554, 'output': 22} |
| partial-1 | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | random-label | A | 8.000 | 4.003 | 0.000 | {'output': 576} |
| partial-1 | random-label | B | 6.000 | 4.252 | 0.000 | {'output': 576} |
| partial-1 | random-label | C | 4.000 | 4.215 | 0.000 | {'output': 576} |
| partial-1 | reward-yoked | A | 8.000 | 4.003 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | B | 6.000 | 4.252 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | C | 4.000 | 4.215 | 6.000 | {'none': 576} |
| partial-1 | shuffled-dose | A | 8.000 | 9.050 | 0.012 | {'output': 569, 'none': 7} |
| partial-1 | shuffled-dose | B | 6.000 | 6.526 | 0.005 | {'output': 573, 'none': 3} |
| partial-1 | shuffled-dose | C | 4.000 | 2.630 | 0.000 | {'hidden': 196, 'output': 380} |

Bounded DATA candidate negative composite with strong scoped partial result. Next isolate one continuous native event-gain gate (no acquisition copy/replay); separate later readout recruitment if robust XOR still fails.

Freeze: f90477abec4a010e9e0c72d270eae47da78da401ce5144d86c48680d8c60f223; analysis: d31bff2540ed016eef2af98240733e5ecb171c79b47403801e93ceabe1b83125; recount: ddd1462b9174f5c49445935c2f518fef73174df8cfd4ff33adf91cea7f18476c; descriptive diagnosis: 72bdbcdb0b8257d96fdb0485a2ab559866308832033935a77014e110237c1392; seed diagnostic: e616e162bbd3882d295b6167a6e55f0acbcd0b1dc2319fc1af2efaa3b4c9d2dc.
