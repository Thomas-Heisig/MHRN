# GEN001-V2 — Prospective local review package

**Status: DRAFT_NOT_PREREGISTERED; no execution authorized.** The authoritative candidate is the complete canonical [JSON review package](PROPOSED-GEN001-V2-review.json), not this explanatory human-readable summary. No scientific data was collected in preparing it. The original frozen PREREG-GEN-001 and all historical experiments remain unchanged. The earlier unapproved proposal is preserved; this refinement balances timing/current distributions and randomizes physical channel roles before any execution.

Exact JSON SHA-256: `c302f2ff98848fda24eea43b04d0792ebb028ccb6f12619699fb0526a6e9d0ce`
Exact base configuration SHA-256: `22ad4be9d1f5bbf2cab60fbe24fbb8b18e384142d5a8746040e947a69899444e`

## Scientific scope and measurement

RQ-GEN-001 / H-GEN-001-A: bounded **supervised native two-output association** with actual novel partial cues. The two 12-channel families share 4 channels; 20 physical channel roles are permuted independently per seed, and family/output mapping is counterbalanced exactly 10/10. Each heldout cue includes at least two family-exclusive channels. Matched family pairs have identical aggregate pulse timing and current multisets, and every delivered schedule/subset is checked for collisions. Not a claim of autonomous logic, biological equivalence, or the same protocol as V82b/V84.

24 train, 6 validation (descriptive only), 8 holdout episodes per seed. Each holdout tested at 1.0, 0.85 and 1.15 drive. One common fresh pretraining baseline, then learning-on, learning-off and sham-replay with identical ordered training cue/teacher/reward submission. All evaluations use fresh native networks with frozen weight vectors; no teacher, no reward, no learning hook. Correct means exactly one correct native output target responds, wrong/no/multiple targets are mistakes. A seen diagnostic cue is separate. Only weights persist between training episodes.

## Fixed effective model and budget

22 native Izhikevich-2003 neurons, 40 feedforward input-to-output synapses, no recurrence, 1 ms ticks, 16 ticks/episode, connection delay 1 tick, initial weight 0.05, bounds [0,1]. Inputs one tick at 0–3 with current 90/100/110 native model units. Teacher one tick at 7 current 100; immediate external reward 1 after the teacher must evoke the designated target. Plain STDP disabled, eligibility enabled with tau 200 ticks, reward learning rate 0.5, clamp/reset trace. Izhikevich a=.02 b=.2 c=-65 d=8, initial v=-65 u=-13, threshold30, refractory0; threshold adaptation, energy dynamics, neuronal traces and homeostasis disabled. This fixes a native software assay, not calibrated biological currents. Full effective configuration and pulse arrays are in the JSON.

195 actual fresh-network episodes per seed, 3,900 episodes and 62,400 native ticks total. Sequential fixed local CPU workers on THOMAS-PC only, whole-campaign wall limit 900 s, at most 8 GiB worker RSS, minimum 4 GiB available RAM and free disk, raw cap 256 MiB. No external AI/network activity, no hidden calibration or parameter tuning on these seeds. If teacher fails or integrity/resource/authority breaks, retain actual prefix and mark current seed invalid and remaining NOT_RUN; no replacement, retry or imputation. Valid negative outcomes continue.

## Predeclared descriptive benchmark and conditional sensitivity

Per seed and each drive scale, compare actual balanced heldout counts against both controls using the common baseline. Proposed practical criterion: at least 75% average treatment accuracy and 75% separately per semantic family, ≥12.5 percentage points gain over baseline and over both controls at every scale, and actual native learning-on weight change; report count of changed seeds. One extra correct cue of eight (12.5pp) is a design granularity threshold, not an empirically calibrated effect. Integer comparisons avoid rounding decisions. Report all seed effects and threshold-win counts. Six one-sided paired exact sign-flip tail calculations (three scales × both controls), plus threshold-win exact binomial sensitivity, Holm-adjusted across each six-comparison family. Fixed deterministic seed schedules and mechanistically different arms do not establish randomized sampling or sign exchangeability; **p-values are conditional sensitivity only, never confirmatory inference**. All 20 complete valid seeds are required for cohort benchmark/sensitivity; incomplete valid subset remains descriptive with denominator. No scientific EVID or automatic promotion.

