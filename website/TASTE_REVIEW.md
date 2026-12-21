# Taste review: What Prompts Don't Say, reproduced

GATE: OPEN 2 (rounds used up), the last line of `taste.sh gate dist/index.html` at 22:10Z on 14 Dec (UTC), round 3 of 3 of the fix round 1 build (armed with `gate.mjs --start dist/index.html --root dist --kind tech --category "What Prompts Don't Say reproduction study" --primary "Inspect a requirement" --new`; logs in private/scratch/browser-logs/r1/). No waivers. The earlier build's record (OPEN 3, 14 Dec) is kept below.

## Fix round 1 (15 Dec): rebuild from claims.json

What changed on the page: the copy follows the panel rulings (label-exchange reference in place of "noise floor" and "noise-only rate"; no "sampling alone", "accounts for" or tie wording; both readings of the sealed decision rule); the statement moment now carries the AMENDMENT-1 family contrast (C18, C19) after the pooled agreement; a new Tasks section reports commit messages and trip plans apart from product descriptions (C20, C22, C24); the reference chart gains the independent-Bernoulli row (C23) and the family chart the Llama minus gpt-4o row; the paper section and the first screen carry the requirement-cluster interval on the paper's own comparison (C21); the footer's evidence line adds the amendment's second implementation and rerun (C25, C26). data.json gains an amendment block projected only after results/run-amend1-second-validation.json passed, and build/check_projection.py compares it field by field with amend1.json (PASS, 7,200 cells, 26 claims).

Rounds (each in one prt heavy browser slot, PRT_HEAVY_GB=2, PRT_LANE=browser):

- First look (`taste.sh check`, not a round): 7 FAIL at 1440, all one cause. The reference section ran 1019px (1.13 screens), so every later section started 119px off the screen grid. Fix: the sweep table cells no longer wrap from 640px up, its headers are shorter ("Threshold", "Reference gap", "Over raw gap", "Excess, 95% interval", with "in points" in its heading), and the 20-point note moved into the text column. Also fixed: ui-fit on the sweep table at 1024, the proximity of the note to the table, a meta description of 183 characters (now 145).
- Quick looks 1 to 4 (`gate.mjs --quick` and `check.mjs` at 1440 and 390, not rounds): the sweep table overflowed at 390 (nowrap now only from 640px); the reference section ran 2.03 phone screens (one sentence shortened); taking the two-screen phone height off paper and families let the next section peek into their frames (neighbour), so it was restored; the hero to paper gap at 390 was 70% under the median, fixed with 96px under the hero and 24px under its panel on phones.
- Round 1: `GATE: FAIL 3 (round 1 of 3)` (section-gaps top/paper at 390, then the two items below). Round 2: `GATE: FAIL 2 (round 2 of 3)`. Round 3 after the last change (the sweep h3 now takes the shared h3 size, clearing a heading-scale warning): `GATE: OPEN 2 (rounds used up)`.

Open items, both at 390 only, both research-site conflicts, neither waived:

