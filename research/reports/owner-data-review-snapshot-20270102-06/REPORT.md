# Owner interpretation review: 6/18 decisions

This is a noncanonical, append-only owner review snapshot. Original candidate dossier, raw experiment results, all 19 existing evidence entries and retired EVID17 stay unchanged. No independent peer review, no new EVID, no release authorization.

## EXP-LOCAL-D01V6-EPISODIC-HOM-20270102
Owner decision: Begrenzte negative Interpretation akzeptieren; 2027-01-02T10:38:00+00:00.
Bounded scope: 84 arms: partial and original/native XOR A/B 576/576, all seven arms C 0/576. Afferent scaling active, both Holm p=1, no advantage. Retrospective signal loss at hidden layer in all 4032 C trials; not causal or autonomous learning.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V6-EPISODIC-HOM-20270102.owner-interpretation.json`, SHA-256 `6dda24b5d3a9955ff03ab3ec36114951053f3bff77eaa87a4116cc2405cb0816`.

## EXP-LOCAL-D01V7-SEVERE-EXPOSURE-20270102
Owner decision: Begrenzte negative Interpretation akzeptieren; 2027-01-02T10:35:48+00:00.
Bounded scope: 108 arms: closed and donor-yoked C 576/576 vs native and closed-no-severe 0/576; both scaled arms A 0/576 with no unique output; C benefit not specific to closed-loop. Negative composite, partial robustness trade-off, no autonomy.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V7-SEVERE-EXPOSURE-20270102.owner-interpretation.json`, SHA-256 `b8b271ea8378cb6e89789a98bab40c1a9022bbbc3fa41c033f33cca6b5c1c510`.

## EXP-LOCAL-D01V8-AVAILABILITY-NORMALIZATION-20270102
Owner decision: Begrenzte positive Interpretation akzeptieren; 2027-01-02T10:34:47+00:00.
Bounded scope: 96 arms: known encoder availability-conditioned gain and native output-only reward, 1728/1728 heldout XOR across 12 fresh seeds, all preregistered controls and contrasts met; no endogenous or autonomous learning.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V8-AVAILABILITY-NORMALIZATION-20270102.owner-interpretation.json`, SHA-256 `d62a116ecc1dddbd130b2b0d0b8477ad8e55bf756a74a46a6c3feea865ca22d0`.

## EXP-LOCAL-D01V9-OBSERVED-SPIKE-BUFFER-20270102
Owner decision: Begrenzte negative Interpretation akzeptieren; 2027-01-02T10:26:54+00:00.
Bounded scope: 96 native arms: actual observed spike-count gain and 75,264 exact acquisition/replay pairs, 1692/1728 and eleven seeds perfect; seed43108 output silence in 01 across A/B/C, A/B threshold missed. All contrasts significant; no autonomous or continuous-state proof.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V9-OBSERVED-SPIKE-BUFFER-20270102.owner-interpretation.json`, SHA-256 `14a3605a9cf1c4fc4d09bd31356372b9f45f8bc8307455d51025b331faf32e96`.

## EXP-LOCAL-D01V10-NATIVE-EVENT-GAIN-20270102
Owner decision: Begrenzte positive Interpretation akzeptieren; 2027-01-02T10:20:07+00:00.
Bounded scope: 96 native arms, continuous within-episode observed-spike gated future-event amplitudes: 1728/1728 and all 12 seeds and controls met. Engineered topology, algorithmic gain, external teacher reward, no learned gain or autonomy.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V10-NATIVE-EVENT-GAIN-20270102.owner-interpretation.json`, SHA-256 `71f62a24722376c7b6a734e10e9a1d2acf02d2e8a79a952e3a5621cc56d9a9b2`.

## EXP-LOCAL-D01V11-LEARNED-GAIN-20270102
Owner decision: Begrenzte negative Interpretation akzeptieren; 2027-01-02T10:17:20+00:00.
Bounded scope: Native CPU 12 seeds, 21,504 episodes. External learned gain table 1689/1728, oracle 1692/1728; all contrast tests pass but seed43501 A/B 36/48 both policies, three additional learned C misses in seed43502. No autonomous or endogenous gain learning.
Citation: `research/reports/owner-data-review-snapshot-20270102-06/EXP-LOCAL-D01V11-LEARNED-GAIN-20270102.owner-interpretation.json`, SHA-256 `d1446ff62a7ecc15f0fe4df0be9384c861f6b4151eb7b15ff5915c15d7b094c2`.

Pending owner decisions: 12.
