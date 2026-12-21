"""Compare the AMENDMENT-1 clean rerun with the first amendment run under PROTOCOL.md's rerun tolerance.

Counts and point values must be identical, interval bounds equal to 6 decimals, and the saved arrays
byte-identical. progress.jsonl differs only in timestamps and is compared by event sequence.
Writes results/rerun-amend1.json (refuses to overwrite; results/rerun.json, the run-1 record, is not touched).

Usage: python validate/compare_rerun_amend1.py <first-run> <rerun> <commands-json>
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
    return "round6" if ("ci95" in path) else "exact"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    first, rerun, commands = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    out_path = os.path.join(PKG, "results", "rerun-amend1.json")
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists; a rerun record is never edited")
    d1, d2 = os.path.join(PKG, "results", first), os.path.join(PKG, "results", rerun)
    compared, differences = [], []
    leaves = []
    walk(json.load(open(os.path.join(d1, "amend1.json"))), json.load(open(os.path.join(d2, "amend1.json"))), "amend1.json", leaves)
    max_dev = 0.0
    for path, kind, x, y in leaves:
        compared.append(path)
        if kind != "leaf":
            differences.append({"field": path, "first": x, "rerun": y, "rule": kind})
            continue
        if isinstance(x, float) and isinstance(y, float):
            max_dev = max(max_dev, abs(x - y))
        ok = round(x, 6) == round(y, 6) if rule(path) == "round6" and isinstance(x, float) and isinstance(y, float) else x == y
        if not ok:
            differences.append({"field": path, "first": x, "rerun": y, "rule": rule(path)})
    arrays = {}
    for name in ("bern_rates.npy", "boot_weights.npy"):
        a, b = np.load(os.path.join(d1, name)), np.load(os.path.join(d2, name))
        same = a.shape == b.shape and a.dtype == b.dtype and np.array_equal(a, b)
        h1, h2 = sha(os.path.join(d1, name)), sha(os.path.join(d2, name))
        arrays[name] = {"identical": bool(same), "sha256_first": h1, "sha256_rerun": h2, "bytes_identical": h1 == h2}
        compared.append(name)
        if not same or h1 != h2:
            differences.append({"field": name, "rule": "byte-identical array"})
    ev = lambda d: [json.loads(l)["event"] for l in open(os.path.join(d, "progress.jsonl"))]
    compared.append("progress.jsonl event sequence")
    if ev(d1) != ev(d2):
        differences.append({"field": "progress.jsonl", "first": ev(d1), "rerun": ev(d2), "rule": "same event sequence"})
    record = {
        "label": "clean rerun, AMENDMENT-1",
        "environment": "fresh venv from environment/uv.lock built with UV_NO_CACHE=1 into private/scratch/rerun-venv-amend1 (outside environment/, wheels downloaded again), PYTHONDONTWRITEBYTECODE=1, python -B and an empty PYTHONPYCACHEPREFIX",
        "commands": commands,
        "first_run": f"results/{first}",
        "rerun": f"results/{rerun}",
        "compared": compared,
        "excluded_fields": ["progress.jsonl timestamps (event sequence compared instead)", "wall-clock timings in the receipts"],
        "tolerances": {"counts, booleans, strings and point values": "identical", "interval bounds (fields under ci95)": "equal to 6 decimals",
                       "bern_rates.npy, boot_weights.npy": "byte-identical"},
        "fields_compared": len(leaves),
        "max_abs_float_difference": max_dev,
        "arrays": arrays,
        "matched": not differences,
        "differences": differences,
        "scope": "AMENDMENT-1 reads run-1's observed_diffs.npy and null_rates.npy; run-1 itself and its clean rerun are compared in results/rerun.json (byte-identical arrays), so this rerun covers every method of the amendment: the label-exchange measures, the exact Bernoulli reference, the paired bootstrap, the strata, the readings, A6 and A7.",
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(f"matched={record['matched']} fields={len(leaves)} max_abs_float_difference={max_dev} differences={len(differences)}")


if __name__ == "__main__":
    main()
