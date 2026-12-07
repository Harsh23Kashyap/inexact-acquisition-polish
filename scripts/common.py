"""Shared runner plumbing: seal check, no-overwrite outputs, one gzip receipt per batch."""
import json
import os
import subprocess
import sys
import warnings

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

# numpy 2.2 on macOS Accelerate emits matmul RuntimeWarnings with finite results; run() asserts finiteness instead.
warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning)


def require_seal():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))


def launch(script, outdir, timeout):
    """Parent mode: refuse an existing output dir, then run the worker once under a receipt."""
    out = os.path.join(PKG, outdir)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {outdir}")
    os.makedirs(out)
    rec = integrity.run_with_receipt([sys.executable, script, "--work", out], os.path.join(out, "receipt.json.gz"),
                                     cwd=PKG, timeout=timeout, inputs=[os.path.join(PKG, "src", "bo.py"), script])
    print(f"exit {rec['returncode']} in {rec['seconds']} s; timed_out={rec['timed_out']}")
    return rec


def write_runs(out, jobs):
    import bo
    with integrity.open_new(os.path.join(out, "runs.jsonl")) as f:
        for job in jobs:
            r = bo.run(**job)
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(r["problem"], r["solver"], r["seed"], round(r["cum_regret"], 3), r["solve_seconds"], flush=True)
