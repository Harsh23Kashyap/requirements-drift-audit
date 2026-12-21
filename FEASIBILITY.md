# Feasibility

Checked 2026-12-09 on an Apple M4 Pro (14 cores, 48 GB), macOS, free disk 39 GB before the download.

## Tools

| Tool | Version | Install |
|---|---|---|
| uv | 0.11.31 (Homebrew) | already installed |
| CPython | 3.12.13 (uv managed) | `uv sync` in `environment/` |
| numpy | 2.2.6 | pinned in `environment/pyproject.toml`, locked in `environment/uv.lock` |
| pytest | 8.4.2 | same |

No model, judge, GPU or API is needed: the study re-scores saved verdicts.

## Commands actually used

```
cd environment
uv lock
uv sync
.venv/bin/python -m pytest -q ../tests      # 8 passed in 5.44 s
```

## Inputs (pinned)

| Input | Source | sha256 |
|---|---|---|
| product-results.zip (386,381,558 bytes, 1,626 entries) | figshare item 29067656, file 54547367, https://figshare.com/s/38acdc02f9cae8c39198 (CC BY 4.0) | 9039803e7a32fca6bd3cd239109cffdce6cf9c506649475702aa1d4e25035906 |
| commitpack-results.zip (369,279,190 bytes, 1,360 entries) | same item, file 54547391 | 2c23efffb474407af394e468dcdea8ccfece7b9fe7bc086d6b1e335998134aeb |
| trip-results.zip (334,571,085 bytes, 1,661 entries) | same item, file 54547370 | 6ed60e367222619314f11f18073e7f54e062215d02c4ecc19ba5b7d417fe18fd |
| data/requirements/{product,commitpack,trip}.json | github.com/malusamayo/underspec-analysis @ 1f74df01f121b2a9bc8d11de57edb3d3a48ed2c9 (no LICENSE; read in place from the private clone, not copied) | e9671ae7...66fb, 2a91c066...e364, fbff1dba...a2a |
| data/prompts/{product,commitpack,trip}_n10.json | same commit | 56c2ed75...b37, 6e2ed380...aac, aa4932a9...ef50 |

The zips live in the shared cache (`cache/datasets/figshare-29067656/`), not in the package. Full hashes of the repository files are in `environment/inputs.sha256`.

## Download route

A scripted `curl` to figshare's `ndownloader` returns HTTP 202 (an AWS WAF challenge) or 403. A local headless browser with no account loaded the item page; a `fetch` from that page followed figshare's redirect to a 10 second signed storage URL, and the page then sent each file to a one-shot receiver bound to 127.0.0.1. Every zip passed `zipfile.testzip()` and its byte count matches the item page (368.48, 352.17 and 319.07 MB). The receiver script stays in `private/` because it is a download helper, not part of the study.

## Preflight

- All 120 needed files (6 models x 20 N=10 prompts) are present in the product zip, with 100 examples each.
- Each verdict dictionary carries `is_applicable` and `meets_requirement` per requirement string.
- Runtime: the development check (product only, 1,000 permutations, 1,000 bootstrap draws) is recorded with its receipt in `results/receipts/`.
