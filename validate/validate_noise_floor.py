"""Independent validator for the Sec. 3.3 reproduction and the noise-floor extension.

Written from PROTOCOL.md, the paper's metric (pass rate over applicable examples, 1 when
none apply; diff = newer minus older; regression = diff < -0.2) and the released figshare
zips. It does not import anything from src/ or scripts/.

The producer estimates each cell's noise-only rate with 10,000 random label permutations.
This validator computes the exact permutation distribution instead: each example's two
verdict pairs are swapped with probability 1/2, so the newer model's (applicable count,
pass count) after permutation is a sum of independent two-point variables, which a 2D
convolution enumerates exactly. The Monte Carlo estimate must agree with the exact value
within binomial error.

Usage: python validate/validate_noise_floor.py <run-name> [--out <new-record.json>]
Writes results/<run-name>-validation.json (refuses to overwrite).
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
import zipfile
from fractions import Fraction

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
ZIPS = os.path.join(ROOT, "cache", "datasets", "figshare-29067656")
UPSTREAM = os.path.join(PKG, "private", "code", "underspec-analysis", "data")

TASKS = ["product", "commitpack", "trip"]
INPUT_KEY = {"product": "product_text", "commitpack": "code", "trip": "query"}
# older -> newer, in the order PROTOCOL.md lists them; "gpt-4o" is the 2024-08-06 snapshot
PAIRS = [
    ("llama3-70b", "llama3.1-70b"),
    ("llama3.1-70b", "llama3.3-70b"),
    ("llama3-70b", "llama3.3-70b"),
    ("gpt-4o-2024-05-13", "gpt-4o"),
    ("gpt-4o-2024-05-13", "gpt-4o-2024-11-20"),
    ("gpt-4o", "gpt-4o-2024-11-20"),
]
MODELS = sorted({m for p in PAIRS for m in p})
THRESHOLDS = [-0.2, -0.15, -0.1, -0.05]
N_PERM = 10_000
REPORTED = {"unspecified": 0.059444, "specified": 0.030278, "ratio": 1.963303}
MARGIN = 0.0029166
BOOT_DRAWS = 10_000
BOOT_SEED = 7_700_001  # deliberately not the producer's seed
REPLICATES = 40
REPLICATE_DRAWS = 4_000


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def as_bool(v):
    if v is True or v == "True" or v == "true":
        return True
    if v is False or v == "False" or v == "false":
        return False
    raise ValueError(f"unexpected verdict value {v!r}")


def load_raw():
    """Verdict arrays per (task, model, prompt): applicable[100, 20] and passed[100, 20]."""
    raw = {"tasks": {}}
    for task in TASKS:
        reqs = [r["requirement"] for r in json.load(open(os.path.join(UPSTREAM, "requirements", f"{task}.json")))]
        prompts = list(json.load(open(os.path.join(UPSTREAM, "prompts", f"{task}_n10.json"))))
        z = zipfile.ZipFile(os.path.join(ZIPS, f"{task}-results.zip"))
        names = set(z.namelist())
        files, inputs = {}, {}
        for model in MODELS:
            for prompt in prompts:
                fname = f"{model}_{prompt}_valset_evaluated.json"
                if fname not in names:
                    continue
                rows = json.load(z.open(fname))
                app = np.zeros((len(rows), len(reqs)), dtype=bool)
                ok = np.zeros((len(rows), len(reqs)), dtype=bool)
                keys = []
                for i, row in enumerate(rows):
                    verdicts = row["requirements_dict"]
                    if list(verdicts) != ["0"]:
                        raise ValueError(f"{task}/{fname} row {i}: sample keys {list(verdicts)}")
                    v = verdicts["0"]
                    if set(v) != set(reqs):
                        raise ValueError(f"{task}/{fname} row {i}: requirement set differs from {task}.json")
                    for j, r in enumerate(reqs):
                        app[i, j] = as_bool(v[r]["is_applicable"])
                        ok[i, j] = as_bool(v[r]["meets_requirement"]) if app[i, j] else False
                    keys.append(hashlib.sha256(json.dumps(row[INPUT_KEY[task]], sort_keys=True).encode()).hexdigest())
                files[(model, prompt)] = (app, ok)
                inputs[(model, prompt)] = keys
        spec = np.zeros((len(reqs), len(prompts)), dtype=bool)
        for p, prompt in enumerate(prompts):
            m = re.fullmatch(r"fixed_((?:\d+\+)*\d+)", prompt)
            if not m:
                raise ValueError(f"prompt name {prompt}")
            for idx in m.group(1).split("+"):
                spec[int(idx), p] = True
        raw["tasks"][task] = {"reqs": reqs, "prompts": prompts, "files": files, "inputs": inputs, "spec": spec}
    return raw


def rate(a, m):
    return np.where(a > 0, m / np.maximum(a, 1), 1.0)


def observed(raw):
    """diffs[task, pair, req, prompt] and the specified mask spec[task, pair, req, prompt]."""
    diffs = np.full((3, 6, 20, 20), np.nan)
    spec = np.zeros((3, 6, 20, 20), dtype=bool)
    for t, task in enumerate(TASKS):
        T = raw["tasks"][task]
        for k, (old, new) in enumerate(PAIRS):
            for p, prompt in enumerate(T["prompts"]):
                ao, mo = T["files"][(old, prompt)]
                an, mn = T["files"][(new, prompt)]
                diffs[t, k, :, p] = rate(an.sum(0), mn.sum(0)) - rate(ao.sum(0), mo.sum(0))
            spec[t, k] = T["spec"]
    return diffs, spec


_EXACT_CACHE = {}


def exact_cell(ao, mo, an, mn):
    """Exact permutation distribution of newer-minus-older diff for one cell.

    Returns (P[a, m] over the permuted newer model's counts, diff grid)."""
    key = hashlib.sha256(np.stack([ao, mo, an, mn]).astype(np.uint8).tobytes()).hexdigest()
    if key in _EXACT_CACHE:
        return _EXACT_CACHE[key]
    n = len(ao)
    a_tot = int(ao.sum() + an.sum())
    m_tot = int(mo.sum() + mn.sum())
    P = np.zeros((n + 1, n + 1))
    base_a = base_m = 0
    P[0, 0] = 1.0
    for i in range(n):
        x = (int(an[i]), int(mn[i]))
        y = (int(ao[i]), int(mo[i]))
        if x == y:
            base_a += x[0]
            base_m += x[1]
            continue
        Q = np.zeros_like(P)
        for da, dm in (x, y):
            Q[da:, dm:] += 0.5 * P[: n + 1 - da, : n + 1 - dm]
        P = Q
    full = np.zeros((n + 1, n + 1))
    full[base_a:, base_m:] = P[: n + 1 - base_a, : n + 1 - base_m]
    a = np.arange(n + 1)[:, None] * np.ones((1, n + 1))
    m = np.ones((n + 1, 1)) * np.arange(n + 1)[None, :]
    rn = np.where(a > 0, m / np.maximum(a, 1), 1.0)
    ao_left = a_tot - a
    rO = np.where(ao_left > 0, (m_tot - m) / np.maximum(ao_left, 1), 1.0)
    out = (full, rn - rO)
    _EXACT_CACHE[key] = out
    return out


def exact_nulls(raw):
    """Exact noise-only rate per cell and threshold, plus exact one-sided p-values."""
    nulls = np.zeros((4, 3, 6, 20, 20))
    p_le = np.zeros((3, 6, 20, 20))
    p_lt = np.zeros((3, 6, 20, 20))
    for t, task in enumerate(TASKS):
        T = raw["tasks"][task]
        for k, (old, new) in enumerate(PAIRS):
            for p, prompt in enumerate(T["prompts"]):
                ao, mo = T["files"][(old, prompt)]
                an, mn = T["files"][(new, prompt)]
                for r in range(20):
                    P, D = exact_cell(ao[:, r], mo[:, r], an[:, r], mn[:, r])
                    for h, thr in enumerate(THRESHOLDS):
                        nulls[h, t, k, r, p] = P[D < thr].sum()
                    d_obs = rate(an[:, r].sum(), mn[:, r].sum()) - rate(ao[:, r].sum(), mo[:, r].sum())
                    p_le[t, k, r, p] = P[D <= d_obs].sum()
                    p_lt[t, k, r, p] = P[D < d_obs].sum()
    return nulls, p_le, p_lt


def block(diffs, spec, null, thr, pair_idx=slice(None)):
    d, s, nl = diffs[:, pair_idx], spec[:, pair_idx], null[:, pair_idx]
    reg = d < thr
    ou, os_ = reg[~s].mean(), reg[s].mean()
    nu, ns = nl[~s].mean(), nl[s].mean()
    return {
        "observed_unspecified": ou, "observed_specified": os_, "observed_ratio": ou / os_,
        "noise_unspecified": nu, "noise_specified": ns, "noise_gap": nu - ns,
        "excess_unspecified": ou - nu, "excess_specified": os_ - ns,
        "excess_difference": (ou - nu) - (os_ - ns), "excess_ratio": (ou - nu) / (os_ - ns),
    }


def per_requirement(diffs, spec, null, thr, pair_idx=slice(None)):
    """Per-requirement means by type: arrays [3, 20] for observed and noise, each type."""
    d, s, nl = diffs[:, pair_idx], spec[:, pair_idx], null[:, pair_idx]
    reg = (d < thr).astype(float)
    out = {}
    for name, mask in (("u", ~s), ("s", s)):
        w = mask.astype(float)
        out["obs_" + name] = (reg * w).sum(axis=(1, 3)) / w.sum(axis=(1, 3))
        out["noise_" + name] = (nl * w).sum(axis=(1, 3)) / w.sum(axis=(1, 3))
    return out


def bootstrap(pr, draws, rng):
    idx = rng.integers(0, 20, size=(draws, 3, 20))
    take = lambda x: np.take_along_axis(np.broadcast_to(x, (draws, 3, 20)), idx, axis=2).mean(axis=(1, 2))
    ou, os_, nu, ns = take(pr["obs_u"]), take(pr["obs_s"]), take(pr["noise_u"]), take(pr["noise_s"])
    with np.errstate(divide="ignore", invalid="ignore"):
        return {
            "observed_unspecified": ou, "observed_specified": os_, "observed_ratio": ou / os_,
            "noise_unspecified": nu, "noise_specified": ns, "noise_gap": nu - ns,
            "excess_difference": (ou - nu) - (os_ - ns), "excess_ratio": (ou - nu) / (os_ - ns),
        }


def ci(x):
    x = x[np.isfinite(x)]
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def binom_tail_ok(k, p, n=N_PERM, alpha=1e-7):
    """False when k successes in n draws is implausible under rate p (two-sided, alpha)."""
    if p <= 0:
        return k == 0
    if p >= 1:
        return k == n
    mu, sd = n * p, math.sqrt(n * p * (1 - p))
    if abs(k - mu) <= 5.5 * sd + 1:
        return True
    lp = lambda j: math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(p) + (n - j) * math.log1p(-p)
    tail = sum(math.exp(lp(j)) for j in (range(k, n + 1) if k > mu else range(0, k + 1)))
    return tail >= alpha


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def failed(self):
        return [c["name"] for c in self.items if not c["ok"]]


def close(a, b, tol):
    return abs(a - b) <= tol


def run_checks(raw, prod, exact=None):
    """All comparisons between the producer outputs and the independent recomputation."""
    C = Checks()
    rep, ext, null_mc, obs_prod = prod["reproduction"], prod["extension"], prod["null_rates"], prod["observed_diffs"]

    # cohort and split
    for task in TASKS:
        T = raw["tasks"][task]
        nfiles = len(T["files"])
        sizes = {v[0].shape for v in T["files"].values()}
        C.add(f"cohort/{task}: 6 models x 20 prompts present", nfiles == 120, f"{nfiles} files")
        C.add(f"cohort/{task}: 100 examples x 20 requirements per file", sizes == {(100, 20)}, str(sorted(sizes)))
        C.add(f"cohort/{task}: matches reproduction.json checks",
              rep["checks"][task]["files"] == nfiles and rep["checks"][task]["examples_per_file"] == 100
              and rep["checks"][task]["requirements"] == 20 and rep["checks"][task]["prompts"] == 20,
              json.dumps(rep["checks"][task]))
        per_req = sorted(set(T["spec"].sum(1).tolist()))
        cyclic = all(T["spec"][(p + j) % 20, p] for p in range(20) for j in range(10)) and T["spec"].sum() == 200
        C.add(f"split/{task}: each requirement specified in 10 of 20 prompts, cyclic N=10", per_req == [10] and cyclic,
              f"specified prompts per requirement {per_req}")
        aligned = all(len(set(tuple(T["inputs"][(m, p)]) for m in MODELS)) == 1 for p in T["prompts"])
        same_set = len({tuple(v) for v in T["inputs"].values()}) == 1
        C.add(f"split/{task}: the 100 inputs are identical and in the same order across 6 models", aligned,
              f"same 100 inputs across all 20 prompts too: {same_set}")

    diffs, spec = observed(raw)
    reg = diffs < -0.2
    nu_cells, ns_cells = int((~spec).sum()), int(spec.sum())
    ru, rs = int(reg[~spec].sum()), int(reg[spec].sum())
    C.add("counts: 3,600 cells per type", nu_cells == 3600 and ns_cells == 3600
          and rep["cells"] == {"unspecified": nu_cells, "specified": ns_cells}, f"{nu_cells} / {ns_cells}")
    C.add("counts: regressed cells equal reproduction.json", rep["regressed"] == {"unspecified": ru, "specified": rs},
          f"recomputed {ru} / {rs}, producer {rep['regressed']}")
    su, ss = ru / nu_cells, rs / ns_cells
    C.add("counts: shares match the paper to 6 decimals",
          round(su, 6) == REPORTED["unspecified"] and round(ss, 6) == REPORTED["specified"]
          and round(su / ss, 6) == REPORTED["ratio"], f"{su:.6f} / {ss:.6f}, ratio {su / ss:.6f}")
    C.add("identity: reproduction.json shares and ratio", close(rep["share"]["unspecified"], su, 1e-15)
          and close(rep["share"]["specified"], ss, 1e-15) and close(rep["ratio"], su / ss, 1e-12), "")

    # Float diff < -0.2 (protocol, notebook) can count an exact -1/5 tie; check float = strict + ties.
    fr = lambda a, m: Fraction(int(m), int(a)) if a else Fraction(1)
    strict = {"unspecified": 0, "specified": 0}
    tie_cells = []
    for t, task in enumerate(TASKS):
        T = raw["tasks"][task]
        for k, (old, new) in enumerate(PAIRS):
            for p, prompt in enumerate(T["prompts"]):
                ao, mo = T["files"][(old, prompt)]
                an, mn = T["files"][(new, prompt)]
                A0, M0, A1, M1 = ao.sum(0), mo.sum(0), an.sum(0), mn.sum(0)
                for r in range(20):
                    d = fr(A1[r], M1[r]) - fr(A0[r], M0[r])
                    typ = "specified" if spec[t, k, r, p] else "unspecified"
                    if d < Fraction(-1, 5):
                        strict[typ] += 1
                    elif d == Fraction(-1, 5) and reg[t, k, r, p]:
                        tie_cells.append({"task": task, "pair": f"{old} -> {new}", "prompt": prompt,
                                          "requirement_index": r, "type": typ, "exact_diff": "-1/5"})
    ties = {typ: sum(c["type"] == typ for c in tie_cells) for typ in strict}
    C.add("counts: float count = strict rational count + float-rounded ties at exactly -0.2",
          all(strict[typ] + ties[typ] == {"unspecified": ru, "specified": rs}[typ] for typ in strict),
          f"strict rational {strict}, ties counted by float rounding {ties}")

    # element-wise observed diffs
    shape_ok = obs_prod.shape == diffs.shape
    maxdev = float(np.nanmax(np.abs(obs_prod - diffs))) if shape_ok else float("inf")
    C.add("cells: observed_diffs.npy equals the independent recomputation in every cell",
          shape_ok and not np.isnan(obs_prod).any() and maxdev <= 1e-12, f"max abs deviation {maxdev:.3g}")

    # exact nulls vs Monte Carlo
    if exact is None:
        exact = exact_nulls(raw)
    nulls, p_le, p_lt = exact
    bad = 0
    if null_mc.shape != nulls.shape:
        bad = -1
    else:
        k_mc = np.rint(null_mc * N_PERM)
        integral = np.abs(null_mc * N_PERM - k_mc).max() < 1e-6
        for ix in np.ndindex(nulls.shape):
            if not binom_tail_ok(int(k_mc[ix]), float(nulls[ix])):
                bad += 1
        C.add("cells: Monte Carlo null rates are counts out of 10,000 permutations", integral, "")
    C.add("cells: every Monte Carlo null rate agrees with the exact permutation rate (binomial, two-sided 1e-7)",
          bad == 0, f"{bad} of {nulls.size} cell-threshold rates outside" if bad >= 0 else "shape mismatch")

    # point estimates: producer blocks from its own arrays (identities) and from exact nulls (tolerance)
    tol_point = 2e-4  # protocol's Monte Carlo tolerance on G
    out_rec = {}
    blocks = [("primary", "-0.2", 0, slice(None), ext["primary"]["point"])]
    for h, key in ((1, "-0.15"), (2, "-0.1"), (3, "-0.05")):
        blocks.append((f"threshold {key}", key, h, slice(None), ext["secondary"]["thresholds"][key]["point"]))
    blocks.append(("family llama", "-0.2", 0, slice(0, 3), ext["secondary"]["families"]["llama"]["point"]))
    blocks.append(("family gpt-4o", "-0.2", 0, slice(3, 6), ext["secondary"]["families"]["gpt-4o"]["point"]))
    for label, key, h, pid, point in blocks:
        thr = float(key)
        from_prod = block(obs_prod, spec, null_mc[h], thr, pid)
        from_exact = block(diffs, spec, nulls[h], thr, pid)
        dev_id = max(abs(point[f] - from_prod[f]) for f in point)
        C.add(f"identity: {label} point estimates equal the means of the saved arrays", dev_id <= 1e-12, f"max dev {dev_id:.3g}")
        dev_g = abs(point["noise_gap"] - from_exact["noise_gap"])
        C.add(f"exact: {label} noise gap G within 0.0002 of the exact-permutation G", dev_g <= tol_point,
              f"producer {point['noise_gap']:.6f}, exact {from_exact['noise_gap']:.6f}")
        dev_ed = abs(point["excess_difference"] - from_exact["excess_difference"])
        C.add(f"exact: {label} excess difference within 0.0002 of exact", dev_ed <= tol_point,
              f"producer {point['excess_difference']:.6f}, exact {from_exact['excess_difference']:.6f}")
        out_rec[label] = {f: float(v) for f, v in from_exact.items()}

    # per-seed spread is consistent with the mean
    seeds = ext["per_seed_point"]
    mean_g = float(np.mean([seeds[s]["noise_gap"] for s in seeds]))
    C.add("identity: mean of per-seed G equals the reported G", close(mean_g, ext["primary"]["point"]["noise_gap"], 1e-12),
          f"{mean_g:.9f}")

    # bootstrap intervals, recomputed from the producer's saved arrays with an independent resampler
    pr = per_requirement(obs_prod, spec, null_mc[0], -0.2)
    rng = np.random.default_rng(BOOT_SEED)
    big = bootstrap(pr, BOOT_DRAWS, rng)
    reps = [bootstrap(pr, REPLICATE_DRAWS, rng) for _ in range(REPLICATES)]
    ci_rec = {}
    for f in ("observed_unspecified", "observed_specified", "observed_ratio", "noise_unspecified",
              "noise_specified", "noise_gap", "excess_difference", "excess_ratio"):
        mine = ci(big[f])
        sd = np.std([ci(r[f]) for r in reps], axis=0, ddof=1)
        theirs = ext["primary"]["ci95"][f]
        ok = all(abs(theirs[i] - mine[i]) <= 4 * sd[i] + 1e-9 for i in range(2))
        C.add(f"bootstrap: {f} 95% interval within 4 Monte Carlo SD of an independent 10,000-draw bootstrap", ok,
              f"producer [{theirs[0]:.6f}, {theirs[1]:.6f}], validator [{mine[0]:.6f}, {mine[1]:.6f}], SD of bounds at 4,000 draws [{sd[0]:.2g}, {sd[1]:.2g}]")
        ci_rec[f] = mine
    p_le0 = float((big["excess_difference"] <= 0).mean())
    C.add("bootstrap: share of draws with excess difference <= 0 agrees (within 0.005)",
          abs(p_le0 - ext["primary"]["p_excess_difference_le_0"]) <= 0.005,
          f"producer {ext['primary']['p_excess_difference_le_0']:.5f}, validator {p_le0:.5f}")
    upper_mine = ci_rec["noise_gap"][1]
    decision_producer = ext["primary"]["noise_gap_upper_below_margin"]
    C.add("decision: H1 (upper bound of G below M) gives the same verdict", decision_producer == (upper_mine < MARGIN),
          f"producer upper below M: {decision_producer}; validator upper {upper_mine:.6f} vs M {MARGIN}")
    pr_exact = per_requirement(diffs, spec, nulls[0], -0.2)
    ci_exact = ci(bootstrap(pr_exact, BOOT_DRAWS, np.random.default_rng(BOOT_SEED + 1))["noise_gap"])

    # descriptive: permutation p-values (ties at the observed diff counted as "at least as extreme")
    neg = diffs < 0
    share_le = {n: float(((p_le < 0.05) & neg)[m].mean()) for n, m in (("unspecified", ~spec), ("specified", spec))}
    share_lt = {n: float(((p_lt < 0.05) & neg)[m].mean()) for n, m in (("unspecified", ~spec), ("specified", spec))}
    rep_p = ext["secondary"]["permutation_p_below_0.05"]
    ok_p = all(abs(rep_p[n] - share_le[n]) <= 0.01 for n in rep_p)
    C.add("secondary: share of cells with permutation p < 0.05 and a negative diff (exact, p = P(D <= d))", ok_p,
          f"producer {rep_p}, exact {share_le}; with strict P(D < d): {share_lt}")

    recomputed = {
        "primary_endpoint": out_rec["primary"]["noise_gap"],
        "primary_endpoint_name": "noise-floor gap G at -0.2 (exact permutation distribution)",
        "primary_ci95_from_exact_nulls": ci_exact,
        "primary_ci95_from_producer_arrays_10000_draws": ci_rec["noise_gap"],
        "regressed": {"unspecified": ru, "specified": rs},
        "share": {"unspecified": su, "specified": ss, "ratio": su / ss},
        "regressed_strict_rational": strict,
        "share_strict_rational": {"unspecified": strict["unspecified"] / nu_cells, "specified": strict["specified"] / ns_cells,
                                  "ratio": (strict["unspecified"] / nu_cells) / (strict["specified"] / ns_cells)},
        "float_ties_counted": tie_cells,
        "blocks_exact": out_rec,
        "bootstrap_ci95_10000_draws": ci_rec,
        "permutation_p_below_0.05": {"le": share_le, "lt": share_lt},
    }
    return C, recomputed


def load_prod(run_dir):
    """The producer saves arrays as [..., task, pair, prompt, requirement]; this validator works in
    [..., task, pair, requirement, prompt], so the last two axes are swapped on load. The cell-by-cell
    observed-diff check confirms the layout."""
    return {
        "reproduction": json.load(open(os.path.join(run_dir, "reproduction.json"))),
        "extension": json.load(open(os.path.join(run_dir, "extension.json"))),
        "null_rates": np.swapaxes(np.load(os.path.join(run_dir, "null_rates.npy"), allow_pickle=False), -1, -2),
        "observed_diffs": np.swapaxes(np.load(os.path.join(run_dir, "observed_diffs.npy"), allow_pickle=False), -1, -2),
    }


def corruption_tests(raw, prod, exact):
    """Plant one corruption at a time and confirm the checks reject it."""
    import copy

    nulls = exact[0]
    tests = []

    def attempt(name, prod_c=None, raw_c=None, recompute_exact=False):
        ex = exact_nulls(raw_c) if recompute_exact else exact
        C, _ = run_checks(raw_c or raw, prod_c or prod, ex)
        f = C.failed()
        tests.append({"name": name, "rejected": bool(f), "failed_checks": f})

    # reorder: swap two requirement slices of observed_diffs
    p = dict(prod); p["observed_diffs"] = prod["observed_diffs"].copy()
    p["observed_diffs"][0, :, [0, 1]] = p["observed_diffs"][0, :, [1, 0]]
    attempt("reorder: swap requirements 0 and 1 of product in observed_diffs.npy", prod_c=p)

    # reorder: swap the two cells with the most different exact null rates in null_rates.npy
    flat = nulls[0].reshape(-1)
    hi, lo = int(flat.argmax()), int(flat.argmin())
    p = dict(prod); nr = prod["null_rates"].copy().reshape(4, -1)
    nr[:, [hi, lo]] = nr[:, [lo, hi]]
    p["null_rates"] = nr.reshape(prod["null_rates"].shape)
    attempt("reorder: swap two cells of null_rates.npy", prod_c=p)

    # score change: G in extension.json
    p = dict(prod); p["extension"] = copy.deepcopy(prod["extension"])
    p["extension"]["primary"]["point"]["noise_gap"] += 0.0005
    attempt("score change: primary G in extension.json +0.0005", prod_c=p)

    # score change: one null rate whose exact value is 0
    p = dict(prod); nr = prod["null_rates"].copy()
    ix = tuple(int(i) for i in np.argwhere(nulls == 0)[0])
    nr[ix] += 0.003
    p["null_rates"] = nr
    attempt("score change: one cell's null rate +0.003 where the exact rate is 0", prod_c=p)

    # score change: upper bound of the G interval
    p = dict(prod); p["extension"] = copy.deepcopy(prod["extension"])
    p["extension"]["primary"]["ci95"]["noise_gap"][1] = 0.0025
    attempt("score change: upper 95% bound of G set to 0.0025 (below M)", prod_c=p)

    # membership change: a model-prompt file missing from the cohort
    r = {"tasks": dict(raw["tasks"])}
    T = dict(raw["tasks"]["trip"]); T["files"] = dict(T["files"]); T["inputs"] = dict(T["inputs"])
    drop = ("gpt-4o", T["prompts"][3])
    T["files"].pop(drop); T["inputs"].pop(drop)
    r["tasks"]["trip"] = T
    try:
        attempt("membership change: one trip file (gpt-4o, prompt 4) removed from the cohort", raw_c=r)
    except KeyError:
        tests.append({"name": "membership change: one trip file (gpt-4o, prompt 4) removed from the cohort",
                      "rejected": True, "failed_checks": ["loader: missing (model, prompt) file raises KeyError"]})

    # membership change: one requirement's cells replaced by another's (duplicated membership)
    p = dict(prod); od = prod["observed_diffs"].copy(); nr = prod["null_rates"].copy()
    od[2, :, 7] = od[2, :, 8]; nr[:, 2, :, 7] = nr[:, 2, :, 8]
    p["observed_diffs"] = od; p["null_rates"] = nr
    attempt("membership change: trip requirement 8 duplicated over requirement 7 in both arrays", prod_c=p)

    # membership change: regressed count in reproduction.json
    p = dict(prod); p["reproduction"] = copy.deepcopy(prod["reproduction"])
    p["reproduction"]["regressed"]["unspecified"] -= 1
    attempt("membership change: one unspecified cell dropped from the regressed count", prod_c=p)

    # label flip: one judge verdict in the raw data
    r = {"tasks": dict(raw["tasks"])}
    T = dict(raw["tasks"]["product"]); T["files"] = dict(T["files"])
    key = ("llama3.3-70b", T["prompts"][0])
    app, ok = T["files"][key]
    j = int(np.argwhere(app[:, 5])[0][0])
    ok2 = ok.copy(); ok2[j, 5] = not ok2[j, 5]
    T["files"][key] = (app, ok2)
    r["tasks"]["product"] = T
    attempt("label flip: one meets_requirement verdict flipped in the raw product data", raw_c=r, recompute_exact=True)

    # label flip: specified/unspecified label of one regressed unspecified cell
    diffs, spec = observed(raw)
    t, k, rq, pp = (int(i) for i in np.argwhere((diffs < -0.2) & ~spec)[0])
    r = {"tasks": dict(raw["tasks"])}
    T = dict(raw["tasks"][TASKS[t]]); s2 = T["spec"].copy(); s2[rq, pp] = True; T["spec"] = s2
    r["tasks"][TASKS[t]] = T
    attempt("label flip: one regressed unspecified cell relabelled specified", raw_c=r)
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", default="run-1")
    parser.add_argument("--out", help="Write a new validation record without replacing the archived record")
    args = parser.parse_args()
    run = args.run
    run_dir = os.path.join(PKG, "results", run)
    out_path = args.out or os.path.join(PKG, "results", f"{run}-validation.json")
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists; a validation record is never overwritten")

    C = Checks()
    expected = {}
    for line in open(os.path.join(PKG, "environment", "inputs.sha256")):
        h, rel = line.split()
        expected[rel] = h
    for rel, h in expected.items():
        path = os.path.join(ROOT, rel) if rel.startswith("cache/") else os.path.join(PKG, "private", "code", "underspec-analysis", rel)
        got = sha256(path)
        C.add(f"hash: {rel}", got == h, got[:16])

    raw = load_raw()
    prod = load_prod(run_dir)
    exact = exact_nulls(raw)
    C2, recomputed = run_checks(raw, prod, exact)
    C.items += C2.items
    tests = corruption_tests(raw, prod, exact)

    inputs = {}
    for f in ("reproduction.json", "extension.json", "null_rates.npy", "observed_diffs.npy"):
        inputs[f"results/{run}/{f}"] = sha256(os.path.join(run_dir, f))
    for rel in expected:
        inputs[rel] = expected[rel]
    record = {
        "validator": "validate/validate_noise_floor.py",
        "label": "separately implemented local validation",
        "run": run,
        "inputs": inputs,
        "passed": not C.failed() and all(t["rejected"] for t in tests),
        "checks": C.items,
        "corruption_tests": tests,
        "recomputed": recomputed,
        "notes": [
            "Noise-only rates are computed from the exact permutation distribution (2D convolution over examples), not by sampling.",
            "Bootstrap seed 7700001 and 10,000 draws, independent of the producer's seed and draw count; tolerance is 4 Monte Carlo SD of each bound, estimated from 40 replicate 4,000-draw bootstraps.",
            "Regression uses float comparison (diff < -0.2) as PROTOCOL.md and the paper's notebook do; an exact rational recount is recorded beside it, and the float-rounded ties at exactly -1/5 are listed in recomputed.float_ties_counted.",
            "Pair order and the gpt-4o = 2024-08-06 alias follow PROTOCOL.md; the producer's array layout ([task, pair, prompt, requirement]) was read from its runner docstring comment, and the observed-diff check confirms it cell by cell.",
        ],
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1, default=float)
    print(f"passed={record['passed']} checks={len(C.items)} failed={C.failed()}")
    print("corruptions rejected:", sum(t["rejected"] for t in tests), "of", len(tests))
    print("G exact:", recomputed["primary_endpoint"], recomputed["primary_ci95_from_exact_nulls"])


if __name__ == "__main__":
    main()
