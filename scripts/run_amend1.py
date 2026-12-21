"""AMENDMENT-1 run: family interaction, exact independent-Bernoulli reference, raw-gap intervals, task strata.

Usage: python run_amend1.py <run-name>   (writes results/<run-name>/, refuses an existing one)
Reads run-1's saved arrays; makes no new label exchanges and no model calls.
"""
import json
import math
import os
import sys
import time

from common import PKG, load, to_jsonable, un, np
from prt import integrity

RUN1 = os.path.join(PKG, "results", "run-1")
N_BOOT = 10000
BOOT_SEED = 20261215
MARGIN = 0.1 * (0.059444 - 0.030278)
FAMILIES = {"all": [0, 1, 2, 3, 4, 5], "llama": [0, 1, 2], "gpt-4o": [3, 4, 5]}
STRATA = {"all": [0, 1, 2], "held_out": [1, 2], "product": [0]}  # indices into un.TASKS
SEALS = ("results/freeze.json", "results/freeze-amend1.json")
STATS = ("N", "R", "Z", "B")  # cells, regressed cells, label-exchange reference sum, Bernoulli reference sum


def preflight(run_name):
    for seal in SEALS:
        if not os.path.exists(os.path.join(PKG, seal)):
            raise SystemExit(f"no seal at {seal}; refusing to run")
        changed = integrity.check_seal(PKG, seal)
        if changed:
            raise SystemExit(f"seal {seal} broken: {changed}")
    out = os.path.join(PKG, "results", run_name)
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; results are never overwritten")
    os.makedirs(out)
    return out


def binom_pmf(n, p):
    k = np.arange(n + 1)
    return np.array([math.comb(n, int(i)) for i in k], float) * np.power(p, k) * np.power(1.0 - p, n - k)


def side(n, p):
    """Possible pass rates of one version and their probabilities; rate 1 when nothing is applicable."""
    if n == 0:
        return np.array([1.0]), np.array([1.0])
    return np.arange(n + 1) / n, binom_pmf(n, p)


def bernoulli_rate(n_old, n_new, passes, thr=un.THRESHOLD):
    """Exact P(new rate - old rate < thr) when both versions' passes are Binomial with the pooled rate."""
    if n_old + n_new == 0:
        return 0.0
    p = passes / (n_old + n_new)
    r_old, p_old = side(n_old, p)
    r_new, p_new = side(n_new, p)
    diff = r_new[None, :] - r_old[:, None]
    return float((p_old[:, None] * p_new[None, :] * (diff < thr)).sum())


def bernoulli_rates(app, meets):
    """[task, pair, prompt, requirement] exact independent-Bernoulli reference rates."""
    cache, out = {}, []
    for a_t, m_t in zip(app, meets):
        n_app = a_t.sum(axis=2)                # [model, prompt, req]
        n_pass = (a_t & m_t).sum(axis=2)
        block = np.zeros((len(un.PAIRS), n_app.shape[1], n_app.shape[2]))
        for k, (a, b) in enumerate(un.PAIRS):
            for p in range(n_app.shape[1]):
                for r in range(n_app.shape[2]):
                    key = (int(n_app[a, p, r]), int(n_app[b, p, r]), int(n_pass[a, p, r] + n_pass[b, p, r]))
                    if key not in cache:
                        cache[key] = bernoulli_rate(*key)
                    block[k, p, r] = cache[key]
        out.append(block)
    return np.stack(out), len(cache)


def cluster_sums(diffs, null, bern, spec, pairs):
    """Per (task, requirement, type) sums over the given pairs and all prompts; type 0 unspecified, 1 specified."""
    d, z, b = diffs[:, pairs], null[:, pairs], bern[:, pairs]
    s = np.broadcast_to(spec[:, None], d.shape)
    reg = d < un.THRESHOLD
    out = {}
    for name, x in (("N", np.ones_like(d)), ("R", reg.astype(float)), ("Z", z), ("B", b)):
        out[name] = np.stack([(x * ~s).sum(axis=(1, 2)), (x * s).sum(axis=(1, 2))], axis=-1)  # [task, req, 2]
    return out


