# BASELINE_FIDELITY

Written 2026-12-05 before the baseline ran. The Verdict section was filled after.

## Reported

Kim, Liu, Chen, arXiv 2506.11831v1, Appendix B, Figure 6 (smaller initial design, n = 5d, total evaluations 20d). This is the configuration the released script (INEXACT_UCB_GRID at cd4a787) runs. The paper gives no table, so the numbers below were read by eye from the figure image and are approximate:

- Branin: Uniform random grid final mean cumulative regret about 40; the three local solvers about 79 to 93.
- Hartmann6: Uniform about 86; L-BFGS-B and Nelder-Mead about 60.

The ordering is the target: the grid beats L-BFGS-B on Branin and loses to it on Hartmann6. The authors release figure images only, no numeric logs or per-seed outputs, so a released-output replay is not possible and this is a small rerun instead.

## Ours

- Code: a separate implementation in src/bo.py written from the paper text and the setting list in the reading notes. The authors' script has no license and is not run or copied.
- Problems: Branin (n_init 10, 20 iterations) and Hartmann6 (n_init 30, 90 iterations), the released script's values. Rastrigin, Hartmann3, Hartmann4 and Levy are not run at this stage.
- Solvers: Uniform random grid of 100t points at iteration t; L-BFGS-B with 10 random restarts, gtol 0.01. Nelder-Mead and CG are not run.
- GP: scikit-learn GaussianProcessRegressor, Matern nu = 1.5, alpha 1e-4, default hyperparameter refit each iteration. UCB weight sqrt(log(t + 1)) with t counted from 1, which equals the script's sqrt(log(i + 2)) with i from 0.
- Seeds: development slice 1000 to 1009 (10 seeds, not the authors' 20). Initial design is scrambled Sobol seeded per run; grid and restart points come from a per-seed numpy Generator, not the authors' global reseed by iteration index.
- Differences that can move numbers: function shifts use the Virtual Library optimum values, seeds differ, and 10 seeds instead of 20.

## Tolerance

Stated before the run:

- Pass on ordering: on Branin the mean cumulative regret of the grid is below that of L-BFGS-B, and on Hartmann6 it is above. Both must hold.
- Magnitude check: each of our four means is within a factor of 2 of the eye-read value above (Branin grid 20 to 80, Branin L-BFGS-B 40 to 186, Hartmann6 grid 43 to 172, Hartmann6 L-BFGS-B 30 to 120). One miss on magnitude with the ordering held is recorded as a discrepancy, not a failure.
- Ordering failure on either problem means the baseline is not reproduced and the extension design is reconsidered before the seal.

## Verdict

Run 2026-12-05 (actual local execution): results/baseline-dev/runs.jsonl, 40 of 40 runs, receipt results/baseline-dev/receipt.json.gz, exit 0 in 111 s through the heavy queue. Paired by seed, 10 seeds each:

- Branin: grid mean 28.5, L-BFGS-B mean 104.3. Grid lower in mean (ordering held); grid worse on 2 of 10 seeds; paired difference -75.8, 95% t interval -166.1 to 14.5, so on 10 seeds the Branin ordering is not resolved.
- Hartmann6: grid mean 94.7, L-BFGS-B mean 63.5. Grid higher in mean (ordering held); grid worse on 10 of 10 seeds; paired difference 31.2, standard deviation 13.7, 95% t interval 21.3 to 41.0.
- Magnitude: 4 of 4 means inside the factor of 2 band (28.5 in 20 to 80; 104.3 in 40 to 186; 94.7 in 43 to 172; 63.5 in 30 to 120).

Verdict: within tolerance. The reported ordering is reproduced on both problems on the development slice. The Branin L-BFGS-B mean sits above the paper's 79 to 93 because 2 of 10 seeds (1001 and 1004) end near 340; the other 8 lie between 7.5 and 89.2; this is noted, not acted on, because the extension uses Hartmann6 only.
