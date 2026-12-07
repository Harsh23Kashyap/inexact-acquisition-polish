# FEASIBILITY

Checked 2026-12-05.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Pinned in environment/pyproject.toml and resolved in environment/uv.lock (12 packages): numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5, plus their dependencies (threadpoolctl 3.8.0 among them).
- Install commands used: `uv lock -p 3.12`, then `uv sync -p 3.12`, both inside environment/.
- Lockfile sha256: uv.lock 66ee8492afddc1648e5fa4959ed9bf5b8f6d6cf252031f173acbe4e29d460ed9; pyproject.toml 2b3ff405df88145e7c0c36d775d3e58fafdefd47b78bded8655985677248640f.

## Inputs

- No datasets. Test functions are closed form, taken from the Virtual Library of Simulation Experiments (https://www.sfu.ca/~ssurjano/optimization.html) and checked by unit tests at their known optima (4 of 4 within 1e-3 of zero).
- Paper: arXiv 2506.11831v1, PDF sha256 15aa5e66d87d8b61bdb5a8c2edfcd357c6de83ceee0aefa2865824ac5c97a494.
- Authors' code (INEXACT_UCB_GRID @ cd4a7876e2978bf78963aa05ba017f4772213a69) has no license; it was read in private/ and not run. src/bo.py is a separate implementation.

## Preflight

- pytest: 10 of 10 tests passed in 1.9 s (actual local execution, 2026-12-05).
- Timing, one seed (1000), single runs outside the queue: Branin 10 + 30 iterations, grid 0.3 s, L-BFGS-B 1.7 s, grid plus polish 0.3 s; Hartmann6 30 + 90 iterations, grid 1.7 s, L-BFGS-B 13.3 s, grid plus polish 3.0 s. Acquisition-gap measurement on Hartmann6 adds about 0.05 s per iteration (10 iterations in 0.5 s).
- numpy 2.2.6 with Apple Accelerate prints "divide by zero / overflow encountered in matmul" RuntimeWarnings inside scikit-learn's GP predict. src/bo.py raises on any non-finite point, value or acquisition value, and no run so far has raised, so the warnings are suppressed in the runners and noted here.
- sklearn prints ConvergenceWarning from the GP hyperparameter fit on some iterations (the fit hits its bound). This matches the default behaviour the authors' script also runs with.

## Fit

The baseline slice (2 problems, 2 solvers, 10 seeds) is estimated at about 3 minutes of CPU and the sealed extension (12 seeds, 2 solvers, Hartmann6) at under 2 minutes; both fit the package budget with room for a clean rerun.
