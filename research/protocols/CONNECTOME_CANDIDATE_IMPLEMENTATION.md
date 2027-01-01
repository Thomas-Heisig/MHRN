# Connectome / embodiment candidate implementation handoff

**Status: engineering candidate; not an operational experiment or accepted evidence.**
This patch leaves all six preregistration files, the design hash lock, the active
catalog, launch and evidence-promotion guards, and causal-boundary audit results
unchanged. Candidate functions are available for code review and bounded,
non-scientific fixture tests. No candidate function is dispatched in the
dashboard or native experiment workflow.

| Protocol | Candidate mechanism | Prerequisite before activation |
| --- | --- | --- |
| connectome_reference_replication_v1 | Local byte-hash-bound graph + independently supplied heldout spike/current tape, explicit full neuron parameters, native LIF and Izhikevich runs; shuffled weights, supplied transmitter sensitivity weights | Obtain and review real licensed subset and independent reference outcomes; confirm mappings and positive-current-only restriction. MHRN's source label alone cannot establish independence. No conversion of signed inhibitory weights to positive ones. |
| embodied_mapping_learning_v1 | Four receptor/two motor cells; real native three-factor learning; bounded per-channel gateway gains, separate training and frozen weight/gateway holdout, precomputed shuffled-reward control | Freeze exact learning parameters, task, budget/donor accounting, holdout metric, and show genuine learning/validated gateway-state persistence. A silent or unsuccessful trajectory is a valid negative result, not a learned mapping. |
| embodied_efference_copy_v1 | Fit a linear next-angle predictor solely on training trajectories; no-copy, offline shuffled-copy, and delayed-copy comparator features; frozen heldout predictions | Review predictor, input signal order/timing and excitation sufficiency; full-rank and non-silent checks; prospective split and effect thresholds; offline shuffles are informational controls, not online predictions. |
| embodied_morphology_transfer_v1 | Round-trip production snapshot, learning trace and gateway state with exact digest equality; distinct inertia and adaptive/frozen/reinitialized/random-gateway arms; right censor no recovery | Validate an actually learned source controller independently; freeze common pre-perturbation body/controller artifact and morphology holdout; choose recovery window and censoring analysis. Current candidate resets body to declared holdout initial state, not a full body continuation. |
| embodied_homeostasis_v1 | Integrity-dependent modulation coupled to actual motor torque and reward plasticity, constant and shuffled donor modulation and task-reward baseline | Review causal perturbation and matched donor costs; freeze integrity threshold, modulation equation and all arms. Modelled mechanical work is not hardware energy. |
| embodied_sensor_compensation_v1 | Two separate synthetic sensor modalities (position error and angular velocity), deterministic noise, filtering, outlier gating, suppression, and complete permutation of donor tuples | Freeze sensor loss/noise regimes and train/holdout separation; two input slots and donor tuple distributions are matched but actual neural spike activity equivalence remains unverified. Distinguish control input matching from activity matching. |

## Candidate equations and boundaries

Neural currents are rectified positive/negative sensor channels, with declared
gain bounds. A filtered difference of actual motor spikes drives torque, not
an injected answer. Training reward is bounded change in absolute tracking
error; the gateway update is bounded per-channel
`g <- clip(g + 0.025 * reward * observation * motor_trace, 0.25, 2)`.
The native learning engine receives the actual completed neural tick and reward.
Plasticity is disabled during mapping holdout. This is an engineered transducer
and a peripheral learned gain, not evidence of autonomous body-schema emergence.

The integrity multiplier is
`1 - 0.8 * clip((abs(angle)-0.40)/0.35, 0, 1)`.
It scales motor command and reward to plasticity. Contact or absolute angle
above 0.6 rad constitutes the countable engineering integrity violation.
No subjective state or organism claim follows.

Reference agreement is proposed as positive-event Jaccard across node/tick
pairs (undefined/null if both are silent); exact frame fraction is supplementary.
Source neuron configurations must be complete and secondary dynamics disabled
for the isolated model comparison. Byte hash matches establish integrity, not
rights, biological validity or independent authorship.

Fixtures use small, non-protocol tick budgets and artificial inputs to exercise
contracts only. Results of these fixture tests cannot enter an experiment
manifest, RQ evidence counts or accepted EVID. No actual biological subset,
external reference result, scientific run or historical outcome is generated.

## Release / operation gate

1. Review mechanism validity and controls, separately from scientific outcomes.
2. Select input artifacts and review rights/provenance; freeze full prospective
   operational contract, seed/tick/task budgets (incl. donor compute), independent
   analysis plan, failure retention and human review.
3. Register reviewed adapters explicitly with the normal manifest-producing
   workflow, test aborted/error runs and unchanged no-auto-promotion restraints.
4. Only then run formal experiments locally on the intended research system.
   Retain all seeds and arms, null/missing/negative outcomes and actual resource
   use. Do not equate any engineering pass to scientific validation.

The four corresponding gap-audit dispositions must remain open until their
actual required artifacts and review exist. Do not replace them with a PING,
fixture score, placeholder result or a file-existence test.
