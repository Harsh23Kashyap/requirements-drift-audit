# Ideas

These are historical planning notes, including hypotheses that were later withdrawn. Use [FINDINGS.md](FINDINGS.md) for the results and current interpretation. The label-exchange reference is not a sampling-noise floor, and an interval that includes zero does not show that sampling explains the gap. The family interaction was chosen post hoc. The dated novelty search below is a search record, not a claim that later work has been ruled out.

## Candidates

1. Noise floor for update regressions (chosen). Permute the two model versions' judged verdicts example by example inside each (requirement, prompt, model pair) cell, take each cell's chance rate of a drop below -20 points, and report the excess regression share by type with a requirement-cluster bootstrap interval. Uses only released verdicts. Links to the question of when a measured regression is real enough to act on.
2. Threshold sweep with intervals. Repeat the excess comparison at drops of 5, 10, 15 and 20 points, since a monitoring team picks the threshold. Cheap add-on to idea 1; kept as a secondary measure.
3. Held-out family. Compute the share separately for the gpt-4o family and the Llama family to see whether one family carries the 2x. Secondary measure; the authors note the validator may favour its own family, so a family split is informative.
4. Conditional vs global requirements. Conditional requirements have fewer applicable examples, so their pass rates are noisier; test whether the excess gap holds within global requirements alone. Secondary measure.
5. Judge noise. Re-judge a sample of outputs with a local open-weight model to estimate validator disagreement as a second noise source. Needs hours of local inference and a different judge than the paper's gpt-4.1-mini, so the comparison would mix two effects; not chosen.
6. Detection effort under noise. Plug the noise-corrected regression rate into the paper's Appendix B formula for how many examples a developer needs to notice a regression. Depends on idea 1's result; left for later.

## Novelty check

Searched on 2026-12-09 (arXiv API, about 10 minutes): "prompt underspecification", "model update" with regression and LLM, "behavioral drift" with LLM, sampling variance in LLM evaluation. Closest papers:

- Yang et al., the paper itself, https://arxiv.org/abs/2505.13360v3: no interval, no test and no noise floor for Sec. 3.3.
- "No Universal Signal Predicts Sample-Level LLM Regression under Version Updates", https://arxiv.org/abs/2608.13607: predicts which samples regress after an update from model signals; no permutation noise floor, no prompt requirements.
- "MUSCLE: A Model Update Strategy for Compatible LLM Evolution", https://arxiv.org/abs/2407.09435: negative flips after base model updates, with a training fix; accuracy tasks only.
- "The Good, The Bad, and The Greedy: Evaluation of LLMs Should Not Ignore Non-Determinism", https://arxiv.org/abs/2407.10457: sampling vs greedy variance on benchmarks; not about update regressions.
- "Randomness in large language models: What researchers need to know (and report)", https://arxiv.org/abs/2607.24372: guidance on reporting randomness; no reanalysis of this paper.
- "Revisiting Prompt Sensitivity in Large Language Models for Text Classification: The Role of Prompt Underspecification", https://arxiv.org/abs/2602.04297: underspecification and prompt sensitivity, single model.

Extended on 2026-12-15 (web search, about 5 minutes, fix round 1):

- Xu and Wu, "What Aggregate Scores Miss: Measuring Item-Level Regressions in Commercial LLM API Migrations", https://doi.org/10.48550/arxiv.2608.17719: calibrates item-level regression shares against a version-label permutation null with a 20-point threshold, using repeated trials per item. The closest method; it does not split requirements by specified vs unspecified and does not test a family contrast.
- Ma, Yang, Kästner, "(Why) Is My Prompt Getting Worse? Rethinking Regression Testing for Evolving LLM APIs", CAIN 2024, https://doi.org/10.1145/3644815.3644950: regressions over gpt-3.5 API updates; no underspecification split, no interval.
- The paper's own Appendix D: 4.3% vs 2.3% on two more tasks, no interval, no family split.

So the label-exchange reference is not new as a method. What is new here is its use on the specified vs unspecified comparison and the paired Llama-minus-gpt-4o interval. The list now holds 9 closest works, not 10.

None of these computes a chance rate of regression for unspecified vs specified requirements. Semantic Scholar citation lists were not checked (rate limits), so a later citing paper could exist; this is a stated limit of the check.

## Chosen hypothesis

Mechanism: with one sampled output per example, a cell's pass rate has binomial spread that is largest near 50% and smallest near 100%. Unspecified requirements have lower and more spread pass rates than specified ones, so their chance rate of a 20-point drop between two identical models is higher. Part of the observed 2x is therefore expected without any model change.

H1: after subtracting each cell's permutation noise floor, the excess regression share for unspecified requirements is still larger than for specified ones (excess difference > 0, interval excluding 0).

Outcomes that can be told apart:
- Survives: excess difference interval above 0 and excess ratio interval above 1.
- Explained by noise: excess difference interval includes 0, or the excess for unspecified requirements is within the interval of the specified one.
- Inconclusive: intervals too wide to separate the two (reported as such, with the width).
