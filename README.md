# Inexact acquisition on Hartmann6: random grid with one local polish

[Open the interactive study](https://harsh23kashyap.github.io/inexact-acquisition-polish/)

An independent study of Kim, Liu and Chen, "Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?", UAI 2025 (arXiv 2506.11831v1). Not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## Question

The paper argues that maximizing the UCB acquisition over a random grid of 100t points is often enough for Bayesian optimization, and its own Figure 1 shows the grid trailing L-BFGS-B on Hartmann6. This study asks how much of that Hartmann6 loss is inner-maximization error: does one L-BFGS-B polish from the best grid point close it?

## Finding

On Hartmann6 (30 initial points, 90 iterations, 12 seeds), grid plus one polish cut mean cumulative regret from 92.67 to 36.61. The paired difference averaged 56.06 per seed (95% t interval 49.98 to 62.14, SD 9.57), and grid plus polish was lower on 12 of 12 seeds. The sealed target (mean difference at least 15, interval above 0, at least 9 of 12 seeds) held, so the protocol label is supported.

Control: the plain 100t random grid on the same seeds and initial designs, 92.67 mean cumulative regret over 12 seeds. Mechanism: the mean per-iteration acquisition gap was 0.489 for the grid and 0.013 for grid plus polish. Cost: grid plus polish used 2.50 times the inner-solver seconds on one laptop.

Limits: one problem, one budget (n = 5d, T = 20d, the released script's setting), 12 seeds against the paper's 20. The result agrees with the paper's Hartmann6 figure and says nothing about the problems where the paper reports the grid is enough. Details in FINDINGS.md and CLAIMS.md.

## Reproduced, extended, built

- Reproduced (baseline fidelity, 10 development seeds): the paper's ordering on Branin (grid ahead) and Hartmann6 (L-BFGS-B ahead), 4 of 4 means within a factor of 2 of values read from Appendix Figure 6. The Branin ordering is not resolved at 10 seeds. See BASELINE_FIDELITY.md.
- Extended and measured: the sealed Hartmann6 grid versus grid plus polish cohort (PROTOCOL.md, results/).
- Application: a seed inspector on the site that replays the 12 sealed seeds with an iteration cursor and exports a seed comparison as JSON, which website/tools/check_export.py checks against the bundled data.

## Install and run

All commands run from this folder. CPU only; no data download.

```
cd environment && uv sync -p 3.12 && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
python3 -B validate/validate_extension.py results/extension/runs.jsonl "$(mktemp -d)/validation.json" results/extension-analysis.json
python3 -B validate/compare_rerun.py results/extension results/rerun-clean "$(mktemp -d)/rerun.json" check
```

The extension itself (about 200 s on an Apple silicon laptop) and a clean rerun into a new folder:

```
environment/.venv/bin/python -B scripts/run_extension.py results/rerun-new
environment/.venv/bin/python -B scripts/analyze.py results/rerun-new/runs.jsonl hartmann6 grid grid_polish
```

The runners import `prt.integrity` from a toolkit folder at `../../toolkit`; outside that layout, point PYTHONPATH at a copy.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

SITE_BASE sets the base path at build time (default `./`). The preview binds 127.0.0.1.

## Evidence labels

Each claim in claims.json carries one label: `actual local execution`, `separately implemented local validation`, `locally frozen`, `clean rerun` or `unrun`. The site is `locally QA checked` and `awaiting deployment`.

## Limits

- One problem, one budget, one UCB schedule, scikit-learn GP defaults, 12 seeds.
- Paper values come from reading figure images by eye; no numeric logs are released.
- The L-BFGS-B comparison against grid plus polish uses different seeds (development slice) and is descriptive only.
- Timing comes from one laptop.
- Not run: the other five problems, Nelder-Mead and CG, GP-TS, the n = 10d setting, 20 seeds.

## Licenses and credits

Our code is MIT (LICENSE). The authors' repository has no license, so none of it is copied here; src/bo.py is a separate implementation from the paper's description. Python dependencies and build tools are listed in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This is an independent study, not affiliated with or endorsed by the paper's authors or their institutions. Built by Harsh Kashyap.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
