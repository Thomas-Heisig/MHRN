# A0 CPU membrane comparison — local technical review, 2027-01-01

## Outcome
Complete: 552/552 arms, 282624 observed 1 ms model steps, 112.2666908 s wall time,
134709970 bytes raw. No invalid arm, no missing observations, no source recheck
error. 48/48 alias groups matched. Gate-bound source 0ed7b2de; prior two failed
attempts remain separately archived. Independent programmatic recount verified
all individual raw and report SHA-256 files, exact predecessor and stimulus
receipt, finite states, spike timing, rates, extrema and trace hashes.
299/299 previously completed raw observations matched byte-for-byte, and their
state trace digests matched. This is same-host replay, not independent
authorship replication.

Matched named native/Playground pairs: 216; spike sequences equal 216/216;
215/216 exact voltage and spike sequences, one LIF comparison differed by
7.105427357601002e-15 in voltage (spike sequence still identical).
Aliases are not independent models. No GPU, learning, PAN feedback,
calibration or model superiority claim.

## Candidate selection: exploratory, not preregistered ranking

Mean spikes per 512-ms run across six fixed seeds:
| Profile | Step | Brief pulse | Frequency train | Silence |
| --- | ---: | ---: | ---: | ---: |
| RS | 12 | 11.5 | 3.33 | 0 |
| FS | 39.67 | 14.67 | 8.17 | 0 |
| LTS | 26.83 | 15.5 | 7.83 | 0 |
| Resonator | 40.67 | 17 | 14.67 | 1 |
| HH Na/K/Ca | 23 | 8 | 14.67 | 0 |

Prospective heterogeneous candidate RS+FS+LTS with optional bounded
resonator subgroup. Compare against same-size single-family configurations,
including RS-only, FS-only, LTS-only, and matched cold/active controls.
Resonator spontaneous spikes are an observed silence-waveform response, not
evidence of autonomous cognition. HH is a biophysical reference, not yet
a chosen scalable model. No inhibition ratio, weight rule, topology,
reward, temporal task or resource budget was tested in this experiment.
Freeze all such factors prospectively, do not infer optimality or learning
from spike counts. PAN/P0 remains separately scoped; no experiment launched
from this candidate interpretation.

Status: technical raw recount complete, pending human review; no EVID
promotion, no public data release.
