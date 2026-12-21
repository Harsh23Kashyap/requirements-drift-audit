# Gap

Paper: Chenyang Yang (lead author), Yike Shi, Qianou Ma, Michael Xieyang Liu, Christian Kästner, Tongshuang Wu, "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts", Findings of ACL 2026 (arXiv 2505.13360v3).

## Demonstrated

Sec. 3.3 and Figure 3: across six within-family model updates (gpt-4o 2024-05-13, 2024-08-06, 2024-11-20; Llama-3, 3.1, 3.3 70B Instruct), 5.9% of (requirement, prompt, model pair) cells drop by more than 20 points when the requirement is unspecified, against 3.0% when it is specified (notebook: 0.059444 vs 0.030278, ratio 1.963, 3,600 cells per type). Data: 3 tasks (code-explain, trip-advisory, product-gen), 20 requirements each, 20 cyclic prompts that each specify 10 requirements, 100 examples per prompt, one generation per example (temperature 1.0 for gpt-4o, 0.6 for Llama-3), judged by an LLM validator per requirement. The authors conclude that regressions on unspecified requirements are "both more frequent and far harder to detect" and call for monitoring them.

Assumption behind the comparison: a drop of 20 points between two models' pass rates on about 100 sampled outputs reflects a change in the model, not sampling noise.

## Reproducible here

Fully, without any model call. The judged verdicts for every (model, prompt, example, requirement) are released on figshare (item 29067656, CC BY 4.0), and the scoring is a deterministic aggregation. All three task archives fit in the shared cache (1.09 GB compressed). The headline can be checked cell for cell (214 of 3,600 and 109 of 3,600).

## Weakness

The paper reports no interval or test on 5.9% vs 3.0%. Each pass rate comes from one sample per example, so two identical models would still show some 20-point drops by chance. That chance rate is not the same for both types: specified requirements sit near 100% pass (little binomial spread) while unspecified ones sit nearer the middle (the most spread), and conditional requirements can have few applicable examples. So part of the 2x gap could come from noise that is larger for unspecified cells, not from model updates. The 7,200 cells are also not independent: each requirement contributes 120 cells, and the three pairs in a family share models.

## Prior work

- The paper itself gives no noise floor or interval for Sec. 3.3 (read in full, 30 of 30 pages).
- "MUSCLE: A Model Update Strategy for Compatible LLM Evolution" (arXiv 2407.09435) and "No Universal Signal Predicts Sample-Level LLM Regression under Version Updates" (arXiv 2608.13607) study instance-level regressions under model updates, on accuracy benchmarks, not on unspecified prompt requirements, and do not subtract a sampling noise floor.
- "The Good, The Bad, and The Greedy: Evaluation of LLMs Should Not Ignore Non-Determinism" (arXiv 2407.10457) and "Randomness in large language models: What researchers need to know (and report)" (arXiv 2607.24372) argue that single-sample evaluation hides sampling variance, without applying it to update regressions.
- "Revisiting Prompt Sensitivity ... The Role of Prompt Underspecification" (arXiv 2602.04297) links underspecification to prompt sensitivity in classification, not to version updates.

## Outcomes

- Useful either way: an excess-regression ratio (observed minus permutation noise floor, unspecified over specified) with a requirement-cluster 95% interval. If the interval excludes 1, the paper's 2x survives sampling noise, now with an uncertainty statement. If it includes 1, or the excess for specified requirements is indistinguishable from zero, the 2x is mostly a noise-floor difference, which changes how a team should set regression alarms.
- Tie: the excess difference interval overlaps zero and also overlaps the paper's raw difference; we report it as inconclusive at this cohort size.
- Failure: the reproduction does not match 214 and 109 cells, or the permutation null cannot be computed for a large share of cells.

Correction (2026-12-15). The two outcome rules above were written before the seal and are superseded by PROTOCOL.md and the errata in FINDINGS.md. An excess-ratio interval that includes 1 would not show the 2x is "mostly a noise-floor difference": it would only mean the gap is not resolved at 60 requirements. The label-exchange reference is not a sampling-noise floor. The tie rule used in the findings is the protocol's (an excess-difference interval containing 0 and inside plus or minus 2.9 points, for the pooled estimate only), not the one written here.
