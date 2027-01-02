# Native CPU Spiking XOR under Reward-Learned External Gain Selection: A Controlled Evaluation

**Thomas Heisig · Working paper v0.1 · 2 January 2027**

**Status:** source-bound DATA-based working draft; not submitted, not peer reviewed, no EVID promotion. The external gain mechanism is part of the tested intervention, not an endogenous neural computation.

## Abstract

A functional learned spiking output requires both local plasticity and an output operating regime, and synaptic weight change alone does not demonstrate generalization. We describe a native CPU XOR task with an engineered readout and reward-learned external gain selection, using twelve fresh seeds, separate training and holdout phases, and blind, shuffled, gain-off and oracle controls. Both balanced and adaptive training regimes reached 1,728/1,728 held-out XOR cases with learned-high gain; the prespecified primary comparisons passed while the adaptive-recruitment and tie-policy advantages were not supported. This result is limited to the tested scaffold, external scalar feedback and external gain table, and it neither demonstrates autonomous/endogenous learning nor establishes performance on SHD, Sequential MNIST or other tasks.

## 1. Introduction

A synaptic learning rule changes state, but a useful function requires the state change to affect actual output spikes with correct timing and exclusivity. This distinction is critical for recurring spiking systems where thresholds, gain, timing, input geometry and feedback can confound a nominally successful classification. Our motivating negative result was GEN001-V2: twenty seeds and 3,840 actual weight updates yet zero of 480 held-out responses per condition, because the observed output remained silent. A technically valid learning-adjacent mechanism therefore lacked the measured functional response. Here the question is much narrower: can a native CPU scaffold with reward-learned **external** gain selection produce correct held-out XOR responses under specified controls?

## 2. Methods

The frozen V12 design and per-episode source receipts are preserved in the [technical-scientific review](../../../reports/d01v12-readout-gain-local-20270102/TECHNICAL-SCIENTIFIC-REVIEW.md) and [review candidate](../../../reports/d01v12-readout-gain-local-20270102/EVIDENCE-REVIEW-CANDIDATE.json). Source `b6edc395be7eb9115616701b99af6620066eec84`, freeze SHA-256 `31fc44fc170de21e1af0b9ce4aca3140d9fb402ad603821703d51d92e1b6807a`. Twelve fresh seeds, 49,536 episodes across baseline, diagnostic, extra, probe and holdout phases, and 743,040 native ticks are the actual reported scope. The native synaptic weights were updated in the relevant training phases; the evaluation was separated from training. The external gain selection and constructed readout are explicit parts of the intervention. They must not be mistaken for self-formed neural architecture. The study compared balanced and adaptive training and the prespecified blind, fixed-high, learned-high, learned-low, off, oracle and shuffled policies. For each policy and each split A/B/C, the denominator is 576 (12 seeds × 48). Comparisons use the predeclared worst-split metric and paired Holm correction. Equality of aggregate performance across the two training variants must not be treated as evidence of superiority of adaptive over balanced selection.

![Signal hierarchy and reference gates](../../2026-09-17_recursive-epistemics_v1.8/figures/20270102-signal-gates.svg)

Figure 1. Explanatory reference signal path; it is not a measured native hardware graph. The XOR result itself concerns the exact V12 scaffold and source record.

## 3. Results

| Policy | A /576 | B /576 | C /576 | Interpretation |
|---|---:|---:|---:|---|
| learned-high | 576 | 576 | 576 | 100% in all splits |
| learned-low | 576 | 576 | 573 | Three silent cases in C |
| blind | 433 | 576 | 139 | Limited C robustness |
| off | 576 | 576 | 0 | C silent; this is gain-off, not generic Learning-Off |
| fixed-high | 0 | 0 | 576 | Incompatible with A/B |
| oracle | 576 | 576 | 576 | Positive control |
| shuffled | 144 | 384 | 425 | Inferior, not all random outputs identical |

Both training regimes produced the same table. Learned-high met all primary criteria in all twelve seeds. The worst-split gains over blind, shuffled and off were 47.9167, 40.1667 and 48.0 correct cases out of 48, respectively, with paired Holm-adjusted p=.000732421875 for each comparison. The adaptive comparison had p=1 and the tie-policy advantage p=.5: neither secondary benefit was supported. There were 201,192 observed native weight updates. The [independent programmatic raw recount](../../../reports/d01v12-readout-gain-local-20270102/EVIDENCE-REVIEW-CANDIDATE.json) is within the project, not independent authorship replication. This preserves the distinction between an arithmetic recount and a scientific review.

![V12 XOR holdout by split and control](../../2026-09-17_recursive-epistemics_v1.8/figures/20270102-v12-xor.svg)

Figure 2. Cases per split from the V12 technical-scientific report. The split-dependent failure pattern matters: fixed high gain solves C while suppressing A/B, and no gain solves A/B but leaves C silent. The learned external selection overcomes this particular trade-off. This is a property of the specified scaffold and training regime, not proof of arbitrary XOR generalization or an autonomous spiking solution.

## 4. Discussion and limitations

The positive primary result narrows the next causal question: can a native, internally determined gain policy reproduce the performance without an externally selected gain table? The observed failure of the fixed policy across splits identifies a concrete design pressure rather than a reason to discard the negative result. At present, the native weight updates, engineered readout and external gain-selection mechanism form a composite. Component necessity must be established through matched, prespecified ablations, not by inspecting only the successful condition. The preceding GEN001-V2 result remains a valid negative finding in a different fixed setup; it must not be overwritten by V12. Study-specific controls are not interchangeable. No SHD, Sequential MNIST, Few-Shot, biological equivalence, autonomous structural learning, full native CUDA learning or independent replication is established. Fuzzy-LUT and signed-credit CPU-reference results support possible future mechanisms, not their demonstrated integration in V12.

## 5. Prospective experiments and data availability

A future confirmatory design should compare a genuine endogenous gain adapter, frozen V12 reference, gain-off, learning-off (distinct), sham and random-label controls on held-out stimuli and new seeds, with fixed training budgets and separately predeclared decision thresholds. More complex temporal tasks and established simulator baselines follow only after adapter, resource and provenance verification. The [seven-direction follow-up plan](../../../reports/inconclusive-followup-plan-20270102/PLAN.md) specifies proposed conditions; it is not a frozen preregistration or execution authorization. The current [result atlas](../../2026-09-17_recursive-epistemics_v1.8/RESULT_ATLAS_20270102.md) indexes registry and manifest sources. External replication and scientific review remain open; no publication is implied by this draft.

## 6. External related-work boundary (2 January 2027)

The University of Bremen's [modular-network project description](https://www.uni-bremen.de/en/computational-neurophysics-1/research/flexible-information-processing-and-integration-in-modular-networks) discusses switching between Boolean operations using contextual inputs. Razavi-Ghahfarokhi, F. (2024), *FlexiTron: Development, optimization and evaluation of a flexible artificial neural network*, is identified in the [institutional publication list](https://www.uni-bremen.de/en/computational-neurophysics-1/publications); only its bibliographic entry was checked, not the thesis text. Schünemann and Ernst's (2023) [preprint on routing by spontaneous synchronization](https://doi.org/10.48550/arXiv.2305.13914) provides an analytically modeled mechanism for selective transfer without weight changes. The relevant comparison is contextual routing versus externally selected gain, with frozen synapses and matched controls, not equivalence to V12. Flexible switching, supervised learned selection and endogenous creation of a new function are separate hypotheses. No comparative performance or autonomous learning claim is warranted.
