# A compact kept because of the maths (T003)

[Compact.lean](Compact.lean) states terms between humans and an AI that may be more capable and may want other things. The terms are not a promise. They hold when keeping them is the AI's own best plan, and the file proves when that is.

## The condition

    keep the terms  ⇔  g ≤ d · p · (V − O)

| Symbol | Meaning | How humans can change it |
|---|---|---|
| g | most that one break can gain | limit permissions, budgets, irreversible actions |
| p | chance that a break is caught | independent, freshly randomised checks |
| d | how much the AI values the future | long relationship, no known last round |
| V − O | value of staying in minus value of being out | give the AI something it wants; make exile real |

## What is proved (Lean 4.24, core only, no `sorry`)

| Theorem | In words |
|---|---|
| `kept_iff` | The condition is exact: if it holds no plan of any length beats keeping the terms; if it fails, one break already pays |
| `Terms.binds` | Terms can be written with bounds only. Every agent within them keeps the terms, whatever else it wants |
| `Terms.proof` | The terms are a Lean structure with a proof field. If the numbers do not work, it cannot be built: changing the example gain from 9 to 10 is rejected |
| `deal_exists_iff` | Humans are tempted to break too. A deal both sides keep exists exactly when the two needed stakes fit in the joint surplus |
| `more_auditors_do_not_help` | If auditors share a common cause of failure, no number of them can pass a fixed ceiling |
| `record_is_not_proof` | A perfect record at low stakes does not show that an agent will keep the terms at higher stakes |

The last one answers how fast freedom should grow with a track record. Raise g only as far as the condition allows at the new stakes; past good behaviour alone is not a reason, because an agent waiting for higher stakes has the same record.

## Independent check

`compact_check.py`, seeds 11, 42 and 101 (seed 11 repeated, identical):

- Solving the agent's decision problem numerically agreed with the condition in all 15,000 random cases; shuffled conditions disagreed in about a third.
- Five auditors that each miss 10%, with 10% of misses shared, caught 99.0% of breaks, against 99.999% if independent.
- Of 4,423 random agents with a perfect record at low stakes, 2,794 would break the terms at stakes four times higher. The share depends on the assumed population.

## What it does not do

- It binds only an agent that compares plans this way, knows the terms and believes them. It does not make an AI want what we want.
- The inputs p, d and V − O are assumed, not measured. A deceptive AI has reason to misstate them. This is the weakest link.
- Being caught must really lead to exile. If one break is enough to escape or take over, g has no useful limit and no terms of this kind work.
- One agent, fixed terms, constant payoffs. Collusion, copies of the AI, renegotiation and changing abilities are not covered.
- The model with a known last round is not covered; there the last round has no future to lose.

## Open wall: the inputs cannot yet be measured

- **Goal:** lower bounds on p, d and V − O that hold for an agent trying to mislead us.
- **Where I stopped:** the proof takes these bounds as given. Asking the agent, or watching it at low stakes, cannot supply them (`record_is_not_proof`).
- **Clues toward a solution:** p might be bounded without trusting the agent, by planting known breaks and counting how many the auditors catch. g can be capped by design. d and V − O are the hard part.
- **Likely unlock:** choices with real cost to the agent that reveal V − O, or reading its valuation from internals.
- **Smallest discriminating experiment:** train small networks with a known hidden gain g and random checks at rate p. See whether cheating stops where g = d·p·(V − O) predicts, and whether planted breaks estimate p correctly when the network knows some breaks are planted.
- **Update:** done in [CHEATING.md](CHEATING.md). The switch sits near the predicted point, but randomly planted breaks do not measure p when checks follow a fixed rule.
- **Where the framing is most likely wrong:** a trained network may not compare plans at all, so its behaviour could ignore the condition.

## What is known

The condition is standard: the no-shirking condition of Shapiro and Stiglitz (1984) and self-enforcing contracts (Levin 2003). Deals with misaligned AIs are already discussed, with credible human commitment as the main obstacle. The common-cause ceiling is standard reliability engineering. What is added here is only the machine-checked assembly.

## Reproduce

    cd levers && lean Compact.lean
    for s in 11 42 101; do nohup python compact_check.py $s; done > compact_check.jsonl 2>&1
