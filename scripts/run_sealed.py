"""Sealed run: step 1 reproduces Sec. 3.3 on all three tasks; step 2 is the noise-floor extension.

Usage: python run_sealed.py <run-name>   (writes results/<run-name>/, refuses an existing one)
"""
import json
import os
import sys
import time

from common import PKG as _PKG, load, to_jsonable, un, np
from prt import integrity

PKG = _PKG
SEEDS = (11, 12, 13, 14, 15)
N_PERM = 2000          # per seed, so 10,000 permutations per cell in total
N_BOOT = 4000
BOOT_SEED = 20261209
MARGIN = 0.1 * (0.059444 - 0.030278)  # a tenth of the reported gap
THRESHOLDS = (-0.2, -0.15, -0.1, -0.05)
FAMILIES = {"llama": [0, 1, 2], "gpt-4o": [3, 4, 5]}  # indices into un.PAIRS
KEYS = ("observed_unspecified", "observed_specified", "observed_ratio", "noise_unspecified",
        "noise_specified", "noise_gap", "excess_unspecified", "excess_specified", "excess_difference", "excess_ratio")


def preflight(run_name):
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        raise SystemExit("no seal at results/freeze.json; refusing to run")
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal broken: {changed}")
    out = os.path.join(PKG, "results", run_name)
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; results are never overwritten")
    os.makedirs(out)
    return out


def write(out, name, obj):
    with integrity.open_new(os.path.join(out, name)) as f:
        json.dump(to_jsonable(obj), f, indent=1)
        f.write("\n")


def interval_block(diffs, null, spec, rng):
    point = un.summary(un.shares(diffs, null, spec, np.ones((spec.shape[0], spec.shape[2]))))
    draws = un.cluster_bootstrap(diffs, null, spec, N_BOOT, rng)
    block = {"point": point, "ci95": {}, "finite_share": {}, "p_excess_difference_le_0": None}
    for k in KEYS:
        vals = np.array([d[k] for d in draws], float)
        fin = np.isfinite(vals)
        block["finite_share"][k] = float(fin.mean())
        block["ci95"][k] = un.percentile_interval(vals[fin]) if fin.any() else None
    block["p_excess_difference_le_0"] = float(np.mean([d["excess_difference"] <= 0 for d in draws]))
    block["primary_margin"] = MARGIN
    block["noise_gap_upper_below_margin"] = bool(block["ci95"]["noise_gap"][1] < MARGIN)
    return block


def main():
    run_name = sys.argv[1]
    out = preflight(run_name)
    progress = os.path.join(out, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.time(), "event": "start", "run": run_name})

    app, meets, spec, checks = load(list(un.TASKS))
    diffs = np.stack([un.cell_diffs(a, m) for a, m in zip(app, meets)])  # [task, pair, prompt, req]
    s = np.broadcast_to(spec[:, None], diffs.shape)
    reg = diffs < un.THRESHOLD
    repro = {
        "checks": checks, "tasks": list(un.TASKS),
        "cells": {"unspecified": int((~s).sum()), "specified": int(s.sum())},
        "regressed": {"unspecified": int((reg & ~s).sum()), "specified": int((reg & s).sum())},
    }
    repro["share"] = {k: repro["regressed"][k] / repro["cells"][k] for k in ("unspecified", "specified")}
    repro["ratio"] = repro["share"]["unspecified"] / repro["share"]["specified"]
    repro["reported"] = {"unspecified": 0.059444, "specified": 0.030278, "ratio": 1.963303}
    repro["match_6dp"] = all(round(repro["share"][k], 6) == repro["reported"][k] for k in ("unspecified", "specified"))
    write(out, "reproduction.json", repro)
    integrity.append_progress(progress, {"t": time.time(), "event": "reproduction", "share": repro["share"]})

    per_seed_rates, per_seed_p = [], []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        rates, pv = [], []
        for t in range(len(un.TASKS)):
            r, p = un.null_regression_rates(app[t], meets[t], N_PERM, rng, THRESHOLDS, observed=diffs[t])
            rates.append(r); pv.append(p)
        per_seed_rates.append(np.stack(rates, axis=1))  # [threshold, task, pair, prompt, req]
        per_seed_p.append(np.stack(pv))
        integrity.append_progress(progress, {"t": time.time(), "event": "null_done", "seed": seed})
    null_all = np.mean(per_seed_rates, axis=0)
    pvals = np.mean(per_seed_p, axis=0)
    np.save(os.path.join(out, "null_rates.npy"), null_all, allow_pickle=False)
    np.save(os.path.join(out, "observed_diffs.npy"), diffs, allow_pickle=False)

    rng = np.random.default_rng(BOOT_SEED)
    primary = interval_block(diffs, null_all[0], spec, rng)
    seeds_point = {str(seed): un.summary(un.shares(diffs, r[0], spec, np.ones((3, spec.shape[2]))))
                   for seed, r in zip(SEEDS, per_seed_rates)}
    secondary = {"thresholds": {}, "families": {}, "permutation_p_below_0.05": {}}
    for j, thr in enumerate(THRESHOLDS[1:], start=1):
        d_thr = diffs - (thr - un.THRESHOLD)  # shift so `< THRESHOLD` means `< thr`
        secondary["thresholds"][str(thr)] = interval_block(d_thr, null_all[j], spec, rng)
    for fam, idx in FAMILIES.items():
        secondary["families"][fam] = interval_block(diffs[:, idx], null_all[0][:, idx], spec, rng)
    for name, sel in (("unspecified", ~s), ("specified", s)):
        secondary["permutation_p_below_0.05"][name] = float(((pvals < 0.05) & (diffs < 0) & sel).sum() / sel.sum())
    write(out, "extension.json", {
        "seeds": SEEDS, "n_perm_per_seed": N_PERM, "n_boot": N_BOOT, "boot_seed": BOOT_SEED,
        "primary": primary, "per_seed_point": seeds_point, "secondary": secondary,
    })
    integrity.append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps(to_jsonable({"reproduction": repro, "primary": primary}), indent=1))


if __name__ == "__main__":
    main()
