# Shared structure and control of a combined output (T003, continued)

Toy models. Results marked *derived* follow from stated assumptions and were checked numerically by `dynamics_check.py` (seeds 11, 42, 101; `results/dynamics_check.jsonl`). None has been tested on real agents. Sources: [REFERENCES.md](REFERENCES.md).

## 1. What a shared creed does

The lever bound limits how far goals can be *moved*, not how far apart they start. If shared values already cover m of n goal dimensions, the remaining n − m need levers: aligned if m + k ≥ n. A party that puts weight w on the shared values stays if wL > (1−w)G, so w* = G/(G+L), with G its gain from leaving and L the loss to the shared values. If w = 0 and defection cannot be punished, no text holds. *Derived, elementary.*

Known related mechanisms: constitutions as coordination devices (Weingast 1997; de Figueiredo & Weingast 2005) and costly commitment (Sosis & Bressler 2003, observational).

## 2. Shared core as a common subgraph

Let f be the share of an agent's beliefs that would fall if the shared core were removed. Each new belief rests on two random earlier ones: with probability p it needs both, otherwise either suffices. Then df/d ln(size) = (2p−1) f(1−f), so

    f/(1−f) ∝ size^(2p−1),   threshold p = 1/2

Above 1/2 the core becomes indispensable as the mind grows; below it, irrelevant. *Derived*; simulated shares after 256-fold growth from 20% were within 0.007 of the formula. A brief search found related random AND/OR circuit models but not this use; novelty is not established.

A matching shape is weak evidence of shared meaning: two independent random graphs on N nodes already share an induced subgraph of about 4 log₂ N nodes (Chatterjee & Diaconis 2023, density 1/2).

## 3. Who controls the combined output?

With fixed levers, x = (d + g₁θ₁ + g₂θ₂)/(1 + g₁ + g₂): influence shifts smoothly. If control s of the output buys levers,

    next s = b/2 + (1−b) A s^r / (A s^r + (1−s)^r)

with advantage A, compounding r and protected share b (b/2 per side).

- **Threshold:** with equal sides, sharing is stable only if r(1−b) < 1. At b = 0.2 a 51/49 start returned to 50/50 at r = 1.2 and went to 71/29 at r = 1.3. *Derived.* Hirshleifer (1995) reports the corresponding result for conflict: anarchy is sustainable only with strongly diminishing returns to fighting.
- **Sudden and hard to reverse:** at r = 2 both outcomes are stable for A between 0.43 and 2.31; beyond that, control flips abruptly. At r = 1 there is no jump.
- **Territories:** with ten domains split five each, coexistence at r = 2 lasted until 28% of power spilled between domains (A = 1) or 15% (A = 1.3). At r = 1.5 and A = 1.3 it did not survive at all.

## 4. If the protection can be attacked

Section 3 assumes b is untouchable. Here it is enforced by the weak side plus the part w of the strong side that values it, against the rest of the strong side:

    b = b₀ D^q/(D^q + K^q),   D = (1−s) + ws,   K = (1−w)s
    protection at least half intact when  w ≥ 1 − 1/(2s)   (tends to 1/2 as s → 1)

- With w = 0 the weak side ended with no control in all 32 settings tested.
- The strong side had to put 31–47% weight on the shared protection to keep half of it, across r = 1–3, A = 1.5–5, b₀ = 0.2–0.5 and q = 1–8.
- Loss was gradual in 26 of 32 settings and abrupt in 6 (sharp enforcement, q ≥ 4). In those 6, regaining protection needed slightly more weight than keeping it (up to 0.39 versus 0.34).

The rule follows directly from the assumed form of D and K, so the simulation checks the arithmetic, not the assumption. w is the strong side's real weight; a displayed commitment can be faked (see Greenblatt et al. 2024).

## 5. Can the weaker side reinforce the shared values?

    dw/dt = −w + (1−w)[ k(1−s) + z w ]

Time is in units of drift; k is the weaker side's reinforcement, scaled by the control it still has; z is the strong side's own upkeep. This is the SIS epidemic equation with outside infection, so without help w* = 1 − 1/z. Checked by `reinforcement_check.py` (deterministic; b₀ = 0.2, r = q = 2, advantage growing to e³).

- At z = 1, protection lasted 4.3 drift times without help, 9.7 at k = 4, 24.5 at k = 8, and to the end of the run (400) from k = 8.55. At z = 1.5 the threshold was 3.8; at z ≥ 2 no help was needed.
- When help stopped at time 100, protection survived only for z ≥ 2.
- Prior guess that late reinforcement would be far costlier: **only partly supported**. Starting at time 80 raised the needed k from 8.55 to 12.45. This depends on the weaker side keeping some influence and on capped growth.
- Rewarding displayed rather than real commitment is not modelled and could reverse the effect.

## Falsifiers and open questions

- Measure p in a real model: how many capabilities or values fail when a shared principle is ablated, and does that share grow with scale?
- Repeated games in which two learning agents gain levers from output: is there a jump, and does it move with r(1−b)?
- Unmodelled: more than two parties, deception, deliberate choice of r or b, and a strong side that changes its own w.
