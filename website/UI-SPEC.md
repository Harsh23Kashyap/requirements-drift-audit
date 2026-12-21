# UI design contract: What Prompts Don't Say, a reproduction study

## Audience and job

Reader: Christian Kästner and his co-authors, then any engineer who ships prompts against models that get updated. They know the paper. The page has one job: show, in one screen, the paper's count of regressing requirements, that we rebuilt it exactly from the released outputs, and, in the study half, how the count compares with a label-exchange reference and how the excess splits between the Llama and gpt-4o updates; then let the reader open any requirement and check a cell for themselves.

Main action: "Inspect a requirement" (verb and object). Second action: "Read the method".

## Token plan (pass 1)

Colour, six named values:

| Name | Hex | Role |
|---|---|---|
| Paper | #fcfaf8 | light ground (neutral-50, warm) |
| Ink | #24201b | text, rules, button borders, the dark instrument panel |
| Night | #17130f | dark-theme ground (warm charcoal, never #000) |
| Drop rose | #f2afc8 | the accent: a cell that dropped more than 20 points, the primary button, the selected segment |
| Rose ink | #933f64 | links and rose used as text on paper (6.43:1) |
| Sage | #3f6d49 light, #8ab893 dark | the specified-requirement series in charts |

Muted text: #605a53 on paper (6.54:1), #aaa39d on night (7.42:1). Hairline: #e9e5e1 light, #332e29 dark.

Type, two families, self-hosted through @fontsource (OFL 1.1):

- Big Shoulders Display (variable, used at 500 and 600): headings and the large figures. A condensed signage face, so counts such as 214 of 3,600 read like a tally.
- Public Sans (variable, 400 and 500): body text, labels, controls, tables (tabular figures).

Three weights in all (400, 500, 600). Scale 1.25 from 16px: 13, 14, 16, 20, 25, 32, 40, 50, 64. Body line height 1.6, headings 1.1. Measure 66ch for prose.

Spacing: 8, 16, 24, 32, 48, 64, 96 only.

Layout concept: a left-aligned study page on one 12-column wrap (max 1200px), text always on the left line, the evidence object on the right; each section states one result under a heading that names its own setting.

```
+--------------------------------------------------------------+  fixed bar from 1024px
| mark  name             Paper  Reference  Families  Tasks     |
+--------------------------------------------------------------+
| h1 Model-update drops in unsaid  | saved cell (dark panel)   |  screen 1
|    prompt requirements,          |  requirement text         |
|    reproduced                    |  older  ||||||||||||      |
| question + paper finding         |  newer  ||||||||||||      |
| exact rebuild + cluster interval |  -1.00  reference 49.9%   |
+--------------------------------------------------------------+
| The paper's count, rebuilt       | two 60x60 cell fields     |  screen 2
+--------------------------------------------------------------+
| A label-exchange reference       | interval chart (3 rows);  |  screen 3
| (method, both decision readings) | threshold sweep, playback |
+--------------------------------------------------------------+
| label; one statement that lights word by word (dealt moment) |  screen 4
+--------------------------------------------------------------+
| Llama and gpt-4o, apart and      | chart: two families and   |  screen 5
| compared (post hoc contrast)     | their difference; counts  |
+--------------------------------------------------------------+
| Tasks after the seal beside the  | chart: raw gap and family |  screen 6
| development task (descriptive)   | contrast per task group   |
+--------------------------------------------------------------+
| Inspector: selects; 20 prompt    | detail panel; six-update  |  screens 7 and 8
| rows in two lists                | table; case-sheet export  |
+--------------------------------------------------------------+
| Checks, limits and sources (disclosures); closing action;    |  footer
| sign-off and non-affiliation lines                           |
+--------------------------------------------------------------+
```

Fix round 1 revision (15 Dec): the page is rebuilt from claims.json after the review panel. Tokens, type, the signature fields and the dealt moment are unchanged. The label-exchange section moves ahead of the statement, so the excess is defined before it is split; the statement now carries the AMENDMENT-1 family contrast (5.31 points, 95% interval 0.85 to 10.87), framed as a refinement of the pooled claim with the pooled agreement stated first; a new Tasks section reports the held-out and development tasks apart, as descriptive blocks. The first screen still leads with the question and the paper's own count (LOCAL_STATUS.json sensitive_finding). The words "noise floor", "noise-only" and "sampling alone" are gone from the page, and the case sheet field is now label_exchange_rate.

Round 3 revision (14 Dec): every section is one or two screens at 1440x900 (min-height, so an opened disclosure still grows its section), the header is fixed over the top of each screen from 1024px and scrolls away below it, the threshold sweep moved under the noise chart, the checks moved into the closing footer, and the dealt moment (word-highlight, `moments.mjs pick --page tech --fits section,statement`) carries the one-sentence result between the paper and the noise sections. On a phone the hero and the inspector stay taller than the house rule allows (TASTE_REVIEW.md).

Alignment: everything starts on the left line; numbers right-aligned in tables; no centred blocks.

Signature element, from the research object itself: the regression field. Each of the 3,600 cells of a type (60 requirements by 10 prompts by 6 updates) is one square in a 60 by 60 grid on the ink panel, one row per requirement; a cell whose pass rate fell more than 20 points is filled Drop rose. The two fields (unspecified, specified) sit side by side, so 214 against 109 is visible as density before it is read as a number.

## Critique against the defaults (pass 2)

