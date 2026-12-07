# Environment

CPU only. Tested on an Apple silicon laptop (macOS 26, arm64) on 2026-12-05.

Fresh machine setup:

```
cd environment
uv sync -p 3.12          # reads uv.lock: numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5
.venv/bin/python -m pytest -q ../tests
```

Runs, from the package root, each through the shared heavy-job queue:

```
cd ../../toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_baseline.py
cd ../../toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py
<pkg>/environment/.venv/bin/python <pkg>/scripts/analyze.py <pkg>/results/<run>/runs.jsonl hartmann6 grid grid_polish
```

The runners import `prt.integrity` from the toolkit at `../../toolkit`. No data download: all test functions are closed form. No network access is needed after `uv sync`.
