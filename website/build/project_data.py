"""Write public/data.json from validated results only. Fails if the validation did not pass or a hashed input changed.

Projected: the claims (id, text, display values), the summary blocks the charts draw (run-1 extension.json
and the AMENDMENT-1 amend1.json, each only after its validation record passed), and per cell the observed
pass-rate change and the label-exchange reference rate of a drop below -0.2 (run-1 arrays, cell order
[task][update][prompt][requirement]; the run files name that rate noise). Verdict files are tied in by their sha256 from
build/verdicts-manifest.json, which extract_verdicts.py writes from the validated zips.
"""
import ast
import hashlib
import json
import os
import re
import struct

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
OUT = os.path.join(SITE, "public", "data.json")
TASKS = ("product", "commitpack", "trip")
UPDATES = [
    {"id": "llama-3-31", "family": "llama", "older": 0, "newer": 1, "label": "Llama 3 70B to Llama 3.1 70B"},
    {"id": "llama-31-33", "family": "llama", "older": 1, "newer": 2, "label": "Llama 3.1 70B to Llama 3.3 70B"},
    {"id": "llama-3-33", "family": "llama", "older": 0, "newer": 2, "label": "Llama 3 70B to Llama 3.3 70B"},
    {"id": "gpt4o-0513-0806", "family": "gpt-4o", "older": 3, "newer": 4, "label": "gpt-4o 2024-05-13 to 2024-08-06"},
    {"id": "gpt4o-0513-1120", "family": "gpt-4o", "older": 3, "newer": 5, "label": "gpt-4o 2024-05-13 to 2024-11-20"},
    {"id": "gpt4o-0806-1120", "family": "gpt-4o", "older": 4, "newer": 5, "label": "gpt-4o 2024-08-06 to 2024-11-20"},
]
TASK_LABELS = {"product": "Product descriptions", "commitpack": "Commit messages", "trip": "Trip plans"}
DIFF_DP, NULL_DP = 6, 6


def keep_side(v):
    """Round to DIFF_DP places, except the two float ties just below -0.2 that the paper counts."""
    r = round(v, DIFF_DP)
    return v if (v < -0.2) != (r < -0.2) else r


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_npy(path):
    """Little-endian float64 .npy in C order, read without numpy so the build needs only the standard library."""
    with open(path, "rb") as f:
        assert f.read(6) == b"\x93NUMPY", path
        major = f.read(2)[0]
        hlen = struct.unpack("<H" if major == 1 else "<I", f.read(2 if major == 1 else 4))[0]
        header = ast.literal_eval(f.read(hlen).decode("latin1"))
        assert header["descr"] == "<f8" and not header["fortran_order"], header
        shape = header["shape"]
        n = 1
        for s in shape:
            n *= s
        flat = struct.unpack(f"<{n}d", f.read(8 * n))
    def nest(offset, dims):
        if len(dims) == 1:
            return list(flat[offset:offset + dims[0]])
        step = 1
        for d in dims[1:]:
            step *= d
        return [nest(offset + i * step, dims[1:]) for i in range(dims[0])]
    return shape, nest(0, list(shape))


def specified(prompt_names, n_req):
    mask = []
    for name in prompt_names:
        m = re.fullmatch(r"fixed_([0-9+]+)", name)
        assert m, name
        named = {int(i) for i in m.group(1).split("+")}
        mask.append([r in named for r in range(n_req)])
    return mask


def amendment_block(a):
    """The AMENDMENT-1 values the page draws: the family interactions and the task strata, copied unchanged."""
    def iv(b):
        return {"point": b["point"], "ci95": b["ci95"], "share_of_draws_le_0": b["share_of_draws_le_0"]}
    def sv(b):
        return {"point": b["point"], "ci95": b["ci95"]}
    keep = ("raw_gap", "raw_ratio", "excess_difference", "bern_gap")
    return {
        "n_boot": a["n_boot"], "post_hoc": a["post_hoc"],
        "interactions": {s: {k: iv(v) for k, v in blk.items()} for s, blk in a["interactions"].items()},
        "strata": {s: {f: {k: sv(v[k]) for k in keep} for f, v in fams.items()} for s, fams in a["strata"].items()},
        "regressed_cells": a["regressed_cells"],
        "minimum_detectable_effect_80pct": a["minimum_detectable_effect_80pct"],
    }


