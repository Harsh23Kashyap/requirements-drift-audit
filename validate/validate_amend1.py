"""Second implementation for AMENDMENT-1 (family interaction, Bernoulli reference, raw-gap intervals, task strata).

Written from AMENDMENT-1.md, PROTOCOL.md and the paper's metric. It imports nothing from src/ or
scripts/; the zip loader, observed diffs and exact label-exchange rates come from the earlier
validator in this folder (validate_noise_floor.py).

Two layers of checks:
1. Identities on the producer's own arrays: every point value and every interval bound in
   results/<run>/amend1.json is recomputed from results/run-1/observed_diffs.npy,
   results/run-1/null_rates.npy, results/<run>/bern_rates.npy and the saved bootstrap weights
   (tolerance 1e-12). The weights are checked to be valid task-stratified resamples.
2. Recomputation from the raw zips: diffs, exact label-exchange rates (convolution, no sampling),
   exact Bernoulli reference rates by a separate binomial routine plus a Monte Carlo spot check,
   and a fresh 10,000-draw bootstrap on a different resampling stream. Points must agree within
   the protocol's Monte Carlo tolerance (0.0002) and interval bounds within 4 Monte Carlo SD.

Usage: python validate/validate_amend1.py <run-name> [<record-name>-validation.json]
Writes results/<run-name>-validation.json (or the named record) and refuses to overwrite it.
The first record for run-amend1 failed on two validator defects (ratio draws with a non-positive
denominator were kept; ratio points got the absolute 0.0002 tolerance); it is kept unedited and
superseded in results/validation-disposition.json.
"""

import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_noise_floor as v1  # noqa: E402  (validator module, not producer code)

PKG = v1.PKG
THR = -0.2
MARGIN = 0.0029166
FAMILIES = {"all": slice(0, 6), "llama": slice(0, 3), "gpt-4o": slice(3, 6)}
STRATA = {"all": [0, 1, 2], "held_out": [1, 2], "product": [0]}  # task order: product, commitpack, trip
MY_STREAM = 99_215_001  # not the producer's stream
MY_DRAWS = 10_000
REPLICATES = 30
REPLICATE_DRAWS = 4_000
TOL_POINT = 2e-4
MEASURES = ["observed_unspecified", "observed_specified", "raw_gap", "raw_ratio", "noise_unspecified",
            "noise_specified", "noise_gap", "excess_unspecified", "excess_specified", "excess_difference",
            "excess_ratio", "bern_unspecified", "bern_specified", "bern_gap", "bern_excess_unspecified",
            "bern_excess_specified", "bern_excess_difference", "bern_excess_ratio"]


# ---------------------------------------------------------------- Bernoulli reference (A3)

def binom_pmf(n, p):
    if n == 0:
        return np.array([1.0])
    if p <= 0.0:
        out = np.zeros(n + 1); out[0] = 1.0; return out
    if p >= 1.0:
        out = np.zeros(n + 1); out[n] = 1.0; return out
    k = np.arange(n + 1)
    lg = np.array([math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) for j in k])
    return np.exp(lg + k * math.log(p) + (n - k) * math.log1p(-p))


_BERN = {}


def bern_cell(n_old, m_old, n_new, m_new):
    """Exact P(rate_new - rate_old < -0.2) with both versions drawn from the pooled pass rate.

    Returns (float-comparison value, strict rational value)."""
    key = (n_old, m_old, n_new, m_new)
    if key in _BERN:
        return _BERN[key]
    tot = n_old + n_new
    if tot == 0:
        _BERN[key] = (0.0, 0.0)
        return _BERN[key]
    p = (m_old + m_new) / tot
    po, pn = binom_pmf(n_old, p), binom_pmf(n_new, p)
    ro = np.arange(n_old + 1) / n_old if n_old else np.array([1.0])
    rn = np.arange(n_new + 1) / n_new if n_new else np.array([1.0])
    joint = pn[:, None] * po[None, :]
    d = rn[:, None] - ro[None, :]
    val_float = float(joint[d < THR].sum())
    # strict rational comparison in integers: a/dn - b/do < -1/5  <=>  5 (a do - b dn) < -dn do
    a_num = np.arange(n_new + 1) if n_new else np.array([1]); dn = n_new or 1
    b_num = np.arange(n_old + 1) if n_old else np.array([1]); do = n_old or 1
    strict = 5 * (a_num[:, None] * do - b_num[None, :] * dn) < -dn * do
    val_strict = float(joint[strict].sum())
    _BERN[key] = (val_float, val_strict)
    return _BERN[key]


