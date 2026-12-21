# Findings

Paper: Yang (lead author), Shi, Ma, Liu, Kästner, Wu, "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts", Findings of ACL 2026, arXiv 2505.13360v3. Target: Sec. 3.3 and Figure 3, "5.9% requirements regress more than 20% over model updates when they are unspecified, an almost 2x increase compared to specified requirements."

Data: the authors' released judged outputs (figshare item 29067656, CC BY 4.0): 3 tasks, 6 models, 20 prompts and 100 examples per task, 20 requirements per task. One cell is a (requirement, prompt, model update) triple. There are 3,600 cells per type (specified, unspecified), from 60 requirements, 10 prompts per requirement and type, and 6 within-family updates. No model was called. The protocol was sealed before any commitpack or trip number was computed. AMENDMENT-1 is post hoc: it was written after the run-1 family values and a review panel's reading were known, and it was hash-sealed in results/freeze-amend1.json before it was computed. It uses no new model calls and no new label exchanges.

Terms. The label-exchange reference rate of a cell is the share of 10,000 example-by-example exchanges of the two versions' saved verdicts that give a drop below -0.2. It conditions on the outputs that were sampled and on how often the two versions disagree, so it is a reference point and not the rate a rerun of one model would give. The run files call it noise_unspecified, noise_specified and noise_gap. The excess difference is (observed share minus reference) for unspecified cells minus the same for specified cells.

## Primary result

Reproduction (released-output replay). Our own reimplementation of the paper's metric gives 214 of 3,600 unspecified cells (5.9444%, 0.059444) and 109 of 3,600 specified cells (3.0278%, 0.030278) with a drop of more than 20 points, a ratio of 1.963303. This matches the paper's notebook to 6 decimals.

Lead result: the family interaction (AMENDMENT-1, post hoc, actual local execution). The interaction I is the Llama excess difference minus the gpt-4o excess difference. The 60 requirements are resampled in pairs: a requirement carries its Llama and its gpt-4o cells together, 20 per task, 10,000 draws.

- I = 5.31 points, 95% requirement-cluster interval 0.85 to 10.87; 0.81% of draws are at or below 0.
- The same contrast against the independent-Bernoulli reference (below) is 5.31 points, 0.83 to 10.87.
- With no reference subtracted, the raw interaction D is 5.17 points, 0.67 to 10.78.
- Reading fixed before the run: the lower bound is above 0, so the attribution stands in a narrower form. The excess gap is larger in the three Llama updates than in the three gpt-4o updates (requirement-cluster interval, given the released outputs). Both references give the same reading.
- By task, each block with its own interval and descriptive only: on commitpack and trip, the 40 requirements not examined before the seal, I = 6.29 points, 0.57 to 13.82. On product, the development task, I = 3.35 points, -2.82 to 11.14, an interval that includes 0. The protocol reads an excess interval only when a block has at least 50 regressed cells per type, and every task-by-family block has at least one type under that floor (unspecified and specified regressed cells: Llama 71 and 16 on commitpack and trip, 80 and 36 on product; gpt-4o 14 and 32 on commitpack and trip, 49 and 25 on product). The pooled interaction uses the two family blocks, which are above it (151 and 52, 63 and 57).
- The second implementation's own 10,000-draw bootstrap on another resampling stream gives I = 5.31 points, 0.86 to 10.60 (commitpack and trip 6.29, 0.63 to 13.44; product 3.35, -2.94 to 10.87).

Sealed primary endpoint (actual local execution). For every cell we exchanged the two versions' verdicts example by example, 10,000 times (5 resampling streams of 2,000).

