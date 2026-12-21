"""Re-read every checked number in claims.json from its JSON pointer and compare it with the text.

Usage: python3 validate/check_claims.py [package_dir]
Exit 0 when every value check matches, every shown value is a display value and appears in its claim
text or in FINDINGS.md, every evidence pointer resolves, and CLAIMS.md carries each claim text verbatim; exit 1 otherwise.
Stdlib only; it imports nothing from the producer code.
"""
import json
import os
import sys

PKG = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
_cache = {}


def resolve(ref):
    path, _, pointer = ref.partition("#")
    if path not in _cache:
        with open(os.path.join(PKG, path)) as f:
            _cache[path] = json.load(f)
    node = _cache[path]
    if not pointer:
        return node
    for raw in pointer.lstrip("/").split("/"):
        key = raw.replace("~1", "/").replace("~0", "~")
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def fmt(value, check):
    x = value * check.get("scale", 1)
    if check.get("format") == "int":
        return f"{int(round(x)):,}"
    s = f"{round(x, check['dp']):.{check['dp']}f}"
    return "0" + s[2:] if s.startswith("-0") and float(s) == 0 else s


def value_of(check):
    kind = check.get("kind", "pointer")
    if kind == "pointer":
        return resolve(check["pointer"])
    if kind == "ratio":
        return resolve(check["num"]) / resolve(check["den"])
    if kind == "diff":
        return resolve(check["a"]) - resolve(check["b"])
    if kind == "product":
        return resolve(check["a"]) * resolve(check["b"])
    if kind == "ratio_of_gap":
        ext = "results/run-1/extension.json#/secondary/thresholds/" + check["threshold"] + "/point"
        p = resolve(ext)
        return p["noise_gap"] / (p["observed_unspecified"] - p["observed_specified"])
    raise ValueError(kind)


def shown_of(check):
    kind = check.get("kind", "pointer")
    if kind == "count_ok":
        rows = resolve(check["pointer"])
        return f"{sum(1 for r in rows if r.get('ok')):,}", f"{len(rows):,}"
    if kind == "count_rejected":
        rows = resolve(check["pointer"])
        return f"{sum(1 for r in rows if r.get('rejected')):,}", f"{len(rows):,}"
    if kind == "count":
        node = resolve(check["pointer"])
        n = len(node) if isinstance(node, (list, dict)) else int(node)
        return f"{n:,}", f"{n:,}"
    if kind in ("ratio", "ratio_of_gap") and "scale" not in check:
        check = {**check, "scale": 100, "dp": 1}
    s = fmt(value_of(check), check)
    return s, s


def main():
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    claims_md = open(os.path.join(PKG, "CLAIMS.md")).read()
    findings = open(os.path.join(PKG, "FINDINGS.md")).read()
    problems, n_checks = [], 0
    for c in claims:
        cid = c["id"]
        if c["text"] not in claims_md:
            problems.append(f"{cid}: text differs between claims.json and CLAIMS.md")
        for ev in c["evidence"]:
            try:
                resolve(ev) if "#" in ev else open(os.path.join(PKG, ev)).close()
            except (KeyError, IndexError, ValueError, OSError) as e:
                problems.append(f"{cid}: evidence {ev} does not resolve ({e!r})")
        display = set(c.get("display_values", []))
        for check in c.get("value_checks", []):
            n_checks += 1
            got, total = shown_of(check)
            want = check["shown"]
            if got != want:
                problems.append(f"{cid}: {check.get('pointer', check.get('kind'))} gives {got}, text shows {want}")
            if total != got:
                problems.append(f"{cid}: {got} of {total} passed")
            if want not in display and want + "%" not in display:
                problems.append(f"{cid}: {want} is not a display value")
            if want not in c["text"] and want not in findings:
                problems.append(f"{cid}: {want} appears neither in the claim text nor in FINDINGS.md")
    for p in problems:
        print("FAIL", p)
    print(f"{'PASS' if not problems else 'FAIL'} check_claims: {len(claims)} claims, {n_checks} value checks, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
