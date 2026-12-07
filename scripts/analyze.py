"""Paired analysis of a runs.jsonl file: per-seed difference of final cumulative regret between two solvers."""
import json
import math
import sys

from scipy import stats


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def paired(runs, problem, a, b):
    by = {(r["solver"], r["seed"]): r for r in runs if r["problem"] == problem}
    seeds = sorted(s for (solver, s) in by if solver == a and (b, s) in by)
    diffs = [by[(a, s)]["cum_regret"] - by[(b, s)]["cum_regret"] for s in seeds]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else float("nan")
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n) if n > 1 else float("nan")
    out = {"problem": problem, "a": a, "b": b, "n": n,
           "mean_a": sum(by[(a, s)]["cum_regret"] for s in seeds) / n,
           "mean_b": sum(by[(b, s)]["cum_regret"] for s in seeds) / n,
           "mean_diff": mean, "sd_diff": sd, "ci95": [mean - half, mean + half],
           "a_worse_count": sum(d > 0 for d in diffs)}
    gaps = {s: [sum(by[(s, k)]["acq_gap"]) / len(by[(s, k)]["acq_gap"]) for k in seeds]
            for s in (a, b) if by[(a, seeds[0])]["acq_gap"]}
    if gaps:
        out["mean_acq_gap"] = {s: sum(v) / len(v) for s, v in gaps.items()}
    return out


if __name__ == "__main__":
    runs = load(sys.argv[1])
    print(json.dumps(paired(runs, sys.argv[2], sys.argv[3], sys.argv[4]), indent=1))
