import json

from src.research import d01_factorial_plan as f
from src.research import d01_native_plan as b


def test_factorial_frozen_primary_and_new_seeds() -> None:
    p = f.protocol()
    assert (
        json.loads(json.dumps(p)) == p
        and len(f.SEEDS) == 12
        and not set(f.SEEDS).intersection(b.SEEDS)
    )
    assert p["trials"]["arms"] == 720 and p["trials"]["ticks"] == 3179520
    assert p["primary_candidate"] == "output_only/tie_penalty"
    assert (
        f.scalar(0, None, 0) == 0
        and f.scalar(0, None, -1) == -1
        and f.scalar(1, 1, -1) == 1
        and f.scalar(1, 0, -1) == -1
    )


def test_factorial_cannot_promote_nonprimary_winner() -> None:
    rows = [
        f.Score(
            f.name(scope, tie),
            task,
            seed,
            condition,
            48 if condition == "learn" and f.name(scope, tie) != (f.PRIMARY) else 0,
            48 if condition == "learn" and f.name(scope, tie) != f.PRIMARY else 0,
        )
        for scope, tie in f.VARIANTS
        for task in b.TASKS
        for seed in f.SEEDS
        for condition in b.CONDITIONS
    ]
    a = f.analyze(rows)
    assert (
        not a["all_primary_requirements_met"]
        and a["numeric_flags_by_variant"]["all/tie_zero"]
    )
    rows = [
        f.Score(
            x.variant,
            x.task,
            x.seed,
            x.condition,
            48 if x.condition == "learn" else 0,
            48 if x.condition == "learn" else 0,
        )
        for x in rows
    ]
    assert (
        f.analyze(rows)["all_primary_requirements_met"]
        and not f.analyze(rows)["evidence_promoted"]
    )
