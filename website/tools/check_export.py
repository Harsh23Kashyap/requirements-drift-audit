"""Check a case sheet downloaded from the requirement inspector against the site's data and verdict files.

Usage (from the package folder): python3 website/tools/check_export.py <case-sheet.json>
Exit 0 when the provenance matches and every prompt row recomputes from the released verdicts.
"""
import base64
import hashlib
import json
import math
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def data_dir():
    for name in ("dist", "public"):
        if os.path.exists(os.path.join(SITE, name, "data.json")):
            return os.path.join(SITE, name)
    sys.exit("no data.json in website/dist or website/public")


def unpack(b64, n=100):
    raw = base64.b64decode(b64)
    return [(raw[i // 4] >> (6 - 2 * (i % 4))) & 3 for i in range(n)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    def reject_constant(value):
        raise ValueError(f"non-finite JSON number: {value}")
    try:
        with open(sys.argv[1]) as source:
            sheet = json.load(source, parse_constant=reject_constant)
    except (OSError, ValueError) as error:
        sys.exit(f"FAIL cannot read case sheet: {error}")
    if not isinstance(sheet, dict):
        sys.exit("FAIL case sheet must be a JSON object")
    if type(sheet.get("schema")) is not int or sheet["schema"] != 1:
        sys.exit("FAIL case sheet schema must be integer 1")
    prompt_rows = sheet.get("prompts")
    if not isinstance(prompt_rows, list) or len(prompt_rows) != 20:
        sys.exit("FAIL a case sheet holds 20 prompt objects")
    for i, row in enumerate(prompt_rows, 1):
        if not isinstance(row, dict):
            sys.exit(f"FAIL prompt row {i} must be an object")
        for key in ("older_applicable", "older_met", "newer_applicable", "newer_met"):
            if type(row.get(key)) is not int or not 0 <= row[key] <= 100:
                sys.exit(f"FAIL prompt row {i}: {key} must be an integer from 0 to 100")
        for key in ("specified", "regressed"):
            if type(row.get(key)) is not bool:
                sys.exit(f"FAIL prompt row {i}: {key} must be a boolean")
        for key in ("change", "label_exchange_rate"):
            value = row.get(key)
            if type(value) not in (int, float) or not -1 <= value <= 1 or not math.isfinite(value):
                sys.exit(f"FAIL prompt row {i}: {key} must be a finite number")
    root = data_dir()
    data = json.load(open(os.path.join(root, "data.json")))
    body = {key: value for key, value in data.items() if key != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        sys.exit("FAIL data.json does not match its recorded data_sha256")
    problems = []
    if sheet.get("schema") != 1 or sheet.get("kind") != "case sheet":
        problems.append("not a case sheet")
    if sheet.get("data_sha256") != data["data_sha256"] or sheet.get("package_version") != data["package_version"]:
        problems.append("data hash or package version differs from this site's data.json")
    known = {c["id"] for c in data["claims"]}
    if sheet.get("claim_ids") != ["C1", "C2"] or not {"C1", "C2"} <= known:
        problems.append("case sheet evidence must contain C1 and C2")
    if sheet.get("threshold") != data["threshold"]:
        problems.append("threshold differs from this site")
    task = next((t for t in data["tasks"] if t["id"] == sheet.get("task")), None)
    ui = next((i for i, u in enumerate(data["updates"]) if u["id"] == sheet.get("update")), None)
    if task is None or ui is None:
        problems.append("unknown task or update")
    else:
        if sheet.get("verdict_file") != task["verdict_file"]:
            problems.append("verdict file name differs")
        if sheet.get("update_label") != data["updates"][ui]["label"]:
            problems.append("update label differs")
        vpath = os.path.join(root, task["verdict_file"])
        if hashlib.sha256(open(vpath, "rb").read()).hexdigest() != task["verdict_sha256"] or sheet.get("verdict_sha256") != task["verdict_sha256"]:
            problems.append("verdict file hash differs")
        vf = json.load(open(vpath))
        r = sheet.get("requirement_index")
        if type(r) is not int or not 0 <= r < 20 or vf["requirements"][r] != sheet.get("requirement"):
            problems.append("requirement index and wording do not match")
        elif len(sheet.get("prompts", [])) != 20:
            problems.append("a case sheet holds 20 prompt rows")
        else:
            up = data["updates"][ui]
            for p, row in enumerate(sheet["prompts"]):
                older, newer = unpack(vf["verdicts"][up["older"]][p][r]), unpack(vf["verdicts"][up["newer"]][p][r])
                oa, om = sum(1 for c in older if c), older.count(2)
                na, nm = sum(1 for c in newer if c), newer.count(2)
                change = (nm / na if na else 1.0) - (om / oa if oa else 1.0)
                want = {"prompt": vf["prompts"][p], "specified": task["specified"][p][r], "older_applicable": oa, "older_met": om,
                        "newer_applicable": na, "newer_met": nm, "regressed": change < data["threshold"], "label_exchange_rate": task["noise"][ui][p][r]}
                for key, value in want.items():
                    if row.get(key) != value:
                        problems.append(f"prompt row {p + 1}: {key} is {row.get(key)!r}, expected {value!r}")
                if abs(row.get("change", 99) - change) > 5e-7 or abs(task["diff"][ui][p][r] - change) > 5e-7:
                    problems.append(f"prompt row {p + 1}: change does not recompute")
    for p in problems:
        print("FAIL", p)
    print("case sheet", "FAIL" if problems else "PASS", f"({sheet.get('task')}, requirement {sheet.get('requirement_index')}, {sheet.get('update')})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
