# Data and licenses

## Data

No dataset is downloaded. The test functions are closed form and implemented in src/bo.py (Branin, Hartmann3, Hartmann6, Levy; only Branin and Hartmann6 were run). Hartmann6 regret uses the optimum 3.32237. Every number in results/ comes from local runs of this package's code.

## Paper

Kim, Liu, Chen, "Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?", UAI 2025, arXiv 2506.11831v1 (https://arxiv.org/abs/2506.11831). Cited, not redistributed. Paper values in BASELINE_FIDELITY.md were read by eye from its figures.

## Authors' code

https://github.com/hwkim12/INEXACT_UCB_GRID at commit cd4a7876e2978bf78963aa05ba017f4772213a69 has no LICENSE file. It was read only and is not included; src/bo.py is a separate implementation.

## Our code and text

MIT (LICENSE).

## Dependencies (from environment/uv.lock and website/package-lock.json)

| Package | Version | License | Use |
|---|---|---|---|
| numpy | 2.2.6 | BSD-3-Clause | experiments |
| scipy | 1.15.3 | BSD-3-Clause | L-BFGS-B, statistics |
| scikit-learn | 1.6.1 | BSD-3-Clause | Gaussian process |
| joblib, threadpoolctl | 1.6.0, 3.8.0 | BSD-3-Clause | scikit-learn dependencies |
| pytest | 8.3.5 | MIT | tests |
| vite | 7.3.8 | MIT | site build |
| typescript | 5.9.3 | Apache-2.0 | site build |
| esbuild, rollup, postcss | 0.28.2, 4.70.0, 8.5.34 | MIT | site build (through vite) |
