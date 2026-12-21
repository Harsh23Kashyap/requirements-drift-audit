import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "scripts")]
import underspec_noise as un  # noqa: E402


def test_pass_rate_counts_only_applicable_and_defaults_to_one():
    app = np.array([[True, False], [True, False], [False, False]])
    meets = np.array([[True, True], [False, True], [True, True]])
    assert un.pass_rate(app, meets, axis=0).tolist() == [0.5, 1.0]


def test_specified_mask_reads_indices():
    m = un.specified_mask(["fixed_0+1", "fixed_1+2"], 3)
    assert m.tolist() == [[True, True, False], [False, True, True]]
    with pytest.raises(ValueError):
        un.specified_mask(["original"], 3)


def test_drop_of_exactly_twenty_points_is_not_a_regression():
    app = np.ones((6, 1, 10, 1), bool)
    meets = np.ones((6, 1, 10, 1), bool)
    meets[1, 0, :2, 0] = False
    d = un.cell_diffs(app, meets)
    assert np.isclose(d[0, 0, 0], -0.2) and not d[0, 0, 0] < un.THRESHOLD


def test_null_is_zero_for_identical_constant_outputs():
    app = np.ones((6, 2, 50, 3), bool)
    meets = np.ones((6, 2, 50, 3), bool)
    rates = un.null_regression_rates(app, meets, 200, np.random.default_rng(0))
    assert rates.shape == (6, 2, 3) and rates.max() == 0


def test_null_is_higher_near_half_than_near_one():
    rng = np.random.default_rng(1)
    app = np.ones((6, 1, 100, 2), bool)
    meets = np.empty((6, 1, 100, 2), bool)
    meets[..., 0] = rng.random((6, 1, 100)) < 0.5
    meets[..., 1] = rng.random((6, 1, 100)) < 0.97
    rates = un.null_regression_rates(app, meets, 500, rng)
    assert rates[:, 0, 0].mean() >= rates[:, 0, 1].mean()


def test_shares_and_bootstrap_shapes():
    rng = np.random.default_rng(2)
    diffs = rng.normal(0, 0.15, (2, 6, 4, 3))
    null = np.full_like(diffs, 0.05)
    spec = np.zeros((2, 4, 3), bool)
    spec[:, :2] = True
    point = un.summary(un.shares(diffs, null, spec, np.ones((2, 3))))
    assert np.isclose(point["noise_unspecified"], 0.05)
    draws = un.cluster_bootstrap(diffs, null, spec, 20, rng)
    assert len(draws) == 20 and set(draws[0]) == set(point)


def test_percentile_interval_orders_bounds():
    lo, hi = un.percentile_interval(np.arange(1000))
    assert lo < hi


def test_runner_refuses_without_seal_and_never_overwrites(tmp_path, monkeypatch):
    import run_sealed
    monkeypatch.setattr(run_sealed, "PKG", str(tmp_path))
    with pytest.raises(SystemExit):
        run_sealed.preflight("run-x")
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {}}')
    (tmp_path / "results" / "run-x").mkdir()
    with pytest.raises(SystemExit):
        run_sealed.preflight("run-x")
    assert run_sealed.preflight("run-y").endswith("run-y")


def test_interval_block_reports_every_key(monkeypatch):
    import run_sealed
    monkeypatch.setattr(run_sealed, "N_BOOT", 30)
    rng = np.random.default_rng(3)
    diffs = rng.normal(-0.05, 0.2, (3, 6, 4, 5))
    null = np.full_like(diffs, 0.01)
    spec = np.zeros((3, 4, 5), bool)
    spec[:, :2] = True
    block = run_sealed.interval_block(diffs, null, spec, rng)
    assert set(block["ci95"]) == set(run_sealed.KEYS)
    assert block["noise_gap_upper_below_margin"] is True
