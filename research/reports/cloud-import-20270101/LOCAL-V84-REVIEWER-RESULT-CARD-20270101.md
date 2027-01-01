# MHRN V84 — reviewer-ready result card (1 January 2027)

**Candidate claim:** Under the fixed, supervised native synaptic learning protocol, four taught associations were retrieved exclusively from previously unseen 36-of-48 input masks at 0% and 25% shared active inputs, but not at 50%. The 50% failure is an output-selectivity limitation of this tested configuration, not an unavoidable ambiguity of the specified input patterns.

## Design and evidence

Frozen source: `cd2f242636b85256c2de35467c7a684fa70f7309` (0.6.0-alpha.9). Protocol `protocol-v84.json` SHA-256 `7b9f08d49c72cebb899da9dea0c9771d05680275ed7b4f94e3e4c77f072206ad`. Four classes, 192 input neurons, four spiking outputs, fixed 768 input-output weights initially 0.05, 24 labelled training presentations per class, 12 seeds and three overlap settings. No teacher, learning or reward at probe time. Primary endpoint: 25% overlap; 0% positive comparator and 50% stress condition are descriptive. All twelve seed-level criteria and five preplanned paired sign-flip comparisons against off/sham/initial/permuted and fixed chance passed (Holm-adjusted p = 0.00244140625). Reproduction on Thomas-PC WSL2/Python 3.12.3 used the same frozen source, with 36 arms and 88,128 native steps in the main run. All 41 raw/fixture/completion files byte-identical to the cloud original, same-team reproduction only.

| Shared active inputs | Probe type | Native exclusive correct | Native multiple outputs | Archived cue overlap score, correct : each wrong | Unique template maximum |
|---|---|---:|---:|---:|---:|
| 0/48 | Full | 48/48 | 0 | 48 : 0 | 48/48 |
| 0/48 | Masked (36) | 240/240 | 0 | 36 : 0 | 240/240 |
| 12/48 | Full | 48/48 | 0 | 48 : 12 | 48/48 |
| 12/48 | Masked (36) | 240/240 | 0 | 36 : 9 | 240/240 |
| 24/48 | Full | 0/48 | 48 | 48 : 24 | 48/48 |
| 24/48 | Masked (36) | 0/240 | 240 | 36 : 18 | 240/240 |

## Analytical check, verified against existing raw files — not a new experiment

Use one binary input template for each teacher-labelled output, reconstructed exclusively from the recorded training masks (all 24 per output identical). For each existing learned-arm probe, count the intersection between its active input set and each of the four stored training templates, then select the unique maximum. The frozen design retains exactly three quarters of the common and class-specific disjoint portions, without adding distractors. For overlap *k*, every full cue therefore has scores 48 vs *k* and every partial cue 36 vs 3*k*/4. A read-only post-hoc calculation on all 36 local raw JSON files verified all 864 probes, four templates per arm, and a unique correct maximum in every case; native correctness and multiple outputs were independently counted from the same raw files. The check is not a preregistered arm, native spike comparison, or evidence of equivalent compute/energy. It uses training labels, not probe labels to select the maximum. Probe expected labels were used solely to evaluate the already computed maximum. It does not show generalization to new classes, noise or arbitrary overlap geometries.

At 50%, nonmatching mean weight from unique inputs rises from 0.05 to 0.494823 and all 288 native learned-arm probes elicit multiple outputs; compatible with reduced selectivity/cross-talk, not proof of a particular causal mechanism. A conventional template lookup succeeds on this constrained task, so the result does not establish an advantage over existing algorithms. The next causal experiment should isolate inhibition/competition and update specificity, use frozen matched controls, and compare to a functional baseline with explicit resource accounting. No additional runs were started by this analysis.

## Reproduction handoff checklist (`#168` successor roadmap, PR #328)

Raw source bundle `MHRN-V84-Rohdaten.zip` SHA-256 `aedd8bb5fb56c979f725e101ef24c4a7fcba35fe3e0f488def8260125bbefb48`; local report `LOCAL-V84-20270101-REVIEW.md` and `LOCAL-V84-20270101-COMPARISON.json` record raw equality. Source freeze, protocol and original reviewer must be preserved; separate original failed preflights from valid measurements, and same-team from external reproduction. Prepare a public package only after owner review of scope and licenses; test the offline summary and independent clean environment installation, including the known Pillow issue. Separate data-analysis instructions from native execution instructions. No public dataset DOI, external reviewer contact, EVID, peer review or submission claimed. GitHub issue #168 was administratively closed and its remaining items moved to the canonical roadmap by PR #328; this card is a local contribution to the already-existing task, not a new issue or public comment.