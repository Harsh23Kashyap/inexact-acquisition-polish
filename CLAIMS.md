# Claims

Each claim below is listed with its evidence label and source. The machine-readable copy is claims.json.

- C1 (actual local execution): On Hartmann6 over 12 seeds, one L-BFGS-B polish from the best random-grid point cut mean cumulative regret from 92.67 to 36.61. Evidence: results/extension-analysis.json (mean_a, mean_b), results/extension-validation.json (recomputed).
- C2 (separately implemented local validation): The paired difference averaged 56.06 per seed, 95% t interval 49.98 to 62.14, standard deviation 9.57, and grid plus polish was lower on 12 of 12 seeds. Evidence: results/extension-analysis.json, results/extension-validation.json.
- C3 (locally frozen): The sealed target was a mean difference of at least 15 with the interval above 0 and at least 9 of 12 seeds; both held, so the label is supported. Evidence: PROTOCOL.md, results/freeze.json, results/extension-validation.json (label).
- C4 (separately implemented local validation): The mean per-iteration acquisition gap was 0.489 for the grid and 0.013 for grid plus polish, a paired difference of 0.476 with 95% interval 0.454 to 0.498. Evidence: results/extension-validation.json (mean_acq_gap, gap_diff).
- C5 (actual local execution): On a 10-seed development slice the paper's ordering held: the grid beat L-BFGS-B on Branin (28.5 against 104.3) and lost on Hartmann6 (94.7 against 63.5), with 4 of 4 means within a factor of 2 of the figure. Evidence: BASELINE_FIDELITY.md, results/baseline-dev/runs.jsonl.
- C6 (actual local execution): On 10 seeds the Branin ordering is not resolved: the paired 95% interval runs from -166.1 to 14.5. Evidence: BASELINE_FIDELITY.md.
- C7 (separately implemented local validation): A separate validator passed 13 of 13 checks and rejected 7 of 7 planted corruptions. Evidence: results/extension-validation.json.
- C8 (clean rerun): A clean rerun reproduced 24 of 24 runs, with every regret and gap within 1e-6 relative. Evidence: results/rerun.json.
- C9 (actual local execution): Grid plus polish used 2.50 times the inner-solver seconds of the plain grid on one laptop. Evidence: results/extension/runs.jsonl (solve_seconds, means 1.67 s and 0.67 s).
- C10 (actual local execution): Grid plus polish finished below the development-slice L-BFGS-B mean of 63.5 on 12 of 12 cohort seeds; the seeds differ, so this is descriptive. Evidence: results/extension/runs.jsonl, BASELINE_FIDELITY.md.
- C11 (unrun): Not run: the other problems, Nelder-Mead and CG, GP-TS, the n = 10d setting, 20 seeds, and L-BFGS-B on the cohort seeds. Evidence: PROTOCOL.md (Unrun, Validation scope).