1. hero-fold (the hero runs 1.75 phone screens). The hero's picture is one released cell with its two 100-example verdict strips and figures; that evidence is what the first screen proves, and at 390 it stacks under the question and the paper's count. Cutting it to one screen would leave the first screen without real data, which GUIDE section 2 (tech: the client's own subject at true size) and the study's provenance rule both need.
2. screen-height on the inspector (5.09 phone screens). The working application lists all 20 prompts of the selected requirement in two groups (unsaid and stated), the detail panel with 200 verdicts, the six-update comparison table and the export. Each part is needed to select, inspect, compare and export a case sheet that the bundled checker accepts; at 390 they stack.

Also left as warnings (not blocking): the statement heading is 37 words (it is the one-sentence result with its interval); copy-length runs above 80 words a screen because every number carries its denominator and interval; the footer sign-off line is the required disclosure; the nav link "Families" is shorter than its section heading.


Kind: tech. Category: What Prompts Don't Say reproduction study. Primary action: Inspect a requirement.

## Rules taken from GUIDE.md and its five references

- Copy (copy.md, copy-voice.md): the h1 names the category in 8 words ("Prompt requirements that break after model updates"); the first screen holds hard facts with denominators (214 of 3,600 against 109 of 3,600); every heading carries a noun and names its own setting; buttons are a verb and an object (Inspect a requirement, Read the method, Download the case sheet, Step through thresholds); nothing invented: every number on the page is a claims.json display value or projected from the validated run. Voice card: technical-dry; "we" for our work, "the paper" for Yang et al.; no virtue words, no puns, no questions as headings.
- One system (system.md): one wrap, one radius (8px), one primary and one secondary button style plus a quiet style for the theme toggle and Pause, one link look, one hairline, one focus ring, two families, labels in sentence case at 13px and 500.
- Equal edges (layout-v4.md section 4): every block starts on the wrap's left line; splits are text left and evidence right on every section, never mirrored; tables scroll inside named regions so the page never scrolls sideways.
- Hero (layout-v4.md section 3): a split with the h1 at the top left, two actions, and the saved cell as the picture; it enters once on load (`data-enter`, 320ms fade and 8px rise), and the h1 is static text.
- Real UI on every screen: the hero holds a real released cell with its 100-example verdict strips; the paper section holds the two 3,600-cell fields; the noise and family sections hold interval charts from the run; the inspector is the working tool.
- A dealt moment: the threshold playback (user-started, four steps, pausable, stops on a hidden tab, hidden under reduced motion), and the exchange button that relabels one cell's verdicts in front of the reader.
- Quiet micro-interactions (motion.md via GUIDE rule 5): nav links draw their underline, buttons step 1px on hover and press to 0.98, prompt rows tint on hover; all hover rules are gated to fine pointers.
- Head (system.md): title, description, og tags with a 1200 by 630 share card drawn from the data, theme-color, an SVG favicon from the brand mark, the canonical link left as a comment until the address exists.

## Round 1 findings and what changed

The round 1 gate listed 50 FAIL rows. Fixed in the source after it (not yet re-checked in a browser):

- text-contrast: body grey raised to 7:1 (light #55504a on paper and card, panel and dark #bab3ac); palette.json and `prt contrast` updated, all pairs ok.
- forms: the inspector controls were a `<form>` with no action; now a labelled group.
- button-styles: the theme toggle and Pause use the secondary style; the exchange button in the ink panel uses the primary style, so the page has one primary and one secondary look (plus the secondary drawn in panel ink inside the panel).
- heading-scale, one-heading, copy-headings (one of five): the hero panel title "One released cell" is no longer an h2.
- split-pair, edge-left: every split (hero, paper, noise, families, inspector) now sits on one 12-column grid with a 24px gap, right column from column 7 (x 732 at 1440).
- edge-left on the playback status: it moved under the buttons, on the column line.
- off-grid: prompt rows lost their 16px inner padding; the hover and selection tint is drawn 12px outside the row, so the row text sits on the column line.
- bleed-one-side at 390: tables fit the phone at default text (min-width 21rem) and still scroll inside their region at 250%.
- hero-enter: the head line that sets html.m-enter is in place, and the 320ms entrance now runs only under it.
- hero-fill, hero-screen, fold-cut at 1440: the hero is one screen under the nav from 1024px up, its content centred.
- credit-wall: the footer credit is one short line; full credits stay in the sources disclosure.
- container-edges: the sections now sit directly in main (the extra #app wrapper is gone; main carries the id), the footer is footer.closing, the disclosures run the full wrap with their text held at 72ch.
- text-only and cta on the closing section: the disclosures carry a 24px Lucide chevron, and the section ends with an Inspect a requirement link.
- no-visual: the evidence panels (saved cell, regression fields, both interval charts, the threshold table, the detail panel) are marked as UI fragments with data-ui; each is a working view of the released data.
- verify and QA findings fixed in the same pass: prompt-row buttons no longer carry an aria-label that differs from their text (hidden text inside the button instead), the quiet field squares on the ink panel are #736c65 (3.13:1, was 2.38:1), `[hidden]` now beats `.btn` display so the playback button is hidden under reduced motion, nav actions and buttons wrap at 250% text on a phone.
- A projection fault seen in the screenshots: the regression fields printed 213 and 108 because the changes were rounded to 6 decimals and the two float ties at -0.2 rounded onto the line. Those two cells now keep full precision, and build/check_projection.py fails if the drawn counts differ from run-1 (now 214 and 109; PASS).

## Items kept open after round 2 (superseded by round 3 below)


1. One section per screen, every section exactly one or two screens tall (house rule 3): the sections hold disclosures (methods, limits, evidence, sources) that the package standard requires and that open in place, and an inspector whose height depends on the requirement chosen. Fixed heights would cut opened content.
2. No caption or description under any visual (house rule 1): each chart carries its axis label, unit and a key line, and the fields carry the line that explains rows and columns; a research figure without its units and key cannot be read or checked.
3. The stat strip WARN from copy-lint (the threshold table): the table is the threshold sweep from claims.json (C10), with its units in the header; it is evidence, not decoration.
4. The footer sign-off WARN from copy-lint ("Built by Harsh Kashyap with Claude Code assistance."): the package standard requires this line and the non-affiliation line word for word.
5. Photographs where they fit (house rule 6) and real full-colour tool icons (house rule 7): the study has no photographs and names no third-party tools; showing stock photographs or logos would invent material.
6. A shader effect or scene on tech pages (house rule 8): the one rich element is the data field itself; an effect would compete with the evidence and add weight to a page whose job is reading numbers.
7. Fixed header (system.md, Nav): the header is sticky, not fixed, so the skip link and the 200% and 250% text layouts never hide content under it.

8. A dealt moment (moment-none): `moments.mjs pick --page tech` dealt "line-carries-colour", which keeps every heading, paragraph and picture of a section hidden until a scrolling line has passed it. On a page whose job is reading and checking numbers, content hidden behind scroll position fails print, export screenshots and reduced-motion readers; the page's moments are the user-started threshold playback and the verdict exchange.
9. The hero as exactly one screen on a phone (hero-screen, hero-fold at 390): the first screen must hold the question, the paper's two counts and the saved cell's evidence; on a 390px screen that is about two screens, and cutting the evidence would leave the claim unshown.
10. Headings that name a section noun (copy-headings, the four left): "The paper's count, rebuilt from released outputs", "Requirement inspector", "This requirement over all six updates" and "Checks, limits and sources" each name the setting their claims sit in, which the package standard requires; renaming them to product nouns would break that.

## copy-lint (run directly; it opens no browser)

On the fixed build: `node ~/.claude/skills/ui/site/taste/scripts/copy-lint.mjs dist/index.html --kind tech`: 0 FAIL, 1 WARN (copy-footer-signoff, kept, item 4 above), 1,241 words.

## Round 2 (09:10Z to 09:33Z on the fixed build)

Down from 50 FAIL to 24. Open rows and their reading:

- section-height, screen-short, screen-height, one-section, neighbour, section-air, section-tile (16 rows), container-edges on section#noise (the threshold sweep is a second block in the noise section) and one-heading on section#noise: item 1 above. Sections hold the required disclosures, the threshold table under the noise result it qualifies and an inspector whose height depends on the requirement chosen.
- moment-none: item 8.
- hero-fold at 390: item 9.
- copy-headings on h2#paper-h: item 10.
- no-visual on section#inspect: the detail panel is a working view but covers less than 25% of a section that is mostly the 20 prompt rows; the rows are the tool itself. Kept with item 1's reason.
- container-edges on the hero grid (the kit expects a .hero-text child) and on footer.closing's .wrap: naming conventions of the kit's starter; this page keeps the toolkit site starter's markup. Open, not waived.
- edge-right on the nav actions at 390: the theme button and the primary action wrap onto a second row on a phone; not fixed in this stage.

Next round (the last one the gate allows), one heavy slot for verify, taste check, taste gate and QA:

`cd <workspace>/toolkit && PRT_HEAVY_GB=3 python3 -m prt heavy -- /bin/bash ./private/scratch/browser-round.sh`

The status is GATE: FAIL, not OPEN: the edge-right and the two container-edges rows are not research-site reasons and need a fix or a written waiver first.

## Round 3 (14 Dec, restart after the 9 Dec interruption)

Before the round, four quick looks (`gate.mjs dist/index.html --quick` and `check.mjs --sizes 390x844,1440x900`, not rounds) drove these changes:

- One section per screen at 1440x900: every section and footer.closing has `min-height: calc(var(--h) * 100svh)` with `--h` 1 or 2, so each is exactly one or two screens when closed and an opened disclosure still grows its section instead of being cut. This answers round 2's item 1: the fixed-height conflict is gone.
- The header is fixed from 1024px (the layout check counts a screen as the viewport only under a fixed bar) and scrolls away below 1024px, so 200% and 250% text on a phone never sits under it. Item 7 is closed.
- The threshold sweep moved under the noise chart, so the noise section is one screen; the family split is its own screen with a count table in its panel (151, 52, 63, 57 of 1,800 and the pooled 214 and 109 of 3,600); the checks moved into footer.closing (heading, disclosures, closing action, then the legal lines: exactly two children).
- The dealt moment: `moments.mjs pick --page tech --count 1 --fits section,statement` dealt word-highlight. Unlike round 2's line-carries-colour it hides nothing (the statement rests at half ink, about 4:1, and is fully ink under reduced motion or without script), so it is mounted: a one-screen statement section between the paper and the noise sections, with the one-sentence result and its interval. The kit's four files are copied unchanged into public/assets/moments/ (MIT, credited in THIRD_PARTY_NOTICES.md). Item 8 is closed.
- The h1 now names the category ("Model-update drops in unsaid prompt requirements, reproduced"), the hero columns are top-aligned, the phone header no longer shows the primary button (which had wrapped the bar to two rows and caused edge-right), and a grid min-width fix stops the inspector side column and the family table from widening the page at 1024 and 320.

Round 3 result: `GATE: OPEN 3 (rounds used up)`, 0 FAIL at 1440, 3 at 390, no waivers. Each open item is a research-site need:

1. screen-height on section#inspect at 390 (4,296px, 5.1 screens): the inspector is the working application. It shows the 20 prompt rows of one requirement, the detail panel with both 100-square verdict strips, the six-update table and the case-sheet export. Stacked on a 390px screen that is about five screens; cutting rows would remove prompts from the evidence, and paging them would hide the comparison between stated and unsaid prompts that the section exists to show.
2. hero-fold at 390 (the hero ends at 1,548px, 1.83 screens): the hero holds the question, the paper's two counts and one released cell with its verdict strips. A trial that moved the cell out of the hero below 1024px left the hero without a visual (no-visual FAIL at 390) and split the claim from its evidence, so it was reverted.
3. section-gaps between section#families and section#inspect at 390 (482px of air): the family section is set to two phone screens so the inspector's heading does not show inside its frame (the neighbour finding of the quick look). Either the gap or the neighbour stays open on a phone; the gap keeps one section per frame.

Not gating, from the full `taste.sh check` (consistency at 1440, 1024, 820, 768 and 390): 0 FAIL at 1440, 1 at 1024 (ui-fit: the sweep table scrolls inside its region at 1024), 15 at 820 and 13 at 768. The tablet rows are the same one-section-per-screen rule at portrait widths, where the min-height sections grow past their screens; the gate checks 1440 and 390 only. WARNs kept: copy-footer-signoff (the required sign-off line), copy-buttons ("Inspect a requirement" and "Step through thresholds" are a verb and an object; the checker's verb list does not include them), heading-scale on the compare h3, nav-labels and nav-current, scroll-reveal on the statement (it is the dealt moment), section-gaps WARNs at 1440.

## Final build (after round 3)

Three fixes followed the round, none of them layout: the statement became the section's h2 (the moment's script set aria-label on a paragraph, an axe aria-prohibited-attr finding in verify and QA), the statement is capped at 9vw and the field headings stack at 250% text (QA's phone 250% overflow), and the phone header is static, so enlarged text never covers the hero. Table headers stopped hyphenating from 640px.

The gate closed the build at round 3, so `taste.sh gate dist/index.html` now prints `GATE: OFF (no build active)`. The gate's checkers on the final build: consistency --quick 1440 and 390, 0 FAIL at 1440 and 1 at 390 (section-gaps, item 3); check.mjs 1440x900 and 390x844, no findings at 1440 and 2 at 390 (items 1 and 2). No waivers. A new build (`gate.mjs --start --new`) was not started: that would reset the rounds rather than finish them.
