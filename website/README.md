# website

The study site: question and paper answer, the Hartmann6 result, a cumulative-regret chart with an acquisition-gap strip, and a seed inspector over the 12 sealed seeds with JSON export.

- `npm ci`, then `npm run build` (build/project_data.py projects results/extension/runs.jsonl into public/data.json, then vite builds dist/).
- `npm run check`: build/check_projection.py compares data.json with the raw runs field by field.
- `npm run preview`: serves dist/ on 127.0.0.1.
- tools/check_export.py <export.json>: checks an exported seed comparison against the bundled data.
- SITE_BASE sets the base path (default `./`). Design notes: UI-SPEC.md, UNSLOP_REVIEW.md.
