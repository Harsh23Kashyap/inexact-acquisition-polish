"""Sealed extension: Hartmann6, random grid versus grid plus one L-BFGS-B polish, with the acquisition-gap check.

Refuses to start unless results/freeze.json matches, and refuses to overwrite its output directory.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

EVAL_SEEDS = range(0, 12)
PROBLEM, N_INIT, N_ITER = "hartmann6", 30, 90


def jobs():
    return [{"problem": PROBLEM, "solver": s, "seed": seed, "n_init": N_INIT, "n_iter": N_ITER, "measure_gap": True}
            for seed in EVAL_SEEDS for s in ("grid", "grid_polish")]


if __name__ == "__main__":
    common.require_seal()
    if len(sys.argv) == 3 and sys.argv[1] == "--work":
        common.write_runs(sys.argv[2], jobs())
    else:
        out = sys.argv[1] if len(sys.argv) == 2 else "results/extension"
        common.launch(os.path.abspath(__file__), out, timeout=3600)
