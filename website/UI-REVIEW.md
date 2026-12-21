# UI Review

**Audited:** 14 Dec 2026, final build of the round 3 site stage; re-read on 15 Dec after the fix round 1 rebuild (scores unchanged, notes below)
**Baseline:** website/UI-SPEC.md (token plan, 1.25 type scale, 8 to 96 spacing)
**Screenshots:** captured: .site-verify fold and section shots (desktop light and dark, mobile light), qa/screenshots (phone 250% text, tablet 200% text, every QA step)

## Pillar Scores

| Pillar | Score | Key Finding |
|--------|-------|-------------|
| 1. Copywriting | 3/4 | Headings name their setting and buttons are a verb and an object; copy-lint 0 FAIL, 1 WARN (the required sign-off). The page runs about 160 words a screen against the kit's 80, because every result carries its denominator and interval. |
| 2. Visuals | 4/4 | Every screen holds the study's own data (saved cell with 200 verdicts, two 3,600-cell fields, two interval charts, the count table, 20 prompt rows); one focal point per screen; the only icons are Lucide SVGs with labels or aria-labels. |
| 3. Color | 4/4 | 16 hex values in site.css, main.ts and charts.ts, all from palette.json; rose is limited to drops, the primary button, the selected row and the statement's strong phrase; axe and Lighthouse contrast clean in light and dark. |
| 4. Typography | 3/4 | Two families, three weights (400, 500, 600). Two sizes sit off the declared 1.25 scale: 0.9375rem (15px, nav links and table text) and 1.125rem (18px, the hero fact and the phone lead). |
| 5. Spacing | 3/4 | Margins, paddings and gaps are 8, 16, 24, 32, 48, 64 and 96. Off-scale values are details, not layout: the 12px outset of the selected row's tint, the 10px underline position of nav links, the 3px link underline offset. |
| 6. Experience Design | 4/4 | Loading (status line and skeletons), error with Retry for the page and for each verdict file, an empty-cell sentence, disabled styling, a reduced-motion path, storage-denied and corrupt-preference paths; QA PASS, 43 of 43. |

**Overall: 21/24**

## Top 3 Priority Fixes

1. **The inspector stacks to about five phone screens** - a phone reader scrolls far between the controls and the detail panel - a phone-only layout that pins the detail above the rows would shorten it; not done because it changes the tool's reading order (TASTE_REVIEW.md item 1).
2. **Two type sizes off the scale** - small inconsistency between nav, table and hero fact - move 15px to 14 or 16 and 18px to 16 or 20 in a later pass.
3. **Words per screen above the kit's budget** - denser reading than a product page - acceptable for a study page whose numbers need their denominators; trimming more would drop intervals.

## Fix round 1 (15 Dec)

Re-read on the rebuilt page (shots in private/scratch/site-verify-r1/ and qa/screenshots). Copywriting stays 3: the label-exchange wording and both decision readings make the study half longer, about 117 words a screen. Visuals stays 4: the new Tasks chart and the family contrast row are data. Typography stays 3: the sweep h3 now shares the h3 size, the 15px and 18px sizes remain. Colour 4, spacing 3 and experience 4 are unchanged (QA 43 of 43). Overall 21/24, every pillar 3 or more. The two open phone items are in TASTE_REVIEW.md.
