"""Small controls and an independent reconstruction of the ARG-26 C score."""
from collections import defaultdict
import csv
import json

import numpy as np

from ash_model.bits import bits_to_int
from ash_model.branching import aggregate_leaf_weights, generate_branch_tree, leaf_nodes
from tools.runic.applications import ranking


def test_ring_distinguishes_bend_continuation_and_branch():
    patch = np.zeros((8, 8))
    patch[2, 1:4] = 0.25
    straight, q = ranking.contacts(patch)
    assert straight[1] == 1/3 and not q.any()
    patch[2, 1], patch[3, 2] = 0, 0.25
    bend, q = ranking.contacts(patch)
    assert bend[2] == 1/3
    np.testing.assert_allclose(q, [0, 1/3, 0, 0])
    patch[2, 1] = 0.25
    junction, q = ranking.contacts(patch)
    assert junction[3] == 1/4 and not q.any()


def test_path_weights_preserve_neutral_prior_and_respond_to_order():
    leaves = leaf_nodes(generate_branch_tree((0,)*9))
    expected = np.zeros(16)
    for msg, weight in aggregate_leaf_weights(leaves).items():
        expected[bits_to_int(msg)] = weight
    np.testing.assert_allclose(ranking.path_prior(leaves, [0.5]*4), expected)
    forward = ranking.path_prior(leaves, [1, 0, 0, 0])
    reverse = ranking.path_prior(leaves, [0, 0, 0, 1])
    assert not np.allclose(forward, reverse)
    assert np.isclose(forward.sum(), 1) and np.all(forward > 0)


def test_registered_split_and_selection_costs():
    results = ranking.run()
    summary = json.loads(results["ranking-summary.json"])
    rows = list(csv.DictReader(results["ranking.csv"].splitlines()))
    costs = defaultdict(dict)
    for r in csv.DictReader(results["ranking-candidates.csv"].splitlines()):
        key = (r["source"], r["width"], r["offset"])
        costs[key][r["message"]] = float(r["mse"])
    assert len(costs) == 244 and all(len(c) == 16 for c in costs.values())
    training = [c for k, c in costs.items() if k[0].startswith("I")]
    assert len(training) == 100
    best = min(training[0], key=lambda m: sum(c[m] for c in training))
    assert len(rows) == 144
    for row in rows:
        key = row["source"], row["width"], row["offset"]
        assert not row["source"].startswith("I") and row["fixed"] == best
        assert float(row["oracle_mse"]) == min(costs[key].values())
        for m in summary["evaluation"]["all"]["methods"]:
            assert float(row[m+"_mse"]) == costs[key][row[m]]
    for family, group in summary["evaluation"].items():
        subset = [r for r in rows if family == "all" or r["family"] == family]
        assert len(subset) == group["renders"] == group["sources"] * 4
        for m, record in group["methods"].items():
            mean = np.mean([float(r[m+"_mse"]) for r in subset])
            assert abs(mean - record["mean_mse"]) <= 1e-12
            assert record["covered"] == len(subset)
