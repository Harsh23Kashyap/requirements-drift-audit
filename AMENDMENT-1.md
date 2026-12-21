# Amendment 1: family interaction, a Bernoulli resample reference, raw-gap intervals and the held-out tasks

Post hoc. Written on 2026-12-15, after run-1 and its clean rerun were read and after a 9-seat review panel read the findings. Everything below is chosen with the run-1 family and pooled point values already known; none of it replaces the sealed primary endpoint G, and PROTOCOL.md stays as sealed. This file and `scripts/run_amend1.py` are hash-sealed in `results/freeze-amend1.json` before the amendment run starts.

## Why

1. The findings say the pooled excess gap comes from the Llama updates, from two separate family intervals. Two separate intervals are not a test of their difference.
2. The label-exchange reference in PROTOCOL.md Methods 2 is conditional on the observed pair of outputs; its width depends on how often the two versions disagree, so it is not a same-model sampling floor. A second reference that does not use the pairing is reported beside it.
3. The paper's own pooled comparison (1.96 ratio, 2.92-point gap) has no interval in the paper or in run-1's gap form.
4. The product task was examined before the seal and stays in the cohort. Commitpack and trip, which were not examined, are reported apart from it.

## Data and inputs

No new model calls and no new label exchanges. Inputs: `results/run-1/observed_diffs.npy` and `results/run-1/null_rates.npy` (first outputs, sha256 recorded in the run output), the three figshare zips listed in `environment/inputs.sha256`, and the authors' requirement and prompt files at commit 1f74df01. Threshold -0.2 throughout, as in the sealed protocol.

## Measures

All values are shares of cells and are reported in percentage points (proportion x 100). Family blocks: Llama = pairs (3 to 3.1, 3.1 to 3.3, 3 to 3.3); gpt-4o = pairs (05-13 to 08-06, 05-13 to 11-20, 08-06 to 11-20).

- A1 (main measure of this amendment). Interaction I = (excess difference over Llama pairs) minus (excess difference over gpt-4o pairs), where excess difference = (observed share minus label-exchange reference) for unspecified cells minus the same for specified cells, exactly as run-1 computes it.
- A2. Raw interaction D = (raw gap over Llama pairs) minus (raw gap over gpt-4o pairs), raw gap = observed unspecified share minus observed specified share. Descriptive.
- A3. Independent-Bernoulli reference. For each cell, both versions are treated as one model with the cell's pooled pass rate p = (passes of the older + passes of the newer) / (applicable examples of the older + of the newer). Each version's applicable count stays as observed (n_old, n_new); passes are drawn as Binomial(n_old, p) and Binomial(n_new, p) independently, and a side with no applicable example has pass rate 1, as in the paper's metric. The cell's reference rate is the exact probability that the newer rate minus the older rate is below -0.2, computed by summing the two binomial distributions over every outcome (no Monte Carlo, no seed). This ignores per-example difficulty, so it is a wider reference than a same-model rerun of identical inputs would give when difficulty varies. Reported: the Bernoulli gap G_B (unspecified minus specified mean reference rate), excess shares, excess difference and excess ratio against it, pooled and by family, and the interaction I_B (A1 with this reference).
- A4. Pooled raw comparison: observed unspecified share, specified share, raw gap and raw ratio, with intervals.
- A5. Task strata: every measure of A1 to A4 plus G and the excess difference from run-1, computed (a) over commitpack and trip together (40 requirements, never examined before the seal) and (b) over product alone (20 requirements, the development task).
- A6. Minimum detectable effect at 80% power and two-sided 5% for the gpt-4o excess difference and the gpt-4o raw gap: 2.8 x (interval width / 3.92).
- A7. Both readings of the sealed protocol's G rule on run-1's sealed interval: Primary endpoint text (H0 stands when the upper bound is at least M) and Analysis plan text (a straddling interval is inconclusive). Reported as computed booleans; no new interval for G is drawn here.

## Intervals

Requirement-cluster bootstrap as in PROTOCOL.md Methods 4: 20 requirements resampled with replacement within each task, stratified by task, percentile 95% intervals. 10,000 draws, resampling stream 20261215. Every measure in a draw uses the same requirement weights, so the family contrast is paired within requirement: a requirement carries its Llama and its gpt-4o cells together. The task strata use the same draws restricted to their tasks. The resampling unit is the requirement given the released outputs; it does not cover output-sampling uncertainty or dependence through outputs shared across requirements.

## Readings fixed before the run

- A1 lower bound above 0: the Llama attribution stands in this form: "the excess gap is larger in the three Llama updates than in the three gpt-4o updates" (requirement-cluster interval, given the released outputs).
- A1 interval includes 0: the attribution is withdrawn; the findings say the family difference is not resolved at 60 requirements and give the interval.
- A1 upper bound below 0: reported as a reversal.
- The same three readings are applied to I_B as a sensitivity check; if A1 and I_B disagree, both are reported and the attribution is stated as reference-dependent.
- No reading of the gpt-4o block alone as a tie or as "no excess": it is reported with its interval and its minimum detectable effect (A6).
- A3 to A5 are descriptive; they change no decision.

## Consistency checks inside the run

The runner stops before writing any result if (a) its recomputed pooled and family point values for the label-exchange reference differ from `results/run-1/extension.json` by more than 1e-12, or (b) its recomputed cell diffs from the zips differ from `results/run-1/observed_diffs.npy`, or (c) the reproduction counts are not 214 and 109 of 3,600.

## Costs

CPU only, under 5 minutes, run through `python3 -m prt heavy` with PRT_HEAVY_GB=2. Outputs under 5 MB in `results/run-amend1/`.

## Failure handling

The runner refuses an existing run directory and a broken seal in either `results/freeze.json` or `results/freeze-amend1.json`. A failed attempt keeps its receipt, console log and progress file; a fix gets AMENDMENT-2.md and a new run directory.