def bern_rates(raw):
    out = np.zeros((3, 6, 20, 20)); out_strict = np.zeros((3, 6, 20, 20)); counts = np.zeros((3, 6, 20, 20, 4), dtype=int)
    for t, task in enumerate(v1.TASKS):
        T = raw["tasks"][task]
        for k, (old, new) in enumerate(v1.PAIRS):
            for p, prompt in enumerate(T["prompts"]):
                ao, mo = T["files"][(old, prompt)]
                an, mn = T["files"][(new, prompt)]
                A0, M0, A1, M1 = ao.sum(0), mo.sum(0), an.sum(0), mn.sum(0)
                for r in range(20):
                    c = (int(A0[r]), int(M0[r]), int(A1[r]), int(M1[r]))
                    counts[t, k, r, p] = c
                    out[t, k, r, p], out_strict[t, k, r, p] = bern_cell(*c)
    return out, out_strict, counts


def bern_monte_carlo(counts, rates, rng, n_cells=300, sims=40_000):
    """Simulate the Bernoulli reference for random cells; return the worst z-score against the exact value."""
    flat = counts.reshape(-1, 4)
    picks = rng.choice(len(flat), size=n_cells, replace=False)
    worst = 0.0
    for i in picks:
        n_old, m_old, n_new, m_new = (int(x) for x in flat[i])
        tot = n_old + n_new
        if tot == 0:
            continue
        p = (m_old + m_new) / tot
        x = rng.binomial(n_new, p, sims) / n_new if n_new else np.ones(sims)
        y = rng.binomial(n_old, p, sims) / n_old if n_old else np.ones(sims)
        est = float((x - y < THR).mean())
        ex = float(rates.reshape(-1)[i])
        sd = math.sqrt(max(ex * (1 - ex), 1e-12) / sims)
        worst = max(worst, abs(est - ex) / sd if sd > 0 else 0.0)
    return worst, n_cells


# ---------------------------------------------------------------- weighted statistics

def per_req_counts(diffs, spec, noise, bern):
    """Per (task, family, requirement): regressed counts and reference sums by type; cell counts by type."""
    reg = (diffs < THR).astype(float)
    out = {}
    for fam, sl in FAMILIES.items():
        s = spec[:, sl]
        for name, mask in (("u", ~s), ("s", s)):
            w = mask.astype(float)
            out[(fam, "obs_" + name)] = (reg[:, sl] * w).sum(axis=(1, 3))
            out[(fam, "noise_" + name)] = (noise[:, sl] * w).sum(axis=(1, 3))
            out[(fam, "bern_" + name)] = (bern[:, sl] * w).sum(axis=(1, 3))
            out[(fam, "n_" + name)] = w.sum(axis=(1, 3))
    return out


def stats_from_weights(pr, W, tasks):
    """All measures for every weight row. W: [draws, 3, 20]. Returns {(fam, measure): array}."""
    Wt = W[:, tasks, :].astype(float)
    res = {}
    with np.errstate(divide="ignore", invalid="ignore"):
        for fam in FAMILIES:
            def share(key, n):
                num = (Wt * pr[(fam, key)][tasks][None]).sum(axis=(1, 2))
                den = (Wt * pr[(fam, n)][tasks][None]).sum(axis=(1, 2))
                return num / den
            ou, os_ = share("obs_u", "n_u"), share("obs_s", "n_s")
            nu, ns = share("noise_u", "n_u"), share("noise_s", "n_s")
            bu, bs = share("bern_u", "n_u"), share("bern_s", "n_s")
            m = {
                "observed_unspecified": ou, "observed_specified": os_, "raw_gap": ou - os_, "raw_ratio": ou / os_,
                "noise_unspecified": nu, "noise_specified": ns, "noise_gap": nu - ns,
                "excess_unspecified": ou - nu, "excess_specified": os_ - ns,
                "excess_difference": (ou - nu) - (os_ - ns), "excess_ratio": (ou - nu) / (os_ - ns),
                "bern_unspecified": bu, "bern_specified": bs, "bern_gap": bu - bs,
                "bern_excess_unspecified": ou - bu, "bern_excess_specified": os_ - bs,
                "bern_excess_difference": (ou - bu) - (os_ - bs), "bern_excess_ratio": (ou - bu) / (os_ - bs),
            }
            # a ratio is defined only on draws with a positive denominator; finite_share is that share
            for r, den in (("raw_ratio", os_), ("excess_ratio", os_ - ns), ("bern_excess_ratio", os_ - bs)):
                m[r] = np.where(den > 0, m[r], np.nan)
            for k, x in m.items():
                res[(fam, k)] = x
        res[("int", "I_excess")] = res[("llama", "excess_difference")] - res[("gpt-4o", "excess_difference")]
        res[("int", "D_raw")] = res[("llama", "raw_gap")] - res[("gpt-4o", "raw_gap")]
        res[("int", "I_bern")] = res[("llama", "bern_excess_difference")] - res[("gpt-4o", "bern_excess_difference")]
    return res


