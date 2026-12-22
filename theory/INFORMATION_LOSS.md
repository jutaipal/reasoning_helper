# T003 — Information loss and validity of abstraction

2026-12-22. Analytical exploration; no novelty claim. Objective: prevent systematic reasoning errors without burdening discovery agents with universal formalisation.

## 1. Exact inference through abstraction

Let X be admissible states, T:X→Z a representation and q:X→Y the intended conclusion. There exists h:T(X)→Y with q=h∘T iff T(x)=T(y) implies q(x)=q(y). Necessity follows by substitution; sufficiency follows by defining h(z) as the common q-value on the nonempty fibre T⁻¹(z). Thus information loss is target-relative. Injectivity is sufficient but unnecessary. A counterexample pair with equal representation and unequal conclusions disproves sufficiency.

## 2. Quantitative loss

For real bounded q, define fibre oscillation D(z)=sup_{T(x)=z}q(x)−inf_{T(x)=z}q(x). Under absolute error, the minimax error of any scalar prediction based only on z is D(z)/2: the midpoint of the extrema achieves it, and the triangle inequality gives the lower bound (using approximating sequences if extrema are not attained). Globally the worst-case error is sup_z D(z)/2. This is not an average-case risk bound. For square-integrable random Q=q(X), the minimum mean squared error using Z=T(X) is E[Var(Q|Z)], achieved by E[Q|Z]; follows from conditional expectation orthogonality. Further deterministic coarsening cannot reduce optimal population risk, but can improve finite-sample estimation or computational efficiency.

## 3. Order of operations

For R:X→X, an induced operation r:T(X)→T(X) satisfying T∘R=r∘T exists iff T(x)=T(y) implies T(R(x))=T(R(y)). Proof: apply section 1 to q=T∘R. This is the precise compatibility condition; arbitrary compositions T∘R and R∘T may not even be typed. For a specific downstream target, only its sufficiency is required. Iterative inference is a separate question: a monotone inflationary operator on a finite lattice reaches a fixed point, but one application need not suffice. Test whether abstraction preserves the required closure, rather than assuming all iteration is useful.

## 4. Limits and singularities

For t→0+, paths (t²,t), (t,t), (t,t²) all converge to (0,0), while their ratios converge to 0,1,+∞ respectively. The limit of the pair is insufficient for the limit of the ratio. No single extension of division at (0,0) preserves all these limits. Keeping leading powers and coefficients distinguishes these examples, but does not suffice for all functions (oscillation and cancellation can require more information). Multiplication by zero collapses all finite scalars; cancellation by zero is invalid. Infinity is not intrinsically erroneous: valid limit operations require their own hypotheses.

## 5. Selective information loss

Example: group A has 9/10 successes in stratum 1 and 20/100 in stratum 2; group B has 80/100 and 1/10 respectively. A has higher success rates in both strata (0.9>0.8 and 0.2>0.1), yet lower pooled rate (29/110<81/110). Both calculations are valid but answer different questions. A common stratum weighting preserves the direction; causal interpretation requires further assumptions. Selecting pooling or stratification after seeing the desired direction is a potential source of bias, not evidence of intent. Likewise selecting a favourable asymptotic path or dropping terms without uniform error control can produce a pleasing but unjustified result. Record target, admissible states, transformation and selection rule before examining outcomes where practical. Distinguish genuine mathematical errors from correct mathematics applied to an insufficient model.

## 6. Research and falsification

- Map F42, F43, informative partitions, ecological fallacy and imposed-versus-discovered structure to explicit targets and counterexample fibres. Do not assume all 43 modes reduce to information loss.
- Compare exact representations, sufficient abstractions and insufficient abstractions; include benign information loss and finite-sample regularisation as negative controls.
- Test transfer on held-out structural templates across scientific domains, and separately vary inference depth. Compare no guide, concise heuristic, theorem plus examples, and token-matched controls. Measure sensitivity, specificity, cost and calibration. Synthetic tasks establish susceptibility, not real-world prevalence.
- Formalise the factorisation and induced-operation theorems in Lean; compiler verification pending. Review existing work on sufficient statistics, Blackwell comparison, quotient maps and abstract interpretation before claiming novelty.

Provisional heuristic (not yet added to operational prompts): Preserve distinctions needed for the intended conclusion; before discarding information, seek two admissible states that would become indistinguishable but require different answers. Use the simplest sufficient representation.
