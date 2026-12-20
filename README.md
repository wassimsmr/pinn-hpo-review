# pinn-hpo-review

Search code, screening decisions and coded data for the systematic scoping review

> Semmar W., Maximov V. V. *Автоматическая оптимизация архитектуры и гиперпараметров нейронных сетей, обучаемых с учётом физики: систематический обзор протоколов оценки* (Automatic optimization of architectures and hyperparameters of physics-informed neural networks: a systematic review of evaluation protocols). Manuscript submitted to «Искусственный интеллект и принятие решений», 2026.

The review maps studies that select the architecture or hyperparameters of physics-informed neural networks (PINNs) with an automatic search procedure (evolutionary, swarm, Bayesian, grid/random, gradient NAS, RL, LLM-guided). It then audits how these studies evaluate the search: whether the reference solution is used for selection, budget equality, baselines, number of search runs, statistics and code availability. Reporting follows PRISMA-ScR.

## Contents

| Folder | File | What it is |
|---|---|---|
| `protocol/` | `protocol_v0.1.md` | Review protocol written before the search |
| `search/` | `review_search.py` | Queries OpenAlex, Semantic Scholar and arXiv; deduplicates; writes `records_all.csv` and `search_log.json` |
| | `openalex_refetch.py` | Re-fetch of OpenAlex with page-based paging (the cursor run in `review_search.py` stopped after 200 records) |
| | `merge_records.py` | Merges the first run with the OpenAlex re-fetch and deduplicates again |
| | `search_log.json` | Date, query strings and hit counts of both runs |
| `data/` | `records_unique.csv` | The 1,055 unique database records (metadata only, no abstracts) |
| | `elibrary_records.csv` | eLibrary.ru records (manual search) and how they map to database records |
| `screening/` | `title_abstract_decisions.csv` | Title/abstract decision code and note for every record |
| | `reliability_sample.csv` | 100 records screened blind by the first author, with the pre-screening code |
| | `kappa.py` | Recomputes Cohen's κ from the sample |
| | `codebook.md` | Decision codes, extraction codes and protocol amendments A1–A3 |
| `fulltext/` | `extraction.csv` | Full-text decision and extracted fields for all 98 full texts sought |
| | `audit_coded.csv` | Standardised audit codes for the 56 included studies (as reported in the article) |
| `analysis/` | `analyse.py` | Regenerates the coded table and all counts in Tables 1–2 |
| | `sensitivity.py` | Best/worst-case check for the 21 full texts that could not be retrieved |
| | `fig1_prisma.png` | PRISMA flow diagram (Fig. 1) |

## PRISMA counts

| Stage | n |
|---|---|
| Database records (OpenAlex 1,042; Semantic Scholar 591; arXiv 154) | 1,787 |
| Duplicates removed | 732 |
| Unique database records | 1,055 |
| New records from eLibrary.ru (17 found) | 14 |
| Records screened on title/abstract | 1,069 |
| Excluded on title/abstract (incl. 116 routine-use studies) | 972 |
| Full texts sought (incl. 1 from another source) | 98 |
| Not retrieved | 21 |
| Assessed in full text | 77 |
| Excluded in full text | 21 |
| **Included** | **56** |

## Reproducing the results

Python ≥ 3.10.

```bash
pip install -r requirements.txt

# 1. Search (needs internet; results change as databases grow)
cd search
python review_search.py            # -> review_search_out/
python openalex_refetch.py         # -> openalex_fix_out/
python merge_records.py . review_search_out/records_all.csv openalex_fix_out/openalex_records.csv records_merged.csv

# 2. Screening agreement
cd ../screening && python kappa.py

# 3. Audit counts (Tables 1–2)
cd ../analysis && python analyse.py   # also writes fulltext/audit_coded_regenerated.csv
python sensitivity.py                # bounds for the 21 missing full texts
```

Optional API keys can be set as environment variables `OPENALEX_API_KEY` and `S2_API_KEY`.

The searches were run on 02.12.2026. A re-run will return a different set because the databases keep growing; the record IDs (`R0001`…) refer to the 2026 snapshot in `data/records_unique.csv`.

Expected output of `kappa.py`:

```
4 categories: agreement 0.80, kappa 0.630
core vs not : agreement 0.98, kappa 0.917
incl vs excl: agreement 0.84, kappa 0.652
```

## What is not included

- **Abstracts**, because of licence restrictions on some sources. They can be retrieved by DOI or arXiv ID.
- **Full-text PDFs**, because of copyright.
- The eLibrary.ru export, beyond the records listed in `data/elibrary_records.csv` (eLibrary requires a login, and its records are not redistributable).

## AI assistance

A large language model (Claude, Anthropic) was used to pre-screen titles and abstracts and to extract data from full texts. Every extracted value was tied to a quoted passage of the paper. The first author screened a random blinded sample of 100 records independently (κ = 0.92 for core vs not core). He also re-checked the selection criterion against the text for all ambiguous studies and resolved all disagreements. Final decisions are the authors'.

## Licence

Code: MIT. Data and documentation: CC BY 4.0. See `LICENSE`.

---

## Кратко по-русски

Репозиторий содержит материалы к обзору «Автоматическая оптимизация архитектуры и гиперпараметров нейронных сетей, обучаемых с учётом физики: систематический обзор протоколов оценки» (В. Семмар, В. В. Максимов). В нём есть:

- программы поиска по OpenAlex, Semantic Scholar и arXiv;
- решения отбора по названию и аннотации для всех 1055 записей;
- выборка для проверки согласованности (κ);
- таблица извлечения данных по 98 полным текстам;
- кодированная таблица 56 включённых исследований;
- скрипт, воспроизводящий все числа Табл. 1–2.

Аннотации и полные тексты не размещаются из-за ограничений лицензий.
