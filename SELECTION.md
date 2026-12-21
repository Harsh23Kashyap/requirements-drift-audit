# Paper selection: Christian Kästner (CMU, S3D)

Checked 2026-12-09. Candidates are papers from 2023 on with Kästner as an author, found through OpenAlex author A5067467896 (51 works since 2023-01-01) and his homepage. Authorship and affiliation come from arXiv metadata, the ACL Anthology, OpenAlex authorships and his CV (dated 2026-10-21). Licenses were read from the LICENSE file or the data record itself; "no LICENSE" means a raw fetch of LICENSE on the default branch returned 404.

Feasibility gate (all six must pass): authorship verified; open access; released artifact; usable data under a stated license; compute fits a CPU-only Apple laptop with free tools; the headline effect can be shown at a scale this laptop allows.

Substance scores: scientific value (30), centrality to his current agenda (25), headroom for one new result (20), scale invariance (15), application and fit (10). Total out of 100. Scores are my judgment from the abstracts and, for the chosen paper, the full text.

## 1. What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts (chosen)

- Venue and year: Findings of ACL 2026, pages 9072 to 9101, DOI 10.18653/v1/2026.findings-acl.441; arXiv 2505.13360v3 (24 Apr 2026).
- Authors: Chenyang Yang (lead), Yike Shi, Qianou Ma, Michael Xieyang Liu, Christian Kästner (5th of 6), Tongshuang Wu. Paper affiliation line: Carnegie Mellon University for all six (Liu "Now at Google DeepMind"). Kästner co-advises Yang with Wu (homepage Team section).
- Open access: https://arxiv.org/abs/2505.13360 and https://aclanthology.org/2026.findings-acl.441/
- Code: https://github.com/malusamayo/underspec-analysis at commit 1f74df01 (5 Jan 2026). No LICENSE file in the clone. Used only inside private/; any public code is a separate reimplementation.
- Data: figshare item 29067656, "Evaluation results for Underspecification in LLM Prompts", shared through private link https://figshare.com/s/38acdc02f9cae8c39198, licence shown on the page "CC BY 4.0", three zips (product 368.48 MB, trip 319.07 MB, commitpack 352.17 MB; 1.02 GB). The public figshare API returns 404 for the item (it is shared privately) and curl gets an AWS WAF challenge (HTTP 202, x-amzn-waf-action: challenge); a headless browser loaded the page with no account.
- Gate: authorship pass; access pass; artifact pass (notebook with saved outputs plus per-example judged outputs); data pass (CC BY 4.0); compute pass (re-scoring saved LLM-judge verdicts is pandas work on a CPU, no model inference); scale pass (the full 60 requirements x 20 prompts x 6 model pairs = 7,200 accuracy differences fit in memory). Risk: the data download has not been attempted yet and may need the browser to pass the WAF challenge.
- Scores: scientific value 26, centrality 24, headroom 18, scale invariance 14, fit 9. Total 91.
- Why it fits: the regression claim ("5.9% requirements regress more than 20% over model updates when they are unspecified, an almost 2x increase compared to specified requirements") is a released-output claim that can be re-scored exactly, and its sampling-noise floor is untested in the paper.

## 2. Speed at the Cost of Quality: How Cursor AI Increases Short-Term Velocity and Long-Term Complexity in Open-Source Projects (backup)

- Venue and year: MSR 2026, DOI 10.1145/3793302.3793349; arXiv 2511.04427v3.
- Authors: Hao He, Courtney Miller, Shyam Agarwal, Christian Kästner (4th of 5), Bogdan Vasilescu; all Carnegie Mellon University (OpenAlex).
- Open access: https://arxiv.org/abs/2511.04427
- Code and data: Zenodo 10.5281/zenodo.18368661 (version 1.0.0, record 18368662, 25 Jan 2026), CursorStudy.zip 663.1 MB, licence "Creative Commons Attribution 4.0 International"; repository URL on the record https://github.com/hehao98/CursorStudy (LICENSE not read).
- Gate: authorship pass; access pass; artifact pass; data pass (CC BY 4.0); compute likely pass (difference-in-differences on a released panel, Python and R); scale pass if the panel is in the zip (not opened yet).
- Scores: scientific value 25, centrality 20, headroom 16, scale invariance 13, fit 7. Total 81.
- Why not first: the study question is how to engineer dependable systems around unreliable AI components; the underspecification paper speaks to that more directly than a velocity and complexity study.

## 3. (Why) Is My Prompt Getting Worse? Rethinking Regression Testing for Evolving LLM APIs

