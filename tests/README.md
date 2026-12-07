# tests

test_bo.py: unit tests for known optima, deterministic runs with paired initial designs, the polish never lowering the acquisition value, a recorded non-negative gap, the paired analysis, refusal without a valid seal, and refusal to overwrite an existing output. Run `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` from the package folder: 9 passed, 1 skipped (the seal-refusal test skips once a valid seal exists).
