"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_runs():
    """Per-seed traces for both arms of the sealed cohort, in seed order."""
    by_seed = {}
    for line in open(os.path.join(PKG, "results", "extension", "runs.jsonl")):
        row = json.loads(line)
        by_seed.setdefault(row["seed"], {"seed": row["seed"]})[row["solver"]] = {
            "cum_regret": row["cum_regret"], "regrets": row["regrets"], "acq_gap": row["acq_gap"]}
    return [by_seed[s] for s in sorted(by_seed)]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["runs"] = load_runs()
    rec = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]
    data["summary"] = {k: rec[k] for k in ("n", "mean_cum_regret", "mean_acq_gap", "primary_endpoint", "ci95", "seeds_favouring_grid_polish", "label")}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
