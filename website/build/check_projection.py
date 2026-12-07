"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    by_key = {}
    for line in open(os.path.join(PKG, "results", "extension", "runs.jsonl")):
        row = json.loads(line)
        by_key[(row["seed"], row["solver"])] = row
    projected = 0
    for entry in data["runs"]:
        for solver in ("grid", "grid_polish"):
            src = by_key.get((entry["seed"], solver))
            got = entry.get(solver)
            if src is None or got is None:
                problems.append(f"seed {entry['seed']} {solver} missing")
                continue
            for key in ("cum_regret", "regrets", "acq_gap"):
                if src[key] != got[key]:
                    problems.append(f"seed {entry['seed']} {solver} {key} differs from runs.jsonl")
            projected += 1
    if projected != len(by_key):
        problems.append(f"{projected} of {len(by_key)} runs projected")
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]
    for key, value in data["summary"].items():
        if rec.get(key) != value:
            problems.append(f"summary {key} differs from extension-validation.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    import hashlib
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
