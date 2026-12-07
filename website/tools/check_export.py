"""Check a seed comparison exported by the site against the bundled data.json it names.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the export's provenance and every value match; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def load_data():
    for path in DATA_CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no data.json found next to the checker")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export names a different data_sha256")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    runs = {r["seed"]: r for r in data["runs"]}
    seed = exp.get("seed")
    if seed not in runs:
        problems.append(f"seed {seed!r} is not in the sealed cohort")
    else:
        run = runs[seed]
        for solver in ("grid", "grid_polish"):
            got = exp.get(solver, {})
            regrets = run[solver]["regrets"]
            gaps = run[solver]["acq_gap"]
            if abs(got.get("cum_regret", float("nan")) - run[solver]["cum_regret"]) > 1e-9:
                problems.append(f"{solver} cum_regret differs")
            if abs(got.get("mean_acq_gap", float("nan")) - sum(gaps) / len(gaps)) > 1e-9:
                problems.append(f"{solver} mean_acq_gap differs")
            it = exp.get("iteration")
            if not isinstance(it, int) or not 1 <= it <= len(regrets):
                problems.append("iteration out of range")
            elif abs(got.get("cum_regret_at_iteration", float("nan")) - sum(regrets[:it])) > 1e-9:
                problems.append(f"{solver} cum_regret_at_iteration differs")
        diff = run["grid"]["cum_regret"] - run["grid_polish"]["cum_regret"]
        if abs(exp.get("difference", float("nan")) - diff) > 1e-9:
            problems.append("difference differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
