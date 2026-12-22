# T004 — Path-independent reasoning

2026-12-22. Analytical pilot, not a novelty claim. Companion to INFORMATION_LOSS.md.

## 1. Semantic criterion

Let X be admissible states, A a set of explicit assumptions restricting X, and q:X→Y a uniquely specified target. A reasoning path P consists of a representation T_P:X→Z_P and decoder h_P:Z_P→Y. It is sound for q iff h_P∘T_P=q on X. Any two sound paths therefore agree. Conversely agreement alone does not establish soundness: both may share the same bias. A decoder exists iff q is constant on each fibre of T_P (T003). Thus a path that merges states with different target values cannot be universally sound, regardless of subsequent computation.

## 2. Irreversible loss theorem

For deterministic successive representations T_1,...,T_n, equality of two intermediate representations implies equality at every subsequent stage. Proof by induction using substitution. If the target distinguishes the original states, no downstream decoder can be correct for both. External evidence or retained side information changes the representation and may restore distinguishability; iteration alone cannot. For bounded scalar targets, the fibre diameter cannot decrease along a deterministic coarsening path when evaluated on the same original state: each successive fibre contains its predecessor. Consequently the minimax absolute error D/2 cannot decrease. This concerns information available to an ideal decoder, not the practical performance of a bounded reasoner.

## 3. Path independence without requiring identical intermediate states

Let representations T_i:X→Z_i label nodes of a directed graph. A valid edge e:i→j is a map f_e satisfying f_e∘T_i=T_j. Along any path from i to j, composition F satisfies F∘T_i=T_j by induction. Hence all paths with the same endpoints agree on reachable inputs T_i(X). Conversely an edge of this type exists exactly when T_i(x)=T_i(y) implies T_j(x)=T_j(y). Proof by defining the edge on each nonempty fibre. This gives a local test for global path consistency, provided node semantics are fixed and every edge is verified. It does not require arbitrary operations to commute. Different target representations or different assumptions need not agree.

## 4. Logical closure and confluence

For a finite universe of propositions U and sound inference rules, let C(S) add all immediate consequences to S⊆U. If C is monotone and inflationary, iteration reaches the least fixed point containing S in at most |U\S| strict expansions. Proof: each strict expansion adds an element; induction shows every iterate is contained in any fixed point containing S. Any exhaustive asynchronous rule schedule that terminates only when no rule adds a consequence reaches the same closure, provided rules are monotone and all additions are sound relative to the rule system. This is completeness relative to those rules, not necessarily semantic completeness. Premature stopping may be path dependent; nonmonotone revision requires different theory. For general rewriting, investigate Church–Rosser confluence and Newman's lemma (termination plus local confluence implies confluence); these are established results, not novel claims.

## 5. Counterexamples and boundaries

- Invertible maps f(x)=x+1 and g(x)=2x do not commute. Information preservation alone is insufficient for arbitrary reordering.
- From p, p→q, q→r, a one-pass rule order can miss r; saturation recovers it. This models iteration failures without asserting their prevalence in scientific reasoning.
- Taking the limit of (t,t²) before division loses relative rate information. Different approach paths to (0,0) give different ratio limits because no unique joint limit exists. This is not a contradiction in mathematics.
- Two biased estimators can agree exactly. Path agreement is a diagnostic, not proof of truth.
- A proof system may reject some manipulations because they are undefined or unsound. Such restrictions can be essential; the hypothesis to test is whether ostensibly equivalent admissible derivations conceal asymmetric assumptions or information loss, not that all paths must be accepted.

## 6. Proposed evaluation

Generate paired derivations with known semantics: valid alternative orders, invalid coarsening, noncommuting operations, differing assumptions, incomplete closure, and shared wrong conclusions. Independently vary inference depth and information loss. Include benign abstraction and tasks with genuinely nonunique answers. Compare ordinary reasoning, a short path-consistency instruction, and explicit semantic/fibre checks at matched budgets. Hold out structural templates; measure error detection sensitivity, specificity, correct repair, and cost. For real scientific examples, independently annotate assumptions and targets before judging disagreement; synthetic susceptibility is not prevalence.

Next: formalise sections 1–4 in Lean, review abstract interpretation, confluence and sufficient statistics literature, and investigate whether alternative derivations can be selected to maximise independent error detection. No compiler or empirical validation performed in this pilot. Operational prompts unchanged.