- Venue and year: CAIN 2024, DOI 10.1145/3644815.3644950.
- Authors: Wanqin Ma, Chenyang Yang, Christian Kästner (3rd of 3, senior); Carnegie Mellon University (OpenAlex).
- Open access: https://dl.acm.org/doi/pdf/10.1145/3644815.3644950
- Code and data: none located in this pass.
- Gate: fails artifact and data. Its experiments depend on API model versions that may no longer be served.
- Scores: scientific value 20, centrality 23, headroom 12, scale invariance 6, fit 9. Total 70.

## 4. What Is Wrong with My Model? Identifying Systematic Problems with Semantic Data Slicing

- Venue and year: ASE 2024, DOI 10.1145/3691620.3695033.
- Authors: Chenyang Yang, Yining Hong, Grace A. Lewis, Tongshuang Wu, Christian Kästner (5th of 5, senior); Carnegie Mellon University (OpenAlex).
- Code: https://github.com/malusamayo/SemSlicer exists; no LICENSE file on either common default branch name.
- Gate: authorship and access pass; artifact present but unlicensed; compute is LLM-based slicing over datasets, so a local model would change the numbers; scale uncertain.
- Scores: scientific value 22, centrality 21, headroom 14, scale invariance 7, fit 8. Total 72.

## 5. Better Harnesses, Smaller Models: Building 90% Cheaper Agents via Automated Harness Adaptation

- Venue and year: arXiv 2607.08938v1 (Jul 2026), preprint.
- Authors: Chenyang Yang, Xinran Zhao, Tongshuang Wu, Christian Kästner (4th of 4, senior); Carnegie Mellon University (OpenAlex).
- Code and data: not located in this pass.
- Gate: fails compute (agent runs across seven business tasks with frontier and small models) and artifact.
- Scores: scientific value 24, centrality 22, headroom 15, scale invariance 4, fit 8. Total 73.

## 6. Six Million (Suspected) Fake Stars on GitHub: A Growing Spiral of Popularity Contests, Spams, and Malware

- Venue and year: ICSE 2026, DOI 10.1145/3744916.3764531; arXiv 2412.13459v2.
- Authors: Hao He, Haoqin Yang, Philipp Burckhardt, Alexandros Kapravelos, Bogdan Vasilescu, Christian Kästner (6th of 6, senior); Carnegie Mellon University (OpenAlex).
- Code: https://github.com/hehao98/StarScout, LICENSE is Apache License 2.0.
- Gate: fails compute and free-tools fit. StarScout scans all GitHub metadata from 2019 to 2024, which needs cloud query infrastructure.
- Scores: scientific value 23, centrality 15, headroom 12, scale invariance 3, fit 5. Total 58.

## 7. FairSense: Long-Term Fairness Analysis of ML-Enabled Systems

- Venue and year: ICSE 2025, DOI 10.1109/icse55347.2025.00159; arXiv 2501.01665v1.
- Authors: Yining She, Sumon Biswas, Christian Kästner (3rd of 4), Eunsuk Kang; Carnegie Mellon University (OpenAlex).
- Code and data: not located in this pass.
- Gate: artifact unverified; compute plausible (Monte Carlo simulation).
- Scores: scientific value 21, centrality 17, headroom 14, scale invariance 11, fit 5. Total 68.

## 8. Beyond Testers' Biases: Guiding Model Testing with Knowledge Bases using LLMs

- Venue and year: Findings of EMNLP 2023, DOI 10.18653/v1/2023.findings-emnlp.901.
- Authors: Chenyang Yang, Rishabh Rustogi, Rachel Brower-Sinning, Grace A. Lewis, Christian Kästner (5th of 6), Tongshuang Wu; Carnegie Mellon University (OpenAlex).
- Code: https://github.com/malusamayo/Weaver exists; no LICENSE, LICENSE.md, LICENSE.txt or COPYING on main.
- Gate: fails compute fit (knowledge-base generation with large LLMs plus a user study) and the code is unlicensed.
- Scores: scientific value 20, centrality 20, headroom 10, scale invariance 5, fit 7. Total 62.

## Excluded on purpose

The symbolic-guardrail paper (arXiv 2604.15579) and "Towards Verifiably Safe Tool Use for LLM Agents" (ICSE 2026 NIER) were left out by instruction before scoring and were not scored.

## Chosen paper

Chosen: "What Prompts Don't Say" (Yang et al., Findings of ACL 2026). It was fixed in advance for this study, it passes all six gates, and it scores highest (91 of 100). Backup if the figshare download fails: "Speed at the Cost of Quality" (He et al., MSR 2026).
