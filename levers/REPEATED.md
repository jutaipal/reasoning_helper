# The repeated linear game: too few levers or too little information (T003, continued)

State x is the gap from the goal. Each round x' = A x + B₁u₁ + B₂u₂ + noise. The controller has k levers and R bits per round about x. The opponent pays for effort; G is its strength (effect² / cost). Checked by `repeated_check.py`, `repeated_check.c` and, for section 4, `history_check.py` (seeds 11, 42, 101).

| Claim | Status |
|---|---|
| Without an opponent, a runaway mode with growth a > 1 needs more than log₂ a bits per round | Known: data-rate theorem |
| k levers hold at most k independent persistent goals; k levers are needed for k uncoupled modes with equal growth | Known: Tinbergen; controllability |
| With perfect information, a finite worst-case cost needs opponent strength below a limit | Known: H-infinity control as a game |
| Critical strength G* below | Derived here, then found to be a scalar special case of known work on control over channels that drop messages, with drop probability 4^(−R): see [PRIOR_ART.md](PRIOR_ART.md) |
| Steady-state formulas and goal count | Derived here; simple consequences of standard theory, not claimed as new |

## 1. Steady state: the one-shot formula survives

If both sides fix their plans in advance and A is stable, the long-run state is the one-shot answer with long-run lever strength:

    x* = (I + G₁ + G₂)⁻¹(G₁θ₁ + G₂θ₂),   G_j = S B_j R_j⁻¹ B_jᵀ Sᵀ,   S = (I − A)⁻¹
    controller's share = tr[(I + G₁ + G₂)⁻¹ G₁] < k

If both react to the current state (one dimension; k_o is the other side's reaction rate and b_o its lever):

    x* = (H₁θ₁ + H₂θ₂) / (1 − a + H₁ + H₂),   H_j = b_j² / (r_j (1 − a + b_o k_o))

- For 0 < a < 1, each side's reactions weaken the other's effective strength.
- For a = 1, where changes persist by themselves, the two shares add to exactly 1: the outcome is a pure weighted compromise.

## 2. Critical opponent strength

The controller minimises E x² and acts without cost, so this is its best case. The opponent maximises E x² − cost and sees x. The controller sees x through R bits, modelled as the ideal Gaussian channel. Let Q = 2^R. The game has a finite value only if G < G*:

    G* = (Q − a)²               if a ≥ Q − 1/Q    (information edge)
    G* = 1 − a²/(Q² − 1)        otherwise         (delay edge)

Equivalently, bits needed per runaway goal:

    r* = log₂(a + √G)               if √G (a + √G) ≤ 1
    r* = ½ log₂(1 + a²/(1 − G))     otherwise, for G < 1
    r* = ∞                          for G ≥ 1

With G = 0 this is the data-rate theorem. As R → ∞, G* → 1 and never beyond: an opponent whose random push does more damage than it costs cannot be cancelled in advance, whatever the controller's intelligence. The limit comes from acting one round late.

**Derivation.** Best linear opponent play is u₂ = f x + random push. Its value obeys α' = 1 + max_φ[−φ²/G + αq(a + φ)²], q = 2^(−2R), with α < 1/G needed so that random pushes do not pay. The fixed point disappears at √G = Q − a, or crosses 1/G at G = 1 − a²/(Q² − 1), whichever comes first.

**Opponent that also sees the controller's estimate:** G* = (1 − a/Q)². At the information edge this is smaller by exactly 4^R, so hiding one's estimate is worth a factor 4 per bit there.

## 3. Counting goals

For separate goals with equal growth a, one lever each and R bits shared equally:

    N = min(k, R / r*(a, G)),   and N = 0 once G ≥ 1

This is a corollary, not separately tested. Coupled goals with different growth rates can share one lever, but with little resistance (table).

## 4. Opponents that learn from history

**Prediction made beforehand:** such an opponent should do better than a memoryless one, landing between "sees x" and "sees the estimate". **Not supported** for the controller of section 2.

**Argument.** The controller cancels its whole estimate each round, and its channel noise is fresh and private. Then the next state depends on the past only through x, which the opponent already sees. The opponent's value α' is the maximum, for each x separately, of a concave quadratic in its push (α < 1/G), so the best push is linear in x. This holds for any memory, inference or nonlinearity, so below G* the controller's guarantee holds against every opponent strategy. Above G* the simple linear opponent already wins. This assumes that the controller knows the current variance of x, to scale its channel.

History helps only when something hidden persists:

| Controller | What the learner gains | Evidence |
|---|---|---|
| Cancels fully, fresh private noise | nothing | 345 optimised policies with three rounds of memory: gain below 1e-12; 180 nonlinear variants all did worse |
| Corrects only 90%, 70%, 50% of the gap | 0.1%, 1%, 5% of what seeing the estimate would give | exact solution for one or two settings, confirmed by simulation |
| Rounds with a secret but fixed offset | about 95% after 200 to 400 rounds | payoff 1.264-1.269, against 1.268-1.271 if the offset is known and 1.226-1.227 with no guessing |
| Rounds with a fresh private offset | a loss | payoff 1.190-1.197: the learner fits a pattern that is not there |

So a fixed secret leaks and private randomness renewed each round does not, as in poker. In this example the stakes are small: knowing the offset raised the opponent's payoff by about 3.5%.

Limits: one setting for rounding (a = 1.2, 1.5 nominal bits), one or two for partial correction, opponent at half the relevant critical strength. With 50% correction and a = 1.2 no stationary solution was found. The learner in the last row wrongly assumed a fixed offset; one that considered both options could avoid the loss but could not gain.

## Checks

| Test | Result |
|---|---|
| Fixed plans, 4 dimensions, 1–4 levers, 100 games per seed | error ≤ 2e-5 against a 60-round numerical solution; shuffled median error about 1 |
| Reacting players, 300 games per seed | error below 1e-12; grid search found no better constant push |
| Critical strength, 200 (a, R) pairs per seed | error ≤ 1e-6 against a numerically optimised opponent; shuffled median error about 0.2 |
| Equilibrium: each side tries 6,001 alternatives | no gain for either side |
| Simulation, 4 settings per seed | larger random pushes lose 20% below G* and win 20% above it, 12 of 12 each |

Critical strength for two runaway modes, growth 1.2 and 1.2 + gap, perfect information:

| Gap | 0 | 0.01 | 0.03 | 0.1 | 0.3 | 1 |
|---|---|---|---|---|---|---|
| One lever | 0 | 0.00001 | 0.0001 | 0.001 | 0.007 | 0.024 |
| Two levers | 1 | 1 | 1 | 1 | 1 | 1 |

So one lever can formally control both modes, but an opponent 40 to 80,000 times weaker is enough to break it.

## Limits

- Linear dynamics, quadratic costs, Gaussian noise, known a and G. The opponent knows the controller's rule; section 4 covers opponents that learn from history.
- The Gaussian channel is ideal. Real digital codes need somewhat more bits.
- Pure conflict in section 2; section 1 covers partly shared goals but with perfect information.
- Levers and information are combined only for separate goals. Nonlinear systems, learning, and several coupled goals with few bits are open.
- Applying this to AI systems is conjecture.

## Reproduce

    cd levers && for s in 11 42 101; do nohup python repeated_check.py $s; done > repeated_check.jsonl 2>&1
    for s in 11 42 101; do nohup python history_check.py $s; done > history_check.jsonl 2>&1

Needs gcc, NumPy, SciPy. Rerunning seed 11 gave identical output for both.
