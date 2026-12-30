"""Frozen draft protocol constants shared by the independent scorer and runner."""

SCORING = {
    "unit": "independent_paired_seed",
    "holdout_rows_per_truth": 12,
    "macroaccuracy_min": 0.90,
    "worst_truth_row_min": 0.80,
    "coverage_min": 0.90,
    "comparators": ["learning-off", "zero", "sham", "yoked", "majority", "random"],
    "paired_test": "one_sided_exact_sign_test_discard_ties",
    "familywise_adjustment": "holm_12_gate_comparator_tests",
    "familywise_alpha": 0.05,
    "paired_mean_delta_strictly_positive": True,
    "paired_bootstrap_lower_strictly_positive": True,
    "bootstrap_replicates": 10000,
    "bootstrap_seed": 243726,
    "bootstrap_percentile_ci": 0.95,
    "bootstrap_order_statistics_zero_based": [249, 9749],
    "bootstrap_stream": "sha256(seed:gate:comparator)",
    "abstention": "incorrect_and_uncovered",
    "incomplete_or_invalid": "INCONCLUSIVE",
}
PROTOCOL = {
    "schema": "native-autonomous-scalar-v1",
    "scope": "NONCANONICAL_ENGINEERING_ONLY",
    "seeds": list(range(31001, 31021)),
    "epochs": 20,
    "conditions": ["scalar", "learning-off", "zero", "sham", "yoked"],
    "holdout_seed_offset": 100000,
    "scoring": SCORING,
}
