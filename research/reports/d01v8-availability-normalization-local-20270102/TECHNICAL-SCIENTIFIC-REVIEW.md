# V8 availability-conditioned gain: all preregistered primary criteria met

Thomas-PC, native CPU, 2 January 2027, 08:58:58-09:04:10 CET; independent raw recount at 09:04:46. Source ca51831b82109b7c05ff20e21927e3e74d128d72. 96/96 arms; 61,440 training and 13,824 holdout episodes; 903,168 native ticks, 5,898,240 independently recounted eligibility traces; 867,837 native output weight updates; 26,880 transient gain changes. All 12 seeds and all controls retained. No EVID or human scientific review.

| topology | arm | split | correct /576 | lowest seed /48 | unique output coverage /576 | conditional accuracy | silent |
|---|---|---|---:|---:|---:|---:|---:|
| original | native | A | 576 | 48 | 576 | 100.000% | 0 |
| original | native | B | 576 | 48 | 576 | 100.000% | 0 |
| original | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | fixed-high | A | 204 | 0 | 261 | 78.161% | 303 |
| partial-1 | fixed-high | B | 203 | 0 | 265 | 76.604% | 300 |
| partial-1 | fixed-high | C | 4 | 0 | 13 | 30.769% | 563 |
| partial-1 | learning-off | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | C | 0 | 0 | 0 | undefined | 576 |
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
| partial-1 | shuffled-dose | A | 0 | 0 | 6 | 0.000% | 570 |
| partial-1 | shuffled-dose | B | 0 | 0 | 3 | 0.000% | 573 |
| partial-1 | shuffled-dose | C | 0 | 0 | 0 | undefined | 576 |

## Decision

Matched gain solves all A/B/C 576/576 each, 1,728/1,728 unseen test episodes across twelve fresh seeds. Same partially rewired native topology and 96 output-only reward edges; fixed native/original native C 0/576. Fixed-high C 4/576; shuffled-dose C 0/576; learning-off, random label and reward-yoked all splits 0/576. Worst-split paired mean gain 48/48 vs native, 47.6667 vs fixed-high, 48 vs shuffled-dose, each Holm p=0.000732421875. All primary criteria and manipulation checks passed. This is a genuine bounded native reward-learned XOR task under known symmetric encoder availability metadata, not endogenous gain learning, unknown dropout detection, spontaneous organization, CUDA, or external replication. No human review or promotion. Prior V6 and V7 negative results remain unchanged.

## Retrospective signal diagnostic

Source-bound observations only, not a causal intervention.

| topology | arm | split | mean input spikes | mean hidden spikes | mean output spikes | first silent stage counts |
|---|---|---|---:|---:|---:|---|
| original | native | A | 8.000 | 4.000 | 4.146 | {'none': 576} |
| original | native | B | 6.000 | 4.000 | 4.146 | {'none': 576} |
| original | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | fixed-high | A | 8.000 | 12.000 | 1.703 | {'output': 303, 'none': 273} |
| partial-1 | fixed-high | B | 6.000 | 11.769 | 1.701 | {'output': 300, 'none': 276} |
| partial-1 | fixed-high | C | 4.000 | 4.188 | 0.054 | {'output': 563, 'none': 13} |
| partial-1 | learning-off | A | 8.000 | 4.005 | 0.000 | {'output': 576} |
| partial-1 | learning-off | B | 6.000 | 4.224 | 0.000 | {'output': 576} |
| partial-1 | learning-off | C | 4.000 | 4.188 | 0.000 | {'output': 576} |
| partial-1 | matched | A | 8.000 | 4.005 | 4.345 | {'none': 576} |
| partial-1 | matched | B | 6.000 | 4.224 | 4.427 | {'none': 576} |
| partial-1 | matched | C | 4.000 | 4.188 | 4.420 | {'none': 576} |
| partial-1 | native | A | 8.000 | 4.005 | 4.118 | {'none': 576} |
| partial-1 | native | B | 6.000 | 3.646 | 4.002 | {'none': 576} |
| partial-1 | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | random-label | A | 8.000 | 4.005 | 0.000 | {'output': 576} |
| partial-1 | random-label | B | 6.000 | 4.224 | 0.000 | {'output': 576} |
| partial-1 | random-label | C | 4.000 | 4.188 | 0.000 | {'output': 576} |
| partial-1 | reward-yoked | A | 8.000 | 4.005 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | B | 6.000 | 4.224 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | C | 4.000 | 4.188 | 6.000 | {'none': 576} |
| partial-1 | shuffled-dose | A | 8.000 | 9.366 | 0.010 | {'output': 570, 'none': 6} |
| partial-1 | shuffled-dose | B | 6.000 | 6.578 | 0.005 | {'output': 573, 'none': 3} |
| partial-1 | shuffled-dose | C | 4.000 | 2.505 | 0.000 | {'output': 364, 'hidden': 212} |

DATA candidate for bounded positive interpretation, no EVID/human decision; next prospective causally timed sensor-spike normalization must not read the known dropout mask or task labels.

Freeze: 538fc38de5514070f480b6e69b285324491a7f63eea4b48a03e97c0a7640346a; analysis: 2e86bda54f7c49d1d25c94ce8604bcbe27af2be2611db28c035c10a6a6293344; recount: 2a546460997f95ea3a03ee0c45112cd0e87172618e92b674f334ecd0dce3e544; descriptive diagnosis: 05d0a2841e4885be7437b8dc55436e6c1ac73917e5df1cd6084c560263da9caf.
