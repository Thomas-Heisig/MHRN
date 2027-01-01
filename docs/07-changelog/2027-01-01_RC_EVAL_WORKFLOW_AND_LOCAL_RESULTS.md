# Next release candidate: evaluation workflow corrections and research disposition

**Status: development candidate; not an installed release, formal evidence registration or independent review.** Historical runs and preregistrations remain untouched. Local measurements below were reported and verified during the 2027-01-01 Thomas-PC campaign at source commit `b29020a7bbb47a0debb3812cd59c00a281464194`; the engineering transport changes on this branch did not rerun them.

## What the actual observations support

| Scope | Measured result | Interpretation and limitation |
| --- | --- | --- |
| EVAL-002, native association holdout | 50/50 arms; 2,000 evaluations of 400 distinct held-out probes across five conditions; 10/10 seeds improve. Learning-on 314/400 = 78.5%, versus 50% in each of four controls; 57% TPR, 0% FPR; Holm-adjusted paired p = 0.0078125. | Bounded supervised synaptic association retrieval. No teacher/learning on test probes; not autonomous logical reasoning or an independently reproduced result. |
| EVAL-003, Brian2 conformance | 3/3 completed seeds; maximum voltage error 99.58106769895082, recovery error 13.995956927875636; spike sequences differ. | A replicated **negative** numerical conformance result, not a simulator-equivalence success. The CLI completed; a scientific negative outcome is distinct from an invalid runtime. |
| V82b, native association | 240/240 held-out masked probes, 48/48 complete patterns across 12 seeds. | A promising controlled native functional precursor, not autonomous Boolean learning. |
| V84, overlap boundary | At 25% overlap: 240/240 masked and 48/48 full; at 50% overlap: 0/240 masked and 0/48 full; multiple outputs despite distinct template maxima (post hoc observation). | Interference is an explicit failure boundary. Next examine preregistered competition/inhibition and generalization, not retrospective threshold adjustment. |
| CPU scaling | Scoped runs at up to 100,000 neurons and 400,000 synapses remained bounded. | Technical CPU feasibility only; does not establish learning at scale, CUDA equivalence, or a 5D advantage. |

The local CLI EVAL-002 and EVAL-003 reruns reproduced the historical raw metric sets (EVAL-003 timing excluded); original invalid dashboard attempts remain available as engineering records. Earlier local campaign accounting: 92/110 locally valid protocol IDs (44 functional/technical, 48 audit-only); these are not 92 empirical scientific successes. No new EVID is authorized here. The 5D advantage, autonomous AND/OR/XOR, independent replication and external peer review remain unproved. The promising first-model path is native learned association under controlled interference, followed by prospective generalization and comparison with independently specified controls. Negative results must be published alongside positive results after proper review.

## Engineering changes proposed for the next release

- EVAL-002: retain every complete compressed DATA row, its digest/index and full deterministic statistics. The optional AI packet now reduces its preview or explicitly omits over-budget fields, within its actual on-disk byte cap. Missing preview fields remain unknown; they must never become zero, negative measurements, or inferred statistics.
- EVAL-003: execute the existing registered comparator in a dedicated main-thread Python process instead of manipulating Brian2's signal handlers in the dashboard's background thread. Bind request, configuration, loaded source and raw response to new-run receipts; propagate incomplete/failed execution via the existing failed-manifest path. Full finite observations survive; a numerical mismatch remains a valid negative result rather than becoming a runtime failure or positive claim.
- No model change is implied by these engineering corrections. The first divergent integration tick and reset/threshold scheduling should be examined under a separately fixed prospective comparison; the existing conformance rule and reference are not revised to turn the negative result green.

Deploy only after the current campaign ends and the integrated release passes its designated engineering and scientific workflow gates. Do not mix local historical runs, new engineering fixtures, and formal observations.
