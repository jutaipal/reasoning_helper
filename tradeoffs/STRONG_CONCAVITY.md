# T002: Quantitative approach to Pareto optimality

Date: 2026-12-21. Analytical extension; no novelty claim. Let k≥1 objectives f_i: R^n→R be maximised, all differentiable, with common strong concavity constant m>0 and gradient Lipschitz constant L≥m. Work in unconstrained Euclidean space. These hypotheses include distinct positive-definite quadratic Hessians and are substantially stronger than general differentiability.

## Results and proofs

For p in the probability simplex, let F_p=Σ p_i f_i, x_p=argmax F_p, and G_p(x)=F_p(x_p)−F_p(x). Each scalarisation has a unique maximiser since it is strongly concave and coercive. Let C(x)=conv{∇f_i(x)}, and define γ(x)=max_{||v||≤1} min_i ∇f_i(x)·v.

**Lemma 1 (common improvement margin).** γ=dist(0,C). Proof: Let q be the closest point of C to 0. The projection inequality gives q·(g−q)≥0 for every g∈C. If q≠0, v=q/||q|| yields min_i g_i·v≥||q||. For any admissible v, min_i g_i·v≤q·v≤||q||. If q=0, the upper bound is zero and v=0 attains it. Thus γ=min_p ||∇F_p(x)||.

**Theorem 1 (distance to the Pareto set).** Write S={x_p:p∈Δ_k}. S is exactly the Pareto-efficient set. Every x_p is efficient because any dominating point y≠x_p would satisfy F_p(y)≥F_p(x_p), contradicting uniqueness; this also works with zero weights. Conversely any efficient point must have no strict common first-order improvement direction; Lemma 1 then yields a p with ∇F_p=0, so x=x_p. For every x,

    m dist(x,S) ≤ γ(x) ≤ L dist(x,S).

Proof: strong monotonicity of −∇F_p and Cauchy–Schwarz imply ||∇F_p(x)||≥m||x−x_p||; Lipschitz continuity implies ||∇F_p(x)||≤L||x−x_p||. Minimise both inequalities over p. No genericity or random gradient assumption is required.

**Theorem 2 (optimality-gap sandwich).** Let δ(x)=min_p G_p(x). Then

    γ(x)^2/(2L) ≤ δ(x) ≤ γ(x)^2/(2m).

Proof: the smoothness bound at x+∇F_p(x)/L gives G_p≥||∇F_p(x)||²/(2L). Maximising the strong-concavity upper quadratic bound around x gives G_p≤||∇F_p(x)||²/(2m). Minimise each inequality over p. For common isotropic quadratic curvature m=L, both bounds are equalities. Note δ is the *smallest* scalarised gap, not the gap for every weighting.

**Theorem 3 (guaranteed finite simultaneous gain).** Even without concavity, if all gradients are L-Lipschitz and γ>0, take v=q/||q|| from Lemma 1 and t=γ/L. Then smoothness gives

    f_i(x+tv)−f_i(x) ≥ tγ − Lt²/2 = γ²/(2L)

for every i. Thus a positive margin is not just an infinitesimal diagnostic; it bounds a feasible simultaneous improvement for smooth unconstrained objectives. At γ=0 this says nothing about second-order improvement.

## Dimension and optimisation

For equal isotropic quadratic curvature, write x=a+u+w, with a in the affine span of optima, u in its parallel linear space of dimension d≤min(k−1,n), and w orthogonal to it. The common avoidable loss is ||w||²/2 for curvature 1. Under isotropic centred Gaussian displacement, ||w||²/||u+w||² is Beta((n−d)/2,d/2) for 0<d<n. Mean (n−d)/n; variance 2d(n−d)/(n²(n+2)). The limiting d=0 and d=n cases are deterministic 1 and 0 (for nonzero displacement).

For gradient flow of the mean of these equal-curvature quadratics, x(t)=a_mean+e^(−t)(x(0)−a_mean). Since S is convex and contains a_mean, dist(x(t),S)≤e^(−t)dist(x(0),S); applying the same result from any later time proves monotonic exponential upper decay of γ. This is a particular trajectory theorem, not a statement about arbitrary optimisation algorithms.

For general strongly concave objectives, Theorems 1–2 imply that γ→0 along any sequence approaching S, but **not** monotone decay along all optimisation trajectories. Ambient n alone gives no probability statement about gradient geometry. Constraints, nonconvexity, poor scaling and correlated objectives can invalidate the simple heuristic. A zero first-order margin can occur at a dominated stationary point outside the strong-concavity assumptions.

## Relevance to reasoning

Before accepting an apparent speed/accuracy trade-off as fundamental, look for improvements in both objectives through architecture, information representation or scheduling. Strong-concavity results justify the optimality–margin connection within a specific mathematical class, not the assumption that real AI architectures belong to that class.

## Next stages

- Verify Lemma 1 and the distance and gap inequalities in Lean using Mathlib projection, convexity and smoothness lemmas. No Lean installation was available for the present work.
- Review prior work on Pareto-stationarity measures, multiobjective error bounds and steepest descent; do not claim originality without this review.
- Investigate quantitative gradient correlations and effective dimension in nonlinear and constrained systems. Construct counterexamples to monotonic margin decay. Compare fixed weighted objectives against simultaneous-improvement algorithms.
