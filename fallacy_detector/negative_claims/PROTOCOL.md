# Are negative claims in the literature supported? A first look, 2026-12-25

**Question (from the author).** Is what remains to be discovered hidden behind failures of judgement? If so, claims that something has no role should often rest on weak arguments, and some should be worth reopening.

**Planned test, not done.** Compare the arguments of negative claims later overturned with those that held up, 20 each, scored without knowing which. Phrase searches find almost no labelled reversals: "previously thought to be dispensable" has 5 hits in all of Europe PMC's indexed abstracts. Reversals are rarely announced, so a matched set cannot be drawn this way. This is itself a selection problem: the overturned cases are largely invisible, so the rate at which negative claims fail cannot be estimated from the literature's own wording.

**What was done instead.** 130 papers from 1995-2010 with "dispensable" in the title and a molecular term (PubMed, title rule, not chosen by hand); 124 abstracts retrieved, 60 of them stating a negative claim. `score_negative_claims.py` counts five weak-evidence patterns, written before the matches were seen: a single condition; no phenotype observed; paralogues or family members present and untested; non-significance; reporter or overexpression only; one time or stage only.

**Result.** 42 of 60 carry at least one pattern, 24 carry two or more: single condition 22, no phenotype 19, redundancy untested 15, reporter only 12, one stage 9. This is a count of how the claims are argued, not evidence that any is wrong.

**Limits.** Abstracts only, so the full papers may answer these objections; the author of this list also chose the patterns; the search covers one word in one period; many of these questions have since been settled either way, which was not checked. The counts say nothing about how often such claims turn out to be false, which is the quantity that matters and which this literature cannot supply.

## Correction, same day: the score does not measure what it claims

The author objected that these claims read as properly qualified. A second pass agrees, and the first result above should not be used.

- Of the 42 flagged claims, 14 were flagged by a phrase in their own title, that is, by the authors' own statement of scope ("dispensable for viral replication in tissue culture"). The more carefully a claim is bounded, the more patterns it collects.
- A separate measure of overreach, a negative conclusion in a sentence carrying no scope, fires on 2 of 60; reading both, the scope is present in wording the regular expression does not recognise. So the rate of claims reaching past their evidence is near zero in this sample.
- The remaining 28 flags come from the abstract alone, where such phrases mostly describe what was done. Naming the system you worked in is not a fault.

**What the score actually counts:** the kind of experiment performed, not the distance between a claim and its support. A detector for this has to compare the scope of the claim with the scope of the evidence and report only the gap.

**The deeper selection problem.** Searching for "dispensable" selects authors who already think in bounded terms, since the word itself names a bounded result. A claim that dismisses something real is more likely to say "has no role", or to omit the possibility entirely, and an omission leaves nothing to search for. The failure this repository was written about is largely invisible to text search of the literature, which is why the case that prompted it was a statement in conversation and not in a paper.

**Still open, and not tested here:** whether negative claims that are properly scoped are nonetheless read by later authors, and by language models, as though they were unscoped. That is a claim about readers, not writers, and it can be tested directly by giving a scoped abstract to a reader and asking what it rules out.
