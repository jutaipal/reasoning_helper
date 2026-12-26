# Structural transfer and worked examples
Restored concise version of v5 notes.

## Seed-conditioned alignment
Jolma et al., Cell 152:327–339 (2013), Fig. 1b, doi:10.1016/j.cell.2012.12.009. BARHL2 seed TAATTG defines six wildcard classes (a 6×6 wildcard-query-by-position matrix where only the six diagonal cells `(j,j)` are unconstrained). Five positions per class are fixed by selection; only the wildcard is unconstrained. Conventional alignment consequently resembles the seed even in cycle 0. Under a uniform independent library, equal pooling of wildcard classes including exact matches yields seed frequency 7/8; counting distinct strings within Hamming distance one yields 16/19. These are different sampling conventions, not empirical panel estimates. Comparing a pooled alignment against a matched cycle-0 null diagnoses imposed structure under the *global* null (no binding anywhere), but does **not** recover unbiased position-specific affinities when other positions have non-uniform binding (see the 16-fold spurious anti-preference counterexample in THEORETICAL_FOUNDATIONS.md); for quantitative position-specific estimation, use the diagonal conditional slice (normalised against cycle-0 counts of the same diagonal slice when background is non-uniform). The author reports repeated first-pass human and AI errors; controlled rates are unknown. The original supplied panel is not reproduced here pending reuse-rights review.

## UMI
Original molecule count M and distinct sequence class count K differ. Sequence deduplication estimates K, not M. UMIs can help identify M under appropriate labelling, collision and error assumptions. Transfer to copies versus titles or events versus event categories; if K is the target, the conclusion differs.

## Proposed benchmark
Test initial accuracy, correction, transfer to unfamiliar structural equivalents, rejection of superficial near-matches and delayed recurrence in fresh contexts. Randomise vocabulary and order; keep test templates separate from guide examples. Compare no-guide, example-only and abstract-rule conditions under matched budgets. Record model/version, prompts and seeds where supported. Not yet run.
