"""Re-score the released judged outputs of Yang et al. (Sec. 3.3) and estimate how much of the
regression share is sampling noise.

Our own implementation of the paper's metric: per (model, prompt) the pass rate of a requirement
is the share of applicable examples that meet it, or 1 when no example is applicable. A cell is
(task, requirement, prompt, model pair); its diff is newer minus older pass rate. A regression is a
diff below -0.2 (strict).
"""
import json
import re
import zipfile

import numpy as np

TASKS = ("product", "commitpack", "trip")
MODELS = ("llama3-70b", "llama3.1-70b", "llama3.3-70b", "gpt-4o-2024-05-13", "gpt-4o", "gpt-4o-2024-11-20")
PAIRS = ((0, 1), (1, 2), (0, 2), (3, 4), (3, 5), (4, 5))
THRESHOLD = -0.2


def specified_mask(prompt_names, n_req):
    """mask[p, r] is True when prompt p names requirement r in its fixed_i+j+... key."""
    mask = np.zeros((len(prompt_names), n_req), dtype=bool)
    for p, name in enumerate(prompt_names):
        m = re.fullmatch(r"fixed_([0-9+]+)", name)
        if not m:
            raise ValueError(f"unexpected prompt name {name}")
        mask[p, [int(i) for i in m.group(1).split("+")]] = True
    return mask


def load_task(zip_path, requirement_strings, prompt_names):
    """Return applicable and meets arrays shaped [model, prompt, example, requirement] (bool)."""
    z = zipfile.ZipFile(zip_path)
    app = meets = None
    for mi, model in enumerate(MODELS):
        for pi, prompt in enumerate(prompt_names):
            records = json.loads(z.read(f"{model}_{prompt}_valset_evaluated.json"))
            if app is None:
                shape = (len(MODELS), len(prompt_names), len(records), len(requirement_strings))
                app, meets = np.zeros(shape, bool), np.zeros(shape, bool)
            if len(records) != app.shape[2]:
                raise ValueError(f"{model}_{prompt}: {len(records)} examples, expected {app.shape[2]}")
            for ei, rec in enumerate(records):
                verdicts = rec["requirements_dict"]["0"]
                for ri, req in enumerate(requirement_strings):
                    v = verdicts[req]
                    app[mi, pi, ei, ri] = bool(v["is_applicable"])
                    meets[mi, pi, ei, ri] = bool(v["meets_requirement"])
    return app, meets


def pass_rate(app, meets, axis=-2):
    """Share of applicable examples that meet the requirement; 1 where none is applicable."""
    n_app = app.sum(axis=axis)
    n_pass = (app & meets).sum(axis=axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        rate = n_pass / n_app
    return np.where(n_app == 0, 1.0, rate)


def cell_diffs(app, meets):
    """diffs[pair, prompt, requirement] = newer minus older pass rate."""
    rate = pass_rate(app, meets)  # [model, prompt, requirement]
    return np.stack([rate[b] - rate[a] for a, b in PAIRS])


def null_regression_rates(app, meets, n_perm, rng, thresholds=(THRESHOLD,), observed=None):
    """Per cell and threshold, the share of label permutations with a diff below the threshold.

    Under no change between the two model versions, each example's pair of judged outputs is
    exchangeable, so the permutation swaps the two versions' verdicts example by example. The
    same swap applies to every requirement of an example, since both come from one output.
    With `observed` diffs [pair, prompt, requirement], also returns one-sided permutation
    p-values P(null diff <= observed diff), counting the observed labelling.
    """
    n_pairs, (n_models, n_prompts, n_ex, n_req) = len(PAIRS), app.shape
    rates = np.zeros((len(thresholds), n_pairs, n_prompts, n_req))
    pvals = np.zeros((n_pairs, n_prompts, n_req))
    for k, (a, b) in enumerate(PAIRS):
        for p in range(n_prompts):
            swap = rng.random((n_perm, n_ex, 1)) < 0.5
            app_a = np.where(swap, app[b, p], app[a, p])
            app_b = np.where(swap, app[a, p], app[b, p])
            met_a = np.where(swap, meets[b, p], meets[a, p])
            met_b = np.where(swap, meets[a, p], meets[b, p])
            d = pass_rate(app_b, met_b) - pass_rate(app_a, met_a)  # [perm, requirement]
            for j, thr in enumerate(thresholds):
                rates[j, k, p] = (d < thr).mean(axis=0)
            if observed is not None:
                pvals[k, p] = ((d <= observed[k, p] + 1e-12).sum(axis=0) + 1) / (n_perm + 1)
    if observed is not None:
        return rates, pvals
    return rates[0] if len(thresholds) == 1 else rates


def shares(diffs, null_rates, spec, weights):
    """Observed and noise-only regression shares by type, with requirement weights.

    diffs, null_rates: [task, pair, prompt, requirement]; spec: [task, prompt, requirement];
    weights: [task, requirement] (bootstrap multiplicities, ones for the point estimate).
    """
    w = np.broadcast_to(weights[:, None, None, :], diffs.shape)
    s = np.broadcast_to(spec[:, None, :, :], diffs.shape)
    reg = diffs < THRESHOLD
    out = {}
    for name, sel in (("unspecified", ~s), ("specified", s)):
        tot = (w * sel).sum()
        obs = (w * sel * reg).sum() / tot
        noise = (w * sel * null_rates).sum() / tot
        out[name] = {"observed": obs, "noise": noise, "excess": obs - noise}
    return out


def summary(sh):
    u, s = sh["unspecified"], sh["specified"]
    return {
        "observed_unspecified": u["observed"], "observed_specified": s["observed"],
        "observed_ratio": u["observed"] / s["observed"] if s["observed"] > 0 else float("inf"),
        "noise_unspecified": u["noise"], "noise_specified": s["noise"],
        "noise_gap": u["noise"] - s["noise"],
        "excess_unspecified": u["excess"], "excess_specified": s["excess"],
        "excess_difference": u["excess"] - s["excess"],
        "excess_ratio": u["excess"] / s["excess"] if s["excess"] > 0 else float("inf"),
    }


def cluster_bootstrap(diffs, null_rates, spec, n_boot, rng):
    """Resample requirements with replacement within each task; return one summary per draw."""
    n_task, n_req = spec.shape[0], spec.shape[2]
    draws = []
    for _ in range(n_boot):
        idx = rng.integers(0, n_req, size=(n_task, n_req))
        weights = np.stack([np.bincount(idx[t], minlength=n_req) for t in range(n_task)]).astype(float)
        draws.append(summary(shares(diffs, null_rates, spec, weights)))
    return draws


def percentile_interval(values, level=0.95):
    v = np.asarray(values, float)
    lo, hi = np.percentile(v, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    return [float(lo), float(hi)]