def measures(sums, weights, tasks):
    """Every A1 to A5 share measure for weights [draw, task, req] restricted to the given tasks."""
    w = weights[:, tasks]
    tot = {k: np.einsum("dtr,trk->dk", w, v[tasks]) for k, v in sums.items()}
    obs, ref, brn = tot["R"] / tot["N"], tot["Z"] / tot["N"], tot["B"] / tot["N"]
    exc, exb = obs - ref, obs - brn
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = lambda u, s: np.where(s > 0, u / np.where(s > 0, s, 1.0), np.inf)
        return {
            "observed_unspecified": obs[:, 0], "observed_specified": obs[:, 1],
            "raw_gap": obs[:, 0] - obs[:, 1], "raw_ratio": ratio(obs[:, 0], obs[:, 1]),
            "noise_unspecified": ref[:, 0], "noise_specified": ref[:, 1], "noise_gap": ref[:, 0] - ref[:, 1],
            "excess_unspecified": exc[:, 0], "excess_specified": exc[:, 1],
            "excess_difference": exc[:, 0] - exc[:, 1], "excess_ratio": ratio(exc[:, 0], exc[:, 1]),
            "bern_unspecified": brn[:, 0], "bern_specified": brn[:, 1], "bern_gap": brn[:, 0] - brn[:, 1],
            "bern_excess_unspecified": exb[:, 0], "bern_excess_specified": exb[:, 1],
            "bern_excess_difference": exb[:, 0] - exb[:, 1], "bern_excess_ratio": ratio(exb[:, 0], exb[:, 1]),
        }


def summarise(point, draws, le0=False):
    vals = np.asarray(draws, float)
    fin = np.isfinite(vals)
    rec = {"point": float(point), "ci95": un.percentile_interval(vals[fin]) if fin.any() else None,
           "finite_share": float(fin.mean())}
    if le0:
        rec["share_of_draws_le_0"] = float(np.mean(vals <= 0))
    return rec


def reading(ci):
    if ci[0] > 0:
        return "lower bound above 0: the excess gap is larger in the three Llama updates than in the three gpt-4o updates"
    if ci[1] < 0:
        return "upper bound below 0: reversal, the excess gap is larger in the gpt-4o updates"
    return "interval includes 0: the Llama attribution is withdrawn; the family difference is not resolved at this sample"


def bootstrap_weights(n_task, n_req, rng):
    idx = rng.integers(0, n_req, size=(N_BOOT, n_task, n_req))
    return (idx[..., None] == np.arange(n_req)).sum(axis=2).astype(np.int16)  # [draw, task, req]


