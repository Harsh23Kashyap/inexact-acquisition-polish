# src

bo.py: the Bayesian optimization loop (scikit-learn GP, UCB), the test functions (Branin, Hartmann3, Hartmann6, Levy), the inner solvers (100t random grid, grid plus one L-BFGS-B polish, L-BFGS-B with restarts) and the acquisition-gap measurement. A separate implementation from the paper's description; it copies no code from the authors' unlicensed repository. Sealed in results/freeze.json.
