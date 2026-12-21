# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are JSON pointers into files in this package. Labels follow the package's evidence vocabulary. Each claim in claims.json carries value_checks, and `validate/check_claims.py` re-reads every checked number from its pointer and fails on any mismatch.

Fix round 1 (15 Dec): C18 to C26 are new (AMENDMENT-1, post hoc). C2, C3, C8, C9, C10, C11, C15, C16 and C17 were reworded: 'noise floor' and 'noise-only rate' became 'label-exchange reference', 'sampling alone' and 'accounts for' were dropped, and the gpt-4o 'tie' was withdrawn. Earlier texts are kept in FINDINGS.md under Errata.

## C1 (released-output replay)

From the authors' released judged outputs, our own reimplementation finds 214 of 3,600 unspecified cells (5.94%) and 109 of 3,600 specified cells (3.03%) dropping by more than 20 points over a model update, a ratio of 1.96, matching the paper to 6 decimals.

Evidence: `results/run-1/reproduction.json#/regressed`, `results/run-1/reproduction.json#/share`, `results/run-1/reproduction.json#/ratio`, `results/run-1/reproduction.json#/match_6dp`

Display values: 214, 3,600, 5.94%, 109, 3.03%, 1.96, 20, 6, 1.963303, 0.059444, 0.030278

## C2 (actual local execution)

Exchanging the two model versions' verdicts example by example, 10,000 times per cell, gives a label-exchange reference rate of a 20-point drop of 0.49% for unspecified cells and 0.04% for specified cells.

Evidence: `results/run-1/extension.json#/primary/point/noise_unspecified`, `results/run-1/extension.json#/primary/point/noise_specified`, `results/run-1/extension.json#/seeds`, `results/run-1/extension.json#/n_perm_per_seed`

Display values: 10,000, 20, 0.49%, 0.04%, 0.4914%, 0.0394%, 5, 2,000

## C3 (actual local execution)

The reference gap between types is 0.45 percentage points (95% requirement-cluster interval 0.01 to 1.14) against a margin of 0.29 points fixed in the locally hash-sealed protocol. H1 is not supported. The protocol's Primary endpoint text then reads H0 as standing, and its Analysis plan text reads the straddling interval as inconclusive. The point estimate is 15.5% of the paper's 2.92-point gap and the interval runs from 0.4% to 39% of it.

Evidence: `results/run-1/extension.json#/primary/point/noise_gap`, `results/run-1/extension.json#/primary/ci95/noise_gap`, `results/run-1/extension.json#/primary/primary_margin`, `results/extension-run.json#/primary_endpoint`, `results/run-amend1/amend1.json#/A7_G_rule_readings`

Display values: 0.45, 95%, 0.01, 1.14, 0.29, 39%, 2.92, 15.5%, 0.4520, 0.0113, 1.1362, 0.2917, 2.9167, 0.0029166, 0.004520, 0.4%

## C4 (separately implemented local validation)

A second implementation using the exact permutation distribution gives a reference gap of 0.4514 points (95% interval 0.0139 to 1.1356, 10,000 draws); bootstrapping the producer's Monte Carlo arrays instead gives 0.0112 to 1.1423. Both intervals straddle the margin.

Evidence: `results/run-1-validation.json#/recomputed/primary_endpoint`, `results/run-1-validation.json#/recomputed/primary_ci95_from_exact_nulls`, `results/run-1-validation.json#/recomputed/primary_ci95_from_producer_arrays_10000_draws`

Display values: 0.4514, 95%, 0.0139, 1.1356, 10,000, 0.0112, 1.1423

## C5 (actual local execution)

Above the label-exchange reference, unspecified cells still regress more often than specified ones: excess shares 5.45% vs 2.99%, a difference of 2.46 points (95% interval 0.34 to 4.84) and a ratio of 1.82 (1.10 to 4.50).

