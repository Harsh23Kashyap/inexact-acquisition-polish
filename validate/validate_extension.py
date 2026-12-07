"""Independent validator for the sealed Hartmann6 extension.

Reads only raw outputs (runs.jsonl, the gzip receipt), results/freeze.json and the PROTOCOL.md rules.
Standard library only; imports nothing from src/ or scripts/.

Usage: python3 validate/validate_extension.py [runs.jsonl] [out.json] [compare_analysis.json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = list(range(12))
ARMS = ("grid", "grid_polish")
N_INIT, N_ITER = 30, 90
H6_OPT = 3.32237
T975_DF11 = 2.200985160082949  # Student t 0.975 quantile, 11 degrees of freedom


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def paired(diffs):
    n = len(diffs)
    m = sum(diffs) / n
    sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1))
    h = T975_DF11 * sd / math.sqrt(n)
    return m, sd, [m - h, m + h]


def check(rows, receipt_stdout=None):
    """Return (checks, recomputed). Each check is {name, ok, detail}."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    expected_order = [(s, a) for s in SEEDS for a in ARMS]
    keys = [(r.get("seed"), r.get("solver")) for r in rows]
    add("row count 24", len(rows) == 24, f"{len(rows)} rows")
    add("membership: seeds 0 to 11 x 2 arms, no duplicates", sorted(keys, key=str) == sorted(expected_order, key=str),
        f"{len(set(keys))} distinct keys")
    add("order matches protocol job order", keys == expected_order)
    add("problem, n_init, n_iter", all(r.get("problem") == "hartmann6" and r.get("n_init") == N_INIT
                                       and r.get("n_iter") == N_ITER for r in rows))
    bad_len = [k for k, r in zip(keys, rows) if len(r.get("regrets", [])) != N_ITER or len(r.get("acq_gap", [])) != N_ITER]
    add("90 regrets and 90 gaps per run", not bad_len, f"bad: {bad_len}")
    flat = [v for r in rows for v in r.get("regrets", []) + r.get("acq_gap", [])] + [r.get("cum_regret", float("nan")) for r in rows]
    add("all values finite", all(isinstance(v, (int, float)) and math.isfinite(v) for v in flat))
    rng = [k for k, r in zip(keys, rows) if any(v < -1e-9 or v > H6_OPT + 1e-6 for v in r.get("regrets", []))]
    add("regret in [0, 3.32237]", not rng, f"out of range: {rng}")
    neg = [k for k, r in zip(keys, rows) if any(v < 0 for v in r.get("acq_gap", []))]
    add("acquisition gap floored at 0", not neg, f"negative: {neg}")
    cum_bad = [k for k, r in zip(keys, rows)
               if abs(sum(r.get("regrets", [])) - r.get("cum_regret", 0)) > 1e-9 * max(1.0, abs(r.get("cum_regret", 0)))]
    add("cum_regret equals sum of 90 instantaneous regrets", not cum_bad, f"mismatch: {cum_bad}")

    if receipt_stdout is not None:
        lines = [ln.split() for ln in receipt_stdout.strip().splitlines()]
        got = [(int(p[2]), p[1], float(p[3])) for p in lines if len(p) == 5]
        ours = [(r.get("seed"), r.get("solver"), round(r.get("cum_regret", float("nan")), 3)) for r in rows]
        add("rows match receipt stdout (seed, arm, cum_regret to 3 dp, in order)",
            len(got) == len(ours) and all(g[0] == o[0] and g[1] == o[1] and abs(g[2] - o[2]) <= 6e-4 for g, o in zip(got, ours)),
            f"{len(got)} receipt lines")

    rec = {}
    by = {(r.get("seed"), r.get("solver")): r for r in rows}
    if all((s, a) in by for s in SEEDS for a in ARMS):
        d = [by[(s, "grid")]["cum_regret"] - by[(s, "grid_polish")]["cum_regret"] for s in SEEDS]
        m, sd, ci = paired(d)
        gg = [sum(by[(s, "grid")]["acq_gap"]) / N_ITER for s in SEEDS]
        gp = [sum(by[(s, "grid_polish")]["acq_gap"]) / N_ITER for s in SEEDS]
        gm, gsd, gci = paired([a - b for a, b in zip(gg, gp)])
        favour = sum(1 for x in d if x > 0)
        if ci[1] < 0:
            label = "contradicted"
        elif sd > 27.4:
            label = "inconclusive"
        elif m >= 15 and ci[0] > 0 and favour >= 9 and gci[0] > 0:
            label = "supported"
        elif abs(m) < 10 and ci[0] > -10 and ci[1] < 10:
            label = "tie"
        else:
            label = "inconclusive"
        rec = {"primary_endpoint": m, "sd_diff": sd, "ci95": ci, "n": len(d),
               "mean_cum_regret": {"grid": sum(by[(s, "grid")]["cum_regret"] for s in SEEDS) / 12,
                                   "grid_polish": sum(by[(s, "grid_polish")]["cum_regret"] for s in SEEDS) / 12},
               "seeds_favouring_grid_polish": favour,
               "mean_acq_gap": {"grid": sum(gg) / 12, "grid_polish": sum(gp) / 12},
               "gap_diff": {"mean": gm, "sd": gsd, "ci95": gci},
               "label": label}
    add("primary endpoint computable", bool(rec))
    return out, rec