## Exact seed schedule manifest hashes

| Seed | Canonical schedule SHA-256 | Class → output |
| --- | --- | --- |
| 95101 | `a1d75c7ffff2e33a485cf231aeee0e90af2a7239fdef32e3765830a7c5e5c48d` | [0, 1] |
| 95102 | `c4cbd212c44f94d25deb07435a896bc884c5ae71ead9429284142a864c2bc45b` | [1, 0] |
| 95103 | `d9556e5bc3b533616ac9deb140f0cfcd9c00b1c43d17d562f3447bc928ba077f` | [0, 1] |
| 95104 | `aea726052d0b64fb0ac058f0e8e920ff6907001cb80579c3a161d16e27f085de` | [1, 0] |
| 95105 | `ea6f6bf217d765c58e2a6c55eb58b5a10616f4b8422f642f671e79218da0ec09` | [0, 1] |
| 95106 | `bc7ef12dc6b61d05e93d7b48b468c673279a365b86e7c717940f8d6bb5f5f6fd` | [1, 0] |
| 95107 | `2954bbfc398066f947c44923eb0129c21d95ca245d9aa64af9b84e9c87eb8793` | [0, 1] |
| 95108 | `4fcd4d440c7318beed852a075e3245187564c335de6495ddb2b9ac11e316e68f` | [1, 0] |
| 95109 | `a8f38b7a86914925434a427032ee464dbe459d3739f152b2ed2c9c2468f55fe6` | [0, 1] |
| 95110 | `1f55dd34e6fc70d584e3530dfa4f2d7774f561604a10c419d6591a38906dd3d3` | [1, 0] |
| 95111 | `f39e67d4f1670fa694f262703cf0a49e0bc6443980cebf0f1e1348a87178fe8d` | [0, 1] |
| 95112 | `9f6a2e65747cf819a3c3ec7720aed0f4d06345baf8326253755bdc181f678ea0` | [1, 0] |
| 95113 | `d06af7755be16bd8fcba17fcf4d67ce2d34085b4fdc3ad556f1b9bdddbc7f572` | [0, 1] |
| 95114 | `e85b020afe1ec2edab644d467d21ccbaa445056f71167fec773a057785464522` | [1, 0] |
| 95115 | `3e311497761e74a9d5a8b152b1cbd205adcab6bb87467da3a235f32303049958` | [0, 1] |
| 95116 | `43624923648025eabe8bdc0004705245cae3c38a009542fdd1d16fd959f08a7e` | [1, 0] |
| 95117 | `58629f44e13d76d76c76a9df8f200b531e5f2bbee3e9554f29424f178014d771` | [0, 1] |
| 95118 | `30d504b5499928da4700aa86a14f6e94003912a0595f4798f32b067fd2d7a41c` | [1, 0] |
| 95119 | `7ad088463ceec48f89b982f30edbe57f6eda297650f3b21a8471c44180fd3f98` | [0, 1] |
| 95120 | `93017ca1669b674dd8e948d83869b614eb36cf7ace70aa0558a5b7833e5e82f5` | [1, 0] |

## Owner/operator decision before execution

Review the complete JSON, fixed model, planned budget, descriptive interpretation, and invalid-run rules. This draft cannot issue authorization. Actual launch requires a clean exact source commit, genuine current source-bound CI and Gates A/B/C, all relevant fixture nodes, local THOMAS-PC Windows/environment and idle/resource verification, explicit human plan review and a separate time-limited one-use owner/operator receipt outside Git. `python -I -B src/research/gen001_v2_local.py inspect EXP-ID` is read-only and refuses stale gates; `run EXP-ID` refuses missing/changed/expired/consumed authority. The wrapper is not exposed as a registered protocol or dashboard run button. No public release or local execution follows from this proposal alone.
