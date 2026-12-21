# Environment

Setup on a fresh machine (macOS or Linux, no GPU):

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync` creates `.venv` with Python 3.12, numpy 2.2.6 and pytest 8.4.2 from `uv.lock`.
3. Place the three figshare zips from item 29067656 (https://figshare.com/s/38acdc02f9cae8c39198, CC BY 4.0) in `../../../cache/datasets/figshare-29067656/` and check them against `inputs.sha256`. figshare blocks scripted downloads with a bot check; a browser download with no account works.
4. Clone https://github.com/malusamayo/underspec-analysis at commit 1f74df01f121b2a9bc8d11de57edb3d3a48ed2c9 into `../private/code/underspec-analysis`. The runners read only its requirement and prompt JSON files (the requirement order defines the `fixed_i+j` indices). The repository has no license, so it is not redistributed here.
5. `.venv/bin/python -m pytest -q ../tests`, then the runners in `../scripts/`.
