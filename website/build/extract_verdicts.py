"""Pack the judge verdicts the site inspects from the released figshare zips (CC BY 4.0, item 29067656).

Writes public/verdicts-<task>.json: for each model, prompt and requirement, 100 example codes
(0 not applicable, 1 applicable and failed, 2 met), four codes to a byte, base64. Only verdict
booleans and the requirement strings leave the zips; no model output or judge text does.
Every zip and the two upstream order files must match the sha256 in results/run-1-validation.json.

Usage: python3 build/extract_verdicts.py   (CACHE_DIR overrides the shared cache folder)
"""
import base64
import hashlib
import json
import os
import zipfile

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
CACHE = os.environ.get("CACHE_DIR", os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache"))
UPSTREAM = os.path.join(PKG, "private", "code", "underspec-analysis")
TASKS = ("product", "commitpack", "trip")
MODELS = ("llama3-70b", "llama3.1-70b", "llama3.3-70b", "gpt-4o-2024-05-13", "gpt-4o", "gpt-4o-2024-11-20")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def resolve(rel):
    if rel.startswith("cache/"):
        return os.path.join(CACHE, rel[len("cache/"):])
    if rel.startswith("data/"):
        return os.path.join(UPSTREAM, rel)
    return os.path.join(PKG, rel)


def pack(codes):
    out = bytearray()
    for i in range(0, len(codes), 4):
        chunk = (codes[i:i + 4] + [0, 0, 0])[:4]
        out.append(chunk[0] << 6 | chunk[1] << 4 | chunk[2] << 2 | chunk[3])
    return base64.b64encode(bytes(out)).decode()


def main():
    record = json.load(open(os.path.join(PKG, "results", "run-1-validation.json")))
    assert record["passed"] is True, "validation did not pass"
    manifest = {"source": "figshare item 29067656 (CC BY 4.0)", "inputs": {}, "files": {}}
    for task in TASKS:
        rels = [f"cache/datasets/figshare-29067656/{task}-results.zip", f"data/requirements/{task}.json", f"data/prompts/{task}_n10.json"]
        for rel in rels:
            got = sha256(resolve(rel))
            assert got == record["inputs"][rel], f"{rel} differs from the validated input"
            manifest["inputs"][rel] = got
        reqs = [r["requirement"] for r in json.load(open(resolve(rels[1])))]
        prompts = list(json.load(open(resolve(rels[2]))))
        z = zipfile.ZipFile(resolve(rels[0]))
        verdicts = []
        for model in MODELS:
            per_prompt = []
            for prompt in prompts:
                records = json.loads(z.read(f"{model}_{prompt}_valset_evaluated.json"))
                assert len(records) == 100, f"{task} {model} {prompt}: {len(records)} examples"
                row = []
                for req in reqs:
                    codes = []
                    for rec in records:
                        v = rec["requirements_dict"]["0"][req]
                        codes.append(0 if not v["is_applicable"] else 2 if v["meets_requirement"] else 1)
                    row.append(pack(codes))
                per_prompt.append(row)
            verdicts.append(per_prompt)
        out = {"schema": 1, "task": task, "models": list(MODELS), "prompts": prompts, "requirements": reqs,
               "examples": 100, "encoding": "2 bits per example, first example in the high bits; 0 not applicable, 1 failed, 2 met",
               "verdicts": verdicts}
        path = os.path.join(SITE, "public", f"verdicts-{task}.json")
        with open(path, "w") as f:
            json.dump(out, f, separators=(",", ":"))
        manifest["files"][f"verdicts-{task}.json"] = sha256(path)
        print("wrote", os.path.relpath(path, PKG))
    with open(os.path.join(SITE, "build", "verdicts-manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)


if __name__ == "__main__":
    main()
