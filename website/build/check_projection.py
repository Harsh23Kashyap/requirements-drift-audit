"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference.

Beyond the claims, it recomputes all 7,200 cell changes from the packed verdict files (pass rate over
applicable examples, 1 when none applies, newer minus older) and checks them against observed_diffs.npy,
the label-exchange reference rates against null_rates.npy, and the summary blocks against extension.json and amend1.json.
"""
import base64
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, SITE, read_npy, sha256, specified  # noqa: E402

DIST = os.path.join(SITE, "dist")


def unpack(b64, n=100):
    raw = base64.b64decode(b64)
    return [(raw[i // 4] >> (6 - 2 * (i % 4))) & 3 for i in range(n)]


def rate(codes):
    app = [c for c in codes if c]
    return 1.0 if not app else sum(c == 2 for c in app) / len(app)


def main():
    data = json.load(open(os.path.join(DIST, "data.json")))
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")

    ext = json.load(open(os.path.join(PKG, "results", "run-1", "extension.json")))
    repro = json.load(open(os.path.join(PKG, "results", "run-1", "reproduction.json")))
    for key in ("cells", "regressed", "share", "ratio", "reported", "match_6dp"):
        if data["reproduction"][key] != repro[key]:
            problems.append(f"reproduction.{key} differs")
    blocks = [("primary", data["primary"], ext["primary"]), ("thresholds -0.2", data["thresholds"]["-0.2"], ext["primary"])]
    blocks += [(f"family {k}", data["families"][k], v) for k, v in ext["secondary"]["families"].items()]
    blocks += [(f"threshold {k}", data["thresholds"][k], v) for k, v in ext["secondary"]["thresholds"].items()]
    for name, got, want in blocks:
        for key in ("point", "ci95", "p_excess_difference_le_0"):
            if got[key] != want[key]:
                problems.append(f"{name}.{key} differs from extension.json")
    if data["margin"] != ext["primary"]["primary_margin"] or data["bootstrap_draws"] != ext["n_boot"]:
        problems.append("margin or bootstrap draws differ")
    if data["permutations_per_cell"] != ext["n_perm_per_seed"] * len(ext["seeds"]):
        problems.append("permutation count differs")

    amend = json.load(open(os.path.join(PKG, "results", "run-amend1", "amend1.json")))
    got = data.get("amendment", {})
    if got.get("n_boot") != amend["n_boot"] or got.get("post_hoc") != amend["post_hoc"]:
        problems.append("amendment draws or post hoc flag differ from amend1.json")
    for s_, blk in amend["interactions"].items():
        for k, v in blk.items():
            g = got.get("interactions", {}).get(s_, {}).get(k, {})
            if (g.get("point"), g.get("ci95"), g.get("share_of_draws_le_0")) != (v["point"], v["ci95"], v["share_of_draws_le_0"]):
                problems.append(f"amendment interaction {s_}/{k} differs from amend1.json")
    for s_, fams in amend["strata"].items():
        for f, v in fams.items():
            for k in ("raw_gap", "raw_ratio", "excess_difference", "bern_gap"):
                g = got.get("strata", {}).get(s_, {}).get(f, {}).get(k, {})
                if (g.get("point"), g.get("ci95")) != (v[k]["point"], v[k]["ci95"]):
                    problems.append(f"amendment stratum {s_}/{f}/{k} differs from amend1.json")
    if got.get("regressed_cells") != amend["regressed_cells"] or got.get("minimum_detectable_effect_80pct") != amend["minimum_detectable_effect_80pct"]:
        problems.append("amendment regressed counts or minimum detectable effects differ from amend1.json")

    _, diffs = read_npy(os.path.join(PKG, "results", "run-1", "observed_diffs.npy"))
    _, nulls = read_npy(os.path.join(PKG, "results", "run-1", "null_rates.npy"))
    checked = 0
    for t, task in enumerate(data["tasks"]):
        path = os.path.join(DIST, task["verdict_file"])
        if sha256(path) != task["verdict_sha256"]:
            problems.append(f"{task['verdict_file']} hash differs")
            continue
        vf = json.load(open(path))
        if vf["requirements"] != task["requirements"] or vf["prompts"] != task["prompts"]:
            problems.append(f"{task['id']}: requirements or prompts differ from the verdict file")
        if task["specified"] != specified(vf["prompts"], len(vf["requirements"])):
            problems.append(f"{task['id']}: specified mask differs")
        for u, up in enumerate(data["updates"]):
            for p in range(20):
                for r in range(20):
                    recomputed = rate(unpack(vf["verdicts"][up["newer"]][p][r])) - rate(unpack(vf["verdicts"][up["older"]][p][r]))
                    if abs(recomputed - diffs[t][u][p][r]) > 1e-12:
                        problems.append(f"{task['id']} {up['id']} prompt {p} req {r}: verdicts give {recomputed}, run-1 has {diffs[t][u][p][r]}")
                    if (task["diff"][u][p][r] < -0.2) != (diffs[t][u][p][r] < -0.2):
                        problems.append(f"{task['id']} {up['id']} prompt {p} req {r}: projected change crosses the -0.2 line")
                    if abs(task["diff"][u][p][r] - diffs[t][u][p][r]) > 5e-7:
                        problems.append(f"{task['id']} {up['id']} prompt {p} req {r}: projected change differs")
                    if abs(task["noise"][u][p][r] - nulls[0][t][u][p][r]) > 5e-7:
                        problems.append(f"{task['id']} {up['id']} prompt {p} req {r}: projected noise rate differs")
                    checked += 1
    drawn = {"unspecified": 0, "specified": 0}
    for task in data["tasks"]:
        for u in range(len(data["updates"])):
            for p in range(20):
                for r in range(20):
                    if task["diff"][u][p][r] < data["threshold"]:
                        drawn["specified" if task["specified"][p][r] else "unspecified"] += 1
    if drawn != repro["regressed"]:
        problems.append(f"regression fields would count {drawn}, run-1 has {repro['regressed']}")
    for p in problems[:40]:
        print("FAIL", p)
    print(f"cells checked {checked}; claims {len(data['claims'])}; problems {len(problems)}")
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