def main():
    run_name = sys.argv[1]
    out = preflight(run_name)
    progress = os.path.join(out, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.time(), "event": "start", "run": run_name})

    inputs = {rel: integrity.sha256_file(os.path.join(PKG, rel)) for rel in
              ("results/run-1/observed_diffs.npy", "results/run-1/null_rates.npy", "results/run-1/extension.json")}
    run1_diffs = np.load(os.path.join(RUN1, "observed_diffs.npy"), allow_pickle=False)
    null = np.load(os.path.join(RUN1, "null_rates.npy"), allow_pickle=False)[0]
    with open(os.path.join(RUN1, "extension.json")) as f:
        run1 = json.load(f)

    app, meets, spec, _ = load(list(un.TASKS))
    diffs = np.stack([un.cell_diffs(a, m) for a, m in zip(app, meets)])
    if not np.array_equal(diffs, run1_diffs):
        raise SystemExit("check (b) failed: recomputed cell diffs differ from results/run-1/observed_diffs.npy")
    s = np.broadcast_to(spec[:, None], diffs.shape)
    counts = (int((diffs < un.THRESHOLD)[~s].sum()), int((diffs < un.THRESHOLD)[s].sum()))
    if counts != (214, 109) or int((~s).sum()) != 3600 or int(s.sum()) != 3600:
        raise SystemExit(f"check (c) failed: regressed cells {counts}")
    integrity.append_progress(progress, {"t": time.time(), "event": "inputs_checked", "regressed": counts})

    bern, n_keys = bernoulli_rates(app, meets)
    np.save(os.path.join(out, "bern_rates.npy"), bern, allow_pickle=False)
    integrity.append_progress(progress, {"t": time.time(), "event": "bernoulli_done", "distinct_cells": n_keys})

    sums = {fam: cluster_sums(diffs, null, bern, spec, pairs) for fam, pairs in FAMILIES.items()}
    ones = np.ones((1, spec.shape[0], spec.shape[2]))
    point = {st: {fam: {k: float(v[0]) for k, v in measures(sums[fam], ones, tasks).items()}
                  for fam in FAMILIES} for st, tasks in STRATA.items()}

    checks = []
    for fam, ref in (("all", run1["primary"]["point"]), ("llama", run1["secondary"]["families"]["llama"]["point"]),
                     ("gpt-4o", run1["secondary"]["families"]["gpt-4o"]["point"])):
        for k in ("observed_unspecified", "observed_specified", "noise_unspecified", "noise_specified",
                  "noise_gap", "excess_difference"):
            gap = abs(point["all"][fam][k] - ref[k])
            checks.append({"family": fam, "measure": k, "abs_difference": gap})
            if gap > 1e-12:
                raise SystemExit(f"check (a) failed: {fam} {k} differs from run-1 by {gap}")
    integrity.append_progress(progress, {"t": time.time(), "event": "run1_points_matched", "checks": len(checks)})

    weights = bootstrap_weights(spec.shape[0], spec.shape[2], np.random.default_rng(BOOT_SEED))
    np.save(os.path.join(out, "boot_weights.npy"), weights, allow_pickle=False)
    w = weights.astype(float)

    result = {"strata": {}, "interactions": {}}
    for st, tasks in STRATA.items():
        draws = {fam: measures(sums[fam], w, tasks) for fam in FAMILIES}
        result["strata"][st] = {fam: {k: summarise(point[st][fam][k], draws[fam][k]) for k in draws[fam]}
                                for fam in FAMILIES}
        inter = {}
        for name, key in (("I_excess", "excess_difference"), ("D_raw", "raw_gap"), ("I_bern", "bern_excess_difference")):
            inter[name] = summarise(point[st]["llama"][key] - point[st]["gpt-4o"][key],
                                    draws["llama"][key] - draws["gpt-4o"][key], le0=True)
        result["interactions"][st] = inter
        integrity.append_progress(progress, {"t": time.time(), "event": "stratum_done", "stratum": st})

    regressed = {}
    for st, tasks in STRATA.items():
        regressed[st] = {fam: {"unspecified": int(sums[fam]["R"][tasks, :, 0].sum()),
                               "specified": int(sums[fam]["R"][tasks, :, 1].sum()),
                               "cells_per_type": int(sums[fam]["N"][tasks, :, 0].sum())} for fam in FAMILIES}

    i_all, ib_all = result["interactions"]["all"]["I_excess"], result["interactions"]["all"]["I_bern"]
    readings = {"A1": reading(i_all["ci95"]), "I_bern": reading(ib_all["ci95"])}
    readings["agree"] = readings["A1"] == readings["I_bern"]
    mde = {}
    for key in ("excess_difference", "raw_gap"):
        lo, hi = result["strata"]["all"]["gpt-4o"][key]["ci95"]
        mde[f"gpt-4o_{key}"] = 2.8 * (hi - lo) / 3.92
    g_lo, g_hi = run1["primary"]["ci95"]["noise_gap"]
    a7 = {"run1_G_ci95": [g_lo, g_hi], "margin": MARGIN,
          "primary_endpoint_text_H0_stands": bool(g_hi >= MARGIN),
          "analysis_plan_text_inconclusive": bool(g_lo < MARGIN <= g_hi),
          "H1_supported": bool(g_hi < MARGIN)}

    write_obj = {
        "amendment": "AMENDMENT-1.md", "post_hoc": True, "n_boot": N_BOOT, "resampling_stream": BOOT_SEED,
        "threshold": un.THRESHOLD, "inputs_sha256": inputs, "bernoulli_distinct_cell_keys": n_keys,
        "run1_point_checks": checks, "regressed_cells": regressed, "readings": readings,
        "minimum_detectable_effect_80pct": mde, "A7_G_rule_readings": a7, **result,
    }
    with integrity.open_new(os.path.join(out, "amend1.json")) as f:
        json.dump(to_jsonable(write_obj), f, indent=1)
        f.write("\n")
    integrity.append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps(to_jsonable({"interactions_all": result["interactions"]["all"], "readings": readings,
                                  "mde": mde, "A7": a7}), indent=1))


if __name__ == "__main__":
    main()
