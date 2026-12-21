# website

Vite and TypeScript site for this study. From this folder: `npm ci`, then `npm run build` (runs build/project_data.py and build/og_card.py, then vite; output in dist/), `npm run check` (recomputes all 7,200 cell changes from the verdict files and compares them with the sealed run), `npm run preview` (127.0.0.1 only).

- build/extract_verdicts.py packs the released verdicts into public/verdicts-<task>.json (needs the figshare zips in the shared cache; already run).
- tools/check_export.py rechecks a case sheet downloaded from the inspector.
- `SITE_BASE` sets the base path (default `./`), `SITE_URL` the public address for the share image and canonical link. Design notes: UI-SPEC.md, TASTE_REVIEW.md, UNSLOP_REVIEW.md, UI-REVIEW.md.
