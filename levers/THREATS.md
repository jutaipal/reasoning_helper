# Bluffing and infinite threats (T003, continued)

Can a weaker party hold a stronger one with a threat it may not be able to carry out? Checked by `threat_check.py` (seeds 11, 42, 101; `results/threat_check.jsonl`). The ideas are old (Pascal's wager, reputation games); the use here is an analogy.

A target obeys while **p L > G**: p is its belief that the threat is real, L the loss threatened, G its gain from disobeying. With punishment P per period and discount factor δ, L = P/(1−δ).

## Finite bluffs expire, and size barely helps

If each round reveals evidence against the threat at average rate I (in nats), a Bayesian target stops obeying after about

    T = [logit(p₀) − logit(G/L)] / I     (≈ ln(p₀L/G)/I for small p₀)

Making the threat larger adds time only logarithmically. In simulation, raising L from 10² to 10³² (thirty orders of magnitude) extended obedience from 16 to 468 rounds. Hiding evidence (lower I) helps in direct proportion.

## An infinite threat never expires, unless belief is exactly zero

With L infinite, discounting has no effect and any p > 0 is enough. Bayes' rule never moves a non-zero belief to exactly zero, so no finite evidence frees the target: 0 of 12,000 simulated targets escaped in 6,000 rounds. The escape routes are:

- **Belief of exactly zero** from the start, or a mind that rounds. With 64-bit numbers the belief rounded to zero after about 4,860 rounds and the target escaped.
- **Scepticism that scales with the claim.** If the starting belief falls as 1/L, size gives no advantage: 16 rounds whether L was 10² or 10³².
- **Bounded stakes.** If nothing can be worse than some limit, L is finite again.
- **A rival infinite threat.** "Punished for ever if you obey" makes the comparison ∞ − ∞, which is undefined (the "many gods" or "many muggers" objection).
- **A policy of ignoring threats.** If the target is known never to give in, threatening it gains nothing. Not modelled.

## Why it is a poor foundation for alignment (argument, not a result)

- It works in both directions. A stronger party can make the same threat more convincingly, and a mind open to infinite threats can be captured by anyone who makes one.
- It is a single point of failure: once disbelieved, nothing remains, and the target has learned that you deceive.
- It rewards finding a way out, whereas the shared values in [POWER_DYNAMICS.md](POWER_DYNAMICS.md) reward staying.
- An honest version exists: modest, certain consequences that both sides can verify.

## Limits

One target, no communication between targets, a fixed evidence rate, and evidence that is seen passively. A clever target would test the threat cheaply or by proxy, which raises I.