Evidence: `results/run-1/extension.json#/primary/point/excess_unspecified`, `results/run-1/extension.json#/primary/point/excess_specified`, `results/run-1/extension.json#/primary/point/excess_difference`, `results/run-1/extension.json#/primary/ci95/excess_difference`, `results/run-1/extension.json#/primary/point/excess_ratio`, `results/run-1/extension.json#/primary/ci95/excess_ratio`

Display values: 5.45%, 2.99%, 2.46, 95%, 0.34, 4.84, 1.82, 1.10, 4.50

## C6 (actual local execution)

37 of 4,000 bootstrap draws (0.925%) put the excess difference at or below 0.

Evidence: `results/run-1/extension.json#/primary/p_excess_difference_le_0`, `results/run-1/extension.json#/n_boot`

Display values: 37, 4,000, 0.925%, 0

## C7 (actual local execution)

In the three Llama updates, 151 of 1,800 unspecified vs 52 of 1,800 specified cells regress (8.39% vs 2.89%); the excess difference is 5.12 points (95% interval 1.27 to 9.62) and the excess ratio 2.80 (1.41 to 7.11).

Evidence: `results/run-1/extension.json#/secondary/families/llama/point`, `results/run-1/extension.json#/secondary/families/llama/ci95`, `results/run-amend1/amend1.json#/regressed_cells/all/llama`

Display values: 151, 1,800, 52, 8.39%, 2.89%, 5.12, 95%, 1.27, 9.62, 2.80, 1.41, 7.11, three, 3

## C8 (actual local execution)

In the three gpt-4o updates, 63 of 1,800 vs 57 of 1,800 cells regress (3.50% vs 3.17%, ratio 1.11, 95% interval 0.58 to 3.82), and the excess difference is -0.19 points (95% interval -2.57 to 1.96). At 60 requirements this block is indeterminate: its minimum detectable effect at 80% power is 3.23 points, larger than the paper's pooled 2.92-point gap.

Evidence: `results/run-1/extension.json#/secondary/families/gpt-4o/point`, `results/run-1/extension.json#/secondary/families/gpt-4o/ci95`, `results/run-amend1/amend1.json#/regressed_cells/all/gpt-4o`, `results/run-amend1/amend1.json#/minimum_detectable_effect_80pct`

Display values: 63, 1,800, 57, 3.50%, 3.17%, 1.11, 95%, 0.58, 3.82, -0.19, -2.57, 1.96, 60, 80%, 3.23, 2.92, 3.25, 0, 2.9, 4, 0.94, 0.44, 2.91, 55.1%

## C9 (actual local execution)

The paper says the effect holds even for small hidden model updates and illustrates it with one gpt-4o update (05-13 to 08-06); neither Sec. 3.3 nor the ANOVA in Appendix C.2 prints a per-family share. Our family split refines the pooled claim: the excess gap is larger in the Llama updates than in the gpt-4o updates, and the gpt-4o block by itself is too imprecise to say whether that family shows the effect.

Evidence: `results/run-amend1/amend1.json#/interactions/all/I_excess`, `results/run-1/extension.json#/secondary/families/gpt-4o/point/excess_difference`, `results/run-amend1/amend1.json#/minimum_detectable_effect_80pct`, `SOURCES.md`

Display values: six, 6, 05-13, 08-06, 3.3, C.2

## C10 (actual local execution)

As the drop threshold shrinks from 20 to 5 points, the reference gap grows from 15.5% to 52.5% of the raw gap between types, while the excess difference stays above 0 at every threshold (2.84 points, 95% interval 0.92 to 4.99, at 5 points).

Evidence: `results/run-1/extension.json#/secondary/thresholds/-0.05/point`, `results/run-1/extension.json#/secondary/thresholds/-0.05/ci95`, `results/run-1/extension.json#/primary/point`

Display values: 20, 5, 15.5%, 52.5%, 0, 2.84, 95%, 0.92, 4.99, -0.20, -0.15, -0.10, -0.05, 0.452, 0.011, 1.136, 0.585, 0.072, 1.265, 15.8%, 1.184, 0.328, 2.147, 24.6%, 3.135, 0.905, 5.494, 3.11, 0.57, 5.88, 3.62, 0.83, 6.70, 2.46, 0.34, 4.84

