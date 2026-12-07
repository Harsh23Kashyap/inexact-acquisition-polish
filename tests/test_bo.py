import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
import bo  # noqa: E402


@pytest.mark.parametrize("name,xstar", [
    ("branin", [np.pi, 2.275]),
    ("hartmann3", [0.114614, 0.555649, 0.852547]),
    ("hartmann6", [0.20169, 0.150011, 0.476874, 0.275332, 0.311652, 0.6573]),
    ("levy5", [1.0] * 5),
])
def test_known_optimum_is_near_zero(name, xstar):
    assert abs(bo.PROBLEMS[name][0](np.array(xstar))) < 1e-3


def test_run_is_deterministic_and_paired_init():
    a = bo.run("branin", "grid", 7, 10, 3)
    b = bo.run("branin", "grid", 7, 10, 3)
    c = bo.run("branin", "grid_polish", 7, 10, 3)
    assert a["regrets"] == b["regrets"]
    assert len(c["regrets"]) == 3 and all(r >= -1e-6 for r in a["regrets"] + c["regrets"])


def test_polish_never_lowers_acquisition_value():
    rng = np.random.default_rng(0)
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import Matern
    lower, upper = np.zeros(6), np.ones(6)
    X = rng.random((20, 6))
    gp = GaussianProcessRegressor(kernel=Matern(nu=1.5), alpha=1e-4).fit(X, [bo.hartmann6(x) for x in X])
    _, gv = bo.solve_grid(gp, 1.0, lower, upper, 5, np.random.default_rng(1))
    _, pv = bo.solve_grid_polish(gp, 1.0, lower, upper, 5, np.random.default_rng(1))
    assert pv >= gv - 1e-12


def test_gap_is_recorded_and_nonnegative():
    r = bo.run("branin", "grid", 3, 10, 2, measure_gap=True)
    assert len(r["acq_gap"]) == 2 and min(r["acq_gap"]) >= 0


def test_paired_analysis():
    runs = [{"problem": "p", "solver": s, "seed": k, "cum_regret": v, "acq_gap": []}
            for k, (x, y) in enumerate([(5, 3), (6, 3), (7, 4)]) for s, v in (("a", x), ("b", y))]
    out = analyze.paired(runs, "p", "a", "b")
    assert out["n"] == 3 and out["mean_diff"] == pytest.approx(8 / 3) and out["a_worse_count"] == 3


def test_extension_refuses_without_valid_seal(tmp_path):
    freeze = os.path.join(PKG, "results", "freeze.json")
    if os.path.exists(freeze):
        pytest.skip("seal present; refusal is exercised only before sealing")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), str(tmp_path / "x")],
                          capture_output=True, text=True)
    assert proc.returncode != 0


def test_launch_refuses_existing_output(tmp_path, monkeypatch):
    import common
    monkeypatch.setattr(common, "PKG", str(tmp_path))
    (tmp_path / "out").mkdir()
    with pytest.raises(SystemExit):
        common.launch("unused.py", "out", 1)