- Label-exchange reference rate: 0.4914% for unspecified cells and 0.0394% for specified cells.
- Reference gap G (unspecified minus specified): 0.4520 percentage points (0.004520 as a proportion), 95% requirement-cluster interval 0.0113 to 1.1362 points (4,000 draws as sealed, 60 requirements resampled within task).
- Margin M, fixed in the locally hash-sealed protocol: a tenth of the reported gap, 0.2917 points (0.0029166 as a proportion; the reported gap is 2.9167 points).
- Decision. The sealed protocol gives two decision texts, and we report both (AMENDMENT-1 A7). Its Primary endpoint text says H0 stands when the upper bound is at least M; the upper bound 1.1362 is above M, so under that text H0 stands. Its Analysis plan text calls an interval that straddles M inconclusive; under that text the result is inconclusive. H1, an upper bound below M, is not supported under either text.
- G is 15.5% of the reported 2.92-point gap, and its interval runs from 0.4% to 39% of it. Both are ratios of two measured quantities, and neither says what share of the gap sampling caused.
- Monte Carlo spread: G per resampling stream ranges from 0.4487 to 0.4554 points over 5 streams.
- Second implementation: from the exact permutation distribution it gets G = 0.4514 points, 95% interval 0.0139 to 1.1356 (10,000 draws, resampling stream 7700002). When it bootstraps the producer's Monte Carlo arrays instead (stream 7700001), its interval is 0.0112 to 1.1423. Both straddle M.
- Independent-Bernoulli reference (A3): each cell's two versions are treated as one model with the cell's pooled pass rate, and the chance of a drop below -0.2 is computed exactly from two binomials. This reference ignores the pairing of outputs and per-example difficulty. It gives a reference gap G_B of 0.41 points, 0.11 to 0.81, which also straddles M.

## Control beside it

The control is the same data with model labels exchanged, so the observed and reference comparisons share inputs, judge verdicts, applicability and cell sizes. The reassigned verdicts still come from both versions, so the update itself stays in the pooled outputs.

- The paper's raw comparison, now with a requirement-cluster interval (A4, 10,000 draws): raw gap 2.92 points, 95% interval 0.83 to 5.25; raw ratio 1.96, 1.22 to 4.93.
- Excess shares above the label-exchange reference: 5.45% unspecified vs 2.99% specified.
- Excess difference: 2.46 points, 95% interval 0.34 to 4.84 (run-1, 4,000 draws); 37 of 4,000 draws (0.925%) are at or below 0. The amendment's 10,000 draws on another stream give 0.38 to 4.85 for the same quantity.
- Excess ratio: 1.82, 95% interval 1.10 to 4.50.
- Against the Bernoulli reference, the excess difference is 2.51 points, 0.46 to 4.83.

Pooled over all six updates and all three tasks, unspecified requirements regress more often than specified ones against both references, so the direction of the paper's claim holds.

Task strata (A5, descriptive). Product supplies 68 of the 105-cell difference in regressed counts (129 vs 61 of 1,200 cells; commitpack and trip together give 85 vs 48 of 2,400). On commitpack and trip alone the raw gap is 1.54 points, 95% interval -0.46 to 3.96, the raw ratio 1.77, 0.77 to 6.62, and the excess difference 0.88 points, -1.12 to 3.39. On product the raw gap is 5.67 points, 1.08 to 10.92, and the excess difference 5.63 points, 1.11 to 10.86. On the two tasks not examined before the seal, the pooled gap points the same way, but 40 requirements do not resolve it.

## Secondary results

By model family (run-1, 4,000 draws, 1,800 cells per type in each family; secondary and not adjusted for multiplicity):

