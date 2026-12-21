# scripts

- `run_sealed.py <run-name>`: the sealed run (reproduction, label-exchange reference, bootstrap, family split, threshold sweep); writes results/<run-name>/ and refuses an existing name.
- `run_amend1.py <run-name>`: AMENDMENT-1 (post hoc, sealed in results/freeze-amend1.json): the paired Llama-minus-gpt-4o interaction, the independent-Bernoulli reference, pooled raw intervals, task strata and minimum detectable effects, from run-1's saved arrays and the zips; writes results/<run-name>/ and refuses an existing name.
- `with_receipt.py <receipt> -- <command>`: runs a command and writes a gzipped receipt (command, times, exit code, output hashes).
- `dev_check.py`: the pre-seal check on the product task only.
- `common.py`: paths and loaders shared by the runners.
