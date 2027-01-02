"""FLUT004 prospective plan; no formal measurement is executed by this module."""
import hashlib
import json
import random
from collections import Counter

Q = 65535
SCHEMA = "MHRN_FLUT004_REVERSIBLE_BINDING_V1"
SEEDS = tuple(range(43601, 43613))
DELAYS = (1, 5, 20, 50, 100, 200, 201)
ARMS = ("historical", "credit_gate", "hysteresis", "frequency", "shuffled_hysteresis", "absent_hysteresis")
CENTERS = tuple(4096 + 8192 * i for i in range(8))
REPEATS = (8, 12, 8)
SOURCE_COMMIT = "5a991c825cf6e31d06f723a43739781ee788661e"


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def rng(seed, tag):
    return random.Random(int.from_bytes(hashlib.sha256(f"{SCHEMA}:{seed}:{tag}".encode()).digest(), "big"))


def schedule(seed):
    if seed not in SEEDS:
        raise ValueError("unregistered seed")
    perm = list(range(4))
    rng(seed, "pair-permutation").shuffle(perm)
    true1 = [(i, 4 + perm[i]) for i in range(4)]
    false1 = [(i, 4 + perm[(i + 1) % 4]) for i in range(4)]
    reverse_true = set(rng(seed, "reverse-true").sample(true1, 2))
    reverse_false = set(rng(seed, "reverse-false").sample(false1, 2))
    truth = set(true1)
    true2 = (truth - reverse_true) | reverse_false
    singles = [i for i in range(8) for _ in range(3)]
    rng(seed, "singleton-order").shuffle(singles)
    phases = []
    for phase, repeat in enumerate(REPEATS):
        targets = truth if phase == 0 else true2
        pairs = [(pair, i) for pair in true1 + false1 for i in range(repeat)]
        rng(seed, f"pair-order-{phase}").shuffle(pairs)
        faults = {
            pair: rng(seed, f"phase3-faults-{pair}").sample(range(8), 3)
            for pair in true1 + false1
        } if phase == 2 else {}
        rows = []
        for pair, ordinal in pairs:
            expected = Q if pair in targets else -Q
            reward = expected
            if phase == 2:
                if ordinal in faults[pair][:2]:
                    reward = None
                elif ordinal == faults[pair][2]:
                    reward = -expected
            rows.append({"pair": list(pair), "ordinal": ordinal, "truth_reward": expected, "reward": reward})
        shuffled = [row["reward"] for row in rows]
        rng(seed, f"feedback-shuffle-{phase}").shuffle(shuffled)
        for row, reward in zip(rows, shuffled, strict=True):
            row["shuffled_reward"] = reward
        phases.append(rows)
    data = {"singles": singles, "true1": sorted(truth), "true2": sorted(true2),
            "reversed_true_to_false": sorted(reverse_true), "reversed_false_to_true": sorted(reverse_false),
            "phases": phases}
    assert len(set(true1 + false1)) == 8 and len(true2) == 4
    for phase, rows in enumerate(phases):
        assert set(Counter(tuple(x["pair"]) for x in rows).values()) == {REPEATS[phase]}
        assert Counter(x["reward"] for x in rows) == Counter(x["shuffled_reward"] for x in rows)
    for pair in true1 + false1:
        rows = [x for x in phases[2] if tuple(x["pair"]) == pair]
        assert sum(x["reward"] is None for x in rows) == 2
        assert sum(x["reward"] == -x["truth_reward"] for x in rows) == 1
        assert sum(x["reward"] == x["truth_reward"] for x in rows) == 5
    return data


def config(arm):
    policy = {"historical": "positive_feedback", "credit_gate": "signed_credit_gate",
              "hysteresis": "signed_count_hysteresis", "frequency": "frequency",
              "shuffled_hysteresis": "signed_count_hysteresis", "absent_hysteresis": "signed_count_hysteresis"}[arm]
    return {"dimensions": 1, "initial_radius": 1024, "minimum_radius": 1024, "maximum_radius": 1024,
            "max_prototypes": 32, "max_archive": 1024, "promotion_episodes": 3, "composition_episodes": 3,
            "coactivation_enabled": True, "composition_enabled": False, "sequence_enabled": False,
            "binding_relevance": policy, "signed_reward_enabled": True, "feedback_source": "external",
            "credit_timebase": "logical_ticks", "credit_window": 200, "credit_decay_episodes": 1000,
            "pruning_policy": "disabled", "radius_expand": 0, "radius_shrink": 0, "omission_policy": "ignore"}


def protocol():
    return {"schema": SCHEMA, "source_commit": SOURCE_COMMIT, "classification": "PROSPECTIVE_CPU_REFERENCE_NOT_NATIVE_SNN_NOT_EVID",
            "research_questions": ["RQ-FLUT-005", "RQ-FLUT-008", "RQ-FLUT-009", "RQ-FLUT-010"],
            "seeds": SEEDS, "delays": DELAYS, "arms": ARMS, "centers": CENTERS, "phase_repetitions_per_pair": REPEATS,
            "schedule": "24 singleton events; 64 / 96 / 64 unordered simultaneous pair episodes; eight equally represented pairs, partial reversal of two true and two false, two true and two false remain unchanged. Eight vs twelve exposures ensures signed cumulative counts can cross the +3 activation threshold instead of imposing an algebraically impossible reversal after equal contradictory counts. No observations or results consulted. Same schedule across arms. Phase3 per pair exactly 5 correct, 1 flipped and 2 absent reward slots; shuffled control permutes the same scalar/None multiset within each phase.",
            "configurations": {a: config(a) for a in ARMS},
            "primary": "Hysteresis in EVERY seed and legal delay: phase1 all 4 true, no false; phase2 exact new truth set (2 reversed newly true, 2 retracted, 2 unchanged true, 2 unchanged false). At 201 no reward-dependent promotion. All raw identities retained exactly, no incidental promotion, no unrelated direct credit changes. Independent exact replay/recount of reward, eligibility, signed counts and clamped state. Historical comparison must not be redefined post hoc.",
            "secondary": "Noisy/missing-feedback phase3 true >=3/4 and false <=1/4 per seed/legal delay. Report separately for all arms; historical/frequency/shuffled/absent controls descriptive, no cherry-picking. No native SNN/biological/endogenous/real asynchronous claim.",
            "budget": {"cells": 504, "episodes_per_cell": 248, "raw_episodes": 124992, "observations_per_cell": 472,
                       "ram_reserve_bytes": 4 * 1024**3, "disk_reserve_bytes": 8 * 1024**3, "wall_seconds": 600},
            "schedule_hashes": [{"seed": s, "sha256": digest(schedule(s))} for s in SEEDS],
            "stop": "Stop on missing or inconsistent source, QA, reserve, raw identity, schedule, receipt or independent recount. Do not retry under changed rules. No evidence promotion."}


if __name__ == "__main__":
    print(digest(protocol()))
