"""Compare a clean rerun with the sealed run under PROTOCOL.md's rerun tolerance.

Counts and point estimates must be identical, interval bounds equal to 6 decimals, and the
saved arrays identical. Writes results/rerun.json (refuses to overwrite).

Usage: python validate/compare_rerun.py <sealed-run> <rerun> <commands-json>
"""

import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append((f"{path}.{k}", "missing on one side", a.get(k), b.get(k)))
            else:
                walk(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, "length", len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out)
    else:
        out.append((path, "leaf", a, b))


def rule(path):
    return "round6" if ".ci95." in path else "exact"


def main():
    sealed, rerun, commands = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    out_path = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out_path):
        raise SystemExit("results/rerun.json exists; the first rerun record is never edited")
    d1, d2 = os.path.join(PKG, "results", sealed), os.path.join(PKG, "results", rerun)
    compared, differences = [], []
    for name in ("reproduction.json", "extension.json"):
        leaves = []
        walk(json.load(open(os.path.join(d1, name))), json.load(open(os.path.join(d2, name))), name, leaves)
        for path, kind, x, y in leaves:
            compared.append(path)
            if kind != "leaf":
                differences.append({"field": path, "sealed": x, "rerun": y, "rule": kind})
                continue
            if rule(path) == "round6" and isinstance(x, float) and isinstance(y, float):
                ok = round(x, 6) == round(y, 6)
            else:
                ok = x == y
            if not ok:
                differences.append({"field": path, "sealed": x, "rerun": y, "rule": rule(path)})
    arrays = {}
    for name in ("null_rates.npy", "observed_diffs.npy"):
        a = np.load(os.path.join(d1, name), allow_pickle=False)
        b = np.load(os.path.join(d2, name), allow_pickle=False)
        same = a.shape == b.shape and np.array_equal(a, b)
        compared.append(name)
        arrays[name] = {
            "sealed_sha256": hashlib.sha256(open(os.path.join(d1, name), "rb").read()).hexdigest(),
            "rerun_sha256": hashlib.sha256(open(os.path.join(d2, name), "rb").read()).hexdigest(),
            "identical": bool(same),
        }
        if not same:
            differences.append({"field": name, "rule": "exact", "max_abs": float(np.max(np.abs(a - b))) if a.shape == b.shape else "shape"})
    n_ci = sum(1 for p in compared if rule(p) == "round6")
    record = {
        "label": "clean rerun",
        "environment": "fresh venv from uv.lock with UV_NO_CACHE=1 (new directory, wheels downloaded again), "
                       "PYTHONDONTWRITEBYTECODE=1, python -B and an empty PYTHONPYCACHEPREFIX so no earlier bytecode is read",
        "commands": commands,
        "sealed_run": f"results/{sealed}",
        "rerun": f"results/{rerun}",
        "compared": compared,
        "excluded_fields": ["progress.jsonl timestamps", "console logs", "receipt timings"],
        "tolerances": {
            "counts and point estimates": "identical",
            "ci95 bounds": f"equal to 6 decimals ({n_ci} bounds)",
            "null_rates.npy and observed_diffs.npy": "identical arrays",
        },
        "arrays": arrays,
        "matched": not differences,
        "differences": differences,
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"matched={record['matched']} fields={len(compared)} differences={len(differences)}")


if __name__ == "__main__":
    main()
