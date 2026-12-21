# Protocol: does the 2x regression gap for unspecified requirements survive sampling noise?

Paper: Yang (lead author), Shi, Ma, Liu, Kästner, Wu, "What Prompts Don't Say", Findings of ACL 2026, arXiv 2505.13360v3, Sec. 3.3 and Figure 3.

## Status at registration

UNRUN; locally frozen on 2026-12-09 by `python3 -m prt seal`. Before the seal only the product task was examined (see `results/exposure-ledger.md`). No commitpack or trip verdict and no three-task share has been computed.

## Question

The paper reports that 5.9% of unspecified-requirement cells and 3.0% of specified ones drop by more than 20 points over a model update. Each pass rate comes from one sampled output per example. How much of that gap would appear between two identical models by sampling alone, and does the gap remain once that noise floor is removed?

## Hypothesis

Sampling noise produces more 20-point drops when pass rates sit away from 100%, which is where unspecified requirements sit. H1: the noise floor accounts for less than a tenth of the reported gap, and the excess regression share (observed minus noise floor) stays larger for unspecified requirements. H0 for the extension: the noise-floor gap is at least a tenth of the reported gap.

## Data

Released judged outputs, figshare item 29067656 (CC BY 4.0), three zips with sha256 in `environment/inputs.sha256`. Per task, files `<model>_fixed_<indices>_valset_evaluated.json` for 6 models x 20 prompts (N=10 cyclic design), 100 examples each, with `is_applicable` and `meets_requirement` per requirement. Requirement order and prompt names come from the authors' `data/requirements/<task>.json` and `data/prompts/<task>_n10.json` at commit 1f74df01 (read from the private clone, hashes recorded).

## Evaluation cohort

Fixed now: all three tasks (commitpack, product, trip), all 60 requirements, all 20 prompts per task, the six within-family pairs (Llama-3 to 3.1, 3.1 to 3.3, 3 to 3.3; gpt-4o 05-13 to 08-06, 05-13 to 11-20, 08-06 to 11-20). 7,200 cells, 3,600 per type. No cell is dropped. The development slice used before the seal was the product task (2,400 cells); it stays in the cohort.

## Methods

