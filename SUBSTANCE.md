# Substance

## What an expert learns

On Hartmann6, most of the random grid's regret loss is inner-maximization error: one L-BFGS-B polish from the best grid point cuts the acquisition gap from 0.489 to 0.013 and mean cumulative regret from 92.67 to 36.61 over 12 seeds, at 2.50 times the inner-solver time.

## Strongest objection

The polish result covers one 6-dimensional problem, one budget (n = 5d, T = 20d) and 12 seeds. The paper already shows the grid trailing L-BFGS-B on Hartmann6, so the extension explains a known gap rather than testing where the paper says the grid is enough. Whether a polish ever hurts on problems like Branin or Rastrigin, where the grid wins, is unrun.

## Auditor verdict

Accept. All 11 claims in claims.json trace to files in results/ or to PROTOCOL.md and BASELINE_FIDELITY.md, and the auditor recomputed the primary means (92.67, 36.61), the paired interval (49.98 to 62.14), the 10-seed baseline means (28.5, 104.3, 94.7, 63.5), the Branin interval (-166.1 to 14.5), the 2.50 time ratio and the 12 of 12 count from the raw runs.jsonl files. The finding is narrow (one problem, one budget, 12 seeds) and the package says so on the site, in FINDINGS.md and in the email; that is a scope limit, not thinness.
