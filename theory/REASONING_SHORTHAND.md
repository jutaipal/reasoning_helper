# T005 — From established mathematics to reasoning shorthand

2026-12-22. Literature pointers and analytical synthesis, not a novelty claim.

## Prior art

- Blackwell (1951), Comparison of Experiments, pp. 93–102, https://doi.org/10.1525/9780520411586-009; Blackwell (1953), Equivalent Comparisons of Experiments, https://doi.org/10.1214/aoms/1177729032. More informative experiments cannot worsen optimal decision risk. T003 deterministic target factorisation and fibre diameter are elementary special-purpose formulations, not claimed new.
- Cousot & Cousot (1977), Abstract interpretation: a unified lattice model for static analysis of programs by construction or approximation of fixpoints, https://doi.org/10.1145/512950.512973 ; author summary https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml. Especially close prior art: sound abstraction, precision and fixed points. Their asynchronous iteration report https://cs.nyu.edu/~pmc309/COUSOTpapers/IMAG-RR88.shtml relates to T004 closure.
- Newman (1942), On theories with a combinatorial definition of equivalence, Annals of Mathematics 43:223–243. Classical confluence; termination plus local confluence implies confluence. T004 commuting representation diagrams are elementary composition, not a new confluence theorem.
- Johnson-Laird (2010), Mental models and human reasoning, https://doi.org/10.1073/pnas.1012933107. Countermodels and omitted possibilities as sources of systematic reasoning errors. Does not establish AI prompt effectiveness.

## Operational compression

Candidate shorthand (not deployed):
1. Preserve distinctions needed for the conclusion; simplify only when sufficient.
2. Same premises and target, same answer; investigate path disagreement.
3. Seek a counterexample before accepting a generalisation.
4. Propagate new consequences when they can change the answer; stop when stable.

A more precise diagnostic for higher layers: for admissible states x,y, if T(x)=T(y) but q(x)≠q(y), abstraction T cannot determine q. For two paths with scalar estimates a,b and certified absolute errors e_a,e_b relative to the same target, |a−b|≤e_a+e_b by triangle inequality. Thus disagreement beyond the combined error budget falsifies at least one guarantee or the shared-target assumption. Agreement is not confirmation. This elementary inequality gives a cheap quantitative alternative to demanding exact agreement in numerical science.

## Evaluation

Test each shorthand alone, jointly, and against generic check-your-work and token-matched controls. Compare errors prevented per additional token and per second, with independent structural templates, benign abstractions, valid path dependence, and shared wrong answers. Do not require exhaustive alternate derivations on every task. Trigger deeper checks when the target is sensitive to a lossy transformation, singularity, hidden assumption or path discrepancy. Novelty of the synthesis and empirical benefit remain open; no benchmark or Lean verification performed. Existing operational prompts unchanged.
