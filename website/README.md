# website

Static site for this study: the question, the paper's rates, the measured slope difference D over 20 seeds with its control, and a seed bench that exports a seed sheet.

- `index.html`, `src/`: markup, styles (`src/site.css`) and the app (`src/main.ts`).
- `build/project_data.py`: writes `public/data.json` from `claims.json` and `results/`; `build/check_projection.py` recomputes every projected field from the results.
- `tools/check_export.py`: checks an exported seed sheet against `data.json`.
- `UI-SPEC.md`, `palette.json`, `UNSLOP_REVIEW.md`: design record.

Run from this folder: `npm ci`, `npm run build` (writes `dist/`), `npm run check`, `npm run preview` (binds 127.0.0.1). `SITE_BASE` sets the base path (default `./`).
