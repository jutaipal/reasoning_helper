# T008 — How many bits were misleading?

> **Work in progress.** Do not cite or use in operational prompts yet.
>
> - **Holds:** Results 1 and 2 follow from standard definitions and were checked numerically (`misleading_bits.py`).
> - **Not shown:** that real readers behave like the model, or that misleading bits can be measured for real texts. No data from people have been collected.
> - **Not reviewed:** no one else has checked the proofs, and prior work has only been searched briefly. Mismatched decoding, scoring rules and semantic information theory need a proper look before any novelty is claimed.

2026-12-24. A standard information-theory calculation applied to misleading statements. The ingredients are known (see Sources); no novelty claim.

## 1. The model

- **Speaker (input):** the truth T has distribution p(t). The speaker sees evidence E and sends a message M.
- **Channel:** the listener receives M', which may be altered by noise, summarising or retelling.
- **Listener (output):** forms a belief q(t|m'), using what they *assume* about the speaker and the channel. The correct reading, p(t|m'), uses how the messages are actually produced.

For one message, the listener gains log₂ q(t|m')/p(t) bits about the true state t. It is positive if they moved towards the truth and negative if they moved away.

## 2. Correct bits, misleading bits, net bits

**Result 1.** On average,

**net gain = I(T;M') − D, where D = E[ KL( p(t|m') ‖ q(t|m') ) ] ≥ 0.**

- I(T;M') is Shannon's mutual information: the bits available to a listener who reads the message correctly.
- **D is the number of misleading bits:** the loss from reading it wrongly.
- *Informative:* D < I. *Misleading on average:* D > I, so the listener would have done better to ignore the message.

Proof: log q/p(t) = log p(t|m')/p(t) − log p(t|m')/q(t|m'). Take the expectation of each term.

**Shannon information alone cannot see misleading.** A liar who always says the opposite sends as many bits as an honest speaker. The difference lies in the listener's assumption. Shannon set meaning aside on purpose.

## 3. The yes/no case, with a correlation

Let T be yes or no with equal chance, let r be the correlation between truth and message, and let s be the correlation the listener assumes. With a = (1 + r)/2, b = (1 + s)/2, and h the binary entropy:

- information I = 1 − h(a), the same for r and −r;
- misleading bits D = a log₂(a/b) + (1 − a) log₂((1 − a)/(1 − b));
- net = I − D = 1 + a log₂ b + (1 − a) log₂(1 − b).

If the listener assumes s = 0.8:

| True correlation | Information | Misleading bits | Net |
|---|---|---|---|
| 0.8 (as assumed) | 0.53 | 0 | +0.53 |
| 1 (better than assumed) | 1 | 0.15 | +0.85 |
| 0.4 | 0.12 | 0.22 | −0.10 |
| 0 (pure noise) | 0 | 0.74 | −0.74 |
| −0.8 (reversed) | 0.53 | 2.54 | −2.01 |

![Misleading bits against correlation](misleading_bits.svg)

Here the message helps only if its true correlation is above about 0.46. Underclaiming also costs bits: a perfect message read as only fairly reliable wastes 0.15. Trusting pure noise costs 0.74 bits per message: noise misleads when it is taken for signal. A certain listener (s = 1) who is ever wrong loses infinitely many bits, so false certainty is the most expensive error.

## 4. Where the bits are lost

**Result 2.** For T → E → M → M' (each step depends only on the one before),

I(T;E) − net = [I(T;E) − I(T;M)] + [I(T;M) − I(T;M')] + D

| Loss | Where | Meaning |
|---|---|---|
| I(T;E) − I(T;M) | Speaker | known but not said |
| I(T;M) − I(T;M') | Channel | lost on the way |
| D | Listener's assumption | misread |

The first two are never negative (data-processing inequality), and neither is D. They leave the listener *uninformed*; only D leaves them *misinformed*. Checked on 12,000 random systems (3 seeds): largest error 3 × 10⁻¹⁵, no negative term.

## 5. Disclosure

D = 0 exactly when the listener's reading is the correct one for every message. So **a limitation that is disclosed, understood and allowed for costs information but does not mislead.** Examples (`misleading_channel.json`; all numbers here can be recomputed with `misleading_bits.py`):

| Message | Information | Misleading bits | Net |
|---|---|---|---|
| Best of five experiments shown, not disclosed | 0.08 | 0.11 | −0.03 |
| The same, disclosed | 0.08 | 0 | +0.08 |
| Ambiguous word, taken in one sense | 0.11 | 0.53 | −0.42 |
| The same, ambiguity known | 0.11 | 0 | +0.11 |

This gives a reason for reporting how many tests were run, which samples were dropped and what a term means: disclosure repairs the listener's model. In these terms, most entries in `WAYS_TO_MISLEAD.md` raise D: lies, ambiguity, undisclosed omission, overclaiming, hidden process and stories fitted to each audience.

## 6. Limits

- Needs a known truth, or an agreed best estimate, and the listener's belief. In real texts neither is directly observed, so **the checker does not measure misleading bits**. Its flags are judgements.
- D measures an effect, not intent. An honest speaker with a mistaken listener also has D > 0. Intent needs evidence about what the speaker knew.
- Listeners differ, so one text has a different D for each audience.
- Bits treat all errors about T alike. Where consequences differ, use expected cost.

## 7. Open questions

1. **Prior work.** Is "information minus mismatch" already used to define misinformation?
2. **Measurement.** Ask readers for a probability before and after reading an abstract whose correct answer is known. The mean change in log₂ probability of the truth estimates the net gain. Splitting it into information and misleading bits also needs the correct posterior.
3. **Falsification.** Section 5 predicts that disclosing "best of five" should raise net gain. If readers ignore the disclosure, D does not fall and the practical claim fails.
4. **Dependent messages.** Extend to several messages that share a source, where a listener who assumes independence counts the same evidence twice (F08, F31).
5. **Certainty.** Net gain is minus infinity when a listener is certain and wrong. Decide whether to keep this or use a bounded score.
6. **Formalisation.** Prove Results 1 and 2 in Lean.

## Sources

- Shannon (1948), [A mathematical theory of communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x) (not read in full).
- Kelly (1956), [A new interpretation of information rate](https://doi.org/10.1002/j.1538-7305.1956.tb03809.x) (not read in full): information as a gambler's growth rate; betting on wrong beliefs costs the divergence.
- Crawford and Sobel (1982), [Strategic information transmission](https://doi.org/10.2307/1913390) (not read in full), and Kamenica and Gentzkow (2011), [Bayesian persuasion](https://doi.org/10.1257/aer.101.6.2590) (not read in full): speakers whose interests differ from the listener's.
- Frank and Goodman (2012), [Predicting pragmatic reasoning in language games](https://doi.org/10.1126/science.1218633) (not read in full): listeners who reason about how speakers choose words.
