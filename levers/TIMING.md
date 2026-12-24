# Time: when does faster-but-worse beat slower-but-better? (T003, continued)

Three simple models, checked by `timing_check.py` (seeds 11, 42, 101; `results/timing_check.jsonl`). The mathematics is standard; the application to alignment is an analogy and untested. Sources: [REFERENCES.md](REFERENCES.md).

## 1. The race: speed wins only if it finishes first

An invader grows at rate a from n₀; the response arrives after delay τ and is decisive; K is the damage limit.

    Ω = aτ / ln(K/n₀)      invader wins if Ω > 1

With K/n₀ = 1000, random growth passed the limit in under 1% of runs at Ω = 0.9, 46% at Ω = 1.0 and 97% at Ω = 1.1. The quality of the late response matters only if Ω < 1. Reserves (K) help only logarithmically; delay and growth rate help linearly. Immune memory and pre-agreed rules both work by shortening τ.

## 2. The loop: reacting cannot control what grows faster than you respond

For dx/dt = ax − g x(t−τ), some gain g works only if **aτ < 1**. In a scan of gains from 0.5 to 8, a workable gain existed at every aτ up to 0.95 and at none from 1.05 up. More force does not help. Known result for proportional feedback.

A controller with a perfect model can predict across the delay and pass aτ = 1, but with noise σ² the best achievable spread grows exponentially:

    variance = σ² (e^(2aτ) − 1)/(2a)

Simulation agreed within about 2%. So understanding can substitute for speed, at an exponentially rising price.

## 3. The moving target: Boyd's trade-off

A target forgets its past at rate λ. An agent observes with accuracy κ, acts after τ, and repeats every τ:

    score = κ [ (e^(−λτ) − e^(−2λτ)) / (λτ) ]²

Example: fast (κ = 0.4, τ = 0.1) against slow (κ = 0.95, τ = 1). Fast wins once λ > 0.32, that is, once the target's memory is shorter than about 3 of the slow side's loops. Below that, the slower and better agent wins. An opponent that can raise λ by making the situation change faster can therefore devalue the slow side's knowledge ("getting inside the loop").

## 4. Slowing the stronger side: one lever on every direction

Dividing the stronger side's speed by c rescales its time, so a → a/c and λ → λ/c. From the results above (exact rescaling, no new simulation):

    reacting becomes possible when   c > aτ
    the race is won when             c > Ω
    time before any uncontrolled direction passes its limit:   c · ln(K/n₀)/a

- One scalar lever is enough to restore control *timing* in all n directions at once, because speed is common to all of them. The needed slowdown is only the factor by which it is too fast.
- **Correction to an earlier version of this note**, which said slowing "buys time, not direction". That is too strong. A faster loop can reuse one lever many times, and if the directions influence each other, one lever can then steer all of them.
  - `slowdown_check.py`: 4 drifting directions, one weak lever (|u| ≤ 1), 40 random systems per seed. When the directions were coupled, the median deviation that could be undone grew in proportion to c, and the share of unit-size deviations that could be undone rose from 8% (c = 1) to 78% (c = 32).
  - With separate directions the share reached only 24% at c = 32. With identical, uncoupled directions, or one direction the lever cannot reach even indirectly, it stayed at 0% for every c.
  - Reaching the other directions uses the stronger side's own dynamics, which are slowed too. With a fixed 200 moves, the benefit peaked near c = 8 and then fell.
  - This assumes the lever's force is not slowed along with the target. Persuasion, which works through the target's own thinking, may be.
- Slowing trades time for skill at a steep rate. Informal chess-engine tests give roughly 50–70 Elo per doubling of thinking time, less at high speeds, so a 400-point gap needs a slowdown of about 50–250 times, and more where returns diminish.
- It is also a single point of failure. It must cover total throughput (copies, tools and successors, not one instance), and be harder to remove than aτ requires. If rivals are not slowed, there is a cost to using it.
- Stopping is the limit c → ∞.

## Combined with the lever bound

Knowledge in the bound of [README.md](README.md) decays while it waits: replace κ by κ times the bracket above. For free levers, N = k κ [·]². Levers set the ceiling, knowledge how much of it is used, and delay how much of the knowledge is still true.

## What it suggests for alignment (hypotheses)

- Human review of each action fails as a reactive control once aτ > 1, whatever its quality. Options: slow the growth (a), shorten the loop (τ), or act in advance.
- A shared constitution acts like immune memory: decisions made before the event, with τ near zero. It is only as good as its prediction of future cases.
- The strong side's own upkeep (z in [POWER_DYNAMICS.md](POWER_DYNAMICS.md)) runs at its own speed, unlike outside correction.

## Limits and falsifiers

- Growth is exponential and unbounded, the target is a stationary Gaussian process, and neither side adapts its speed.
- Virus versus host is an analogy: real infections also involve innate immunity, exhausted target cells and harm caused by the response itself.
- Falsifier: in a two-agent learning task, a slower but more accurate agent keeps control when aτ > 1 without prediction or pre-commitment.
