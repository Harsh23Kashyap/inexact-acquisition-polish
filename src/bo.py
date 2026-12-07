"""GP-UCB with interchangeable inner solvers, written from the description in arXiv 2506.11831v1 Section 5.1.

Test functions follow the Virtual Library of Simulation Experiments (Surjanovic and Bingham,
https://www.sfu.ca/~ssurjano/optimization.html), negated and shifted so the maximum is 0.
"""
import time

import numpy as np
from scipy.optimize import minimize
from scipy.stats import qmc
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern

_H_ALPHA = np.array([1.0, 1.2, 3.0, 3.2])
_H3_A = np.array([[3.0, 10, 30], [0.1, 10, 35], [3.0, 10, 30], [0.1, 10, 35]])
_H3_P = 1e-4 * np.array([[3689, 1170, 2673], [4699, 4387, 7470], [1091, 8732, 5547], [381, 5743, 8828]])
_H6_A = np.array([[10, 3, 17, 3.5, 1.7, 8], [0.05, 10, 17, 0.1, 8, 14],
                  [3, 3.5, 1.7, 10, 17, 8], [17, 8, 0.05, 10, 0.1, 14]])
_H6_P = 1e-4 * np.array([[1312, 1696, 5569, 124, 8283, 5886], [2329, 4135, 8307, 3736, 1004, 9991],
                         [2348, 1451, 3522, 2883, 3047, 6650], [4047, 8828, 8732, 5743, 1091, 381]])


def _hartmann(x, a, p):
    return float(np.sum(_H_ALPHA * np.exp(-np.sum(a * (np.asarray(x) - p) ** 2, axis=1))))


def branin(x):
    x1, x2 = x
    b, c, t = 5.1 / (4 * np.pi ** 2), 5 / np.pi, 1 / (8 * np.pi)
    val = (x2 - b * x1 ** 2 + c * x1 - 6) ** 2 + 10 * (1 - t) * np.cos(x1) + 10
    return -(val - 0.397887)


def hartmann3(x):
    return _hartmann(x, _H3_A, _H3_P) - 3.86278


def hartmann6(x):
    return _hartmann(x, _H6_A, _H6_P) - 3.32237


def levy(x):
    w = 1 + (np.asarray(x) - 1) / 4
    val = (np.sin(np.pi * w[0]) ** 2
           + np.sum((w[:-1] - 1) ** 2 * (1 + 10 * np.sin(np.pi * w[:-1] + 1) ** 2))
           + (w[-1] - 1) ** 2 * (1 + np.sin(2 * np.pi * w[-1]) ** 2))
    return -val


PROBLEMS = {
    "branin": (branin, [(-5.0, 10.0), (0.0, 15.0)]),
    "hartmann3": (hartmann3, [(0.0, 1.0)] * 3),
    "levy5": (levy, [(-10.0, 10.0)] * 5),
    "hartmann6": (hartmann6, [(0.0, 1.0)] * 6),
}


def ucb(points, gp, kappa):
    mu, sd = gp.predict(np.atleast_2d(points), return_std=True)
    return mu + kappa * sd


def solve_grid(gp, kappa, lower, upper, t, rng):
    pts = lower + (upper - lower) * rng.random((100 * t, len(lower)))
    vals = ucb(pts, gp, kappa)
    i = int(np.argmax(vals))
    return pts[i], float(vals[i])


def _polish(gp, kappa, lower, upper, x0):
    res = minimize(lambda x: -ucb(x.reshape(1, -1), gp, kappa)[0], x0=x0,
                   bounds=list(zip(lower, upper)), method="L-BFGS-B",
                   options={"gtol": 0.01, "maxiter": 200 * len(lower)})
    return np.clip(res.x, lower, upper), -float(res.fun)


def solve_lbfgsb(gp, kappa, lower, upper, t, rng, restarts=10):
    best_x, best_v = None, -np.inf
    for _ in range(restarts):
        x, v = _polish(gp, kappa, lower, upper, lower + (upper - lower) * rng.random(len(lower)))
        if v > best_v:
            best_x, best_v = x, v
    return best_x, best_v


def solve_grid_polish(gp, kappa, lower, upper, t, rng):
    """Random grid of 100t points, then one L-BFGS-B run from the best grid point; keeps the better of the two."""
    gx, gv = solve_grid(gp, kappa, lower, upper, t, rng)
    px, pv = _polish(gp, kappa, lower, upper, gx)
    return (px, pv) if pv > gv else (gx, gv)


SOLVERS = {"grid": solve_grid, "lbfgsb": solve_lbfgsb, "grid_polish": solve_grid_polish}


def reference_max(gp, kappa, lower, upper, rng, n=20000, top=5):
    """Near-exact UCB maximum used only for the mechanism check: dense grid, then L-BFGS-B from the top points."""
    pts = lower + (upper - lower) * rng.random((n, len(lower)))
    vals = ucb(pts, gp, kappa)
    best = float(vals.max())
    for i in np.argsort(vals)[-top:]:
        best = max(best, _polish(gp, kappa, lower, upper, pts[i])[1])
    return best


def run(problem, solver, seed, n_init, n_iter, measure_gap=False):
    f, bounds = PROBLEMS[problem]
    lower, upper = np.array(bounds)[:, 0], np.array(bounds)[:, 1]
    d = len(bounds)
    X = qmc.scale(qmc.Sobol(d, scramble=True, seed=seed).random(n_init), lower, upper)
    Y = np.array([f(x) for x in X])
    rng = np.random.default_rng([seed, 1])
    gap_rng = np.random.default_rng([seed, 2])
    gp = GaussianProcessRegressor(kernel=Matern(nu=1.5), alpha=1e-4)
    regrets, gaps = [], []
    solve_seconds = 0.0
    for i in range(n_iter):
        kappa = np.sqrt(np.log(i + 2))
        gp.fit(X, Y)
        start = time.perf_counter()
        x, v = SOLVERS[solver](gp, kappa, lower, upper, i + 1, rng)
        solve_seconds += time.perf_counter() - start
        if measure_gap:
            gaps.append(max(0.0, reference_max(gp, kappa, lower, upper, gap_rng) - v))
        y = f(x)
        if not (np.all(np.isfinite(x)) and np.isfinite(y) and np.isfinite(v)):
            raise FloatingPointError(f"non-finite value at iteration {i}")
        regrets.append(-y)
        X, Y = np.vstack([X, x]), np.append(Y, y)
    return {"problem": problem, "solver": solver, "seed": seed, "n_init": n_init, "n_iter": n_iter,
            "cum_regret": float(np.sum(regrets)), "regrets": [float(r) for r in regrets],
            "acq_gap": [float(g) for g in gaps], "solve_seconds": round(solve_seconds, 3)}