## C11 (actual local execution)

For unspecified cells, the label-exchange reference rate is about 8% of the observed rate of 20-point drops (0.49% vs 5.94% of cells) and about 65% of the observed rate of 5-point drops (9.22% vs 14.11%).

Evidence: `results/run-1/extension.json#/primary/point/noise_unspecified`, `results/run-1/extension.json#/primary/point/observed_unspecified`, `results/run-1/extension.json#/secondary/thresholds/-0.05/point/noise_unspecified`, `results/run-1/extension.json#/secondary/thresholds/-0.05/point/observed_unspecified`

Display values: 8%, 20, 0.49%, 5.94%, 65%, 5, 9.22%, 14.11%, 8.3%, 65.3%, 100

## C12 (separately implemented local validation)

An exact rational recount gives 213 vs 108 of 3,600 cells (ratio 1.97), because two cells with a drop of exactly 1/5 count as below 0.2 in float arithmetic; no conclusion changes.

Evidence: `results/run-1-validation.json#/recomputed/regressed_strict_rational`, `results/run-1-validation.json#/recomputed/share_strict_rational`, `results/run-1-validation.json#/recomputed/float_ties_counted`

Display values: 213, 108, 3,600, 1.97, 1.972, 1/5, 0.2, two, 2, -1/5, -0.2

## C13 (separately implemented local validation)

A separate validator that imports none of the producer code passed 62 of 62 checks and rejected 10 of 10 planted corruptions.

Evidence: `results/run-1-validation.json#/passed`, `results/run-1-validation.json#/checks`, `results/run-1-validation.json#/corruption_tests`

Display values: 62, 10

## C14 (clean rerun)

A clean rerun from a fresh environment matched the sealed run in 349 of 349 compared fields, with both saved arrays byte-identical.

Evidence: `results/rerun.json#/matched`, `results/rerun.json#/compared`, `results/rerun.json#/arrays`

Display values: 349

## C15 (actual local execution)

Reference gaps per permutation stream range from 0.4487 to 0.4554 points over 5 resampling streams.

Evidence: `results/run-1/extension.json#/per_seed_point`

Display values: 0.4487, 0.4554, 5

## C16 (unrun)

The global vs conditional requirement split is not run. The paper's scope labels sit in data/all-requirements.csv, which the authors' repository does not contain; the released is_applicable field could approximate the split, but that proxy was not computed.

Evidence: `PROTOCOL.md`, `FINDINGS.md`

## C17 (unrun)

A same-version control with repeated generations per example, which would measure output-sampling variation directly, is not run: the Llama models are 70B, which does not fit this laptop's memory budget, and hosted access is paid.

Evidence: `PROTOCOL.md`, `AMENDMENT-1.md`

Display values: 70

## C18 (actual local execution)

Resampling the 60 requirements in pairs, the excess gap on unspecified requirements is 5.31 points larger in the three Llama updates than in the three gpt-4o updates (95% interval 0.85 to 10.87, 10,000 draws); against an independent-Bernoulli reference the same contrast is 5.31 points (0.83 to 10.87).

Evidence: `results/run-amend1/amend1.json#/interactions/all/I_excess`, `results/run-amend1/amend1.json#/interactions/all/I_bern`, `results/run-amend1/amend1.json#/n_boot`

Display values: 60, 5.31, 95%, 0.85, 10.87, 10,000, 0.83

## C19 (actual local execution)

The interaction was chosen after the family values were seen, and its readings were fixed and hash-sealed before it ran. Its lower bound is above 0, so the reading that applies is that the excess gap is larger in the Llama updates than in the gpt-4o updates; 0.81% of draws are at or below 0.

Evidence: `results/run-amend1/amend1.json#/readings`, `results/run-amend1/amend1.json#/post_hoc`, `results/freeze-amend1.json#/sealed_at`, `results/run-amend1/amend1.json#/interactions/all/I_excess/share_of_draws_le_0`

