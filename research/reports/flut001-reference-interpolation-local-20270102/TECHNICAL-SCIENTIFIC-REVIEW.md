# FLUT001 reference interpolation and abstention: composite negative

Thomas-PC 2 January 2027 09:04:46-09:04:48 CET, 216/216 arms, 41,472 actual CPU-reference queries independently reconstructed; 36 train blocks, 9 exact anchors per block, 12 fresh seeds and three synthetic analytic functions. No native SNN steps; not tissue or biological evidence. Model unchanged across holdout.

| method | in-hull mean penalized MAE (units of 65535) | in-hull unique coverage | near-OOD accept | far-OOD accept | mean combined loss |
|---|---:|---:|---:|---:|---:|
| analog | 75.613064 | 100.000% | 100.000% | 0.000% | 0.250577 |
| binary | 21330.473307 | 100.000% | 0.000% | 0.000% | 0.162741 |
| exact | 65535.000000 | 0.000% | 0.000% | 0.000% | 0.500000 |
| guarded-analog | 75.613064 | 100.000% | 0.000% | 0.000% | 0.000577 |
| linear | 75.609809 | 100.000% | 0.000% | 0.000% | 0.000577 |
| nearest | 1533.090278 | 100.000% | 0.000% | 0.000% | 0.011697 |

## Decision

Raw analog in-hull interpolation improves normalized penalized MAE by 0.324328 (binary), 0.998846 (exact), 0.022240 (nearest); all Holm p=0.000732421875. Its per-seed mean distance from ordinary adjacent linear interpolation is at most 0.0234375 integer units. No demonstrated advantage over linear interpolation. Raw analog returns a value in all near OOD cases (within support radius beyond the observed anchor hull); far OOD all abstained. This fails the preregistered calibrated abstention criterion and composite. Explicit external hull-guarded analog yields zero observed OOD acceptance and unchanged in-hull predictions; this is a separately defined descriptive control, not an endogenous novelty or learned calibration method. No new EVID or review.

No target labels used to determine OOD; evaluation set has no numerical target for OOD. Conditional accuracy undefined for exact lookup on unseen internal points; penalty not interpreted as prediction error. Raw outputs can equal zero without abstention.

Freeze: 1a3c6671b21d3708c6f02c36f98dbfdfe70cc320b98ab90af992b8393a2f0c77; raw: 76cfe5e9bdcc246295780c97ccdb8267bcdeddf53564dbe6130bac7f83c7104b; independent recount: 8f65bf29f0e7900d11108672edf22900bc0d81a232bd51bab8bb34d69e92a169; run receipt: e6ba4665b2dbe7682786978afd9591c8b29c81cd0c76798d955c9fad789cb478.
