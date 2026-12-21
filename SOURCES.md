# Sources

All accessed 2026-12-09 unless a row says otherwise. Paper passages used in fix round 1 (from the v3 PDF above): Limitations, Evaluation methodology paragraph (judge family bias); Appendix D, Results item (2) (4.3% vs 2.3% on two more tasks).

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Yang, Shi, Ma, Liu, Kästner, Wu. "What Prompts Don't Say: Understanding and Managing Underspecification in LLM Prompts" (PDF) | https://arxiv.org/pdf/2505.13360v3 | arXiv v3, 24 Apr 2026; sha256 d49939e221e4108545c9bcb88c7b712736d4c18361da33d164f2335064492d9a | CC BY 4.0 (arXiv abstract page license link) | Full reading; the reproduced claims (Sec. 3.2 and 3.3) |
| Same paper, LaTeX source bundle | https://arxiv.org/e-print/2505.13360v3 | sha256 b90028b07683a47d17d0df44d48cb967066015c1a67d857a906b5b758e44b363 | as above | Exact wording of claims, figure files |
| Same paper, ACL Anthology record | https://aclanthology.org/2026.findings-acl.441/ | Findings of ACL 2026, pages 9072 to 9101, DOI 10.18653/v1/2026.findings-acl.441 | CC BY 4.0 (Anthology footer: materials from 2016 on) | Venue, pages and DOI |
| underspec-analysis repository | https://github.com/malusamayo/underspec-analysis | commit 1f74df01f121b2a9bc8d11de57edb3d3a48ed2c9 (5 Jan 2026) | No LICENSE file; kept private, not redistributed | Analysis notebook with saved outputs (sha256 ae4e43a7...8773), scoring code, prompts, requirements, configs |
| Evaluation results for Underspecification in LLM Prompts (figshare item 29067656) | https://figshare.com/s/38acdc02f9cae8c39198 | modified 2025-05-15; files 54547367, 54547370, 54547391 (three zips, 1.02 GB) | CC BY 4.0 (stated on the item page) | Per-example judged outputs, re-scored; all three zips downloaded 2026-12-09, sha256 in environment/inputs.sha256 (file 54547367 product, 54547370 trip, 54547391 commitpack) |
| Christian Kästner homepage | https://www.cs.cmu.edu/~ckaestne/ | fetched 2026-12-09 | page content, no license | Title, department, research statement |
| Christian Kästner CV | https://www.cs.cmu.edu/~ckaestne/cv.pdf | dated 2026-10-21 | no license | Appointment dates, publication list |
| OpenAlex author and works records | https://api.openalex.org/works?filter=author.id:A5067467896,from_publication_date:2023-01-01 | 51 works returned | CC0 | Candidate list, authorship positions, affiliations |
| arXiv API records for candidates | https://export.arxiv.org/api/query?id_list=2511.04427,2607.08938,2501.01665,2412.13459 | as returned | arXiv metadata CC0 | Candidate abstracts and author lists |
| He, Miller, Agarwal, Kästner, Vasilescu replication package (backup paper) | https://doi.org/10.5281/zenodo.18368661 | version 1.0.0, record 18368662 | CC BY 4.0 | Backup feasibility check only |
| StarScout repository | https://github.com/hehao98/StarScout | default branch LICENSE read | Apache-2.0 | Candidate license check only |
| SemSlicer and Weaver repositories | https://github.com/malusamayo/SemSlicer, https://github.com/malusamayo/Weaver | default branch | No LICENSE file found | Candidate license check only |
| Xu and Wu, "What Aggregate Scores Miss" (arXiv 2608.17719) | https://doi.org/10.48550/arxiv.2608.17719 | as returned by web search, 2026-12-15 | not checked | Novelty check: closest prior method (version-label permutation null) |
| Ma, Yang, Kästner, "(Why) Is My Prompt Getting Worse?" (CAIN 2024) | https://doi.org/10.1145/3644815.3644950 | as published | not checked | Novelty check |

Datasets the paper re-purposed (not downloaded; the judged outputs already contain the model outputs): Commitpackft https://huggingface.co/datasets/bigcode/commitpackft (MIT per the paper), UltraChat travel subset https://huggingface.co/datasets/soniawmeyer/travel-conversations-finetuning (MIT per the paper), Amazon ESCI https://huggingface.co/datasets/tasksource/esci (Apache-2.0 per the paper).
