# Unsaid requirements: model-update regressions against a label-exchange reference

[Open the website](https://harsh-requirements-drift-audit.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/requirements-drift-audit)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md) · [Release notes](SOURCE_RELEASE_NOTES.md)

This project reproduces one result of Yang (lead author), Shi, Ma, Liu, Kästner and Wu, "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts" (Findings of ACL 2026, arXiv 2505.13360), from the authors' released judged outputs, compares it with a label-exchange reference, and asks whether the effect differs between the two model families.

## The question

Section 3.3 of the paper reports that 5.9% of requirements regress by more than 20 points over a model update when the prompt leaves them unspecified, almost twice the rate for specified requirements. Each pass rate comes from one sampled output per example (temperature 1.0 for gpt-4o, 0.6 for Llama). If the two versions' verdicts are exchanged example by example, how many 20-point drops does that reference produce, and does the gap between unspecified and specified requirements stay above it? Does the gap differ between the three Llama updates and the three gpt-4o updates?

## Finding

- Reproduced (released-output replay): 214 of 3,600 unspecified cells and 109 of 3,600 specified cells drop more than 20 points, a ratio of 1.963303, matching the paper's notebook to 6 decimals. With a requirement-cluster interval the pooled raw gap is 2.92 points (95% interval 0.83 to 5.25) and the ratio 1.96 (1.22 to 4.93).
- Main new result (AMENDMENT-1, post hoc, readings hash-sealed locally before it ran): resampling the 60 requirements in pairs, the excess gap on unspecified requirements is 5.31 points larger in the three Llama updates than in the three gpt-4o updates (95% interval 0.85 to 10.87, 10,000 draws). The lower bound is above 0, so the pre-fixed reading applies: the excess gap is larger in the Llama updates. An independent-Bernoulli reference gives 5.31 (0.83 to 10.87). On the 40 commitpack and trip requirements, not examined before the seal, the contrast is 6.29 points (0.57 to 13.82); on product alone it is 3.35 (-2.82 to 11.14). The task blocks are descriptive.
- gpt-4o block: excess difference -0.19 points (95% interval -2.57 to 1.96). With 60 requirements its minimum detectable effect at 80% power is 3.23 points, larger than the pooled 2.92-point gap, so this block is indeterminate.
- Sealed primary endpoint (actual local execution): the reference gap between types is 0.45 points (95% interval 0.01 to 1.14) against a margin of 0.29 points. H1 is not supported. The protocol's Primary endpoint text reads this as H0 standing; its Analysis plan text reads the straddling interval as inconclusive. Both readings are reported.
- Control (same data, verdicts exchanged per example): above the reference, unspecified cells still regress more often, 5.45% vs 2.99%, an excess difference of 2.46 points (95% interval 0.34 to 4.84). On commitpack and trip alone the raw gap is 1.54 points (-0.46 to 3.96), an interval that includes 0.
- Main limit: the reference exchanges existing verdicts, so it is conditional on the one sampled output per example; the intervals resample requirements given those outputs and do not cover output-sampling noise.

Details: FINDINGS.md, CLAIMS.md (26 claims, each traced to a JSON field in results/), SUBSTANCE.md, AMENDMENT-1.md.

## What was reproduced, extended and built

- Reproduced: the Sec. 3.3 share of regressing requirements, from figshare item 29067656, with our own reimplementation of the metric (src/underspec_noise.py).
- Extended: a per-cell label-exchange reference (10,000 exchanges per cell, 5 permutation streams of 2,000), a requirement-cluster bootstrap within task (4,000 draws, as sealed), a family split and a threshold sweep. The protocol (PROTOCOL.md) was hash-sealed locally before any commitpack or trip number was computed (results/freeze.json).
- AMENDMENT-1 (AMENDMENT-1.md, sealed in results/freeze-amend1.json before it ran): the paired Llama-minus-gpt-4o interaction, an independent-Bernoulli reference, cluster intervals on the pooled raw comparison, the task strata and minimum detectable effects (scripts/run_amend1.py, 11.1 s).
- Checked: a second implementation of the sealed run (validate/validate_noise_floor.py, which imports none of the producer code) passes 62 of 62 checks and rejects 10 of 10 planted corruptions; a second implementation of AMENDMENT-1 (validate/validate_amend1.py) passes 45 of 45 checks and rejects 15 of 15. Clean reruns from fresh environments matched 349 of 349 fields (sealed run) and 794 of 794 fields (AMENDMENT-1), with byte-identical arrays.
- The site in website/ shows the reproduced counts, the reference with its interval, the family contrast, the task groups and a requirement inspector that recomputes any cell from the released verdicts and exports a case sheet that website/tools/check_export.py can recheck.

## Install and run

Python 3.12 and uv; Node 20 or later for the site. No GPU, no model calls.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

Data: the three zips of figshare item 29067656 (https://figshare.com/s/38acdc02f9cae8c39198, CC BY 4.0) go in `../../cache/datasets/figshare-29067656/`; check them with `environment/inputs.sha256`. The runners also read the requirement and prompt JSON files of github.com/malusamayo/underspec-analysis at commit 1f74df01f121b2a9bc8d11de57edb3d3a48ed2c9, which has no license and is therefore not included here (see environment/README.md).

```
environment/.venv/bin/python -B scripts/run_sealed.py <new-run-name>
environment/.venv/bin/python -B validate/validate_noise_floor.py <new-run-name>
environment/.venv/bin/python -B scripts/run_amend1.py <new-amendment-run-name>
environment/.venv/bin/python -B validate/validate_amend1.py <new-amendment-run-name>
```

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

released-output replay (the reproduction), actual local execution (label-exchange reference, bootstrap, family split, sweep, AMENDMENT-1), locally frozen (PROTOCOL.md and results/freeze.json; AMENDMENT-1.md and results/freeze-amend1.json), separately implemented local validation (results/run-1-validation.json, results/run-amend1-second-validation.json), clean rerun (results/rerun.json, results/rerun-amend1.json), locally QA checked (qa/qa-report.json), public deployment ([website](https://harsh-requirements-drift-audit.dhruv249983.chatgpt.site)), unrun (the global vs conditional split, repeated generations per example).

## Limits

- AMENDMENT-1 is post hoc: the contrast was chosen after the family values were seen. Its readings were fixed and sealed before it ran.
- The task-by-family blocks have fewer than the protocol's 50 regressed cells in at least one type, so the task split is descriptive.
- Two cells have a drop of exactly -1/5 that float arithmetic counts below -0.2; an exact rational count gives 213 vs 108 of 3,600 (ratio 1.97). No conclusion changes.
- Judge error is not modeled; the paper's 95.6% human agreement on 1,095 judgments is taken as given. A judge bias that is constant within a family cancels in the interaction; one that changes between gpt-4o snapshots does not, and it is not measured.
- The independent unit is the requirement (60, in 3 task strata of 20), which is why the intervals are wide.
- The released files have 100 examples per task; which split of the paper they are is not stated.

## Licenses and credits

Our code is MIT (LICENSE). The judged outputs are by the paper's authors, CC BY 4.0; the site repackages only per-example verdict booleans and requirement wording. Fonts, icons and the one copied code module are listed in THIRD_PARTY_NOTICES.md; data sources in DATA_AND_LICENSES.md and SOURCES.md.

Every number was recomputed from saved outputs. This project is not affiliated with, reviewed by or endorsed by the paper's authors or Carnegie Mellon University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

## Publication verification

The authors’ Figshare share page was checked in an ordinary anonymous browser and explicitly states CC BY 4.0. The three archives downloaded through its visible link match every original archive SHA-256 pin. The independent saved-output checks passed 62 primary and 45 amendment checks and rejected 10 and 15 planted corruptions. This is a fresh review of the saved outputs, not a new generation or judge run. The 13 original core tests also pass.

The original primary validator accepts an optional `--out` path so a fresh check can preserve the archived record. Its numerical functions, thresholds, seeds, corruption checks and refuse-overwrite guard are unchanged. The original two seals and all 15 frozen files are preserved; the public protocol restores its exact safe relative project names rather than changing the pins. Full raw-data research reproduction still requires the licensed archives and the separately obtained upstream requirement/order files described above. Those upstream code files have no licence and are not redistributed here.

Fifty-nine of the sixty released requirement sentences match the paper’s list. The final product requirement about not reusing context descriptions is a paraphrase of the paper’s original source prompt, not an exact item in that list. The inspector preserves the released dataset’s wording.

The supplied `MANIFEST.sha256` is a historical package inventory. `RELEASE_FILES.sha256` records the current tracked release separately; neither replaces the scientific seals. No raw model responses, judge reasoning or third-party source clone is included.

The case-sheet checker also verifies that its local `data.json` matches its recorded data hash. A local corrupted-reference fixture previously passed; it is now rejected. This checks consistency with the downloaded release files and does not authenticate independently supplied files.
