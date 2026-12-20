# Article 2 — Systematic scoping review: protocol v0.1 (DRAFT, 27.11.2026)

Status: DRAFT for the author's approval. Nothing has been searched yet with this protocol. Once approved and the search is run, the protocol is frozen (v1.0) and any later change is logged with a date and reason.

## 1. Working title

RU: «Эволюционные и стохастические методы оптимизации архитектур и гиперпараметров нейронных сетей, обученных с учётом физики (PINN): систематический обзор методов и протоколов оценки»

EN: "Evolutionary and stochastic optimisation of physics-informed neural network architectures and hyperparameters: a scoping review of methods and evaluation protocols"

## 2. Why this review (rationale and positioning)

- The closest existing review, Wong et al. (Evo-PINN, IEEE CIM 2025; arXiv 2501.06572, v5), was checked on 27.11.2026 (HTML, first 100k of 122k characters):
  - It is a *perspective* on evolutionary optimisation of PINNs in general: weight training by EAs, loss balancing, NAS, transfer, meta-learning and symbolic models.
  - It does **not** describe a literature-search method (no databases, queries or inclusion criteria; "a curated subset").
  - It does **not** audit how studies evaluate search methods: leakage of the reference solution into selection, equal budgets, number of runs, statistical tests, baselines.
- Methodological guidance for NAS/HPO evaluation exists for general deep learning (Lindauer & Hutter 2020 checklist; Bischl et al. 2023), but no one has checked PINN studies against it.
- Study 3 (Article 1) showed that these protocol choices change conclusions. Selecting by training loss instead of a few measurements costs ≈ 1.3–1.6× in error, and short-training rankings are unreliable on some PDEs. This is the practical motivation; Article 1's *results* are not reused as review evidence.

**Provisional contribution** (to confirm after the search, not claimed yet):
1. The first documented, reproducible search and map of automatic architecture/hyperparameter optimisation for PINNs, with a focus on evolutionary and stochastic methods.
2. A quantitative audit of evaluation protocols, e.g. "x of N studies select with the reference solution", "y of N report more than one search run".
3. A reporting checklist adapted to PINNs.

If the corpus turns out to be very small (< ~15 eligible studies), the review is reframed as a "critical review with documented search", and the audit numbers are reported as counts without percentages.

## 3. Review questions

- **RQ1 (methods).** Which algorithms (evolutionary, swarm, other population-based, Bayesian/TPE, random/grid, multi-fidelity/Hyperband, gradient-based NAS, LLM-guided) are used to optimise PINN architectures and hyperparameters? Which search-space elements do they cover (depth, width, activation, connectivity, optimiser and learning rate, loss weights, collocation points/sampling, training schedule)?
- **RQ2 (evaluation protocols).** How are these methods evaluated?
  - Selection criterion: is the reference/exact solution used for selection (leakage)?
  - Budget definition and equality across methods.
  - Baselines used.
  - Independent search runs and retraining seeds.
  - Statistical analysis.
  - Benchmark PDEs and test metric.
  - Code availability.
- **RQ3 (evidence).** For which PDE classes and under which budgets is there evidence that evolutionary/stochastic search beats default configurations and simpler baselines (random search, TPE/BO)? How strong is that evidence, as rated by the RQ2 audit?
- **RQ4 (gaps).** Which open problems follow from RQ1–RQ3?

## 4. Eligibility criteria

**Include** a study if all of the following hold:

| | Criterion |
|---|---|
| I1 | The model is a physics-informed neural network: the training loss contains a residual of a differential equation (PINN and close variants, e.g. VPINN, XPINN, cPINN, physics-informed operator networks — marked as a subgroup). |
| I2 | At least one **architecture or training hyperparameter** is chosen by an **automatic search procedure**: any of evolutionary, swarm, DE, CMA-ES, BO/TPE, random, grid, Hyperband/successive halving, gradient NAS, RL, LLM-guided. |
| I3 | Empirical results of the search are reported. |
| I4 | Language: English or Russian. |
| I5 | Period: 01.01.2017 – date of search. |
| I6 | Type: journal article, conference paper, or preprint (arXiv etc.). Preprints are included because the field is young, and flagged in all tables. |

