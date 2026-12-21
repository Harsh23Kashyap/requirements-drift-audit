# Unslop review: What Prompts Don't Say, reproduced

Method: the unslop guide by Damir Sokolovsky (CC BY 4.0), its signs and tokens references, then the /ui slop_check rubric (T1 to T18) and the judgement rows of core/self-check.md.

## Direction

- Product: a study page that rebuilds one count from a published paper (requirements that drop more than 20 points after a model update), sets it against sampling noise, and lets a reader inspect any released cell.
- Character: exact, tallying, a little dry.
- World: a reviewer's verdict sheet: rows of pass and fail marks, a red-pencil line at the threshold, warm paper and an ink panel.
- Moments: the two 3,600-cell regression fields (one square per cell, drops filled rose) and the saved cell's two 100-square verdict strips.
- Signature: the rose square for "dropped past the line", used for regressed cells, the drop value, the threshold line and the brand mark's two filled squares, and nowhere else.

## Audit before the passes (code and markup)

The page was written to the UI-SPEC, so the audit found few signs: hover rules not gated to fine pointers (fixed), a mixed set of easing curves (fixed), font sizes in px that would not grow with the reader's text size (fixed), a compare table allowed to squeeze instead of scroll (fixed). No gradients on surfaces, no glows, no emoji, no tracked capitals, no pill badges, no hype words.

## The nine passes

