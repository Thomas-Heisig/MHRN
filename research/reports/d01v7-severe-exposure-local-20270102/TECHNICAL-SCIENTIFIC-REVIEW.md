# V7 severe exposure: robustness trade-off, composite criterion not met

Thomas-PC, native CPU, 2 January 2027, 08:38:39-08:44:47 CET; independent raw recount at 08:45:29. Source 6b023e20224467526d289ea3f3a777ed0e9eef46. 108/108 arms; 69,120 training and 15,552 holdout episodes; 1,016,064 native ticks; 6,635,520 independently recounted eligibility traces; 943,577 native output updates; 8,640 scaling windows and 1,105,920 edge rows; 47,688 actual afferent weight changes. Every closed seed changed afferent weights. All 12 seeds and all controls retained. No EVID or human review.

| topology | arm | split | correct /576 | lowest seed /48 | unique output coverage /576 | accuracy conditional on unique output | silent |
|---|---|---|---:|---:|---:|---:|---:|
| original | native | A | 576 | 48 | 576 | 100.000% | 0 |
| original | native | B | 576 | 48 | 576 | 100.000% | 0 |
| original | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | closed | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | closed | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | closed | C | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | closed-no-severe | A | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | closed-no-severe | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | closed-no-severe | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | learning-off | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | learning-off | B | 0 | 0 | 11 | 0.000% | 565 |
| partial-1 | learning-off | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | native | A | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | native-no-severe | A | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native-no-severe | B | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | native-no-severe | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | open-yoked | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | open-yoked | B | 570 | 42 | 570 | 100.000% | 0 |
| partial-1 | open-yoked | C | 576 | 48 | 576 | 100.000% | 0 |
| partial-1 | random-label | A | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | B | 0 | 0 | 0 | undefined | 576 |
| partial-1 | random-label | C | 0 | 0 | 0 | undefined | 576 |
| partial-1 | reward-yoked | A | 0 | 0 | 0 | undefined | 0 |
| partial-1 | reward-yoked | B | 12 | 0 | 24 | 50.000% | 0 |
| partial-1 | reward-yoked | C | 21 | 0 | 33 | 63.636% | 5 |

## Decision

Partial closed C 576/576 versus partial fixed-native and closed-no-severe 0/576 (both paired gain 48/48, Holm p=0.000732421875). Open-yoked also C 576/576 (gain 0, Holm p=1). Both scaled severe-exposure arms A 0/576, no unique output; B closed 576/576, open-yoked 570/576. The preregistered composite fails: severe-drop robustness is gained at expense of intact inputs, and closed-loop benefit over donor-yoked is not established. Correct outcomes depend on supervised reward and engineered native graph; no autonomous formation or universal robustness.

## Retrospective signal diagnostic

Source-bound descriptive observations, not a new experiment or a causal attribution. All recorded data preserved.

| topology | arm | split | mean input spikes | mean hidden spikes | mean output spikes | first silent stage counts |
|---|---|---|---:|---:|---:|---|
| original | native | A | 8.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | B | 6.000 | 4.000 | 4.104 | {'none': 576} |
| original | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | closed | A | 8.000 | 11.583 | 6.000 | {'none': 576} |
| partial-1 | closed | B | 6.000 | 4.297 | 4.569 | {'none': 576} |
| partial-1 | closed | C | 4.000 | 3.719 | 4.375 | {'none': 576} |
| partial-1 | closed-no-severe | A | 8.000 | 4.417 | 4.750 | {'none': 576} |
| partial-1 | closed-no-severe | B | 6.000 | 4.000 | 4.667 | {'none': 576} |
| partial-1 | closed-no-severe | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | learning-off | A | 8.000 | 11.583 | 6.000 | {'none': 576} |
| partial-1 | learning-off | B | 6.000 | 4.297 | 0.019 | {'output': 565, 'none': 11} |
| partial-1 | learning-off | C | 4.000 | 3.719 | 0.000 | {'output': 576} |
| partial-1 | native | A | 8.000 | 4.003 | 3.911 | {'none': 576} |
| partial-1 | native | B | 6.000 | 3.627 | 3.778 | {'none': 576} |
| partial-1 | native | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | native-no-severe | A | 8.000 | 4.003 | 4.538 | {'none': 576} |
| partial-1 | native-no-severe | B | 6.000 | 3.627 | 4.413 | {'none': 576} |
| partial-1 | native-no-severe | C | 4.000 | 0.000 | 0.000 | {'hidden': 576} |
| partial-1 | open-yoked | A | 8.000 | 11.458 | 6.000 | {'none': 576} |
| partial-1 | open-yoked | B | 6.000 | 4.352 | 4.479 | {'none': 576} |
| partial-1 | open-yoked | C | 4.000 | 3.684 | 4.208 | {'none': 576} |
| partial-1 | random-label | A | 8.000 | 11.583 | 0.000 | {'output': 576} |
| partial-1 | random-label | B | 6.000 | 4.297 | 0.000 | {'output': 576} |
| partial-1 | random-label | C | 4.000 | 3.719 | 0.000 | {'output': 576} |
| partial-1 | reward-yoked | A | 8.000 | 11.583 | 6.000 | {'none': 576} |
| partial-1 | reward-yoked | B | 6.000 | 4.297 | 5.938 | {'none': 576} |
| partial-1 | reward-yoked | C | 4.000 | 3.719 | 5.842 | {'none': 571, 'output': 5} |

DATA candidate for bounded negative composite interpretation, including positive C contrast and zero unique output coverage in A. No EVID, human review or scientific superiority claim. No exclusions or post hoc changes to thresholds.

A further prospective study should distinguish rate normalization / saturation from credit allocation and use fresh seeds, fixed/yoked and learning-off controls. No train or test label should be used to adjust the sensor scaling.

Freeze: 9fab3c2a334abaf2cbbb9f77f7124a809f983fd9e17e0798549068fe2a9c9660; analysis: 89ded912564d2e135fef48dcda58f0b8aa44d5055e59a051e50a4eb6668c43cf; recount: 6c8fcee3d50d5cdd7393f88c04f7d9bd09b8ee8c5be2621f48ed8674e3da2cf0; descriptive diagnosis: 59bf01e5f82f6c5b23287bafedcf0e49097f66fe3af449ef83207e1ae7349fff.
