# GAP

Paper: Kim, Liu, Chen, "Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?", UAI 2025, arXiv 2506.11831v1.

## Demonstrated

- Theory (Section 4): GP-UCB and GP-TS whose acquisition is maximized over t uniform random points at iteration t keep sublinear cumulative regret, with an extra term of order T^((d-1)/d) up to log factors. This holds under the paper's assumptions (GP prior on f, exact posterior, the stated beta schedule).
- Experiment (Section 5.1, Figure 1): on six synthetic functions in 2 to 6 dimensions, GP-UCB with a random grid of 100t points against L-BFGS-B, Nelder-Mead and CG (10 restarts each), 20 seeds. Read by eye, the grid has the lowest mean cumulative regret on 2 of 6 problems (Branin, Levy), ties on 1 (Hartmann3), and is highest or near highest on 3 of 6 (Rastrigin, Hartmann4, Hartmann6). Figure 2 shows the grid has the lowest mean wall-clock time on 6 of 6 problems, on hardware the paper does not name.
- Appendix Figure 6 (n = 5d, 20d evaluations) shows the same pattern: the grid wins on Branin and Levy and loses on Hartmann6.

## Reproducible here

- All six functions are closed form and cost nothing to evaluate; the GP and solvers are scikit-learn and SciPy on CPU. One Hartmann6 run takes about 2 s with the grid and about 13 s with L-BFGS-B on this laptop (one timing at seed 1000).
- The authors' script has no license, so a separate implementation (src/bo.py) is used; outputs released as images only, so the check is a small rerun on a development slice, not an output replay.
- Not reproduced at this depth: 20 seeds, all six problems, Nelder-Mead and CG, the Section 5.1 configuration n = 10d, and the AutoML task of Section 5.2.

## Weakness

- The grid loses on the higher-dimensional Hartmann problems (4 and 6 dimensions), where 100t uniform points cover the box thinly. The paper states that the runtime gap narrows with dimension but does not say why regret is worse there, and it does not measure the acquisition inaccuracy its theory is built on: the gap between the grid maximum of UCB and the true maximum of UCB is never reported.
- Each comparison is a single curve with one standard deviation bands that overlap on every panel; no paired test across seeds is given.
- Which configuration produced Figure 1 is not recorded in the repository (the script runs n = 5d while the text says n = 10d).

## Prior work

- The paper itself cites Chowdhury and Gopalan (2017), who needed a grid of size t^(2d), and Kandasamy et al. (2018) for Thompson sampling over random points. Its own Remark in Section 4 says a grid growing as t^2 or t^d shrinks the inaccuracy term, which is a statement about grid size, not about a local refinement step.
- A random or Sobol candidate set followed by a gradient polish from the best candidates is the standard acquisition optimizer in BoTorch (optimize_acqf with raw_samples and num_restarts, https://botorch.org/docs/optimization). So a grid-plus-polish solver is common practice, not new. What is not in the paper is a measurement of whether the grid's regret loss on Hartmann6 is caused by acquisition inaccuracy, which a one-step polish would remove.
- No later work was searched (quick depth).

## Outcomes

- Useful: on Hartmann6, adding one L-BFGS-B polish from the best grid point lowers cumulative regret against the plain grid by more than the margin, and the measured acquisition gap falls with it. That ties the grid's loss to inaccurate inner maximization, the quantity the theory bounds.
- Tie: regret differs by less than the equivalence margin; the grid's inaccuracy then does not drive its loss at this budget.
- Failure of the mechanism: regret falls but the acquisition gap does not, or the gap falls and regret does not; either way the paper's inaccuracy story does not explain the Hartmann6 result here.
