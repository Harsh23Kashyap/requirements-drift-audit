# Baseline fidelity

Written 2026-12-09 before any re-scoring ran. Results are appended under Verdict.

## Reported

Yang, Shi, Ma, Liu, Kästner, Wu, "What Prompts Don't Say" (Findings of ACL 2026, arXiv 2505.13360v3), Sec. 3.3 and Figure 3 (page 5): "5.9% requirements regress more than 20% over model updates when they are unspecified", "an almost 2x increase compared to specified requirements". The authors' notebook (analysis-reproduction.ipynb, cell 20, saved output) prints 0.059444 for unspecified and 0.030278 for specified, ratio 1.963303. Both shares are over 3,600 cells each: 3 tasks x 20 requirements x 10 prompts per type x 6 within-family model pairs.

The paper prints no per-task value, so the full number can be checked only on all three tasks.

## Ours

- Data: the released judged outputs (figshare item 29067656, CC BY 4.0), files `<model>_fixed_<indices>_valset_evaluated.json`, 100 examples each. These are the 50/50 "valset" the code evaluates, not the 15/35/50 test split the paper text describes; we match the released files.
- Scoring: our own implementation in `src/underspec_noise.py` of the metric as the paper and its code define it (pass rate over applicable examples, 1 when none applicable; newer minus older within family; strict `< -0.2`). No judge or model is called; we re-score the saved verdicts.
- Development slice (before the seal): the product task only, 20 requirements, 1,200 cells per type. This slice has no reported value of its own. Its checks are structural: 100 examples per file, 120 files present, every requirement in every verdict dictionary, exactly 10 specified prompts per requirement, and an observed unspecified share above the specified share (the paper's ordering).
- Full reproduction on all three tasks is step 1 of the sealed runner, after the seal.

## Tolerance

- Full three-task reproduction: unspecified and specified shares equal 0.059444 and 0.030278 after rounding to 6 decimals (214 of 3,600 and 109 of 3,600 cells), ratio 1.963303. Any difference of even one cell is a discrepancy to explain before the extension result is read.
- Development slice: all structural checks pass, and the ordering holds (unspecified share > specified share). A failed structural check stops the stage.

## Verdict

Development slice run on 2026-12-09 at 02:34 IST (`scripts/dev_check.py`, 37 s; output `results/dev/product-dev-check.json`, receipt `results/receipts/dev-check.json.gz`). Evidence label: actual local execution on released outputs.

- Structural checks: all pass. 120 of 120 files, 100 examples each, 20 requirements present in every verdict dictionary, each requirement specified in exactly 10 of 20 prompts, 1,200 cells per type.
- Ordering: holds. Product unspecified share 129 of 1,200 = 0.1075, specified 61 of 1,200 = 0.0508 (ratio 2.11). There is no reported per-task value to compare against, so this is not yet a reproduction of the 5.9% and 3.0%.
- Verdict: within tolerance for the development slice. The three-task comparison against 214 of 3,600 and 109 of 3,600 was step 1 of the sealed run (see the update below).

The dev check ran directly rather than through `prt heavy`: free disk was 7.2 GB, so the heavy queue was paused for every package, and the job needs 37 s of one core with no model and no large writes. The queued heavy copy was cancelled before it started.

## Update, 2026-12-15

- Full three-task reproduction: done in the sealed run-1 on 2026-12-09. 214 of 3,600 unspecified and 109 of 3,600 specified cells, shares 0.059444 and 0.030278, ratio 1.963303: within tolerance, exact to 6 decimals (`results/run-1/reproduction.json`). The clean rerun matched it (`results/rerun.json`).
- Split. The released files are named valset, and the authors' code builds that set by a 50/50 split of 200 rows; the paper text describes a 15/35/50 split. The exact match shows the Sec. 3.3 numbers come from these released files. The authors do not say which description of the split produced them, so "the 50/50 valset" above describes the files and the code, not a statement by the authors.