- Cream ground, serif display, terracotta accent (AI look 1): the ground is a cooler warm-grey paper, the display face is a condensed sans and the accent is a rose, not terracotta. Kept.
- Near-black with one acid accent (look 2): the dark panel is warm ink with a pastel rose, and it carries data, not decoration. The dark theme is the same tokens, not a "tech" default. Kept, with care: the panel must never become a black hero.
- Broadsheet hairlines and zero radius (look 3): first plan used rules between every section. Revised: sections are parted by space and one ground change (the inspector sits on a raised card ground), radius 8 on panels and controls.
- SaaS card kit (look 4): first plan had three stat cards in the hero. Revised: one sentence carries the finding with its denominators; the only box in the hero is the saved cell, which is real evidence. No identical card rows anywhere; results are a chart, a table and the fields.
- Template chrome (look 5): no eyebrows, no middle-dot meta, no mono labels, no arrow glyph on every link. Section headings name their setting in sentence case.
- Purple or neon: none. Rose hue is 355 in OKLCH, outside the 270 to 330 band.
- Default font: Inter, Roboto, Space Grotesk avoided; Big Shoulders is used for headings and figures only, never for body.
- First accent ideas (rust, teal, oxblood) all fell under CIEDE2000 15 from earlier sites in the registry window; the rose is about 20 away and also fits the subject: the mark a reviewer leaves on a failed check.

## Spacing scale

| Token | Value | Usage |
|---|---|---|
| s1 | 8px | icon gaps, chip padding |
| s2 | 16px | paragraph spacing, control padding |
| s3 | 24px | card padding, grid gap |
| s4 | 32px | between blocks |
| s5 | 48px | heading to content, section padding on phones |
| s6 | 64px | hero bottom padding |
| s7 | 96px | section padding on desktop |

Exceptions: 1px hairlines, 2px focus ring, 44px minimum control height.

## Typography

| Role | Size | Weight | Line height |
|---|---|---|---|
| Body | 16px (18px lead) | 400 | 1.6 |
| Label | 13px, sentence case | 500 | 1.3 |
| Small and table | 14px | 400 | 1.5 |
| H3 | 25px | 500 (display) | 1.15 |
| H2 | 40px | 600 (display) | 1.1 |
| H1 | 64px desktop, 40px phone | 600 (display) | 1.05 |
| Figure | 50px | 600 (display) | 1 |

## Colour (60/30/10)

| Role | Value | Usage |
|---|---|---|
| Dominant | #fcfaf8 | page ground |
| Secondary | #f6f3f0 card, #24201b ink panel | inspector card, the fields and the saved cell |
| Accent | #f2afc8 | regressed cells, primary button, selected segment, the 20-point line marker |
| Destructive | none | the page has no destructive action |
| On-accent | #17130f on #f2afc8, 10.33:1 | button label |
| Muted fg | #605a53, 6.54:1 | labels and meta |
| Border | #d8d3ce inputs on #fcfaf8 with ink label | select boxes carry a 1px ink border at 3:1 or more |
| Ring | #24201b light, #f2afc8 dark | 2px focus outline, 3:1 or more on its ground |

Accent reserved for: regressed cells, the primary button, the active segment and the selected prompt row. Never for body text on paper (Rose ink #933f64 there).

## Copywriting contract

| Element | Copy |
|---|---|
| Primary action | Inspect a requirement |
| Secondary action | Read the method |
| Export | Download the case sheet |
| Loading | Loading the released verdicts |
| Error | The saved results could not be loaded. Check the connection and press Retry; nothing on this page needs an account. |
| Empty (inspector, no applicable example) | No example of this prompt was judged applicable, so the paper scores this cell as a pass rate of 1. |
| Destructive confirmation | n/a |

Voice: technical-dry. Plain sentences of 8 to 20 words, the numbers with their denominators, "we" for our work, "the paper" for Yang et al. No virtue words, no puns, no questions as headings.

## UI states

| Surface | Loading | Empty | Error | Success | Disabled |
|---|---|---|---|---|---|
| Whole page data | status line with aria-busy, skeleton panel | n/a | explained error and Retry | data-ready on #app | n/a |
| Task verdict file | "Loading verdicts for this task" in the inspector status | n/a | inline message and Retry for that file | strips drawn | selects stay usable |
| Prompt row with no applicable example | n/a | the empty sentence above | n/a | n/a | n/a |
| Threshold playback | n/a | n/a | n/a | "Stopped at 5 points" | Play hidden under reduced motion; all four rows shown |
| Export | n/a | n/a | download failure leaves the button enabled with a status line | status line names the file | n/a |

## Motion

The hero enters once on load (220 ms opacity and 8px rise, skipped under reduced motion). Hover: links draw their underline, buttons step 1px and press on click, prompt rows tint. One user-started playback walks the four drop thresholds (20, 15, 10, 5 points), 1.2 s a step, pausable, stops on a hidden tab, never runs under reduced motion. Nothing moves on scroll.

## References and the decision each informed

From public pages known before this build; none was fetched or copied on 9 Dec 2026.

1. The paper's own Figure 3 (Yang et al., arXiv 2505.13360): kept its 20-point threshold and its split into specified and unspecified as the page's two series.
2. Distill.pub explainers: a result is shown next to a control the reader can operate; informed the inspector sitting on the same page as the claim.
3. Our World in Data chart pages: every chart carries its unit and source line; informed the provenance line under each chart.
4. Datawrapper waffle charts: one mark per counted unit; informed the 60 by 60 regression field.
5. The USWDS (the source of Public Sans): plain labels and 44px targets for form controls; informed the select and button sizes.
