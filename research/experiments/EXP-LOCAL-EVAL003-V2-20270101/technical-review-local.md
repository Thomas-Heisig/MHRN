# Technical data review — EVAL003-V2 (Thomas-PC, 2027-01-01)

- Source `a83b5343be5d8e0d5f9031b91219eeacc371ab0d`; approved plan and immutable preregistration matched; one-use local authorization consumed.
- Browser-started, native CPU and Brian2 2.10.1; 7/7 conditions completed; manifest valid, zero runtime/fatal errors. 132 raw observation files + 60 generated-code files (34,842,523 bytes); all 192 SHA-256 digests and statistics index match. Data-only reducer re-execution reproduced exact stored analysis, with no simulator calls.
- 12 seed groups × 64 shared starting states (768): all transition decisions agree. Max pre-reset v error 6.821210263296962e-13; post-reset v 5.684341886080802e-14; max u 3.552713678800501e-15.
- 24 common-predecessor replay arrays, 120,000 transitions, all spike decisions/local criteria agree; max pre-v error 6.821210263296962e-13. All 24 native self-repeat, ordered scalar and phase-guard controls passed. No native helper mismatch.
- Free-running strict criterion: legacy fixed-envelope 0/12; seeded envelope 10/12. Both scoped hypotheses supported by reducer; original V1 negative unchanged. This supports a bounded diagnosis consistent with numerical accumulation/threshold sensitivity, not free-trajectory parity or learned function.
- Statistics/report/manifest hashes verified; manifest SHA256 db49486b5b48b8804df3d9d933bd0fe96ab4157fe8cb6e4753027ab43ea29736, report SHA256 cdfc503e044043cb6030b7775c21867ff97e9bb80e9e856943360ae212a555f2. Human review PENDING; no automatic evidence promotion and no independent external replication.
- Technical review performed by Dot (AI-assisted data verification), not represented as a human decision. Local-only result archive; no raw host/environment records published.
