# The repeated linear game: too few levers or too little information (T003, continued)

State x is the gap from the goal. Each round x' = A x + B₁u₁ + B₂u₂ + noise. The controller has k levers and R bits per round about x. The opponent pays for effort; G is its strength (effect² / cost). Checked by `repeated_check.py` and `repeated_check.c` (seeds 11, 42, 101).

| Claim | Status |
|---|---|
| Without an opponent, a runaway mode with growth a > 1 needs more than log₂ a bits per round | Known: data-rate theorem |
| k levers hold at most k independent persistent goals; k levers are needed for k uncoupled modes with equal growth | Known: Tinbergen; controllability |
| With perfect information, a finite worst-case cost needs opponent strength below a limit | Known: H-infinity control as a game |
| Formulas below, combining the three | Derived here for a linear-Gaussian class. Related work on rate-limited H-infinity control exists (REFERENCES.md); novelty not established |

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

- Linear dynamics, quadratic costs, Gaussian noise, known a and G. The opponent uses the current state plus random pushes; one that infers the controller's estimate from history could do better, up to the "sees the estimate" formula.
- The Gaussian channel is ideal. Real digital codes need somewhat more bits.
- Pure conflict in section 2; section 1 covers partly shared goals but with perfect information.
- Levers and information are combined only for separate goals. Nonlinear systems, learning, and several coupled goals with few bits are open.
- Applying this to AI systems is conjecture.

## Reproduce

    cd levers && for s in 11 42 101; do nohup python repeated_check.py $s; done > repeated_check.jsonl 2>&1

Needs gcc, NumPy. Rerunning seed 11 gave identical output.