def build():
    rec = json.load(open(os.path.join(PKG, "results", "run-1-validation.json")))
    assert rec["passed"] is True, "run-1 validation did not pass"
    for rel, digest in rec["inputs"].items():
        if rel.startswith("results/"):
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after the validation"
    manifest = json.load(open(os.path.join(SITE, "build", "verdicts-manifest.json")))
    for rel, digest in manifest["inputs"].items():
        assert rec["inputs"][rel] == digest, f"verdicts were packed from {rel} with a different hash"
    for name, digest in manifest["files"].items():
        assert sha256(os.path.join(SITE, "public", name)) == digest, f"public/{name} changed after packing"

    amend_rec = json.load(open(os.path.join(PKG, "results", "run-amend1-second-validation.json")))
    assert amend_rec["passed"] is True and all(t.get("rejected") for t in amend_rec["corruption_tests"]), "AMENDMENT-1 validation did not pass"
    for rel, digest in amend_rec["inputs"].items():
        if rel.startswith("results/"):
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after the AMENDMENT-1 validation"
    amend = json.load(open(os.path.join(PKG, "results", "run-amend1", "amend1.json")))

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    ext = json.load(open(os.path.join(PKG, "results", "run-1", "extension.json")))
    repro = json.load(open(os.path.join(PKG, "results", "run-1", "reproduction.json")))
    dshape, diffs = read_npy(os.path.join(PKG, "results", "run-1", "observed_diffs.npy"))
    nshape, nulls = read_npy(os.path.join(PKG, "results", "run-1", "null_rates.npy"))
    assert dshape == (3, 6, 20, 20) and nshape == (4, 3, 6, 20, 20), (dshape, nshape)

    tasks = []
    for t, task in enumerate(TASKS):
        vf = json.load(open(os.path.join(SITE, "public", f"verdicts-{task}.json")))
        tasks.append({
            "id": task, "label": TASK_LABELS[task], "requirements": vf["requirements"], "prompts": vf["prompts"],
            "specified": specified(vf["prompts"], len(vf["requirements"])),
            "verdict_file": f"verdicts-{task}.json", "verdict_sha256": manifest["files"][f"verdicts-{task}.json"],
            "diff": [[[keep_side(v) for v in row] for row in pair] for pair in diffs[t]],
            "noise": [[[round(v, NULL_DP) for v in row] for row in pair] for pair in nulls[0][t]],
        })

    def block(b):
        return {"point": b["point"], "ci95": b["ci95"], "p_excess_difference_le_0": b["p_excess_difference_le_0"]}

    data = {
        "schema": 1, "package_version": "1.0.0",
        "source": "Released judged outputs of Yang et al., figshare item 29067656 (CC BY 4.0); our run-1 and its validation",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "updates": UPDATES, "models": json.load(open(os.path.join(SITE, "public", "verdicts-product.json")))["models"],
        "threshold": -0.2, "examples": 100, "permutations_per_cell": ext["n_perm_per_seed"] * len(ext["seeds"]),
        "bootstrap_draws": ext["n_boot"], "margin": ext["primary"]["primary_margin"],
        "reproduction": {k: repro[k] for k in ("cells", "regressed", "share", "ratio", "reported", "match_6dp")},
        "primary": block(ext["primary"]),
        "families": {k: block(v) for k, v in ext["secondary"]["families"].items()},
        "thresholds": {"-0.2": block(ext["primary"]), **{k: block(v) for k, v in ext["secondary"]["thresholds"].items()}},
        "amendment": amendment_block(amend),
        "tasks": tasks,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), data["data_sha256"][:12])


if __name__ == "__main__":
    main()