def ci(x):
    x = x[np.isfinite(x)]
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def reading(lo, hi):
    if lo > 0:
        return "lower bound above 0: the excess gap is larger in the three Llama updates than in the three gpt-4o updates"
    if hi < 0:
        return "upper bound below 0: reversal"
    return "interval includes 0: attribution withdrawn"


# ---------------------------------------------------------------- checks

def load_prod(run):
    d = os.path.join(PKG, "results", run)
    sw = lambda a: np.swapaxes(a, -1, -2)  # producer layout [..., prompt, requirement]
    return {
        "amend": json.load(open(os.path.join(d, "amend1.json"))),
        "bern": sw(np.load(os.path.join(d, "bern_rates.npy"), allow_pickle=False)),
        "W": np.load(os.path.join(d, "boot_weights.npy"), allow_pickle=False),
        "diffs": sw(np.load(os.path.join(PKG, "results", "run-1", "observed_diffs.npy"), allow_pickle=False)),
        "nulls": sw(np.load(os.path.join(PKG, "results", "run-1", "null_rates.npy"), allow_pickle=False))[0],
        "ext": json.load(open(os.path.join(PKG, "results", "run-1", "extension.json"))),
    }


def run_checks(base, prod):
    """base: independent recomputation (diffs, spec, exact nulls, exact bern, my bootstrap draws)."""
    C = v1.Checks()
    A, W = prod["amend"], prod["W"]
    spec = base["spec"]

    # inputs the amendment names
    for rel, h in A["inputs_sha256"].items():
        C.add(f"hash: amend1.json input {rel}", v1.sha256(os.path.join(PKG, rel)) == h, h[:16])
    C.add("settings: 10,000 draws, threshold -0.2, post hoc", A["n_boot"] == 10_000 and W.shape == (10_000, 3, 20)
          and A["threshold"] == THR and A["post_hoc"] is True, f"weights {W.shape}")

    # bootstrap weights are task-stratified resamples of 20 requirements
    integral = np.issubdtype(W.dtype, np.integer) and int(W.min()) >= 0
    sums = np.unique(W.sum(axis=2))
    C.add("weights: non-negative integers summing to 20 within every task in every draw", integral and sums.tolist() == [20],
          f"dtype {W.dtype}, per-task sums {sums.tolist()}")
    mean_w, var_w = float(W.mean()), float(W.var())
    C.add("weights: mean 1 and variance near 19/20 (multinomial 20, 1/20)", abs(mean_w - 1) < 1e-12 and abs(var_w - 0.95) < 0.02,
          f"mean {mean_w:.6f}, variance {var_w:.4f}")
    rows = len(np.unique(W.reshape(len(W), -1), axis=0))
    C.add("weights: draws are distinct", rows == len(W), f"{rows} distinct of {len(W)}")

    # cell arrays
    dev = float(np.abs(prod["diffs"] - base["diffs"]).max())
    C.add("cells: run-1 observed_diffs.npy equals the diffs recomputed from the zips", dev <= 1e-12, f"max dev {dev:.3g}")
    devb = float(np.abs(prod["bern"] - base["bern"]).max())
    C.add("cells: bern_rates.npy equals an exact binomial recomputation in every cell (1e-9)", devb <= 1e-9, f"max dev {devb:.3g}")
    C.add("cells: Bernoulli rates lie in [0, 1]", float(prod["bern"].min()) >= 0 and float(prod["bern"].max()) <= 1 + 1e-12, "")
    C.add("cells: Monte Carlo spot check of the exact Bernoulli rates (300 cells, 40,000 draws, |z| < 5)", base["bern_mc_z"] < 5,
          f"worst |z| {base['bern_mc_z']:.2f}")

    # regressed counts per stratum and family
    reg = base["diffs"] < THR
    for st, tasks in STRATA.items():
        for fam, sl in FAMILIES.items():
            s = spec[tasks][:, sl]
            r = reg[tasks][:, sl]
            mine = {"unspecified": int(r[~s].sum()), "specified": int(r[s].sum()), "cells_per_type": int((~s).sum())}
            theirs = A["regressed_cells"][st][fam]
            C.add(f"counts: regressed cells {st}/{fam}", mine == theirs and int(s.sum()) == mine["cells_per_type"],
                  f"recomputed {mine}, producer {theirs}")

    # identities: every point and every interval bound from the producer's arrays and weights
    pr_prod = per_req_counts(prod["diffs"], spec, prod["nulls"], prod["bern"])
    ones = np.ones((1, 3, 20), dtype=int)
    worst_pt, worst_ci, worst_fs = 0.0, 0.0, 0.0
    n_bounds = 0
    for st, tasks in STRATA.items():
        pt = stats_from_weights(pr_prod, ones, tasks)
        dr = stats_from_weights(pr_prod, W, tasks)
        for fam in FAMILIES:
            for m in MEASURES:
                rec = A["strata"][st][fam][m]
                worst_pt = max(worst_pt, abs(rec["point"] - float(pt[(fam, m)][0])))
                lo, hi = ci(dr[(fam, m)])
                worst_ci = max(worst_ci, abs(rec["ci95"][0] - lo), abs(rec["ci95"][1] - hi))
                worst_fs = max(worst_fs, abs(rec["finite_share"] - float(np.isfinite(dr[(fam, m)]).mean())))
                n_bounds += 2
        for key in ("I_excess", "D_raw", "I_bern"):
            rec = A["interactions"][st][key]
            x = dr[("int", key)]
            worst_pt = max(worst_pt, abs(rec["point"] - float(pt[("int", key)][0])))
            lo, hi = ci(x)
            worst_ci = max(worst_ci, abs(rec["ci95"][0] - lo), abs(rec["ci95"][1] - hi))
            le0 = float((x[np.isfinite(x)] <= 0).mean())
            worst_fs = max(worst_fs, abs(rec["share_of_draws_le_0"] - le0), abs(rec["finite_share"] - float(np.isfinite(x).mean())))
            n_bounds += 2
    C.add("identity: every point value in amend1.json equals the saved arrays (1e-12)", worst_pt <= 1e-12, f"max dev {worst_pt:.3g}")
    C.add(f"identity: every interval bound equals the percentile of the saved weights ({n_bounds} bounds, 1e-12)", worst_ci <= 1e-12,
          f"max dev {worst_ci:.3g}")
    C.add("identity: finite shares and shares of draws at or below 0 equal the saved weights", worst_fs <= 1e-12, f"max dev {worst_fs:.3g}")

    # agreement with run-1's sealed point values
    e = prod["ext"]
    p1 = e["primary"]["point"]
    a = A["strata"]["all"]["all"]
    pairs = [("noise_gap", "noise_gap"), ("excess_difference", "excess_difference"), ("excess_ratio", "excess_ratio"),
             ("observed_unspecified", "observed_unspecified"), ("observed_specified", "observed_specified")]
    dv = max(abs(a[x]["point"] - p1[y]) for x, y in pairs)
    for fam in ("llama", "gpt-4o"):
        pf = e["secondary"]["families"][fam]["point"]
        dv = max(dv, abs(A["strata"]["all"][fam]["excess_difference"]["point"] - pf["excess_difference"]),
                 abs(A["strata"]["all"][fam]["noise_gap"]["point"] - pf["noise_gap"]))
    C.add("identity: pooled and family points equal run-1 extension.json (1e-12)", dv <= 1e-12, f"max dev {dv:.3g}")

    # independent recomputation: points within the Monte Carlo tolerance, bounds within 4 SD
    pr_mine = per_req_counts(base["diffs"], spec, base["nulls"], base["bern"])
    worst_ind, worst_ind_name = 0.0, ""
    bound_bad, bound_rows = [], 0
    recomputed = {}
    for st, tasks in STRATA.items():
        pt = stats_from_weights(pr_mine, ones, tasks)
        big = stats_from_weights(pr_mine, base["myW"], tasks)
        reps = [stats_from_weights(pr_mine, Wr, tasks) for Wr in base["repW"]]
        recomputed[st] = {}
        keys = [(fam, m) for fam in FAMILIES for m in MEASURES] + [("int", k) for k in ("I_excess", "D_raw", "I_bern")]
        for key in keys:
            rec = A["interactions"][st][key[1]] if key[0] == "int" else A["strata"][st][key[0]][key[1]]
            val = float(pt[key][0])
            d = abs(rec["point"] - val)
            tol = TOL_POINT
            if key[1].endswith("ratio"):  # propagate the tolerance on numerator and denominator into the ratio
                den = {"raw_ratio": "observed_specified", "excess_ratio": "excess_specified",
                       "bern_excess_ratio": "bern_excess_specified"}[key[1]]
                tol = TOL_POINT * (1 + abs(val)) / abs(float(pt[(key[0], den)][0]))
                d = d * TOL_POINT / tol
            if d > worst_ind:
                worst_ind, worst_ind_name = d, f"{st}/{key[0]}/{key[1]}"
            mine = ci(big[key])
            sd = np.std([ci(r[key]) for r in reps], axis=0, ddof=1)
            bound_rows += 1
            # ratio bounds are heavy-tailed; they get the same rule but are listed if they fail
            if not all(abs(rec["ci95"][i] - mine[i]) <= 4 * sd[i] + 2 * tol for i in range(2)):
                bound_bad.append(f"{st}/{key[0]}/{key[1]} producer {rec['ci95']} validator {mine}")
            recomputed[st][f"{key[0]}/{key[1]}"] = {"point": val, "ci95": mine,
                                                     "share_of_draws_le_0": float((big[key][np.isfinite(big[key])] <= 0).mean())}
    C.add("independent: every point within 0.0002 of the recomputation from the zips (exact references; ratios with the tolerance propagated)",
          worst_ind <= TOL_POINT, f"max dev (tolerance units of 0.0002) {worst_ind:.3g} at {worst_ind_name}")
    C.add(f"independent: every interval bound within 4 Monte Carlo SD (+0.0004) of a 10,000-draw bootstrap on another stream ({bound_rows} intervals)",
          not bound_bad, "; ".join(bound_bad[:5]))

    # readings fixed before the run
    for key, rk in (("I_excess", "A1"), ("I_bern", "I_bern")):
        lo, hi = A["interactions"]["all"][key]["ci95"]
        C.add(f"reading: {rk} follows the pre-fixed rule from its interval", A["readings"][rk] == reading(lo, hi),
              f"[{lo:.6f}, {hi:.6f}] -> {reading(lo, hi)}")
        mlo, mhi = recomputed["all"][f"int/{key}"]["ci95"]
        C.add(f"reading: {rk} gives the same reading on the validator's own interval", reading(mlo, mhi) == A["readings"][rk],
              f"validator [{mlo:.6f}, {mhi:.6f}]")
    C.add("reading: agree flag", A["readings"]["agree"] == (A["readings"]["A1"] == A["readings"]["I_bern"]), "")

    # A6 minimum detectable effect
    mde = {}
    for k, m in (("gpt-4o_excess_difference", "excess_difference"), ("gpt-4o_raw_gap", "raw_gap")):
        lo, hi = A["strata"]["all"]["gpt-4o"][m]["ci95"]
        mde[k] = 2.8 * (hi - lo) / 3.92
    dm = max(abs(mde[k] - A["minimum_detectable_effect_80pct"][k]) for k in mde)
    C.add("A6: minimum detectable effect = 2.8 x width / 3.92", dm <= 1e-12, json.dumps(mde))

    # A7 both readings of the sealed G rule
    g = e["primary"]["ci95"]["noise_gap"]
    r7 = A["A7_G_rule_readings"]
    C.add("A7: G interval is run-1's sealed interval", r7["run1_G_ci95"] == g and r7["margin"] == MARGIN, str(g))
    C.add("A7: Primary endpoint text (H0 stands when the upper bound is at least M)", r7["primary_endpoint_text_H0_stands"] == (g[1] >= MARGIN), "")
    C.add("A7: Analysis plan text (straddling interval is inconclusive)", r7["analysis_plan_text_inconclusive"] == (g[0] < MARGIN <= g[1]), "")
    C.add("A7: H1 (upper bound below M)", r7["H1_supported"] == (g[1] < MARGIN), "")
    return C, recomputed