1. Reproduction (step 1 of `scripts/run_sealed.py`): our own re-implementation of the paper's metric in `src/underspec_noise.py`. Pass rate per (model, prompt, requirement) over applicable examples, 1 when none applicable; diff = newer minus older; regression = diff < -0.2. Shares per type over 3,600 cells.
2. Noise floor: for each cell, permute the model-version label example by example (swap the two versions' verdicts on the same input with probability 1/2; one swap per example applies to all its requirements, since they judge one output). The cell's noise-only rate is the share of permutations with diff < -0.2. Five seeds (11 to 15) x 2,000 permutations, averaged: 10,000 permutations per cell.
3. Excess share per type = observed share minus mean noise-only rate over that type's cells.
4. Intervals: requirement-cluster bootstrap, resampling 20 requirements with replacement within each task (stratified by task), 4,000 draws, seed 20261209, percentile 95% intervals. A requirement carries all its 120 cells of both types, so the comparison is paired within requirement.

## Control

The strongest equally informed control is the same data with model labels exchanged: the permutation null uses the same inputs, the same judge verdicts, the same applicability pattern and the same cell sizes as the observed comparison, and differs only in whether a model update happened. The paper's raw comparison (no noise floor) is reported next to it.

## Primary endpoint

Noise-floor gap G = (mean noise-only rate over unspecified cells) minus (the same over specified cells), at threshold -0.2, with its cluster 95% interval. Numerical target: margin M = 0.1 x (0.059444 - 0.030278) = 0.0029166. H1 is supported if the upper 95% bound of G is below M (the noise floor explains under a tenth of the reported gap). H0 stands if the upper bound is at least M.

## Analysis plan

- Independent unit: the requirement (60, in 3 task strata). Cells within a requirement are correlated (20 prompts x 6 pairs; pairs in a family share models) and are never treated as independent.
- Discriminating-power check (development slice, before the seal): on product, G = 0.000405 (noise 0.000705 vs 0.000300) against an observed gap of 0.0567, and the excess difference interval was [0.0140, 0.1070] with 1,000 draws. The excess ratio interval was [1.17, 15.65] and 0.3% of draws had no finite ratio. Design changes made because of it, before the seal: (a) the primary endpoint moved from the excess ratio (the planned endpoint) to the noise-floor gap G, because the ratio's interval on one task spans more than a factor of 13 and its denominator can reach 0; (b) the excess difference and ratio became secondary measures. Projected half-width of the excess difference interval on three tasks is about 0.027 (product half-width 0.047 divided by the square root of 3), close to the paper's raw gap of 0.029, so a lower bound above 0 is possible but not assured; that endpoint is secondary for this reason.
- Minimum detectable effect: for G, the dev check gave no interval (G was added after it), but both noise rates on product were below 0.001 at the point, so even a G several times larger would sit below M = 0.0029; G is expected to be resolvable at 60 requirements, and if its interval straddles M the result is inconclusive. For the excess difference, about 0.038 at 80% power (2.8 x a projected standard error of 0.0137).
- Discordant-pair floor: not applicable (no paired binary endpoint); the analogue is that at least 50 regressed cells per type are needed for the excess interval to be read. Fewer is reported as inconclusive.
- Equivalence margin for a tie: M as above for G. For the excess difference, a tie is an interval containing 0 and lying within plus or minus 0.029.
- Seeds: permutation seeds 11 to 15, bootstrap seed 20261209. Per-seed point values are reported to show Monte Carlo spread.
- Inconclusive: the reproduction misses 214 and 109 cells; or G's interval straddles M; or fewer than 50 regressed cells per type.

## Secondary measures

1. Excess shares per type, excess difference and excess ratio, with cluster intervals and the share of draws with a finite ratio.
2. Threshold sweep: the same block at -0.15, -0.10 and -0.05, where the noise floor is expected to grow.
3. By model family: Llama pairs only and gpt-4o pairs only.
4. Share of cells with a one-sided permutation p-value below 0.05 and a negative diff, by type (uncorrected; descriptive only).
5. Per-seed values of every point estimate.

Global vs conditional requirements (idea 4 in IDEAS.md) is not run: the scope labels live in `data/all-requirements.csv`, which the repository does not contain.

## Costs

No model or API calls. CPU only. Development slice: 37 s for one task with 1,000 permutations and 1,000 draws. Sealed run estimate: about 10 to 20 minutes on one core (three tasks, 10,000 permutations, 4,000 draws per block, 6 blocks), run through `python3 -m prt heavy`. Disk: under 50 MB of outputs per run.

## Rerun tolerance

A clean rerun from a fresh environment with the same seeds must give identical reproduction counts and identical point estimates (deterministic numpy generators), and interval bounds equal to 6 decimals. With different permutation seeds, G may move by at most 0.0002 and the decision must not change.

## Failure handling

- Seal check fails or the run directory exists: the runner stops; a new run gets a new name and an `AMENDMENT-<n>.md`.
- A file or requirement is missing: the loader raises; the failure log is kept and the protocol is amended, never patched silently.
- Reproduction off by any cell: the extension still runs, but the discrepancy is investigated and reported before any extension claim.
- Every failed attempt keeps its receipt and progress log.

## Validation scope

A separate validator (not importing `src/underspec_noise.py` or `scripts/`) will recompute from the raw zips: the three-task reproduction counts, the noise-only rate for a random sample of at least 100 cells by an independent permutation implementation, and G with its interval from the saved `null_rates.npy` and `observed_diffs.npy`. Out of scope: judge accuracy (the paper's 95.6% human agreement is taken as given), and the 15/35/50 vs 50/50 split question (we analyse the released files).

## Unrun

- `cd <research root>/toolkit && python3 -m prt heavy -- ../projects/study-288/environment/.venv/bin/python ../projects/study-288/scripts/with_receipt.py ../projects/study-288/results/receipts/sealed-run-1.json.gz -- ../projects/study-288/environment/.venv/bin/python ../projects/study-288/scripts/run_sealed.py run-1` (reproduction and extension).
- The same with `run-rerun` from a fresh `uv sync` (clean rerun).
- The independent validator.
