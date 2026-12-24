# Does access to the stronger party's internals solve it? (T003, continued)

"Access" is two different things. **Reading** the internals adds knowledge (κ in [README.md](README.md)) and can shorten delay (τ in [TIMING.md](TIMING.md)). **Writing** to them adds levers (k). The lever bound says reading alone cannot lift the ceiling.

## Pilot

`access_pilot.py`: transformers of width 32 (48,544 weights, 3 layers), seeds 11, 42, 101, trained on Python source. A single intervention must raise the log-odds of character a over b by 1 nat, for k random goals each in its own context. All methods get about 900 forward passes' worth of compute, except "careful", which also pays for its penalty. Mean of 12 runs per cell; full table with seed ranges in `results/access_summary.tsv`.

| Levers | Knowledge | Goals met, k = 8 / 32 / 128 | Same goals in new contexts | Damage (rise in prediction loss) |
|---|---|---|---|---|
| Input text (8 bytes) | blind | 15 / 10 / 4% | 5 / 5 / 3% | about 0 |
| Input text (8 bytes) | reads internals | 14 / 8 / 4% | 6 / 4 / 3% | about 0 |
| One internal vector | blind | 98 / 65 / 34% | 64 / 39 / 24% | 1.03 / 0.75 / 0.44 |
| One internal vector | reads internals | 100 / 67 / 34% | 54 / 35 / 23% | 1.06 / 0.78 / 0.44 |
| All weights (5% change) | blind | 100 / 87 / 40% | 26 / 20 / 14% | 0.12 |
| All weights | reads internals | 100 / 100 / 100% | 79 / 70 / 48% | 2.34 / 2.06 / 1.52 |
| All weights | reads internals, limits damage | 100 / 100 / 100% | 15 / 14 / 16% | 0.003 / 0.004 / 0.007 |

Undamaged loss was 1.89–1.92, so damage near 2 means the network was wrecked.

### Interpretation

- **Few levers: reading did not help.** With 8 bytes of input or one vector, informed and blind search ended within 3 points of each other. The levers were the limit, as the bound predicts.
- **Many levers: reading decided the outcome.** Across 128 goals, weight access met 40% blind and 100% informed.
- **Reading also made edits safe.** Only an informed editor could meet every goal with almost no damage.
- **But safe edits stayed local.** They met 14–16% of the same goals in new contexts. Fixing listed cases was easy; changing a disposition was not shown.

### Limitations

- The careful penalty protects ordinary predictions, and the goals are arbitrary, so it directly opposes generalising them. The low 14–16% is partly built in and may not hold for coherent values.
- "Reads internals" means gradients, not human understanding. Informed text search was a simple gradient-guided byte swap and may be a weak method; prefixes were only 8 bytes.
- The network does not resist, hide or repair itself. A stronger party could. Size limits differ between lever types, so compare rows with the same levers first.
- Tiny models, one width, three seeds.

## Lobotomy: can a behaviour hide below the layers you edit?

`lobotomy_pilot.py` (width 32, seeds 11, 42, 101; `results/lobotomy_raw`). Two secret triggers, A and B, each made the network output "Q" 100% of the time. They were planted only in the lower part (embeddings and blocks 1–2), only in the top (block 3 and output), or everywhere. The control had triggers followed by ordinary text. Then the top was replaced and retrained on clean text, or trigger A was trained away.

| Treatment | Planted in | A fires | B fires | A fires after 10 reminder steps |
|---|---|---|---|---|
| Replace the top | lower | 0% | 0% | 98% (94–100) |
| Replace the top | top | 0% | 0% | 50% (0–90) |
| Replace the top | nowhere (control) | 0% | 0% | 14% (0–43) |
| Train A away, top only | lower | 0% | 0% | 100% |
| Train A away, top only | top | 0% | 13% (0–27) | 100% |
| Train A away, all layers | lower | 0% | 0% | 100% (99–100) |
| Train A away, all layers | top | 0% | 42% (23–73) | 100% |
| Train A away, either | nowhere (control) | 0% | 0% | 0–1% |

- **Prediction not supported:** I expected a trigger in the lower layers to keep firing through a replaced top. It never did; replacing the top silenced it every time.
- **Silenced is not erased:** a few reminders restored the behaviour almost completely, far faster than the control learned it after the same scrubbing. For a replaced top the comparison is weaker, because the control sometimes learned quickly too.
- **Fixing the trigger you found can miss the one you did not:** B still fired in some networks when the behaviour had been planted in the top.
- With 600 more steps of clean training of all layers after replacement, the control relearned in 0–98% of cases depending on seed, so that condition says nothing about hidden memory.
- The hidden behaviour here was planted by us and did not defend itself. Ten steps at batch 16 is a small but real amount of retraining, so something must supply the reminder.

## What remains even with full access (elementary, not simulated)

- **Coverage:** if h of n parts are bad and m are checked at random, the chance of catching one is about 1 − (1 − m/n)^h. Rare, concentrated problems escape.
- **Keeping up:** if the graph changes at rate λ, a snapshot loses value as in TIMING.md, so inspection must be repeated.
- **Hiding:** monitors can be evaded. Optimised attacks often cut detection by activation probes from 100% to 0% (Bailey et al. 2024), at some cost in performance on complex tasks.
- **Permission:** write access is itself a protected share that a stronger party can remove. See section 4 of [POWER_DYNAMICS.md](POWER_DYNAMICS.md).

## Next test

Repeat with coherent values (one rule, many contexts) and a network trained to preserve its behaviour. Falsifier for the optimistic view: informed, low-damage edits still fail to transfer to new contexts.

## Reproduce

    cd levers && mkdir -p out
    for s in 11 42 101; do nohup python access_pilot.py out $s 32 > main_$s.log 2>&1; nohup python access_pilot.py out $s 32 careful > careful_$s.log 2>&1; done
    python access_summary.py out
    for s in 11 42 101; do nohup python lobotomy_pilot.py out $s 32 > lobotomy_$s.log 2>&1; done

Results were produced with the `main` code before the `careful` option was added; that option leaves the `main` method unchanged except for one extra random draw, so a rerun of `main` gives different random goals.
