# Screening and extraction codebook

## Title/abstract codes (`title_abstract_decisions.csv`, column `code`)

| Code | Meaning | Goes to full text? |
|---|---|---|
| C | Core: the study proposes, studies or compares an automatic architecture or hyperparameter search for PINNs | yes |
| U | Use: a PINN application that uses an automatic search (BO, Optuna, grid, PSO, …) as one routine step | no (counted, not audited; amendment A1) |
| QC | Uncertain, possibly core | yes |
| QU | Uncertain, possibly use only | no |
| X1 | Not a PINN / no physics residual in the loss | no |
| X2 | No automatic architecture/hyperparameter search | no |
| X3 | Evolutionary/swarm method trains the network weights only | no (context) |
| X4 | Loss weights adapted during training by a rule, no outer search | no (context) |
| X5 | Review, perspective or tutorial | no (background) |
| X6 | PINN used as a surrogate inside optimisation of a physical design or parameters | no |
| X8 | Code or data deposit (linked to its parent study where possible) | no |
| DUP | Duplicate report of a study already in the set | no |

## Full-text decisions (`fulltext/extraction.csv`)

`ft_decision` = include / exclude / not retrieved. Exclusion reasons: manual or one-factor tuning (no automatic search); weights or in-training adaptation only; not a PINN; search used only as a comparison tool; duplicate.

## Selection criterion (`selection_criterion`)

| Code | Meaning |
|---|---|
| REF | The reference (exact, analytical or numerical) solution used for evaluation is also used at some selection stage: search objective, final choice, or best-of-several-runs |
| TL | Training loss / residuals on training points |
| HR | Residual on held-out collocation points |
| MD / VD | Held-out measured data / validation split |
| proxy | Training-free score |
| NR / unclear | Not reported |

For REF studies, `audit_coded.csv` column `ref_subtype` gives the severity: *search objective* (error against the reference is part of the search objective, 18), *final choice / reference variant only* (search is leakage-free but the final configuration or a reference variant is chosen with the reference, 3), *separate validation subset of reference solution* (2).

Other audited fields: `equal_budget`, `baselines`, `n_search_runs`, `stat_test`, `code`. Each is coded as reported in the paper; nothing is inferred.

## Protocol amendments made during screening

- **A1.** Split of includes into C (core) and U (use). Only C/QC records proceed to the full-text audit.
- **A2.** Records whose title and abstract contain neither search-method nor HPO terms were screened on title; those with optimisation-related title words were inspected individually. Records without abstracts were judged on titles.
- **A3.** Code X6 added (PINN as surrogate in design/inverse optimisation), the most frequent false positive.
