# Are negative claims in the literature supported? A first look, 2026-12-25

**Question (from the author).** Is what remains to be discovered hidden behind failures of judgement? If so, claims that something has no role should often rest on weak arguments, and some should be worth reopening.

**Planned test, not done.** Compare the arguments of negative claims later overturned with those that held up, 20 each, scored without knowing which. Phrase searches find almost no labelled reversals: "previously thought to be dispensable" has 5 hits in all of Europe PMC's indexed abstracts. Reversals are rarely announced, so a matched set cannot be drawn this way. This is itself a selection problem: the overturned cases are largely invisible, so the rate at which negative claims fail cannot be estimated from the literature's own wording.

**What was done instead.** 130 papers from 1995-2010 with "dispensable" in the title and a molecular term (PubMed, title rule, not chosen by hand); 124 abstracts retrieved, 60 of them stating a negative claim. `score_negative_claims.py` counts five weak-evidence patterns, written before the matches were seen: a single condition; no phenotype observed; paralogues or family members present and untested; non-significance; reporter or overexpression only; one time or stage only.

**Result.** 42 of 60 carry at least one pattern, 24 carry two or more: single condition 22, no phenotype 19, redundancy untested 15, reporter only 12, one stage 9. This is a count of how the claims are argued, not evidence that any is wrong.

**Limits.** Abstracts only, so the full papers may answer these objections; the author of this list also chose the patterns; the search covers one word in one period; many of these questions have since been settled either way, which was not checked. The counts say nothing about how often such claims turn out to be false, which is the quantity that matters and which this literature cannot supply.
