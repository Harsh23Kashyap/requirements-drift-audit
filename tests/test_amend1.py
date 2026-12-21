"""Synthetic checks of the AMENDMENT-1 runner; no released data is read."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import run_amend1 as ra  # noqa: E402


def test_bernoulli_rate_matches_simulation():
    rng = np.random.default_rng(0)
    for n_old, n_new, passes in ((10, 12, 15), (5, 0, 2), (0, 7, 3), (30, 25, 50), (8, 8, 16), (8, 8, 0)):
        exact = ra.bernoulli_rate(n_old, n_new, passes)
        p = passes / (n_old + n_new)
        old = rng.binomial(n_old, p, 200000) / n_old if n_old else np.ones(200000)
        new = rng.binomial(n_new, p, 200000) / n_new if n_new else np.ones(200000)
        assert abs(exact - np.mean(new - old < -0.2)) < 0.005


def test_bernoulli_rate_edges():
    assert ra.bernoulli_rate(0, 0, 0) == 0.0
    assert ra.bernoulli_rate(10, 10, 20) == 0.0   # everything passes: no drop possible
    assert ra.bernoulli_rate(10, 0, 0) == 0.0     # new side is 1, old side is 0: a rise


def test_measures_and_interaction_by_hand():
    diffs = np.zeros((1, 6, 2, 2))
    diffs[0, 0, 0, 1] = -0.5   # one Llama unspecified regression
    null = np.zeros_like(diffs)
    bern = np.zeros_like(diffs)
    spec = np.array([[[True, False], [False, True]]])  # [task, prompt, req]
    sums = {f: ra.cluster_sums(diffs, null, bern, spec, p) for f, p in ra.FAMILIES.items()}
    ones = np.ones((1, 1, 2))
    llama = ra.measures(sums["llama"], ones, [0])
    gpt = ra.measures(sums["gpt-4o"], ones, [0])
    assert np.isclose(llama["observed_unspecified"][0], 1 / 6)
    assert np.isclose(llama["excess_difference"][0] - gpt["excess_difference"][0], 1 / 6)
    assert np.isinf(llama["raw_ratio"][0])


def test_bootstrap_weights_sum_per_task():
    w = ra.bootstrap_weights(3, 20, np.random.default_rng(1))
    assert w.shape == (ra.N_BOOT, 3, 20)
    assert (w.sum(axis=2) == 20).all()