Display values: 0, 0.81%

## C20 (actual local execution)

On commitpack and trip, the 40 requirements not examined before the seal, the interaction is 6.29 points (95% interval 0.57 to 13.82); on the product task alone it is 3.35 points (-2.82 to 11.14), an interval that includes 0. Both task blocks are descriptive: each of their family blocks has fewer than the protocol's 50 regressed cells in at least one type.

Evidence: `results/run-amend1/amend1.json#/interactions/held_out/I_excess`, `results/run-amend1/amend1.json#/interactions/product/I_excess`, `results/run-amend1/amend1.json#/regressed_cells/held_out`, `results/run-amend1/amend1.json#/regressed_cells/product`

Display values: 40, 6.29, 95%, 0.57, 13.82, 3.35, -2.82, 11.14, 0, 50

## C21 (actual local execution)

With a requirement-cluster interval, the paper's pooled comparison is a raw gap of 2.92 points (95% interval 0.83 to 5.25) and a ratio of 1.96 (1.22 to 4.93).

Evidence: `results/run-amend1/amend1.json#/strata/all/all/raw_gap`, `results/run-amend1/amend1.json#/strata/all/all/raw_ratio`

Display values: 2.92, 95%, 0.83, 5.25, 1.96, 1.22, 4.93

## C22 (actual local execution)

On commitpack and trip alone the raw gap is 1.54 points (95% interval -0.46 to 3.96) and the excess difference 0.88 points (-1.12 to 3.39); product, the development task, supplies 68 of the 105-cell difference in regressed counts (raw gap 5.67 points, 1.08 to 10.92).

Evidence: `results/run-amend1/amend1.json#/strata/held_out/all/raw_gap`, `results/run-amend1/amend1.json#/strata/held_out/all/excess_difference`, `results/run-amend1/amend1.json#/strata/product/all/raw_gap`, `results/run-amend1/amend1.json#/regressed_cells`

Display values: 1.54, 95%, -0.46, 3.96, 0.88, -1.12, 3.39, 68, 105, 5.67, 1.08, 10.92

## C23 (actual local execution)

An independent-Bernoulli reference, which ignores the pairing of outputs, gives a reference gap of 0.41 points (95% interval 0.11 to 0.81), which also straddles the 0.29-point margin.

Evidence: `results/run-amend1/amend1.json#/strata/all/all/bern_gap`

Display values: 0.41, 95%, 0.11, 0.81, 0.29

## C24 (actual local execution)

Within gpt-4o, the excess difference is -2.26 points (95% interval -5.32 to -0.11) on commitpack and trip and 3.95 points (0.32 to 8.39) on product, so its pooled value near 0 combines blocks of opposite sign; these task blocks are descriptive.

Evidence: `results/run-amend1/amend1.json#/strata/held_out/gpt-4o/excess_difference`, `results/run-amend1/amend1.json#/strata/product/gpt-4o/excess_difference`

Display values: -2.26, 95%, -5.32, -0.11, 3.95, 0.32, 8.39, 0

## C25 (separately implemented local validation)

A second implementation of AMENDMENT-1 passed 45 of 45 checks, rejected 15 of 15 planted corruptions, and on its own resampling stream gives the interaction as 5.31 points (95% interval 0.86 to 10.60).

Evidence: `results/run-amend1-second-validation.json#/passed`, `results/run-amend1-second-validation.json#/checks`, `results/run-amend1-second-validation.json#/corruption_tests`, `results/run-amend1-second-validation.json#/recomputed/primary_endpoint`, `results/run-amend1-second-validation.json#/recomputed/primary_ci95_validator_stream`

Display values: 45, 15, 5.31, 95%, 0.86, 10.60

## C26 (clean rerun)

A clean rerun of AMENDMENT-1 in a fresh environment matched 794 of 794 compared fields, with both saved arrays byte-identical.

Evidence: `results/rerun-amend1.json#/matched`, `results/rerun-amend1.json#/fields_compared`, `results/rerun-amend1.json#/arrays`

Display values: 794
