# V10 continuous native within-episode event gain: bounded positive DATA candidate

Thomas-PC, native CPU, 2 January 2027, 09:35:22-09:41:12 CET; independent raw recount at 09:41:57. Source 242fd5edb27d65ccc12438d2bfcae46e07f7d88d. 96/96 arms, 61,440 train + 13,824 holdout, 1,128,960 native ticks, 75,264 future-event gate transactions; 5,898,240 native eligibility pairs, 895,162 output weight updates, 26,880 transient gains. All 12 seeds and all controls retained. No EVID or human scientific review.

| topology | arm | split | correct /576 | lowest seed /48 | unique output coverage /576 | conditional accuracy | silent |
|---|---|---|---:|---:|---:|---:|---:|
| original | native | A | 576 | 48 | 576 | 100.000% | 0 |
| original | native | B | 576 | 48 | 576 | 100.000% | 0 |
| original | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | fixed-high | A | 145 | 0 | 244 | 59.426% | 323 |
| partial-1 | fixed-high | B | 134 | 0 | 229 | 58.515% | 327 |
| partial-1 | fixed-high | C | 51 | 0 | 63 | 80.952% | 501 |
| partial-1 | learning-off | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | B | 0 | 0 | 2 | 0.000% | 574 |
| partial-1 | learning-off | C | 0 | 0 | 4 | 0.000% | 572 |
| partial-1 | matched | A | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | matched | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | matched | C | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native | A | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | reward-yoked | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | reward-yoked | B | 0 | 0 | 0 | undefined | 0 |
| partial-1 | reward-yoked | C | 0 | 0 | 0 | undefined | 0 |
| partial-1 | shuffled-dose | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | shuffled-dose | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | shuffled-dose | C | 0 | 0 | 0 | undefined | 576 |

## Decision

Matched 576/576 in each A/B/C, 1728/1728 and each seed 48/48. Native partial and original C each 0/576; fixed-high C 51/576, shuffled-dose C 0/576. Negative controls learning-off/random-label/reward-yoked each 0/1728 correct, distinguish silence, ties and incorrect unique output. Worst-split mean gains 48,44.75,48/48; Holm p=.000732421875 each. All primary criteria met. Continuous native single episode: gain uses actually observed prior spikes, no availability mask, no replay/reset inside the 15-tick episode. Only not-yet-delivered event amplitudes changed; IDs, timing, multiplicity and persistent base weights unchanged. Engineered topology and explicit gain, external teacher reward, discrete episodes; neither learned gain nor endogenous logic, long-term continuous state, CUDA parity, arbitrary topology transfer or independent external replication demonstrated. V9 negative and V8 positive remain distinct.

## Retrospective signal diagnostic

Source-bound descriptive observations only; no causal intervention or independent repeat.

| topology | arm | split | mean input spikes | mean hidden spikes | mean output spikes | first silent stage counts |
|---|---|---|---:|---:|---:|---|
| original | native | A | 8.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | B | 6.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | fixed-high | A | 8.000 | 12.000 | 1.566 | {'output': 323, 'none': 253} |
| partial-1 | fixed-high | B | 6.000 | 11.653 | 1.533 | {'output': 327, 'none': 249} |
| partial-1 | fixed-high | C | 4.000 | 4.226 | 0.286 | {'output': 501, 'none': 75} |
| partial-1 | learning-off | A | 8.000 | 4.007 | 0.000 | {'output': 576} |
| partial-1 | learning-off | B | 6.000 | 4.326 | 0.003 | {'output': 574, 'none': 2} |
| partial-1 | learning-off | C | 4.000 | 4.226 | 0.007 | {'output': 572, 'none': 4} |
| partial-1 | matched | A | 8.000 | 4.007 | 4.392 | {'none': 576} |
| partial-1 | matched | B | 6.000 | 4.326 | 4.465 | {'none': 576} |
| partial-1 | matched | C | 4.000 | 4.226 | 4.441 | {'none': 576} |
| partial-1 | native | A | 8.000 | 4.007 | 3.896 | {'none': 576} |
| partial-1 | native | B | 6.000 | 3.606 | 3.710 | {'none': 576} |
| partial-1 | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | random-label | A | 8.000 | 4.007 | 0.000 | {'output': 576} |
| partial-1 | random-label | B | 6.000 | 4.326 | 0.000 | {'output': 576} |
| partial-1 | random-label | C | 4.000 | 4.226 | 0.000 | {'output': 576} |
| partial-1 | reward-yoked | A | 8.000 | 4.007 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | B | 6.000 | 4.326 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | C | 4.000 | 4.226 | 6.000 | {'none': 576} |
| partial-1 | shuffled-dose | A | 8.000 | 9.177 | 0.000 | {'output': 576} |
| partial-1 | shuffled-dose | B | 6.000 | 6.460 | 0.000 | {'output': 576} |
| partial-1 | shuffled-dose | C | 4.000 | 2.583 | 0.000 | {'output': 374, 'hidden': 202} |

Freeze: d7c065553cc3e35ecc8747490208d125483bdd5509433f65f768fe53e0a5fee2; analysis: df4aaebd36735e4e58663c1e8c0f8e4337fe9f286680c6805e1ab593f53005a3; recount: 87de0b5a5312d4b397e4a5c95434468ee2a3ad6cf10c16bec3dc4467d1e57c54; descriptive diagnosis: 0e39d3fac7bb16cb917852a359cc4c7123512961f5ce3332dfa73034c5255b07.
