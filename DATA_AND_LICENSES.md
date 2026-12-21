# Data and licenses

| Item | Source | License | How it is used here |
|---|---|---|---|
| Judged outputs of "What Prompts Don't Say" (product, trip, commitpack zips) | figshare item 29067656, https://figshare.com/s/38acdc02f9cae8c39198 | CC BY 4.0 | Read from the shared cache, never redistributed as zips. sha256 in environment/inputs.sha256. The site ships only per-example verdict booleans (applicable, met) and the requirement wording, in website/public/verdicts-*.json. |
| Paper, arXiv 2505.13360v3 | https://arxiv.org/abs/2505.13360 | CC BY 4.0 | Read; quoted briefly with attribution. The PDF is not redistributed. |
| Analysis code and requirement and prompt files | https://github.com/malusamayo/underspec-analysis at commit 1f74df01f121b2a9bc8d11de57edb3d3a48ed2c9 | No license file | Read locally only; not redistributed. The metric was reimplemented from the paper and the notebook's behavior. The runners read the requirement and prompt JSON files from a local clone (hashes in environment/inputs.sha256). |
| Our code (src/, scripts/, tests/, validate/, website/ sources) | this project | MIT (LICENSE) | |
| Our results (results/) | this project | CC BY 4.0, derived from the judged outputs above | Aggregates and per-cell arrays; no model text. |
| Fonts, icons, the word-highlight module | see THIRD_PARTY_NOTICES.md | OFL 1.1, ISC, MIT | Bundled in the site build. |

Attribution for the data: Chenyang Yang, Yike Shi, Qianou Ma, Michael Xieyang Liu, Christian Kästner and Tongshuang Wu, judged outputs for "What Prompts Don't Say", figshare, CC BY 4.0. Our study changes the form of the data (aggregation, verdict packing) and is not endorsed by them.
