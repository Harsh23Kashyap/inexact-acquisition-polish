# SELECTION

Speed-first shortlist: 2 candidates, taken in order from the professor's publication list (https://yuxinchen.org/publications/, read 2026-12-05). Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment plus its clean rerun under about 30 minutes at a scale where the effect still shows. Candidate 1 failed the code criterion, candidate 2 passed, so no further candidates were examined.

## Candidate 1: Learning Regions of Interest for Bayesian Optimization with Adaptive Level-Set Estimation (BALLET)

- Venue and year: ICML 2023 (PMLR v202, pages 41579 to 41595)
- Authors: Fengxue Zhang, Jialin Song, James Bowden, Alexander Ladd, Yisong Yue, Thomas A. Desautels, Yuxin Chen (last author). The PMLR PDF gives Fengxue Zhang and Yuxin Chen the same affiliation index (1); the affiliation text itself was not opened this stage.
- Open access: https://arxiv.org/abs/2307.13371 (v1)
- Code: none found. The arXiv source links only to baseline code (LaMCTS, HesBO, the BoTorch TuRBO tutorial). No code link on the publication list. Guessed GitHub paths returned HTTP 404.
- Data: synthetic functions plus real tasks (GB1, Rosetta, Nanophotonics, Water Converter per the source); licenses not checked.
- Gate: authorship pass; access pass; artifact FAIL (no released code; the method needs deep kernel learning with an autoencoder pretraining step, so reimplementation is outside the time box); data not checked; compute fit not checked; scale not checked.
- Substance scores: not scored, the gate failed first.

## Candidate 2: Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?

- Venue and year: UAI 2025 (arXiv comment: "This paper is accepted to UAI 2025")
- Authors and affiliations (arXiv source, main.tex): Hwanwoo Kim (Department of Statistical Science, Duke University), Chong Liu (Department of Computer Science, University at Albany, SUNY), Yuxin Chen (Department of Computer Science, University of Chicago), last author. The acknowledgements say the work was partially done when the first two authors were at the University of Chicago.
- Open access: https://arxiv.org/abs/2506.11831 (v1, 21 pages)
- Code: https://github.com/hwkim12/INEXACT_UCB_GRID at commit cd4a7876e2978bf78963aa05ba017f4772213a69. No LICENSE file in the clone, and raw LICENSE requests on both common default branch names return HTTP 404. Status: unlicensed, so the code stays in private/ and the mechanism gets reimplemented for any public file.
- Dependencies of the reproduced path: numpy, scipy, scikit-learn, pandas, matplotlib, seaborn, all on pip.
- Data: six closed-form synthetic test functions (Branin, Rastrigin, Hartmann3, Hartmann4, Levy, Hartmann6) defined in the script; no download, no license needed. The AutoML task uses the sklearn breast-cancer dataset (bundled with scikit-learn, BSD-3-Clause package license), but it is not the result chosen for reproduction.
- Gate:
  - authorship: pass (UChicago affiliation, last author)
  - access: pass (arXiv PDF and source)
  - artifact: pass with condition (pip-only Python script, 510 lines, read in full; unlicensed, private use only)
  - data: pass (synthetic)
  - compute fit: pass at reduced scale. Figure 2 bars, read by eye from the authors' machine (hardware not stated), sum to about 350 seconds per seed across 6 problems and 4 solvers, so the paper's 20 seeds take about 2 hours. That does not fit; 3 seeds of the full configuration is about 17 minutes at the authors' speed, and the released script's shorter setting (n = 5d, T = 20d) is smaller still. The design stage must time one seed locally before fixing the seed count.
  - scale: pass. The claim is a comparison of cumulative regret curves at fixed small budgets in 2 to 6 dimensions; it does not depend on a large scale.
  - caution: Figure 2 is a wall-clock timing comparison. The reproduction should treat cumulative regret (Figure 1) as the primary measure and report timing only as a secondary, machine-specific number.
- Substance scores (total 69 of 100):
  - scientific value 18 of 30: a theory paper whose experiment supports a practical claim, that a random grid of size 100t solves UCB well enough
  - centrality 18 of 25: Section 5.1 is the paper's main empirical evidence for the random grid result
  - headroom 14 of 20: the released script uses n = 5d and T = 20d while the Section 5.1 text uses n = 10d and longer horizons; the text says 100 iterations for Hartmann4 while Figure 1 shows 120; the shaded bands overlap heavily at 20 seeds; Thompson sampling is not tested
  - scale invariance 12 of 15: small budgets, cheap functions, few dimensions
  - application and fit 7 of 10: matches the professor's Bayesian optimization line of work

## Chosen paper

Chosen paper: Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient? (Kim, Liu, Chen, UAI 2025, arXiv 2506.11831v1). It is the first candidate to pass the gate: pip-only code, synthetic public data, and a CPU-sized primary experiment once seeds are reduced. Reproduction target: Section 5.1, Figure 1 (cumulative regret of Uniform random grid versus L-BFGS-B, Nelder-Mead and CG on six functions), with Figure 2 timing as secondary.