1. Spacing: every margin, padding and gap is 8, 16, 24, 32, 48, 64 or 96; rows in the inspector share one height (44px minimum) and one padding; the heading-to-content gap is 16px inside a block and section padding is 64 or 96.
2. Colour: one warm neutral ramp (paper #fcfaf8, card #f6f3f0, ink #24201b, night #17130f), three text roles (ink, muted #605a53 or #aaa39d, rose ink for links), one accent (rose #f2afc8) reserved for drops, the primary button and selection. Hairlines are #e9e5e1 or #332e29. All declared pairs pass in palette.json (text 4.5:1, UI 3:1, both themes).
3. Icons: Lucide only (download, rotate-ccw, shuffle), 18px, stroke 2, currentColor, 8px gap to the label. No decorative icons before headings.
4. Copy: headings name their setting ("Sampling noise under the 20-point count", "Llama and gpt-4o updates, measured apart"); buttons are a verb and an object; no exclamation marks, no trailing periods on labels or buttons; every number is a claim display value; the humanizer pass changed five sentences and factcheck.py reported all facts preserved.
5. Type: Big Shoulders Display for headings and figures, Public Sans for text; weights 400, 500, 600; sentence case; tabular figures in tables and figures; no italic for emphasis; letter spacing only on display sizes. Sizes in rem so 200% and 250% text scale the copy.
6. Layout: an asymmetric split hero (text on seven columns, the saved cell on five), splits text left and evidence right on every section, one 1200px wrap, left-aligned throughout. The section order is the paper, the noise control, the family split, the inspector, the checks.
7. Details: radius 8 on controls and panels; the selected prompt row is a surface step with a 1px ink border; charts sit on a muted grid with labelled axes; the threshold table carries its units in the header.
8. Visuals: no decorative filler. The two visuals are data: the regression fields and the verdict strips, both drawn from the released verdicts, plus two interval charts.
9. Motion: one easing curve, cubic-bezier(0.22, 1, 0.36, 1); one entrance on load (320ms fade and 8px rise, text then evidence 60ms later); button press scale 0.98; skeleton pulse runs 3 times at most and never under reduced motion; the threshold playback is user-started, finite, pausable and stops on a hidden tab.

## Slop check on the rendered screens (T1 to T18)

Round 1 of 3, scored from the round 1 render (07:11Z build of 06:48Z): .site-verify/contact-sheet.jpg, the desktop-light fold and the paper, noise, inspector and checks section shots, the desktop-dark families shot, the mobile-light fold and inspector shots. Concept: a reviewer's verdict sheet, rows of pass and fail marks with a red-pencil line at the threshold.

First glance: the h1 reads first, then the ink panel with the one released cell; it reads as a study tool, not a template.

| ID | Score | Evidence (screen, region, what) | Fix |
|---|---|---|---|
| T1 | 9 | every screen: the regression fields and verdict strips are the study's own data | none |
| T2 | 9 | warm paper #fcfaf8, ink #24201b, one rose; no purple, no cream with terracotta | none |
| T3 | 10 | flat surfaces, no gradients or glows | none |
| T4 | 8 | rose on the primary buttons, drops, the selection and the hero change figure; sage only for specified marks | keep rose off any new element |
| T5 | 9 | desktop fold: h1, then the panel; one focal point per section | none |
| T6 | 8 | five ink panels of one style, each a different figure; the prompt list is hairline rows, not cards | none |
| T7 | 8 | split hero, text left and evidence right, a common skeleton carried by real evidence | none |
| T8 | 7 | inspector: row text 17px off the column line; the playback status sat off the line beside the buttons; split columns on two different lines (744 and 840) | rows to padding 0, status under the buttons, all splits on the 12-column line at column 7 |
| T9 | 7 | desktop and mobile body text hyphenated ("nev-er", "un-specified", "check_ex-port.py") | hyphens off from 640px up and on code |
| T10 | 10 | Lucide only (download, rotate-ccw, shuffle) at one size and stroke | none |
| T11 | 9 | one 8px radius on controls, panels and the selected row | none |
| T12 | 6 | paper section: the fields printed 213 and 108 under a paragraph that says 214 and 109; inspector detail heading read "leaves unsaid this requirement" | keep the two tie cells at full precision so the fields count 214 and 109, and check it in check_projection.py; reword to "leaves this requirement unsaid" |
| T13 | 9 | controls 44px tall; at 250% text a phone scrolled sideways (QA) | let nav actions and buttons wrap |
| T14 | 10 | no illustration | none |
| T15 | 9 | every chart answers one question, axis labels and units shown | none |
| T16 | 8 | screenshots show the loaded state; QA exercised loading, Retry, missing and corrupt data, storage denied | none |
| T17 | 9 | one 320ms entrance; playback user-started, finite, paused on a hidden tab | none |
| T18 | 8 | measured: body grey 6.2 to 6.5:1 on card and panel; quiet field squares 2.38:1 on the panel | body grey to 7:1, quiet squares #736c65 (3.13:1) |

Screen scores: desktop 6, mobile 6 (T12).
Worst 3: T12 (the 213 against 214 disagreement), T8 (off-line row text and split columns), T9 (hyphenation).
Verdict: ANOTHER PASS. All three fixes are in the source and the build; round 2 needs a new render, which did not run (see Final lines), so no PASS is claimed.

## Self-check judgement rows (from the code)

| Row | Result |
|---|---|
| Reading measure | prose capped at 66ch; disclosures at 72ch |
| Type floor | headings get section padding above and 16px below; display text at most 4rem; letter spacing never below -0.005em |
| Hover is a bonus | every hover rule sits inside (hover: hover) and (pointer: fine); nothing is reachable only by hover |
| Focus visible | 2px outline in ink on paper, rose on the ink panel and in dark mode |
| No broken SVGs | every svg has a viewBox; colours in SVG attributes are hex, theme colours go through CSS classes |
| UI states | loading (status line with aria-busy, skeletons), error with Retry (page data) and Retry this task (verdict file), empty (no applicable example sentence), success (case sheet status line names the file), disabled styling for buttons |
| Edge cases | long requirement text wraps in the select and the detail heading; tables scroll inside named regions; reduced motion hides the playback and shows all rows |
| Rendered, not just grepped | round 1 render read (verify shots, contact sheet); the fixed build is not yet rendered |

## Slop check round 2

Scored from the round 2 render of the fixed build (09:10Z): desktop-light fold and paper section shots. T12 rises to 9 (the fields now print 214 and 109, matching the text), T8 to 9 (all splits on one line at x 732, row text on the column line), T9 to 9 (no hyphen breaks on desktop), T18 to 9 (body grey at 7:1, quiet squares 3.13:1). One new instance: the panel title "One released cell" fell back to the text face after it stopped being an h2 (T9, 8); fixed in the build after the render, not yet re-rendered. Every tell is now 8 or more and no B tell is under 8 on the screens read, so the round 2 verdict is PASS for those screens; the mobile and dark section shots of round 2 were not re-scored in the time box.

## Passes revisited in round 3 (14 Dec)

The direction lines above still hold. The round 3 build changed layout and one moment, so passes 1, 6, 8 and 9 were walked again:

1. Spacing: section padding 96 above and 64 below from 1024px, 64 and 48 on a phone; panel padding 16 on a phone; gaps 16 inside the noise evidence column. All on the 8 to 96 scale.
6. Layout: each section one or two screens at 1440x900; the sweep table sits under the noise chart in the right column; the family panel carries a three-row count table; the checks and the legal lines share the closing footer.
8. Visuals: the new count table and the statement are both data; no decoration was added.
9. Motion: one dealt moment (word-highlight), scrubbed to scroll inside its own section, resting at half ink (readable) and full ink under reduced motion or without script; nothing else moves with the scroll.

## Slop check round 3 (final build)

Scored from the final-build renders: .site-verify fold and section shots (desktop-light fold, floor, noise, inspect; desktop-dark families and checks; mobile-light fold) and qa/screenshots phone-text-250 and tablet-text-200. Every tell re-scored.

| ID | Score | Evidence (screen, region, what) | Fix |
|---|---|---|---|
| T1 | 9 | every screen shows the study's data: saved cell, regression fields, interval charts, count table, prompt rows | none |
| T2 | 9 | warm paper, ink, one rose; dark theme is the same tokens | none |
| T3 | 10 | flat surfaces, no gradients or glows | none |
| T4 | 8 | rose on primary buttons, drops, the selected row and the statement's one strong phrase (rose ink on paper) | none |
| T5 | 9 | desktop fold: the h1 reads first, then the saved cell; the statement screen has one focal sentence | none |
| T6 | 8 | ink panels in one style; the prompt list is hairline rows; the new count table sits inside its panel, not as cards | none |
| T7 | 8 | split hero with the real cell; a statement screen breaks the run of splits | none |
| T8 | 9 | all splits on the column line at x 732; the sweep and chart share the right column edge | none |
| T9 | 9 | table headers no longer hyphenate on desktop (fixed this round: "expect-ed"); the statement is a heading, so it never hyphenates | none |
| T10 | 10 | Lucide only, one size and stroke | none |
| T11 | 9 | one 8px radius | none |
| T12 | 9 | every count agrees across text, fields, statement and table (214 and 109, 151 and 52, 63 and 57) | none |
| T13 | 9 | controls 44px; at 250% text the phone page no longer scrolls sideways (fixed this round: the field headings and the overlapping header) | none |
| T14 | 10 | no illustration | none |
| T15 | 9 | each chart answers one question, axis labels and units shown | none |
| T16 | 8 | QA exercised loading, Retry, missing and corrupt data, storage denied; screenshots show the loaded state | none |
| T17 | 9 | one entrance, one dealt scroll moment in its own section, user-started playback | none |
| T18 | 9 | axe clean in all six verify combos and all QA states; Lighthouse accessibility 100 | none |

Screen scores: desktop 8, mobile 8, dark 8. Every tell is 8 or more and no B tell is under 8. Verdict: PASS (round 3 of 3).

## Self-check rows touched in round 3

| Row | Result |
|---|---|
| Reading measure | prose 66ch, statement 26ch at display size |
| Type floor | statement capped at 9vw so long words fit a phone at 250% text |
| Hover is a bonus | unchanged; nothing new depends on hover |
| UI states | unchanged; QA reran loading, error with Retry, empty, success and disabled paths |
| Edge cases | 250% phone text and 200% tablet text read cleanly (QA shots); the header is static below 1024px so enlarged text never sits under it |

## Final lines (14 Dec, after the last fix, in the card's order)

- slop_scan.py on website/src and website/index.html: `0 signs (0 gating *)`.
- verify.mjs (18:19:49Z build): `[verify] PASS: 0 failures, 1 warnings` (the warning: sitemap.xml lists no URL, kept empty while the site is noindex, as DEPLOYMENT_HANDOFF.md says; SEO 66 for the same reason). Lighthouse 100/100/100 on mobile and desktop.
- taste.sh gate: `GATE: OPEN 3 (rounds used up)` on the round 3 build (18:02:46Z). After it the gate closed the build (build.done.json), so a rerun on the final build prints `GATE: OFF (no build active)`; the gate's own checkers were run on the final build instead: consistency --quick at 1440 and 390 gives 0 FAIL at 1440 and 1 at 390 (section-gaps), and check.mjs at 1440x900 and 390x844 gives no findings at 1440 and 2 at 390 (screen-height on the inspector, hero-fold). These are the same three open items, each explained in TASTE_REVIEW.md.
- toolkit QA: `QA PASS: 43 passed, 0 failed`.

## Fix round 1 (15 Dec): rebuild from claims.json

Read again for this round: unslop GUIDE.md, references/signs.md and references/tokens.md (Damir Sokolovsky, CC BY 4.0, credited in THIRD_PARTY_NOTICES.md), app/slop_check.md and core/self-check.md.

### Direction (five lines, product line revised)

- Product: a study page that rebuilds one count from a published paper (requirements that drop more than 20 points after a model update), sets it beside a label-exchange reference, splits the excess by model family and task group, and lets a reader inspect any released cell.
- Character: exact, tallying, a little dry.
- World: a reviewer's verdict sheet: rows of pass and fail marks, a red-pencil line at the threshold, warm paper and an ink panel.
- Moments: the two 3,600-cell regression fields and the saved cell's two 100-square verdict strips; the interval charts carry the study half.
- Signature: the rose square for "dropped past the line", and nowhere else outside the primary action, the selection and the statement's one figure.

Audit before the passes: light slop only (polish mode). The new copy had none of the signs in signs.md; the mechanical scan (`slop_scan.py src index.html`) gave 0 signs. What the audit found were rhythm and fit faults from the added content: the reference section over one screen, a table that wrapped and then overflowed, and a note touching the table above it.

### The nine passes, walked again on the changed parts

1. Spacing: the moved note and the new Tasks section use the existing steps (16 between paragraphs, 24 grid gap, 64 and 48 section padding on phones); the only new values are 96 under the phone hero and 24 under its panel, both on the scale.
2. Colour: no new colour. The new chart rows reuse ink, rose and the muted grid; the Tasks panel is the same ink panel.
3. Icons: none added.
4. Copy: "noise floor", "noise-only rate", "sampling alone", "accounts for" and the tie wording are gone; both decision readings are stated; every heading names its setting ("A label-exchange reference under the 20-point count", "Llama and gpt-4o updates, measured apart and compared", "Tasks examined after the seal, beside the development task"); one wording for the contrast ("Llama minus gpt-4o") in text and charts. Humanizer pass on the new copy: one sentence changed, `factcheck.py`: all facts preserved (before and after in private/scratch/site-r1/).
5. Type: the sweep h3 now takes the shared h3 size (one size per level); nothing else changed.
6. Layout: the reference section moved ahead of the statement so the excess is defined before it is split; Tasks is a new split section, text left and its chart right, like the others; every section is one screen at 1440x900.
7. Details: sweep table cells stay on one line from 640px; headers shortened so the table fits its column at 1024.
8. Visuals: two new chart rows and one new chart, all from data.json, no decoration.
9. Motion: unchanged; the dealt word-highlight moment now carries the family-split statement.

### Slop check, fix round 1 (T1 to T18)

Scored from the final-build renders (22:07Z): the verify contact sheet, desktop-light fold, reference, split, families and tasks shots, desktop-dark families, mobile-light fold and tasks, and QA's phone-text-250 and tablet-text-200. Concept: a reviewer's verdict sheet, rows of pass and fail marks with a red-pencil line at the threshold.

First glance: the h1 reads first, then the ink panel with one released cell; the study half reads as charts with their numbers beside them, not as a template.

| ID | Score | Evidence (screen, region, what) | Fix |
|---|---|---|---|
| T1 | 9 | every screen shows the study's data: saved cell, fields, three interval charts, count table, prompt rows | none |
| T2 | 9 | warm paper, ink, one rose; dark theme the same tokens | none |
| T3 | 10 | flat surfaces, no gradients or glows | none |
| T4 | 8 | rose on primary buttons, drops, chart points, the selected row and the statement's figure | none |
| T5 | 9 | desktop fold: h1, then the panel; the statement screen has one focal sentence | none |
| T6 | 8 | ink panels in one style, each a different figure; the new Tasks panel holds a chart, not cards | none |
| T7 | 8 | split hero with a real cell; the statement breaks the run of splits | none |
| T8 | 9 | every split on the column line at x 732; the moved note sits on the text column's line | none |
| T9 | 9 | one h3 size now; tabular figures in the sweep table; no hyphen breaks on desktop | none |
| T10 | 10 | Lucide only | none |
| T11 | 9 | one 8px radius | none |
| T12 | 9 | counts and intervals agree across text, charts, statement and table (214 and 109, 151 and 52, 63 and 57, 5.31 with 0.85 to 10.87) | none |
| T13 | 9 | controls 44px; at 250% text the phone page reads in one column with no sideways scroll | none |
| T14 | 10 | no illustration | none |
| T15 | 9 | each chart answers one question with labelled rows, axis and units; reference lines dashed at 0 or the margin | none |
| T16 | 8 | QA exercised loading, Retry, missing and corrupt data, storage denied, reduced motion; screenshots show the loaded state | none |
| T17 | 9 | one entrance, one dealt moment in its own section, user-started playback | none |
| T18 | 9 | axe clean in all verify combos and QA states; Lighthouse accessibility 100 | none |

Screen scores: desktop 8, mobile 8, dark 8. Every tell is 8 or more and no B tell is under 8. Verdict: PASS (round 1 of this build; no fix was needed after scoring).

### Self-check judgement rows (changed parts)

| Row | Result |
|---|---|
| Reading measure | prose 66ch; the moved note sits in the same measure |
| Type floor | heading margins unchanged; display text at most 4rem |
| Hover is a bonus | nothing new depends on hover |
| UI states | unchanged; QA reran loading, error with Retry, empty, success and disabled paths (43 of 43) |
| Edge cases | the sweep table scrolls inside its region at 390 and wraps there; 250% phone text and 200% tablet text read cleanly |

### Final lines (fix round 1, after the last fix, in the card's order)

- slop_scan.py on website/src and website/index.html: `0 signs (0 gating *)`.
- verify.mjs (22:07Z build): `[verify] PASS: 0 failures, 1 warnings` (the warning: sitemap.xml lists no URL, kept empty while the site is noindex; SEO 66 for the same reason). Lighthouse 100/100/100 on mobile and desktop.
- taste.sh gate: `GATE: OPEN 2 (rounds used up)` (the two phone-only items in TASTE_REVIEW.md, fix round 1).
- toolkit QA: `QA PASS: 43 passed, 0 failed`.
