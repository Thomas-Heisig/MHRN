# Local integration verification, 2 January 2027

Main d34044e847c24b41410761802a530c90a33ab545, Develop 2f0d484a42578a215000c196109b5fb6ee8b9bce, Research 7424303dc4e47b174001784398e8afedbfef0741: 3037 passed and 75 conditional skips each, no errors or failures. Four static checks, publication and governance passed. The Research source stayed unchanged throughout baseline generation, with 110 required local Gate A test nodes verified against the exact JUnit source receipt. Determinism, documentation, maturity and connectome checks passed.

First attempt on 06d06163 had 3036 passed, 1 failed, 75 skipped because the existing cockpit literal expected Quell-CI instead of CI extern. The untouched failed originals and exact hashes are archived separately. The test now checks the true separate labels and local/hosted/release semantics.

Official gate counts: {'gate_a': {'pending': 14, 'passed': 8}, 'gate_b': {'passed': 24}, 'gate_c': {'passed': 17}}. Independent hosted CI and release readiness are not confirmed. No new scientific DATA/EVID or human peer review is established by these engineering checks.
