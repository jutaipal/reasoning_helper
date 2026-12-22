# Generative reasoning: theoretical foundations
Restored concise version of the earlier v5 notes; elementary derivations, not novelty claims.

## Imposed versus discovered information
For null observations X, selection event A and representation T, use the conditional null distribution of T(X) given A. Repeat adaptive selection under the null or validate independently. For a uniform library of length L conditioned on Hamming distance at most one from a seed, there are 1+3L distinct strings; the seed nucleotide frequency at each position is (3L−2)/(3L+1), or 16/19 for L=6. Counting only the wildcard position conditional on the other positions matching gives 1/4. Real libraries require selection-matched backgrounds.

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
If $b>0$, the signs of $a/b-1$ and $a-b$ agree, including ties. If $b<0$, the signs reverse. Hence for all positive neighbour scores, the tests $f(v)/f(w)\ge1$ and $f(v)-f(w)\ge0$ identify exactly the same local maxima; the analogous tests with $\le$ identify exactly the same minima. This holds for any neighbourhood and any realised noisy scores satisfying positivity. At $b=0$ the ratio is undefined, while the difference remains well-defined. Signed scores can be compared directly by subtraction without changing conventions. This proves equivalence of extrema locations for pairwise comparisons of the original scalar field, not equivalence of extrema or rankings of ratio and difference score fields themselves.

**Noise propagation.** For measurements $A=a+e_A$, $B=b+e_B$, the difference has exact variance $\sigma_A^2+\sigma_B^2-2\sigma_{AB}$, where $\sigma_{AB}=\operatorname{Cov}(e_A,e_B)$. For $b\ne0$ and sufficiently small errors relative to the denominator, first-order expansion gives
$$
A/B\approx a/b+e_A/b-ae_B/b^2,
$$
and therefore
$$
\operatorname{Var}(A/B)\approx \sigma_A^2/b^2+a^2\sigma_B^2/b^4-2a\sigma_{AB}/b^3.
$$
This is a local approximation, not valid when the denominator can approach or cross zero; ratios can be unstable or even lack finite moments. For a fixed additive noise scale, a small uncertain denominator can greatly amplify error. For example $(a,b)=(2,1)$ and $(110,100)$ have differences $1,10$ but ratios $2,1.1$, reversing their strength ranking. Difference-based comparisons avoid the singularity and preserve absolute contrast; relative effects or multiplicative error models may instead justify ratios. Differences are not automatically optimal or variance-normalised.

**Layered instruction.** Discovery: use inexpensive, robust comparisons and seed features from extrema where applicable; prefer subtraction when the comparison is equivalent. Formalisation and verification: specify the estimand and model $Y_i=\theta_i+S_i+\varepsilon_i$ (value, structured error, uncorrelated measurement-specific residual), check covariance, validate residual assumptions and select any further scoring or standardisation accordingly. Equivalence of pairwise comparisons is exact; improved feature recovery from difference-based ranking in particular applications is an empirical question.