**Exclude:**

| | Criterion |
|---|---|
| E1 | Data-driven neural networks without a physics residual in the loss, even if applied to PDE data. The distinction PINN vs data-driven network is preserved. |
| E2 | Evolutionary/stochastic optimisation of network **weights only** (e.g. CMA-ES instead of Adam), with no architecture/hyperparameter search → recorded as "context", not in the audit. |
| E3 | Loss weights adapted **during training** by a rule (gradient balancing, NTK, self-adaptive weights) without an outer search → context. |
| E4 | Manual tuning or a one-factor-at-a-time sensitivity study without an automatic search procedure. |
| E5 | Reviews, perspectives, theses without new results → used for snowballing and discussion, not in the audit. |
| E6 | Duplicate reports of the same study: keep the most complete version (journal over preprint), link the others. |

## 5. Information sources and search

| Source | How | Who runs it |
|---|---|---|
| OpenAlex (title + abstract) | API, script `review_search.py` | Author, in Google Colab |
| Semantic Scholar (bulk search) | API, same script | Author, Colab |
| arXiv (abstract field) | API, same script | Author, Colab |
| eLibrary.ru (Russian literature) | Manual, fixed queries (§5.2), results exported | Author, browser (login needed) |
| Google Scholar | Backward and forward snowballing of 4 seed papers: Kaplarević-Mališić 2023; Auto-PINN; Wong et al. 2025; Buzaev 2024 | Author + Claude |

The search date, query strings, number of hits per source and the raw files are recorded (PRISMA flow).

### 5.1 English query (concept blocks, A AND B)
- **A (PINN):** "physics-informed neural network(s)" OR "physics informed neural network(s)" OR PINN OR PINNs.
- **B (search):** "hyperparameter optimization/optimisation" OR "hyper-parameter" OR hyperparameter(s) OR "neural architecture search" OR "architecture search" OR AutoML OR "genetic algorithm" OR evolutionary OR neuroevolution OR "differential evolution" OR "particle swarm" OR CMA-ES OR "Bayesian optimization/optimisation" OR "random search" OR Hyperband OR Optuna OR "tree-structured Parzen".

The exact strings for each API are in the script.

### 5.2 Russian query (eLibrary)
- («физически информированн*» OR «нейронн* сет* с учетом физик*» OR PINN) AND (гиперпараметр* OR архитектур* OR генетическ* OR эволюцион* OR «роя частиц» OR «байесовск* оптимизац*»).
- Search in title, abstract and keywords.

## 6. Selection process

