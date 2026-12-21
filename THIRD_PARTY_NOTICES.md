# Third-party notices

## Data shown on the website

- Judged outputs of Yang, Shi, Ma, Liu, Kästner and Wu, "What Prompts Don't Say" (figshare item 29067656), licensed CC BY 4.0. The site repackages only the per-example verdict booleans (applicable, met) and the requirement wording, in `website/public/verdicts-*.json`, built by `website/build/extract_verdicts.py`. No model output text or judge reasoning is copied. Attribution appears in the page footer and in the sources disclosure.

## Fonts bundled with the website

- Big Shoulders Display, by Patric King, SIL Open Font License 1.1, through the npm package `@fontsource-variable/big-shoulders-display` 5.3.1. Licence verdict checked with the /ui `fonts.py google "Big Shoulders Display" --info` on 9 Dec 2026 (METADATA licence: OFL).
- Public Sans, by USWDS, Dan Williams, Pablo Impallari and Rodrigo Fuenzalida, SIL Open Font License 1.1, through `@fontsource-variable/public-sans` 5.3.1. Licence checked the same way (OFL).

The OFL text ships inside each npm package (`LICENSE`).

## Icons

- Lucide icons `download`, `rotate-ccw` and `shuffle` (lucide-static 1.68.0, ISC licence), inlined as SVG in `website/index.html` and `website/src/main.ts`.

## Code shipped with the website

- The word-highlight moment from tasteskill 2.5.1 (Copyright (c) 2026 Leonxlnx, MIT licence): `website/public/assets/moments/moments.js`, `website/public/assets/moments/lib.js`, `website/public/assets/moments/word-highlight/moment.js` and `website/public/assets/moments/word-highlight/moment.css`, copied unchanged from the /ui vendored kit (upstream github.com/leonxlnx/taste-skill), with the licence text beside them in `LICENSE.txt`. Listed in deployment/THIRD_PARTY_FILES.txt.

## Build and test tools (not shipped in the built site)

- Vite and TypeScript (MIT, Apache-2.0) as listed in `website/package-lock.json`.
- The /ui skill's taste kit (tasteskill 2.5.1, MIT) and `verify.mjs` were run as checkers.
- The unslop review used the token and sign references by Damir Sokolovsky, licensed CC BY 4.0, as a checklist (`website/UNSLOP_REVIEW.md`); no text from them is reproduced on the site.
