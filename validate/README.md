# validate

Standard library only; neither script imports src/ or scripts/.

- validate_extension.py [runs.jsonl] [out.json] [analysis.json]: 13 checks on the raw extension outputs and 7 planted corruptions. Pass an out path under a temporary folder to avoid overwriting results/extension-validation.json.
- compare_rerun.py orig_dir new_dir out.json command: compares a rerun with the sealed run, 1e-6 relative on every regret and gap, label exact.