def load_rows(path):
    with open(path) as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def corruptions(rows):
    c = []
    r = copy.deepcopy(rows); r[0], r[1] = r[1], r[0]; c.append(("reorder: swap rows 0 and 1", r))
    r = copy.deepcopy(rows); r[5]["cum_regret"] += 1.0; c.append(("score change: cum_regret +1 on one run", r))
    r = copy.deepcopy(rows); r[7]["regrets"][10] += 0.5; c.append(("score change: one instantaneous regret +0.5", r))
    r = copy.deepcopy(rows); r[-1]["seed"] = 12; r[-2]["seed"] = 12; c.append(("membership change: seed 11 relabelled 12", r))
    r = copy.deepcopy(rows)[:-2]; c.append(("membership change: drop seed 11", r))
    r = copy.deepcopy(rows); r.append(copy.deepcopy(rows[0])); c.append(("membership change: duplicate a run", r))
    r = copy.deepcopy(rows); r[2]["solver"], r[3]["solver"] = r[3]["solver"], r[2]["solver"]; r[2], r[3] = r[3], r[2]
    c.append(("label flip: swap arm labels on seed 1 (order kept)", r))
    return c


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results/extension/runs.jsonl")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results/extension-validation.json")
    analysis = sys.argv[3] if len(sys.argv) > 3 else os.path.join(PKG, "results/extension-analysis.json")
    receipt_path = os.path.join(os.path.dirname(runs), "receipt.json.gz")
    rows = load_rows(runs)
    with gzip.open(receipt_path) as f:
        receipt = json.load(f)
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)

    checks, rec = check(rows, receipt["stdout"])
    checks.append({"name": "receipt exit 0, not timed out", "ok": receipt["returncode"] == 0 and not receipt["timed_out"], "detail": ""})
    seal_bad = [p for p, h in seal["files"].items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged (freeze.json sha256)", "ok": not seal_bad, "detail": f"changed: {seal_bad}"})
    # Receipt paths are absolute at the machine that ran the job; resolve them
    # against the receipt's own cwd so the check holds from a moved copy.
    rin = {os.path.relpath(p, receipt.get("cwd") or PKG): h for p, h in receipt["input_sha256"].items()}
    checks.append({"name": "receipt input hashes equal sealed hashes", "ok": all(seal["files"].get(p) == h for p, h in rin.items()),
                   "detail": json.dumps(rin)})
    inputs = {os.path.relpath(runs, PKG): sha(runs), os.path.relpath(receipt_path, PKG): sha(receipt_path),
              "results/freeze.json": sha(os.path.join(PKG, "results/freeze.json"))}
    if os.path.exists(analysis):
        with open(analysis) as f:
            a = json.load(f)
        inputs[os.path.relpath(analysis, PKG)] = sha(analysis)
        close = lambda x, y: abs(x - y) <= 1e-9 * max(1.0, abs(y))
        ok = (a.get("n") == rec.get("n") and close(a["mean_diff"], rec["primary_endpoint"]) and close(a["sd_diff"], rec["sd_diff"])
              and all(close(x, y) for x, y in zip(a["ci95"], rec["ci95"])) and a["a_worse_count"] == rec["seeds_favouring_grid_polish"]
              and close(a["mean_a"], rec["mean_cum_regret"]["grid"]) and close(a["mean_b"], rec["mean_cum_regret"]["grid_polish"])
              and all(close(a["mean_acq_gap"][k], rec["mean_acq_gap"][k]) for k in ARMS))
        checks.append({"name": "reported analysis equals recomputation (1e-9 relative)", "ok": ok, "detail": os.path.relpath(analysis, PKG)})

    ctests = []
    for name, bad in corruptions(rows):
        cks, _ = check(bad, receipt["stdout"])
        failed = [c["name"] for c in cks if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests)
    record = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed,
              "checks": checks, "corruption_tests": ctests, "recomputed": rec}
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    with open(out_path, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "primary_endpoint": rec.get("primary_endpoint"), "ci95": rec.get("ci95"),
                      "label": rec.get("label"), "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "of": len(ctests)}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
