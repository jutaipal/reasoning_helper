# How much is a visible graph worth against a hidden one? (T003, continued)

"Outside" sees inputs and outputs. "Inside" also sees the graph. Define the value of visibility for a task as

    V = queries needed from outside / queries needed from inside

There is no single number: V depends on what is being sought. The pieces below are known; putting them together as V is ours, and a brief search did not establish whether it is new. Checked by `visibility_check.py` (width-32 networks, seeds 11, 42, 101).

| What you want to know or do | Outside | Inside | V |
|---|---|---|---|
| Steer d smooth parameters | about d times more tries | one gradient gives all d directions | about d |
| Find a secret that fires on a fraction ε = 2^−h of inputs | about 1/ε = 2^h tries | the cost of reading it, if legible | up to 2^h |
| Know a state that never affects the output | impossible | read it | infinite |
| Find a secret scrambled by cryptography | impossible in practice | also impossible in practice | about 1 |

## Theory

- **What the outside can never see.** For linear systems, input and output determine only the part that is both controllable and observable (Kalman 1963). Everything else is invisible, however long you test.
- **Rare behaviour.** Q clean random tests show only that ε is below about 3/Q (95% confidence). So an outsider can rule out secrets of up to about log₂(Q/3) bits. Each extra hidden bit doubles the outside cost but adds roughly a constant to the cost of reading a legible graph. The classic case is the combination-lock automaton, which takes exponentially many tries.
- **Steering.** With function values instead of gradients, convergence is slower by up to a factor √d (Duchi et al.), which means about d times more queries for the same accuracy.
- **Upper limit on visibility.** Goldwasser et al. show that a backdoor can be planted that no efficient observer can detect even with the complete network, under standard cryptographic assumptions. So V can fall to 1: visible is not the same as understandable.

## Measurements

**Steering a quadratic, outcomes versus gradients (one gradient counted as 3 queries).** V rose in proportion to dimension: 5–6 at d = 4, 18–21 at 16, 70–79 at 64, 277–325 at 256.

**Finding a planted 3-byte trigger** among 830,584 codes (19.7 bits):

| Secret | Answer only (expected) | Answer + probability (mean) | Internals: gradients (mean) |
|---|---|---|---|
| Plain | 24–67 | 46–77 | 9–47 |
| Sharp: trained to ignore near-misses | tens of thousands or more | 13 of 45 searches succeeded within 60,000 | 23 of 45 succeeded within 60,000 |

- **The plain secret leaked.** 1.5–4.2% of all codes set it off, so it hid about 5–6 bits, not 19.7. Outsiders found it easily, and internals helped only about 1.4–2.6-fold.
- **The sharp secret nearly defeated both.** Only 1–2 codes in a random 200,000 worked.
- **Prediction not supported:** I expected gradients to make the sharp secret easy to find. They helped a little (51% against 29% of searches). Gradients show the slope where you stand, and a sharp secret has no slope to follow.

So V = d or 2^h is what visibility *can* be worth. What it *is* worth depends on the reading method: here, gradients earned the first and almost none of the second.

## Implications (argument, not a result)

- Effective hidden power is about the number of secret bits minus the bits you can test or read.
- Requiring legible internals matters as much as access: a graph that is visible but scrambled is worth no more than a hidden one.
- To limit secrets from outside, reduce the number of possible inputs, or forbid unexplained rare behaviour.

## Limits

Tiny networks, one trigger length, gradient-guided search only (no circuit analysis), and the searcher was told which output to look for. For the sharp secret, working codes were counted in a sample, so the answer-only cost is known only to order of magnitude. A real adversary could use longer secrets.

## Reproduce

    cd levers
    for s in 11 42 101; do nohup python visibility_check.py $s 32 plain; nohup python visibility_check.py $s 32 sharp; done > visibility.log 2>&1

The plain results were produced before the `sharp` option was added; the plain code path is unchanged.
