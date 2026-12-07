# Exposure ledger

What outcome data was seen before the seal, so the reader can judge how much the design was tuned on it.

| Date | Run | Seeds | What was seen | Used for |
|---|---|---|---|---|
| 2026-12-05 | timing check, Branin 10 + 30 and Hartmann6 30 + 90, solvers grid, lbfgsb, grid_polish | 1000 | final cumulative regret per solver: Branin 34.96, 23.06, 23.23; Hartmann6 84.54, 38.85, 18.67 | timing; it also exposed one Hartmann6 grid versus grid_polish pair before the hypothesis was written |
| 2026-12-05 | gap timing, Hartmann6 30 + 10, grid | 1001 | per-iteration acquisition gap 0.39 to 1.48 | cost of the mechanism check |
| 2026-12-05 | baseline-dev, Branin and Hartmann6, grid and lbfgsb | 1000 to 1009 | final cumulative regret per run | baseline ordering and the discriminating-power calculation |

Evaluation cohort seeds 0 to 11 were not run before the seal.
