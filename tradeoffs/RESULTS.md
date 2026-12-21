# T002 pilot results

Hypothesis: strong-concavity and smoothness bounds on common improvement, Pareto distance and scalarised optimality gap hold for different curvatures, not just shared isotropic quadratics.

Method: two diagonal quadratic objectives, n=4,16,64; seeds 11,42,101; equal and distinct curvature; five points approaching the mean scalarisation optimum. The gradient-segment minimum is analytic. Distance to the Pareto curve and scalarised gap use scalar numerical minimisation with endpoint and grid checks (not certified global minimisers). All 90 cases passed the inequalities, finite common-gain assertions and shared-curvature equalities with tolerance 1e-8. Same-seed results reproduced exactly in the same process. See pilot.tsv and pilot.log.

Interpretation: an implementation sanity check supporting the analytical derivation. Not a novelty test, and not a test of arbitrary nonlinear trajectories or optimisation-dependent gradient correlations. The numerical pilot covers k=2 only. No empirical FDR is warranted for these deterministic algebraic identities; future stochastic claims require appropriate nulls.

Reproduce: nohup python tradeoffs/pilot.py > tradeoffs/pilot.log 2>&1 &
Dependencies used: Python 3, NumPy 2.3.5, SciPy 1.17.0.
