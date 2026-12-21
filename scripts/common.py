"""Paths and input loading shared by the runners."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
CACHE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "figshare-29067656")
UPSTREAM = os.path.join(PKG, "private", "code", "underspec-analysis", "data")
sys.path[:0] = [os.path.join(PKG, "src"), TOOLKIT]

import numpy as np  # noqa: E402
import underspec_noise as un  # noqa: E402


def task_inputs(task):
    """Requirement strings (file order) and prompt names (file order) from the authors' data files."""
    with open(os.path.join(UPSTREAM, "requirements", f"{task}.json")) as f:
        reqs = [r["requirement"] for r in json.load(f)]
    with open(os.path.join(UPSTREAM, "prompts", f"{task}_n10.json")) as f:
        prompts = list(json.load(f))
    return reqs, prompts


def load(tasks):
    """Stack tasks into arrays: diffs and spec plus the raw verdicts per task."""
    app_all, meets_all, spec_all, checks = [], [], [], {}
    for task in tasks:
        reqs, prompts = task_inputs(task)
        app, meets = un.load_task(os.path.join(CACHE, f"{task}-results.zip"), reqs, prompts)
        spec = un.specified_mask(prompts, len(reqs))
        checks[task] = {
            "files": int(app.shape[0] * app.shape[1]), "examples_per_file": int(app.shape[2]),
            "requirements": int(app.shape[3]), "prompts": int(app.shape[1]),
            "specified_prompts_per_requirement": sorted(set(spec.sum(axis=0).tolist())),
        }
        app_all.append(app); meets_all.append(meets); spec_all.append(spec)
    return app_all, meets_all, np.stack(spec_all), checks


def to_jsonable(x):
    if isinstance(x, dict):
        return {k: to_jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [to_jsonable(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x