# ---------------------------------------------------------------- corruptions

def corruption_tests(base, prod):
    tests = []

    def attempt(name, p=None, b=None):
        C, _ = run_checks(b or base, p or prod)
        f = C.failed()
        tests.append({"name": name, "rejected": bool(f), "failed_checks": f})

    def pc(**kw):
        p = dict(prod)
        for k, val in kw.items():
            p[k] = val
        return p

    # reorder
    W = prod["W"].copy(); W[:, [1, 2]] = W[:, [2, 1]]
    attempt("reorder: commitpack and trip weight rows swapped in boot_weights.npy", pc(W=W))
    br = prod["bern"].copy(); flat = br.reshape(-1); hi, lo = int(flat.argmax()), int(flat.argmin())
    flat[[hi, lo]] = flat[[lo, hi]]
    attempt("reorder: two cells swapped in bern_rates.npy", pc(bern=br))
    A = copy.deepcopy(prod["amend"]); A["strata"]["all"]["llama"], A["strata"]["all"]["gpt-4o"] = A["strata"]["all"]["gpt-4o"], A["strata"]["all"]["llama"]
    attempt("reorder: Llama and gpt-4o blocks swapped in amend1.json", pc(amend=A))

    # score change
    A = copy.deepcopy(prod["amend"]); A["interactions"]["all"]["I_excess"]["point"] += 0.001
    attempt("score change: A1 interaction point +0.001", pc(amend=A))
    A = copy.deepcopy(prod["amend"]); A["interactions"]["all"]["I_excess"]["ci95"][0] -= 0.01
    attempt("score change: A1 lower bound moved below 0 (-0.01)", pc(amend=A))
    A = copy.deepcopy(prod["amend"]); A["strata"]["held_out"]["all"]["raw_gap"]["ci95"][0] = 0.001
    attempt("score change: held-out raw-gap lower bound set to 0.001", pc(amend=A))
    br = prod["bern"].copy(); ix = tuple(int(i) for i in np.argwhere(br == 0)[0]); br[ix] = 0.01
    attempt("score change: one Bernoulli rate +0.01 where the exact rate is 0", pc(bern=br))
    A = copy.deepcopy(prod["amend"]); A["minimum_detectable_effect_80pct"]["gpt-4o_excess_difference"] *= 0.9
    attempt("score change: gpt-4o minimum detectable effect scaled by 0.9", pc(amend=A))

    # membership change
    W = prod["W"].copy(); row = W[17, 0]; i = int(np.argmax(row)); row[i] -= 1; W[17, 0] = row
    attempt("membership change: one requirement dropped from one bootstrap draw (task sums to 19)", pc(W=W))
    A = copy.deepcopy(prod["amend"]); A["regressed_cells"]["held_out"]["gpt-4o"]["unspecified"] += 1
    attempt("membership change: one cell added to the held-out gpt-4o regressed count", pc(amend=A))
    d = prod["diffs"].copy(); d[2, 3] = d[2, 2]
    b = dict(base); b["diffs"] = base["diffs"].copy(); b["diffs"][2, 3] = base["diffs"][2, 2]
    attempt("membership change: trip pair gpt-4o 05-13 to 08-06 replaced by a Llama pair in both diff arrays", pc(diffs=d), b)
    A = copy.deepcopy(prod["amend"]); A["strata"]["product"] = copy.deepcopy(A["strata"]["held_out"])
    attempt("membership change: product stratum replaced by the held-out stratum", pc(amend=A))

    # label flip
    sp = base["spec"].copy(); t, k, r, p = (int(x) for x in np.argwhere((base["diffs"] < THR) & ~sp)[0])
    sp[t, :, r, p] = True
    b = dict(base); b["spec"] = sp
    attempt("label flip: one regressed unspecified requirement-prompt cell relabelled specified", b=b)
    A = copy.deepcopy(prod["amend"]); A["readings"]["A1"] = reading(-1, 1)
    attempt("label flip: A1 reading set to withdrawn", pc(amend=A))
    A = copy.deepcopy(prod["amend"]); A["A7_G_rule_readings"]["H1_supported"] = True
    attempt("label flip: A7 H1_supported set to true", pc(amend=A))
    return tests


