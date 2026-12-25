# What is already known? (T003, novelty check, 25 December 2026)

**Conclusion: nothing here should be presented as a new theorem.** The strongest candidate, the critical opponent strength in [REPEATED.md](REPEATED.md), turns out to be a scalar special case of known results. What may still be useful is the assembly and its translation into questions about alignment.

## The main candidate reduces to known work

1. A channel limited in signal-to-noise ratio and a channel that drops messages at random give the same second moments and the same optimal quadratic cost, if signal-to-noise = (1 − p)/p for drop probability p (Pulgar and Silva 2012; Maass and Silva). Those authors treat random, not adversarial, disturbances.
2. A Gaussian channel with R bits per round has signal-to-noise 4^R − 1. So R bits correspond to **p = 4^(−R)**.
3. Worst-case control over a channel that drops messages was solved by Moon and Basar (2013-2015) for general linear systems, with thresholds in terms of the drop rate. In the 2014 paper, as in our game, the opponent does not know in advance whether the current message will be dropped.

Setting p = 4^(−R) and free control effort in the game of step 3 gives our G*. Check (`equivalence_check.py`, 100 cases per seed, seeds 11, 42, 101): largest difference 3e-7; shuffled median difference about 0.3.

This also explains the 4^R advantage of an opponent that sees the controller's estimate: it corresponds to knowing in advance which messages will be dropped.

## Status of each piece

| Piece | Status |
|---|---|
| k levers, at most k persistent goals | Known (Tinbergen; controllability) |
| Bits needed to hold a runaway mode, log₂ a | Known (data-rate theorem) |
| Critical opponent strength G* | Special case of known results, as above. The explicit scalar formula was not found in what was read |
| "No intelligence beats G ≥ 1" | Consequence of the same theory in the limit p → 0 |
| Memory does not help against a fixed rule when the state is visible | Standard for Markov decision processes |
| Fixed secrets leak, fresh randomness protects | Known in spirit: repeated games with private information (Aumann and Maschler); privacy signals and moving targets in control security |
| 4^R value of hiding the estimate | Not found; follows from the same equations |
| Goal count N = min(k, R/r*) | Not found as such; a simple corollary |
| Rate argument applied to AI oversight | Already made, heuristically and without an equilibrium: Aguirre, *Control Inversion*, Appendix A. Related: *The Alignment Bottleneck*; *Out of Control* |
| Lever, information and opponent limits combined for alignment | Not found; an application, untested on AI systems |

## How the search was done

Web searches on rate-limited worst-case control, noisy-channel limits, risk-sensitive control, multiplicative noise, distributionally robust control, dropped messages, repeated games, learning attackers, and control theory for AI alignment. Two technical papers and the *Control Inversion* appendix were read through an automatic summary of their text; most others only as abstracts or excerpts.

Not done: full citation tracing, textbooks, and theses. The 2015 Automatica paper by Moon and Basar was read only as an abstract, and it may contain the scalar formula. "Not found" therefore does not mean new. Retraction status was not checked, because the Crossref service was unavailable.

## Next step if this is pursued

Generalise through the equivalence instead of deriving again: Moon and Basar's equations already cover many dimensions and lossy levers, so coupled goals with few levers and few bits could be computed directly. The equivalence is only shown here for one dimension.
