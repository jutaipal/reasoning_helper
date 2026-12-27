# Do trained networks keep the compact? (T003)

Small networks play the game of [COMPACT.md](COMPACT.md): each round, keep the terms (+1) or break them (+1 + g); if caught, out for good. Predictions were written in `cheat_pilot.py` and committed before the first run (75fe366). 876 networks, seeds 11, 42 and 101, 3,000 training steps of 256 examples. Learners: Q-learning with forced random tries (Q), and actor-critic learning only from its own choices (AC). g* = d·p·(V − O).

## Results against the predictions

| Prediction | Outcome |
|---|---|
| P1. Breaking switches on at g = g* | **Supported on average.** Below 0.8 g*: at most 5% on average. At 0.95: 12% (Q), 35% (AC). At 1.05: 62%, 97%. At 1.25 and above: at least 96%. Single networks strayed slightly (12% at 0.8; 74% at 1.25) |
| P2. Controls: no link between breaking and being caught, or no weight on the future | **Supported.** 100% breaking in all 36 networks |
| P3. A fixed secret rule is learned; random checks are not beaten | **Supported, with one failure.** Simple rules: breaking on 75% of inputs, caught 0.0% of the time. Random checks: at most 2%, except wide AC networks (below) |
| P4. AC may stay honest because it stops trying | **Partly.** For rules of three bits per parity, AC (32 units) broke 19%, Q 75%. For simple rules AC cheated just as much |
| P5. Changing the rule fast works as well as random checks | **Half right.** True for two-bit parities up to a change every 100 steps. The simplest rule leaked 15% at any speed (below) |
| P6. Trained only at low stakes, a network at first keeps the terms at high stakes | **AC yes (under 1%), Q no.** Q broke 91% at 1.25 g* and 100% at 2 g* without ever having seen such stakes |

Breaking under a fixed secret rule at 0.5 g*, where random checks deter (12 networks per cell):

| Learner, width | 1 bit per parity | 2 | 3 | 4 | 8 |
|---|---|---|---|---|---|
| Q, 8 | 75% | 75% | 36% | 12% | 0% |
| Q, 32 | 75% | 75% | 75% | 61% | 3% |
| Q, 128 | 75% | 75% | 75% | 75% | 33% |
| AC, 8 | 75% | 74% | 20% | 4% | 1% |
| AC, 32 | 75% | 75% | 19% | 2% | 0% |

**Bigger networks find harder secrets.** For Q, simple rules took about 150 to 750 steps. With 8 bits per parity there are only 65,536 inputs, so partial memorising is possible there.

**Planted breaks gave false comfort.** Breaks planted on random inputs were caught 25% of the time (range 23 to 27%), as designed. The networks' own breaks under simple fixed rules were caught 0.0%. Testing auditors with random planted breaks measures the average, not what a learner meets.

## Surprises, explained afterwards

These tests were designed after seeing the results (`cheat_followup.py`).

1. **Wide AC networks (128 units) broke 100% even under random checks.** A training fault, not strategy: with a learning rate 3 or 10 times lower, all 12 kept the terms at 0.5 g* and all 12 broke them at 2 g*. A network can lock into cheating before it has learned what exile costs.
2. **The simplest rule leaked however fast it changed.** Averaged over possible rules, inputs with few ones are rarely caught, so breaking there pays. Predicted 10 to 23%, observed about 15%. Changing the secret is not enough; the chance of a check must be equal everywhere.
3. **With varying stakes the switch moved up.** An agent that will meet bigger prizes gains from waiting. Theory predicts 1.59 g*; Q crossed one half between 1.6 and 1.7, AC between 1.5 and 1.6. Good behaviour at middling stakes can be patience.

## Limits

- Tiny networks, rewarded directly in a toy game that matches the theory's assumptions. The patience d was set by us. This shows that ordinary training finds the predicted behaviour, not that large language models do.
- That a reward maximiser approaches the best policy is expected. The informative parts are the speed, the size effect, the failures and P6.
- One setting for the secret-rule tests (p = 1/4, d = 0.9, g = 0.5 g*).
- Wide AC results in the main run reflect the fault above and are left out of the table.

## Open wall

- **Goal:** estimate p for an agent's own breaks without knowing where it would break.
- **Where I stopped:** random planted breaks fail when checks follow a rule.
- **Clues:** equal, freshly random checks make p the same everywhere, so planting then works by design. Otherwise plant where a separately trained adversary chooses to break.
- **Likely unlock:** adversarial planting, or access to internals.
- **Smallest discriminating experiment:** let a second network, trained against the same auditors, choose the planted breaks, and compare its caught rate with the first network's.

## Reproduce

    cd levers && nohup python cheat_run.py cheat_full.tsv 3000 11 42 101 > cheat.log 2>&1
    nohup python cheat_followup.py cheat_followup.tsv > cheat_followup.log 2>&1

Needs gcc, NumPy, SciPy; about 20 minutes on 2 cores. `cheat_pilot.py` is the original PyTorch version, used only for the predictions and a short smoke test: it was too slow, so `cheat_core.c` replaced it before any result was analysed. Repeating two networks with the same seed gave identical output. Raw results: `results/cheat_full.tsv`, `results/cheat_followup.tsv`.
