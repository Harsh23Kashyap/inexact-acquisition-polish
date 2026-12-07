# scripts

- common.py: seal check, refusal to overwrite an existing output folder, and one gzip receipt per batch (imports prt.integrity from ../../toolkit).
- run_baseline.py: development slice, seeds 1000 to 1009, Branin and Hartmann6, grid and L-BFGS-B, into results/baseline-dev/.
- run_extension.py [out_dir]: sealed Hartmann6 cohort, seeds 0 to 11, grid and grid_polish; default out_dir results/extension. Use a new folder for reruns.
- analyze.py runs.jsonl problem arm_a arm_b: paired difference, t interval and the protocol label.

Run with environment/.venv/bin/python from the package folder.