1. Deduplication by DOI, arXiv ID and normalised title (script).
2. **Title/abstract screening.** Claude pre-screens every record with a reason code (I1–I6, E1–E6). The author independently screens a random 20 % sample plus all "uncertain" records. Agreement (Cohen's κ) is reported; disagreements are resolved by the author.
3. **Full-text screening** of all records that pass, with the same codes, by the author. Claude extracts data from the full texts the author supplies.
4. AI assistance in screening and extraction is **disclosed** in the article (method section and acknowledgements).

## 7. Data extraction (audit form, `Extraction_Form.csv`)

Each item is coded *reported / not reported* rather than guessed.

| Group | Fields |
|---|---|
| Bibliographic | ID, authors, year, venue, type (journal/conf/preprint), DOI/arXiv |
| Problem | PDEs, dimension, forward/inverse, exact/reference solution available |
| Search space | depth, width, activation, connectivity/skip, optimiser, lr, epochs/schedule, loss weights, collocation number/sampling, other; size (discrete/continuous) |
| Method | search algorithm family, specific algorithm, multi-fidelity (y/n, how), surrogate (y/n), multi-objective (y/n, objectives) |
| **Selection criterion** | training loss / held-out residual / validation data from solution / **reference solution error (leakage)** / not reported |
| **Budget** | unit (trials, epochs, steps, GPU-h); value; equal across compared methods (y/n/unclear) |
| **Baselines** | default/manual, random, grid, BO/TPE, other EA, none |
| **Repetition** | independent search runs (n); retraining seeds of the final model (n); variability reported (y/n) |
| **Statistics** | test used (none / named test); multiple-comparison correction (y/n) |
| Results | test metric; headline claim; improvement vs best baseline (as reported) |
| Reproducibility | code public (y/n), hardware, runtime reported |

## 8. Appraisal of evaluation quality (not exclusion)

Eight yes/no items, derived from Lindauer & Hutter (2020) and Bischl et al. (2023), adapted to PINNs:

1. Selection does not use the reference solution.
2. The budget is stated in a hardware-independent unit.
3. Compared methods have equal budgets.
4. A random-search baseline is included.
5. A strong model-based HPO baseline (BO/TPE/SMAC etc.) is included.
6. There is more than one independent search run.
7. Variability is reported and/or a statistical test is used.
8. Code is available.

The score is reported per study and summarised. It is used to weigh evidence in RQ3, **not** to exclude studies.

## 9. Synthesis
- Descriptive counts and cross-tabulations: method family × search-space element; method × appraisal items; year trend.
- Evidence map table (RQ3): PDE class × method × strongest baseline beaten × appraisal score.
- Narrative critical synthesis per method family.
- Gap table in the project format (problem / approaches / studies / strengths / limitations / uncertainty / potential contribution / evidence needed).
- PRISMA flow diagram. Reporting follows PRISMA-ScR (Tricco et al. 2018).

## 10. Target journal (TBD)
- Not the Perm journal, which will receive Article 1, so the two papers do not compete in the same review cycle.
- Candidates from `Journal_Targets_Study3.md`:
  - «Искусственный интеллект и принятие решений» (free; reviews in scope? UNVERIFIED);
  - «Программные системы: теория и приложения»;
  - «Вестник ВГУ. САИТ».
- Check that review articles are accepted before choosing.

## 11. Timeline (provisional)
| Week | Deliverable |
|---|---|
| 1 | Protocol approved → v1.0; search run in Colab; eLibrary search; PRISMA numbers |
| 2 | Title/abstract screening + κ sample; full-text list; author obtains full texts |
| 3 | Extraction and appraisal; tables |
| 4 | Synthesis and gap table; figures (PRISMA, evidence map) |
| 5 | Manuscript (Russian), reference check, journal formatting |

## 12. Methodological references (verification status)
| Reference | Status |
|---|---|
| Tricco A. C. et al. PRISMA Extension for Scoping Reviews (PRISMA-ScR). Annals of Internal Medicine. 2018. P. 467–473. doi 10.7326/M18-0850 | Verified (White Rose repository record); volume/issue to confirm: 169(7) from memory |
| Page M. J. et al. The PRISMA 2020 statement. BMJ. 2021;372:n71. doi 10.1136/bmj.n71 | Title verified (repository listings); volume/DOI from memory, to confirm |
| Lindauer M., Hutter F. Best Practices for Scientific Research on Neural Architecture Search. JMLR. 2020;21(243):1–18 | Verified (jmlr.org) |
| Bischl B. et al. Hyperparameter optimization: Foundations, algorithms, best practices, and open challenges. WIREs Data Mining and Knowledge Discovery. 2023;13(2) | Title/journal/volume verified (LMU repository); article no. e1484 and doi 10.1002/widm.1484 from memory, to confirm |
| Wong J. C. et al. Evolutionary optimization of physics-informed neural networks: Evo-PINN frontiers and opportunities. IEEE CIM. 2025. doi 10.1109/MCI.2025.3607749 | Verified earlier (Study 3); volume/pages unverified |

## 13. Decisions needed from the author
1. Approve the scope (§4), especially: include preprints (I6); include BO/random/grid/gradient NAS alongside evolutionary methods (I2). Recommended: yes — without them RQ3 cannot compare against baselines.
2. Approve AI-assisted pre-screening with the author's 20 % check and disclosure (§6).
3. Run the search script in Colab and do the eLibrary search.
