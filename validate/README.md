# validate

- `validate_noise_floor.py <run-name>`: second implementation, written from PROTOCOL.md and the raw zips without importing src/ or scripts/. It computes exact label-exchange reference rates, rechecks every reported block and rejects 10 planted corruptions. Writes results/<run-name>-validation.json and refuses to overwrite it.
- `compare_rerun.py <sealed> <rerun> '<commands json>'`: compares two run folders field by field and the saved arrays byte by byte; writes results/rerun.json once.
- `validate_amend1.py <run-name> [<record>-validation.json]`: second implementation for AMENDMENT-1. It recomputes every amend1.json number from the saved arrays and bootstrap weights (identities), and again from the raw zips with exact label-exchange and exact binomial Bernoulli rates and its own 10,000-draw bootstrap (tolerances); 15 planted corruptions. Imports only validate_noise_floor.py from this folder.
- `compare_rerun_amend1.py <first> <rerun> '<commands json>'`: compares the amendment rerun with the first amendment run; writes results/rerun-amend1.json once.
