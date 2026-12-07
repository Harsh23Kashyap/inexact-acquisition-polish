"""Development-slice baseline (pre-seal): Uniform grid versus L-BFGS-B, released-script configuration n = 5d, T = 20d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

DEV_SEEDS = range(1000, 1010)
CONFIG = {"branin": (10, 20), "hartmann6": (30, 90)}


def jobs():
    return [{"problem": p, "solver": s, "seed": seed, "n_init": ni, "n_iter": nt}
            for p, (ni, nt) in CONFIG.items() for s in ("grid", "lbfgsb") for seed in DEV_SEEDS]


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--work":
        common.write_runs(sys.argv[2], jobs())
    else:
        common.launch(os.path.abspath(__file__), "results/baseline-dev", timeout=1800)