- Llama updates (3 to 3.1, 3.1 to 3.3, 3 to 3.3): 151 of 1,800 unspecified vs 52 of 1,800 specified cells regress (8.39% vs 2.89%). Excess difference 5.12 points, 95% interval 1.27 to 9.62; excess ratio 2.80, 1.41 to 7.11.
- gpt-4o updates (05-13 to 08-06, 05-13 to 11-20, 08-06 to 11-20): 63 of 1,800 vs 57 of 1,800 (3.50% vs 3.17%), raw ratio 1.11, 95% interval 0.58 to 3.82. Excess difference -0.19 points, 95% interval -2.57 to 1.96; excess ratio 0.94, 0.44 to 2.91; 55.1% of draws at or below 0.
- The gpt-4o block is indeterminate at 60 requirements. Its minimum detectable effect at 80% power is 3.23 points for the excess difference and 3.25 points for the raw gap (A6), both larger than the paper's pooled 2.92-point gap. Its raw-ratio interval contains the paper's 1.96. The sealed protocol's tie margin of plus or minus 2.9 points was written for the pooled excess difference and is as wide as the whole pooled gap, so we do not apply it to this block. We do not call the block a tie, and we do not say it shows no excess.
- gpt-4o by task (descriptive): the excess difference is -2.26 points, 95% interval -5.32 to -0.11, on commitpack and trip, where only 14 vs 32 of 1,200 cells regress (under the protocol's floor of 50 regressed cells per type). On product it is 3.95 points, 0.32 to 8.39. The pooled gpt-4o value near 0 combines blocks of opposite sign.

Relation to the paper. Sec. 3.3 says the effect "is true even for small hidden model updates" and illustrates it with per-requirement averages for one gpt-4o update (05-13 to 08-06). It prints no per-family share. Appendix C.2 (Table 4) reports ANOVA F-values with a Model factor (0.68 in the accuracy-delta column, not marked significant) and no per-family regression share either. Our result refines the pooled claim and does not contradict the paper's example. The excess gap is larger in the Llama updates than in the gpt-4o updates, and the gpt-4o share statistic by itself is too imprecise at 60 requirements to say whether that family shows the effect. The difference is one of setup: the paper pools the six updates and subtracts no reference. Appendix D reports the same direction on two further tasks (health-consulting and lesson-planning: 4.3% vs 2.3% of unspecified and specified requirements regress over model updates), with no interval. Those judged outputs are not in the three released zips, so we did not re-score them.

Threshold sweep (run-1; G divided by the raw gap, from point estimates):

| Drop threshold | G (points) | 95% interval | G / raw gap | Excess difference (points), 95% interval |
|---|---|---|---|---|
| -0.20 | 0.452 | 0.011 to 1.136 | 15.5% | 2.46, 0.34 to 4.84 |
| -0.15 | 0.585 | 0.072 to 1.265 | 15.8% | 3.11, 0.57 to 5.88 |
| -0.10 | 1.184 | 0.328 to 2.147 | 24.6% | 3.62, 0.83 to 6.70 |
| -0.05 | 3.135 | 0.905 to 5.494 | 52.5% | 2.84, 0.92 to 4.99 |

At a 5-point threshold G is about half the raw gap between types, while the excess difference stays above 0 at every threshold. For unspecified cells, the label-exchange reference rate is 8.3% of the observed rate at -0.20 (0.49% vs 5.94% of cells) and 65.3% of it at -0.05 (9.22% vs 14.11%).

Per-cell evidence (descriptive, uncorrected): 11.06% of unspecified cells and 6.69% of specified cells have a negative drop with a one-sided permutation p-value below 0.05.

## What failed

- The planned primary endpoint, the excess ratio, was dropped before the seal: on the product task alone its interval ran from 1.17 to 15.65. The reference gap G replaced it, and at 60 requirements it does not support H1.
- The first findings said the pooled gap "comes from the Llama updates" on the strength of two separate family intervals. That is not a test of their difference. AMENDMENT-1 supplies the test, and the claim is now stated in the narrower form above.
- The first findings called the label-exchange reference a sampling-noise floor and the gpt-4o block a tie. Both wordings are withdrawn (see Errata).
- Two earlier attempts at the sealed run and one at the rerun never started (they waited for a shared compute slot and were stopped, exit 143). Their logs are kept in results/.
- The validator's dry run caught one bug in the validator itself (a tie check that contradicted the protocol's float comparison). It was fixed before the validation record was written.
- The first validation of AMENDMENT-1 failed on two defects in the validator itself, not in the amendment outputs: it kept ratio draws with a zero or negative denominator, and it held ratio points to the 0.0002 tolerance meant for differences. The second record passed (results/run-amend1-second-validation.json); the first is kept unedited (results/validation-disposition.json).

## Limits

