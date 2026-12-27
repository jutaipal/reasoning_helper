# Levers, knowledge and alignment (T003, exploratory)

Question: how much of another system's goals can an agent change, given its number of levers and what it knows? Links to [TRADEOFFS.md](../TRADEOFFS.md): "levers" are the n inputs there, "goals" are the k objectives.

## Status of each claim

| Claim | Status |
|---|---|
| Perfect knowledge cannot align more goal directions than there are independent levers | Known: Tinbergen's instruments-and-targets rule; controllability |
| Same idea for several players at Nash equilibrium | Known: Acocella and Di Bartolomeo (2006), linear-quadratic policy games (abstract only read) |
| Formula below | Derived here; a special case of linear-quadratic-Gaussian games, not claimed as new |
| m levers can *set* m goals but *improve* about 2m at once | Known mathematics (Wendel 1962, already in TRADEOFFS.md); its application to steering is ours, novelty not established |
| A budget-limited steering vector improves about 0.5 goals per dimension in small trained networks | Measured here, small scale |
| The same numbers hold in large language models | Untested |

## Theory

Gap between the two goal vectors: n independent Gaussian dimensions of equal variance. Per lever: strength g, the other side's resistance h, R bits known about that dimension, κ = 1 − 2^(−2R). The other side knows its own goal. Simultaneous (Nash) play with quadratic costs gives

    aligned dimensions N = Σ over k levers of κg / [(1+g)(1+h) − κgh]
    perfect knowledge:   N = Σ g/(1+g+h) < k
    free levers (g → ∞, h = 0):  N = kκ, so one bit per lever gives 75% of the ceiling

An agent with perfect knowledge and k₁ free levers changes less than one with k₂ levers and R bits per lever whenever k₁ < k₂(1 − 2^(−2R)).

k is the rank of the reachable set, not the number of controls: one control of a coupled system can reach many dimensions. More intelligence can therefore raise k by finding levers; it cannot exceed the true reachable rank.

**Setting versus improving.** If each goal is equally likely to point either way, m levers can improve all k goals with probability 2^(1−k) Σ_{j<m} C(k−1, j): certain for k ≤ m, one half at k = 2m. Unequal lever strengths do not change this to first order. With a limited steering budget they do.

`game_check.py` (seeds 11, 42, 101): freely chosen best replies matched the formula within 0.002; shuffled knowledge gave alignment below 0.001; the lever count was right in 900/900 random cases; the set/improve rule held with lever strengths spanning 1000-fold.

## Pilot: steering small networks

Model downloads were unavailable, so byte-level transformers (3 layers, widths 8–64, 3 seeds) were trained on Python source code. One steering vector is added after layer 1, no longer than a typical activation. Each goal is "raise the log-odds of character a over b by at least 1 nat in context c", with random a, b and c. `capacity` is the number of goals at which the *worst* goal's mean improvement falls to 1 nat.

| Per dimension of width | Trained | Untrained |
|---|---|---|
| Goals improvable to first order, 50% success (theory: 2) | 1.73–2.19 | 1.50–2.15 |
| Capacity within the steering budget | 0.36–0.63 | 0.21–0.34 |
| Growth of capacity: exponent versus width | 1.04 | 0.88 |

Share of goals met by trained models, for k ≤ width/2: 80% in the contexts optimised, 51% in new contexts, versus 26% for a random vector of the same length and 27% for unrelated goals.

### Interpretation

- The factor of 2 is imposed by the random direction of the goals. It checks the implementation and is **not** evidence about language models.
- Capacity is the empirical result. It grew roughly in proportion to width, so the prior guess that it would saturate was **not supported** over this 8-fold range.
- Linear prediction from the margin γ of TRADEOFFS.md overestimates capacity: measured/predicted was about 0.7.

### Limitations

- Tiny models, one corpus, one layer, one budget, one threshold; three seeds. Width 128 was started and stopped for time, and is not analysed.
- Goals are random and symmetric. Human goals are correlated and may conflict systematically, which can raise or lower the number.
- Steering vectors are only one kind of lever; prompts and training are not tested.
- New contexts come from the same held-out files, so the 51% is generalisation within one distribution.
- Capacity is a lower bound: the optimiser reached 94–100% of known optima on linear test problems, but the networks are nonlinear.
- One untrained width-8 model never reached 1 nat, so 11 of 12 untrained capacities are available.

### Development failures, kept for the record

The first version wrote control columns with a wrong separator and used projected Adam, which has the wrong fixed point on a ball (72–97% of known optima). Both were fixed before the reported run, and the optimiser test now stops the script if it falls below 90%.

## Next test

Measure capacity in a public model family at several sizes, for realistic, correlated goals. Falsifier: capacity per dimension falls steadily with model size.

## Reproduce

    cd levers && mkdir -p out
    nohup python game_check.py 11,42,101 > game_check.jsonl 2>&1 &
    nohup python steer_pilot.py out 11,42,101 8,16,32,64 > steer.log 2>&1 &
    python analyse.py results/raw

Python 3.13, PyTorch 2.16.0 (CPU, one thread per process), NumPy, SciPy. The corpus is the installed Python standard library, so its hash (in `results/raw/info_*.json`) must match for identical numbers. Rerunning seed 11, width 8 gave a byte-identical file.

## Further notes and sources

- [POWER_DYNAMICS.md](POWER_DYNAMICS.md): shared creeds, shared subgraphs, and when joint control tips into dominance (`dynamics_check.py`).
- [TIMING.md](TIMING.md): speed versus quality, control delay and races (`timing_check.py`).
- [ACCESS.md](ACCESS.md): reading versus writing the stronger party's internals, with a pilot (`access_pilot.py`).
- [THREATS.md](THREATS.md): bluffing, discounting and infinite threats (`threat_check.py`).
- [VISIBILITY.md](VISIBILITY.md): what seeing the graph is worth compared with inputs and outputs only (`visibility_check.py`).
- [REPEATED.md](REPEATED.md): the repeated game, with limits on both levers and information (`repeated_check.py`).
- [PRIOR_ART.md](PRIOR_ART.md): what is already known, including the reduction of the main formula to known results (`equivalence_check.py`).
- [COMPACT.md](COMPACT.md): terms that a self-interested AI keeps because it is its best plan, proved in [Compact.lean](Compact.lean) (`compact_check.py`).
- [CHEATING.md](CHEATING.md): 876 small networks tested against the compact, with predictions registered first (`cheat_run.py`, `cheat_core.c`).
- [REFERENCES.md](REFERENCES.md): all sources, with what was actually read.
