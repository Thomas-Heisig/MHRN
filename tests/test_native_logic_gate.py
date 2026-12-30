"""Engineering regression tests; no research manifests or claims generated."""

from collections import Counter
from itertools import product

import pytest

from scripts.examples.native_logic import native_logic_gate as fixed
from scripts.examples.native_logic import native_pairing_attempt as paired


@pytest.fixture(scope="module")
def fixed_result():
    return fixed.run()["results"]


@pytest.fixture(scope="module")
def paired_result():
    return paired.run()


def test_fixed_decoder_is_only_spike_counts():
    assert fixed.decode((0, 0)) is None
    assert fixed.decode((3, 3)) is None
    assert fixed.decode((3, 2)) == 0
    assert fixed.decode((1, 2)) == 1


@pytest.mark.parametrize("gate", ["AND", "OR"])
def test_wired_truth_table_and_controls(fixed_result, gate):
    rows = [r for r in fixed_result if r["gate"] == gate]
    for a, b in product((0, 1), repeat=2):
        case = [r for r in rows if (r["a"], r["b"]) == (a, b)]
        for condition in ("wired", "disconnected", "swapped-output"):
            observations = [r for r in case if r["condition"] == condition]
            assert len(observations) == 36
            if condition == "wired":
                assert all(
                    r["correct"] and r["delivered_events"] > 0 for r in observations
                )
            elif condition == "disconnected":
                assert all(
                    r["prediction"] is None and r["delivered_events"] == 0
                    for r in observations
                )
            else:
                assert all(r["prediction"] == 1 - r["target"] for r in observations)


def test_inference_does_not_consult_expected(monkeypatch):
    def forbidden(*args):
        raise AssertionError("target looked up inside inference")

    monkeypatch.setattr(fixed, "expected", forbidden)
    circuit = fixed.build("AND", "wired")
    stimulus = fixed.Stimulus(1, 1, (0, 1, 2, None), (2, 0, 1, None))
    assert fixed.observe(circuit, stimulus)["prediction"] == 1
    with pytest.raises(ValueError, match="fresh network"):
        fixed.observe(circuit, stimulus)


def test_topology_input_and_output_roles_disjoint():
    circuit = fixed.build("OR", "wired")
    assert len(circuit.network.neurons) == 22
    assert len(circuit.network.input_cells) == 16
    assert len(circuit.network.output_cells) == 6
    assert not circuit.network.input_cells & circuit.network.output_cells
    assert sum(map(len, circuit.network.synapses.values())) == 48


def test_acquisition_preserves_same_topology_and_initial_weights(paired_result):
    rows = paired_result["training"]
    assert len(rows) == 24
    for row in rows:
        assert len(row["training"]) == 80
        assert row["training"][0]["weights_before"] == (0.0,) * 48
        assert Counter((r["a"], r["b"]) for r in row["training"]) == Counter(
            {(a, b): 20 for a, b in product((0, 1), repeat=2)}
        )
        updates = sum(r["reward_updates"] for r in row["training"])
        if row["condition"] == "paired":
            assert updates == 1440
            assert any(row["final_weights"])
        elif row["condition"] in ("learning-off", "sham"):
            assert updates == 0
            assert row["final_weights"] == (0.0,) * 48
    for gate in ("AND", "OR"):
        for seed in paired.TRAIN_SEEDS:
            conditions = [r for r in rows if r["gate"] == gate and r["seed"] == seed]
            assert (
                len(
                    {tuple((t["a"], t["b"]) for t in r["training"]) for r in conditions}
                )
                == 1
            )
            assert (
                len(
                    {
                        tuple(
                            sorted(Counter(t["teacher"] for t in r["training"]).items())
                        )
                        for r in conditions
                    }
                )
                == 1
            )


@pytest.mark.parametrize("gate", ["AND", "OR"])
def test_paired_heldout_and_controls(paired_result, gate):
    rows = [r for r in paired_result["observations"] if r["gate"] == gate]
    assert set(r["seed"] for r in rows).isdisjoint(paired.TRAIN_SEEDS)
    for a, b in product((0, 1), repeat=2):
        observations = [r for r in rows if (r["a"], r["b"]) == (a, b)]
        for condition in ("paired", "learning-off", "sham", "shuffled-teacher"):
            case = [r for r in observations if r["condition"] == condition]
            assert len(case) == 36
            assert all(
                any(x != 0 for x in r["input_offsets_a"] + r["input_offsets_b"])
                for r in case
            )
            if condition == "paired":
                assert all(
                    r["correct"] and r["output_counts"][r["target"]] > 0 for r in case
                )
            elif condition in ("learning-off", "sham"):
                assert all(r["prediction"] is None for r in case)
    # Shuffled teacher cannot solve the minority output despite majority bias.
    shuffled = [r for r in rows if r["condition"] == "shuffled-teacher"]
    minority = 1 if gate == "AND" else 0
    assert len([r for r in shuffled if r["target"] == minority]) == 36
    assert all(r["prediction"] is None for r in shuffled if r["target"] == minority)