- The interaction is post hoc. It was chosen after the run-1 family points were seen, and its readings were fixed before it was computed, so it is a sealed check of a pattern we had already noticed and not a confirmatory test in the sense of the original protocol. The run-1 family points pooled all three tasks, so commitpack and trip are held out from the protocol's development inspection, not from the observation that prompted the interaction.
- Product, the task inspected before the seal, stays in the confirmatory cohort and carries most of the pooled gap. On commitpack and trip alone the pooled raw gap and excess difference both include 0; the interaction does not.
- Two cells have an exact drop of -1/5 that float arithmetic counts as below -0.2, one per type (product, Llama 3.1 to 3.3). The paper's notebook and our protocol both compare floats. An exact rational count gives 213 vs 108 of 3,600 (ratio 1.972); no conclusion changes. The Bernoulli reference uses the same float comparison; a strict rational version moves G_B from 0.4104 to 0.4097 points.
- The label-exchange reference conditions on the sampled outputs. It treats each example's verdicts as exchangeable between the two versions and measures how much a cell's score moves when those pooled verdicts are reassigned, not what a fresh generation would give. The Bernoulli reference drops the pairing but also ignores per-example difficulty, so it is wider than a same-model rerun would be when difficulty varies.
- The intervals cover resampling of requirements given the released outputs. They do not cover output-sampling uncertainty, or dependence through outputs shared across requirements and through model snapshots reused across the three updates in a family.
- The judge (gpt-4.1-mini executing o3-mini plans) ran at temperature 0, which lowers but does not remove run-to-run variation on a hosted model. We re-score its saved verdicts, so its variation and its errors are fixed in the data and not modeled. We take the paper's 95.6% human agreement on 1,095 judgments as given; errors that differ by type would pass through.
- Judge family. The paper's Limitations note that LLM validators "can exhibit preference biases toward models from the same family" and that this "does not affect our main results, which do not compare across model families". The interaction does compare families, and the judge comes from the same provider as gpt-4o. Each family's term is a newer-minus-older difference with the same judge on both sides, so a bias that is constant across a family's versions cancels. A bias that changes between gpt-4o snapshots, or that differs between specified and unspecified requirements, does not cancel, and this package does not measure it.
- The independent unit is the requirement (60, in 3 task strata of 20). Cells inside a requirement are correlated and are never treated as independent, which is why intervals are wide.
- The producer used 4,000 bootstrap draws for run-1 as sealed. The validator's 10,000-draw intervals for G agree (0.0139 to 1.1356 on exact rates, 0.0112 to 1.1423 on the producer's arrays), and the amendment's 10,000 draws give 0.0120 to 1.1411 points. More draws cut Monte Carlo error; the width comes from 60 requirement clusters.
- Split. The released files are named valset, and the authors' code builds that set by a 50/50 split of 200 rows. The paper text describes a 15/35/50 split and reports test-split results. Our exact match shows the Sec. 3.3 numbers come from these released files; the authors do not say which description of the split produced them.

## Unrun

- Global vs conditional requirements (the Sec. 3.2 breakdown): unrun. The paper's scope labels are in data/all-requirements.csv, which the authors' repository does not contain. The released is_applicable field could approximate the split (a conditional requirement applies to fewer examples), and the applicable-example counts may drive part of G, but that proxy was not computed in this round, so no command exists yet.
- A same-version control with repeated generations per example (Llama 3.1 to 3.3 70B at temperature 0.6, gpt-4o at 1.0), which would measure output-sampling variation directly: unrun. A 70B model does not fit this laptop's memory budget, and hosted access is paid.

## Errata to sealed text

PROTOCOL.md and AMENDMENT-1.md stay as sealed. These readings replace the listed sentences wherever they are quoted.

- PROTOCOL.md, Question: "How much of that gap would appear between two identical models by sampling alone". Read: how large is the gap in the label-exchange reference rate. The method does not simulate two identical models.
- PROTOCOL.md, Hypothesis: "the noise floor accounts for less than a tenth of the reported gap". Read: the label-exchange reference gap G is below a tenth of the reported gap. No share of the gap is attributed to sampling.
- PROTOCOL.md, Control: "and differs only in whether a model update happened". Read: the reassigned verdicts still come from both versions, so the reference conditions on the update's outputs.
- PROTOCOL.md, Primary endpoint and Analysis plan: two decision texts for G. Both readings are reported in Primary result.
- PROTOCOL.md, tie margin for the excess difference (plus or minus 0.029): stated for the pooled excess difference. It is not applied to family or task blocks.
- "Noise floor" and "noise-only rate" in PROTOCOL.md, AMENDMENT-1.md and the run field names (noise_*) mean the label-exchange reference throughout.

## Checks behind these numbers

- Separately implemented local validation of run-1: 62 checks, 0 failed; 10 of 10 planted corruptions rejected (results/run-1-validation.json).
- Second implementation of AMENDMENT-1: 45 checks, 0 failed; 15 of 15 planted corruptions rejected; its own 10,000-draw bootstrap gives the interaction as 5.31 points, 95% interval 0.86 to 10.60 (results/run-amend1-second-validation.json).
- Clean rerun of run-1 from a fresh environment: 349 fields compared, 0 differences, both arrays byte-identical (results/rerun.json).
- Clean rerun of AMENDMENT-1 in a fresh environment outside environment/: 794 fields compared, 0 differences, both arrays byte-identical (results/rerun-amend1.json).
- `validate/check_claims.py` re-reads every checked number in claims.json from its JSON pointer and compares it with the shown text.
