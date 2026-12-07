"""Compare the clean rerun with the sealed extension under the PROTOCOL.md rerun tolerance.

Same machine and lockfile: every per-seed cumulative regret within 1e-6 relative. Also compares each
instantaneous regret and acquisition gap under the same rule, and the conclusion label.
Standard library only; imports nothing from src/ or scripts/.
"""
import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = 1e-6


def load(p):
    with open(p) as f:
        return {(r["seed"], r["solver"]): r for r in map(json.loads, filter(str.strip, f))}


def close(a, b):
    return abs(a - b) <= REL * max(abs(a), abs(b), 1e-12) or abs(a - b) <= 1e-12


def main(orig_dir, new_dir, out_path, command):
    a, b = load(os.path.join(PKG, orig_dir, "runs.jsonl")), load(os.path.join(PKG, new_dir, "runs.jsonl"))
    diffs = []
    if set(a) != set(b):
        diffs.append({"field": "membership", "original": sorted(map(str, a)), "rerun": sorted(map(str, b))})
    for k in sorted(set(a) & set(b)):
        if not close(a[k]["cum_regret"], b[k]["cum_regret"]):
            diffs.append({"field": f"{k}/cum_regret", "original": a[k]["cum_regret"], "rerun": b[k]["cum_regret"]})
        for fld in ("regrets", "acq_gap"):
            bad = [i for i, (x, y) in enumerate(zip(a[k][fld], b[k][fld])) if not close(x, y)]
            if bad or len(a[k][fld]) != len(b[k][fld]):
                diffs.append({"field": f"{k}/{fld}", "indices": bad[:10], "n_bad": len(bad)})
    # Recompute both with the independent validator, written to scratch paths, and compare labels.
    labels = {}
    for name, d in (("original", orig_dir), ("rerun", new_dir)):
        scratch = os.path.join(PKG, "private", "notes", f"rerun-compare-{name}.json")
        if os.path.exists(scratch):
            os.remove(scratch)
        subprocess.run([sys.executable, "-B", os.path.join(PKG, "validate", "validate_extension.py"),
                        os.path.join(PKG, d, "runs.jsonl"), scratch, "/nonexistent"], check=False, capture_output=True)
        with open(scratch) as f:
            v = json.load(f)
        labels[name] = {"passed": v["passed"], "label": v["recomputed"].get("label"),
                        "primary_endpoint": v["recomputed"].get("primary_endpoint"), "ci95": v["recomputed"].get("ci95")}
        os.remove(scratch)
    if labels["original"]["label"] != labels["rerun"]["label"]:
        diffs.append({"field": "label", "original": labels["original"]["label"], "rerun": labels["rerun"]["label"]})
    if not labels["rerun"]["passed"]:
        diffs.append({"field": "rerun validation", "detail": "validator checks failed on the rerun output"})
    record = {"label": "clean rerun",
              "environment": "same locked environment (environment/.venv from uv.lock sha256 66ee8492...), no rebuild; "
                             "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty path so no "
                             "existing __pycache__ is read; new output directory; same machine",
              "commands": [command],
              "compared": ["runs.jsonl[seed, solver]/cum_regret (24 runs)", "runs.jsonl[seed, solver]/regrets[0..89]",
                           "runs.jsonl[seed, solver]/acq_gap[0..89]", "membership (seed, solver)",
                           "validator-recomputed label and primary endpoint"],
              "excluded_fields": ["solve_seconds", "receipt seconds and timestamps"],
              "tolerances": {"cum_regret": "1e-6 relative (PROTOCOL.md Rerun tolerance)", "regrets": "1e-6 relative",
                             "acq_gap": "1e-6 relative", "label": "exact"},
              "original_dir": orig_dir, "rerun_dir": new_dir, "runs_compared": len(set(a) & set(b)),
              "summary": labels, "matched": not diffs, "differences": diffs}
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    with open(out_path, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "runs_compared": record["runs_compared"], "n_differences": len(diffs),
                      "summary": labels}, indent=1))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]))
