# Generative reasoning: theoretical foundations
Restored concise version of the earlier v5 notes; elementary derivations, not novelty claims.

## Imposed versus discovered information
For null observations X, selection event A and representation T, use the conditional null distribution of T(X) given A. Repeat adaptive selection under the null or validate independently. For a uniform library of length L conditioned on Hamming distance at most one from a seed, there are 1+3L distinct strings; the seed nucleotide frequency at each position is (3L−2)/(3L+1), or 16/19 for L=6. Counting only the wildcard position conditional on the other L−1 positions matching (the diagonal cells `(j,j)` of the L×L wildcard-query-by-position table) gives 1/4. Real libraries require selection-matched backgrounds within each conditional slice.

**Crucial distinction (null test vs. unbiased estimator):** Comparing a *pooled* Hamming-≤1 alignment against its matched cycle-0 null validly tests the global sharp null (no binding anywhere), but does **not** generally recover position-specific affinities once other positions have non-uniform binding. *Counterexample:* for seed `TAATTG` (L=6), suppose positions 1, 3, 4, 5, 6 are rigidly specific (zero weight for mismatches) while position 2 is completely degenerate (`A,C,G,T` equal weight 100). Pooled Hamming-≤1 reads contain only `TNATTG`, giving uniform `(1/4,1/4,1/4,1/4)` at position 2. Dividing by the matched uniform cycle-0 pooled null `(16/19, 1/19, 1/19, 1/19)` yields apparent relative affinities `A: 1, C: 16, G: 16, T: 16`—manufacturing a 16-fold anti-preference against `A` at a neutral position (and a 3.5-fold anti-preference under equal pooling of the 6 wildcard classes, where cycle-0 is `7/8` vs. `1/24` and observed is `2/3` vs. `1/9`). Selection at positions k≠j alters the stratum weights of the pooled alignment; only the diagonal conditional slice (`TNATTG`, normalised by cycle-0 counts of the same slice if the library is non-uniform) isolates position 2.

## Dependence
For N equal-variance observations, Var(mean)=σ²[1+(N−1)ρ̄]/N, where ρ̄ is average pairwise correlation. N=1,000,000 and ρ̄=0.0001 give effective N≈9,901 for the mean. Common-mode uncertainty need not vanish. Zero covariance is not independence.

## Randomised discovery
At baseline (0,0), individual flips cannot distinguish f(x)=x₁x₂ from zero. Simultaneous perturbations can. For independent uniform sign-vector designs and bounded |Y|≤B, estimate each prespecified Walsh coefficient β_S=E[Y∏x_j] by its sample average. Hoeffding and a union bound give P(max error≥ε)≤2M exp(−mε²/(2B²)) for M features and m independent experiments. Thresholding at ε recovers the catalogue when all nonzero coefficients exceed 2ε and errors are strictly below ε. No independence of coefficient estimates is needed. Rare high-order interactions, inadequate catalogues and dependent designs can defeat recovery.

## Generative complexity
K(G(x))≤K(x)+K(G)+O(1) for computable deterministic G. DNA of length L carries at most 2L bits in nucleotide identities. Possible interactions are not independently encoded interactions; environmental inputs and stochasticity can add information. Neither low description length nor low intrinsic dimension should be assumed without evidence.

Compare random, factorial, one-factor and adaptive designs at matched costs; measure prediction, mechanism recall and false features. These tests are proposed, not run.

## Extrema, feature extraction and noise-robust comparisons (F43)

Let $f:V\to\mathbb R$ be a scalar feature score on a domain with a specified neighbourhood $N(v)$ (e.g. adjacent k-mers or graph features). A local maximum satisfies $f(v)-f(w)\ge 0$ for every $w\in N(v)$; a local minimum reverses the inequality. Strict extrema use strict inequalities. These extrema can seed downstream feature extraction.

**Proposition.** For any real $a$ and nonzero $b$,
$$
a/b-1=(a-b)/b.
$$
If $b>0$, the signs of $a/b-1$ and $a-b$ agree, including ties. If $b<0$, the signs reverse. Hence for any positive realised scores, the unweighted pairwise events $\{A/B>1\}$ and $\{A-B>0\}$ are **identical events in probability space** and therefore identify the exact same local maxima with identical noise behaviour (though subtraction avoids division-by-zero singularities at $b=0$ and sign reversals when $b<0$). Noise robustness diverges only when **magnitudes** are scored, ranked, thresholded or averaged (e.g. ranking peak strength by $a/b$ vs. $a-b$, or computing enrichment ratios $c_k/c_0$ with small noisy denominators), where the two operations define *different* statistics rather than equivalent comparisons.

**Noise propagation and variance-stabilised contrasts.** For measurements $A=a+e_A$, $B=b+e_B$, the difference has exact variance $\sigma_A^2+\sigma_B^2-2\sigma_{AB}$, where $\sigma_{AB}=\operatorname{Cov}(e_A,e_B)$. For $b\ne0$ and sufficiently small errors relative to the denominator, first-order expansion gives
$$
A/B\approx a/b+e_A/b-ae_B/b^2,
$$
and therefore
$$
\operatorname{Var}(A/B)\approx \sigma_A^2/b^2+a^2\sigma_B^2/b^4-2a\sigma_{AB}/b^3.
$$
This is a local approximation, invalid when $B$ can approach or cross zero; unregularised ratios can explode or lack finite moments. Match the contrast to the noise model and estimand rather than substituting subtraction blindly:
- **Additive constant-variance noise** ($\sigma_A=\sigma_B=\sigma$): $a-b$ has constant variance $2\sigma^2$ and avoids small-denominator blowup.
- **Poisson count noise** ($\sigma_A^2=a, \sigma_B^2=b$, e.g. k-mer counts in SELEX): raw $a-b$ has variance $a+b$, so $(1020,1000)$ has a larger difference ($20$) than $(110,100)$ ($10$) yet a *smaller* Poisson $z$-score $(a-b)/\sqrt{a+b}$ ($0.445$ vs. $0.690$, even below $(2,1)$'s $0.577$). Variance-stabilising $\sqrt{a}-\sqrt{b}$ (asymptotic variance $\approx 1/2$), Poisson $z$-scores, or regularised/pseudocounted log-ratios account for count scaling while preventing zero-denominator singularities.
- **Multiplicative scale/batch error** ($Y_i = c\,\theta_i(1+\eta_i)$): ratios or regularised log-differences $\log(a+\epsilon)-\log(b+\epsilon)$ cancel the shared scale $c$, whereas raw $a-b$ remains confounded by $c$.

**Layered instruction.** Discovery: use inexpensive, noise-robust contrasts, avoid unregularised division by small or zero-prone denominators, and seed features from local extrema where applicable. Formalisation and verification: specify the estimand and measurement model—in the additive case $Y_i=\theta_i+S_i+\varepsilon_i$ with $\operatorname{Cov}(\varepsilon_i,\varepsilon_j)=0$ ($i\neq j$) **and** $\operatorname{Cov}(\varepsilon_i,S_j)=0$ (and $\operatorname{Cov}(\varepsilon_i,\theta_j)=0$ if $\theta$ is random), or the appropriate multiplicative/count generative model when errors scale with signal—test residual decorrelation, and choose contrasts accordingly.