def strict_note(base):
    diff = base["bern"] - base["bern_strict"]
    sp = base["spec"]
    gap = lambda x: float(x[~sp].mean() - x[sp].mean())
    return {"cells_where_float_and_rational_comparison_differ": int((np.abs(diff) > 1e-15).sum()),
            "max_abs_difference": float(np.abs(diff).max()),
            "bern_gap_float": gap(base["bern"]), "bern_gap_strict_rational": gap(base["bern_strict"]),
            "note": "AMENDMENT-1 says 'below -0.2'; the producer and this validator use the float comparison, as the paper's notebook does for the observed diffs; the strict rational version is recorded here for reference."}


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "run-amend1"
    record_name = sys.argv[2] if len(sys.argv) > 2 else f"{run}-validation.json"
    if not record_name.endswith("-validation.json"):
        raise SystemExit("record name must end in -validation.json")
    out_path = os.path.join(PKG, "results", record_name)
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists; a validation record is never overwritten")

    C0 = v1.Checks()
    expected = {}
    for line in open(os.path.join(PKG, "environment", "inputs.sha256")):
        h, rel = line.split()
        expected[rel] = h
    for rel, h in expected.items():
        path = os.path.join(v1.ROOT, rel) if rel.startswith("cache/") else os.path.join(PKG, "private", "code", "underspec-analysis", rel)
        C0.add(f"hash: {rel}", v1.sha256(path) == h, h[:16])

    raw = v1.load_raw()
    diffs, spec = v1.observed(raw)
    nulls = v1.exact_nulls(raw)[0][0]
    bern, bern_strict, counts = bern_rates(raw)
    rng = np.random.default_rng(MY_STREAM)
    mc_z, _ = bern_monte_carlo(counts, bern, rng)
    myW = np.stack([rng.multinomial(20, [1 / 20] * 20, size=3) for _ in range(MY_DRAWS)])
    repW = [np.stack([rng.multinomial(20, [1 / 20] * 20, size=3) for _ in range(REPLICATE_DRAWS)]) for _ in range(REPLICATES)]
    base = {"diffs": diffs, "spec": spec, "nulls": nulls, "bern": bern, "bern_strict": bern_strict,
            "bern_mc_z": mc_z, "myW": myW, "repW": repW}
    prod = load_prod(run)

    C, recomputed = run_checks(base, prod)
    C.items = C0.items + C.items
    tests = corruption_tests(base, prod)

    d = os.path.join("results", run)
    inputs = {f"{d}/{f}": v1.sha256(os.path.join(PKG, d, f)) for f in ("amend1.json", "bern_rates.npy", "boot_weights.npy")}
    for f in ("observed_diffs.npy", "null_rates.npy", "extension.json"):
        inputs[f"results/run-1/{f}"] = v1.sha256(os.path.join(PKG, "results", "run-1", f))
    inputs.update(expected)
    a1 = recomputed["all"]["int/I_excess"]
    record = {
        "validator": "validate/validate_amend1.py",
        "label": "second implementation, AMENDMENT-1",
        "run": run,
        "inputs": inputs,
        "passed": not C.failed() and all(t["rejected"] for t in tests),
        "checks": C.items,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": a1["point"],
            "primary_endpoint_name": "A1 interaction I: Llama excess difference minus gpt-4o excess difference at -0.2, exact label-exchange reference, proportion",
            "primary_ci95_validator_stream": a1["ci95"],
            "blocks": recomputed,
            "bernoulli_float_vs_rational": strict_note(base),
        },
        "notes": [
            "Layer 1 recomputes every amend1.json number from the producer's saved arrays and bootstrap weights; layer 2 recomputes from the zips with exact label-exchange rates (no permutation sampling), an exact binomial Bernoulli reference and a separate 10,000-draw bootstrap (stream 99215001, multinomial weights).",
            "Interval tolerance is 4 Monte Carlo SD of each bound, estimated from 30 replicate 4,000-draw bootstraps, plus 0.0004 for the gap between Monte Carlo and exact label-exchange rates.",
            "The interval covers resampling of requirements given the released outputs; it does not cover output-sampling uncertainty.",
        ],
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1, default=float)
    print(f"passed={record['passed']} checks={len(C.items)} failed={C.failed()}")
    print("corruptions rejected:", sum(t["rejected"] for t in tests), "of", len(tests))
    for t in tests:
        if not t["rejected"]:
            print("NOT REJECTED:", t["name"])
    print("A1 validator:", a1)


if __name__ == "__main__":
    main()
