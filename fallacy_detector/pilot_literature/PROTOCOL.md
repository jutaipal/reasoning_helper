# Pilot protocol: error types in published abstracts

Written 2026-12-24, before any coding. The epidemiology and psychology abstracts (16) had already been retrieved and seen; the genomics and machine-learning ones had not.

**Question.** How often do abstracts contain inferences whose stated reason does not support the conclusion, and are these patch-type (F) or standard (S) errors? Exploratory; no confirmatory claim.

**Sample.** PubMed, March 2025, English, with abstract, not tagged as reviews in the query. Four groups: genomics or gene regulation, risk-factor epidemiology, psychology (four journals), machine learning (MeSH major topic; biomedical by construction). First 100 records by publication date (98 for psychology); 8 drawn at random per group with a fixed seed. arXiv was the intended machine-learning source but refused requests. The papers are not named here: the seed, positions, quotations and per-paper codes are held back so that no authors are singled out.

**Unit.** The abstract. One coder (Claude, not blind to field or to the hypothesis).

**Coding.** An inference is a result or design offered in support of a conclusion, recommendation or claim about cause, mechanism, generality or importance. Restating a result is not one.
- unsound: the abstract's own words draw a conclusion that its stated evidence cannot support, and no qualification covers the gap
- unresolved: a gap is visible, but the full paper could close it, or the wording is hedged ("may", "suggest")
- sound: otherwise
Each unsound or unresolved item gets one best-fitting form and an exact quotation, checked by code.

**Categories.** patch only (F without an exact standard equivalent), shared (the five F forms with one: F15, F23, F24, F27, F29), standard only (S). A shared form is always coded with its F number, so S counts exclude them.

**Analysis.** Abstracts with at least one item, per group and category, with Wilson 95% intervals. Paired comparison across abstracts of patch only against standard (shared + S), exact McNemar. Difference between groups: permutation of group labels, 9,999 permutations, seed 11. Reported for unsound only and for unsound plus unresolved. With 8 per group, only very large differences are detectable.
