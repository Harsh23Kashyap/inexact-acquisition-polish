# Findings

Paper: Kim, Liu, Chen, "Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?", UAI 2025, arXiv 2506.11831v1. All runs below are actual local execution on one laptop with a separate implementation (src/bo.py); the authors' script has no license and was not run.

## Primary result

On Hartmann6 (30 initial points, 90 iterations, 12 seeds), adding one L-BFGS-B polish from the best point of the 100t random grid cut mean cumulative regret from 92.67 to 36.61. The paired difference (grid minus grid plus polish) averaged 56.06 per seed, with a 95% t interval from 49.98 to 62.14 and a standard deviation of 9.57. Grid plus polish had lower regret on 12 of 12 seeds. The sealed target was a mean difference of at least 15 with the interval above 0, and at least 9 of 12 seeds in its favour. Both held, so the protocol label is supported.

## Control

The control is the plain random grid of 100t points, the solver the paper proposes, run on the same seeds and the same initial designs. Its mean cumulative regret was 92.67 over 12 seeds. On a separate development slice of 10 seeds, our L-BFGS-B with 10 restarts averaged 63.5 on Hartmann6, and grid plus polish finished below 63.5 on 12 of 12 cohort seeds. That comparison uses different seeds and is descriptive only.

## Mechanism

The acquisition gap is the near-exact UCB maximum minus the UCB of the chosen point, floored at 0. Averaged over 90 iterations and 12 seeds, it was 0.489 for the grid and 0.013 for grid plus polish. The paired difference was 0.476, with a 95% interval from 0.454 to 0.498 (computed by the validator from the raw runs). The regret gain comes with a much smaller inner-maximization error, the quantity the paper's theory bounds.

## Baseline fidelity

Before the extension, a 10-seed development slice reproduced the ordering in the paper's Appendix Figure 6: the grid beat L-BFGS-B on Branin (mean 28.5 against 104.3) and lost on Hartmann6 (94.7 against 63.5). All 4 of 4 means fell within a factor of 2 of values read by eye from the figure. On Branin the 95% interval of the paired difference (-166.1 to 14.5) includes 0, so on 10 seeds the Branin ordering is not resolved.

## Checks

- Validation: a separate standard-library validator passed 13 of 13 checks on the raw outputs and rejected 7 of 7 planted corruptions. Its recomputed mean difference matches the reported one.
- Clean rerun: the same locked environment, with bytecode caches disabled and a fresh output directory, reproduced 24 of 24 runs. Every cumulative regret, all 90 regrets and all 90 gaps per run matched within 1e-6 relative.

## What failed or did not hold

- No run failed: 24 of 24 cohort runs finished with finite values, and no amendment was needed.
- The Branin ordering from the baseline is not resolved at 10 seeds (above).
- Grid plus polish spent 2.50 times as many inner-solver seconds as the plain grid on this machine (mean 1.67 s against 0.67 s per run). That is the cost side of the paper's argument, and it was measured on one laptop only.

## Limits

- One problem (Hartmann6), one budget (n = 5d, T = 20d, the released script's setting rather than the Section 5.1 text's n = 10d), one UCB schedule, scikit-learn GP defaults, 12 seeds against the paper's 20.
- This is consistent with the paper's own Hartmann6 result, where the grid trails L-BFGS-B. It says nothing about the problems where the paper reports the grid is enough.
- Paper values were read by eye from figure images, since no numeric logs are released.

## Unrun

- The other five synthetic problems (Branin in the cohort, Rastrigin, Hartmann3, Hartmann4, Levy), Nelder-Mead and CG, GP-TS, the n = 10d configuration, and 20 seeds: not run at quick depth.
- L-BFGS-B with 10 restarts on cohort seeds 0 to 11: not in the sealed cohort, not run.
- Timing on other hardware: not run.
