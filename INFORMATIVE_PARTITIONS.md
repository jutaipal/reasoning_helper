# Informative partitions and statistical aggregation
Restored concise version of v6 notes.

Var(mean)=sum(Cov(X_i,X_j))/n². Independent equal-variance errors give σ²/n; common bias does not vanish. Standard error describes estimator uncertainty, not individual observation error.

At identical depth and observation model, (X,Z) with partition labels Z is at least as informative as X in Blackwell's sense: any decision rule on X can ignore Z. Minimum achievable expected loss cannot increase. This does not guarantee lower-depth superiority.

For independent original molecule values with variance σ², exact duplicates and multiplicities independent of values, six unlabelled reads with multiplicities (4,1,1) give ordinary read-mean variance σ²/2. Accurate labels allow equal-molecule mean variance σ²/3. Retaining only four reads (2,1,1) with labels gives the same three-molecule mean. This is a conditional illustrative comparison against the naive unlabelled mean, not an optimal-estimator or universal UMI theorem. If all reads are distinct and labels consume capacity, reduced depth may hurt. Within-group noise, unequal inclusion, collisions and amplification-dependent sampling matter.

Research programme: derive risk versus depth under occupancy, amplification, collisions and noise; compare strong unlabelled estimators at equal reads, bases and cost; use independent seeds, null signals and correlated errors; report bias, variance, MSE and mechanism recall. Formalise decision-rule inclusion and sufficient conditions if useful. Not yet tested.

Literature pointers: Blackwell (1953), Equivalent comparisons of experiments; Kivioja et al. (2012), doi:10.1038/nmeth.1778; Smith et al. (2017), doi:10.1101/gr.209601.116. Not freshly verified.
