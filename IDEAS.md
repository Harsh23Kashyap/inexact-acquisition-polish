# IDEAS

## Candidates

1. Grid plus one polish. Keep the 100t random grid and run a single L-BFGS-B from the best grid point. Tests whether the grid's Hartmann6 loss comes from acquisition inaccuracy. Cost per iteration: one local run instead of ten.
2. Grid size by dimension. Replace 100t with a size that grows as t^2 (the paper's own Remark) and measure regret and time on Hartmann4 and Hartmann6. Tests the theory's grid-size knob directly, but the grid at t = 90 would hold 8100 points per iteration at most for t^2 with constant 1 and so it needs a constant choice the paper does not give.
3. Measured inaccuracy curve. Record the per-iteration gap between grid UCB and a near-exact UCB maximum for all six problems and compare its growth with the T^((d-1)/d) term. Descriptive only; no intervention.
4. Thompson sampling over the grid. The paper proves a GP-TS bound but runs no TS experiment. A random-grid GP-TS run on the same problems would test the second theorem. Needs joint posterior samples over up to 9000 points, which is slow at quick depth.

## Novelty check

Not searched (quick depth). The closest work already met in the reading: the BoTorch acquisition optimizer (random raw samples, then gradient restarts from the best ones, https://botorch.org/docs/optimization), which is candidate 1 as practice but without the inaccuracy measurement; and Chowdhury and Gopalan 2017 (cited by the paper) for grid-based inexact UCB. Candidate 1 is a diagnostic of the paper's claim, not a new method.

## Chosen hypothesis

Candidate 1, with candidate 3's gap measurement as the mechanism check.

- Hypothesis: on Hartmann6 (n_init 30, 90 iterations), GP-UCB with the random grid plus one L-BFGS-B polish has lower final cumulative regret than the plain random grid, paired by seed, because the polish removes most of the grid's acquisition gap.
- Mechanism check: the mean per-iteration acquisition gap (near-exact UCB maximum minus the chosen point's UCB) is smaller for grid plus polish than for the grid.
- Outcomes that can be told apart:
  - Regret lower and gap lower: supports inaccuracy as the cause.
  - Regret within the equivalence margin, gap lower: inaccuracy is not what costs the grid regret here.
  - Regret lower, gap not lower: some other effect of the polish (for example a different point choice among near ties) drives the change.
  - Regret higher: the polish hurts; report it.
