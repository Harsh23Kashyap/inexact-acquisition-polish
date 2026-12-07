# PROTOCOL

Registered 2026-12-05. Paper: Kim, Liu, Chen, UAI 2025, arXiv 2506.11831v1.

## Status at registration

UNRUN; locally frozen. The evaluation cohort (seeds 0 to 11) has not been run. Outcome data seen before the seal is listed in results/exposure-ledger.md, including one development pair (seed 1000) of grid versus grid plus polish on Hartmann6.

## Question

On Hartmann6, does the random-grid GP-UCB solver lose cumulative regret to L-BFGS-B because its inner maximization of UCB is inexact, the quantity the paper's theory bounds?

## Hypothesis

Adding one L-BFGS-B polish from the best of the 100t grid points lowers final cumulative regret against the plain grid, paired by seed, and lowers the mean per-iteration acquisition gap.

## Data

Hartmann6 on [0, 1]^6, negated and shifted so the maximum is 0 (Virtual Library definition, optimum 3.32237). Instantaneous regret is minus the observed value. No external data.

## Evaluation cohort

Seeds 0 to 11 (12 seeds), fixed now. Each seed gives one scrambled Sobol initial design of 30 points shared by both arms. The development slice (seeds 1000 to 1009) was used only for the baseline and the power calculation and is not pooled with the cohort.

## Methods

GP-UCB as in src/bo.py: scikit-learn GaussianProcessRegressor, Matern nu = 1.5, alpha 1e-4, hyperparameters refit each iteration; UCB weight sqrt(log(t + 1)) at iteration t from 1; 30 initial points and 90 iterations (the released script's Hartmann6 setting, n = 5d, T = 20d).

- Arm grid: maximize UCB over 100t uniform random points.
- Arm grid_polish: the same grid, then one L-BFGS-B run (gtol 0.01, maxiter 1200, box bounds) started at the best grid point; keep whichever of the two has the higher UCB.

Both arms draw grid points from a numpy Generator seeded by (seed, 1). Because the arms pick different points, their streams diverge after the first iteration.

Mechanism check: at every iteration, the acquisition gap is the near-exact UCB maximum (best of 20000 uniform points and L-BFGS-B from the top 5, drawn from a separate Generator seeded by (seed, 2)) minus the UCB of the chosen point, floored at 0. It does not change the chosen point.

## Control

The plain random grid of 100t points, the paper's proposed solver, run on the same seeds and initial designs. L-BFGS-B with 10 restarts is the paper's stronger-regret comparator on this problem and is already measured on the development slice; it is not rerun in the cohort.

## Primary endpoint

Paired difference D = cumulative regret (grid) minus cumulative regret (grid_polish) after 90 iterations, mean over the 12 seeds. Target: mean D at least 15 with the 95% t interval above 0.

## Analysis plan

- Independent unit: the seed (one initial design and one pair of runs). No clustering beyond the pair.
- Minimum detectable effect and sample size: on the development slice the paired standard deviation of grid minus L-BFGS-B on Hartmann6 was 13.7 (10 seeds). Taking that as the spread of D, a two-sided test at alpha 0.05 with power 0.8 detects D = 15 with n = ((1.96 + 0.84) x 13.7 / 15)^2 = 6.6 seeds, 9 after a t correction; 12 seeds gives a 95% interval half-width of about 2.201 x 13.7 / sqrt(12) = 8.7. The development slice showed the paper's ordering resolved at 10 seeds (interval 21.3 to 41.0), so the design can show the ordering at this size.
- Discordant-pair floor: the sign of D must favour grid_polish on at least 9 of 12 seeds for "supported"; a two-sided sign test at 9 of 12 has p = 0.146, so the sign count is a consistency check, not the test.
- Equivalence margin for a tie: |mean D| below 10 with the whole 95% interval inside -10 to 10.
- Method: paired t interval on D (scripts/analyze.py). Mechanism: mean over seeds of each arm's mean per-iteration gap, compared by a paired t interval on the per-seed difference.
- Outcomes: supported if the D target and the sign floor are met and the gap is lower for grid_polish with its interval above 0; tie under the equivalence rule; contradicted if the interval of D lies below 0; inconclusive otherwise, including when the observed standard deviation of D exceeds 27.4 (twice the planning value).

## Secondary measures

- Inner-solver seconds per run for each arm (machine-specific, reported only as a ratio).
- Count of seeds where grid_polish beats the development-slice L-BFGS-B mean of 63.5 (descriptive; different seeds).

## Costs

About 3 s per grid_polish run and 2 s per grid run, plus about 5 s of gap measurement per run; 24 runs in under 5 minutes of CPU through the heavy queue. No network, no paid service.

## Rerun tolerance

A clean rerun on the same machine and lockfile must reproduce every per-seed cumulative regret to within 1e-6 relative, since all randomness is seeded. On another machine (different BLAS), the conclusion label must match and mean D must lie within the original 95% interval.

## Failure handling

The runner refuses to start if the seal does not match and refuses to overwrite its output directory. A crash or a non-finite value keeps the partial runs.jsonl and the receipt; the fix goes in AMENDMENT-1.md and a new output directory. No seed is dropped or replaced. If the heavy queue times out the run (3600 s), the partial output is kept and reported.

## Validation scope

Validated: one problem (Hartmann6), one budget (n = 5d, T = 20d), one UCB schedule, scikit-learn GP defaults, 12 seeds. Not covered: the other five problems, the Section 5.1 configuration n = 10d, Nelder-Mead and CG, GP-TS, and timing on other hardware.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Its analysis: `./environment/.venv/bin/python ./scripts/analyze.py ./results/extension/runs.jsonl hartmann6 grid grid_polish`
- Baseline on Rastrigin, Hartmann3, Hartmann4 and Levy, Nelder-Mead and CG, and 20 seeds: not run at quick depth.
