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
