# From a possible difference to a downstream target

## What was traced

The [parent scan](https://github.com/jutaipal/autoseed_graph/tree/04ed5b538d9278dfe35d26936811d35cdc10b024/benchmarks/neural_forms/larger/readouts)
identified all 246 qualifying worm blocks and 938 in a fixed sample of
32,768 larval fly blocks. The larval sample is a subset of 78,130,399
complete blocks. Here we follow every original candidate through every
direct outgoing chemical contact in the corresponding processed matrix.
The fly matrix includes axon-to-dendrite contacts only. These are
overlapping subgraphs of one reconstruction per species.

Each block has three input neurons and three outputs. For binary active
inputs of equal strength, no single output orders all four counts 0–3.
At least one output difference does. Specifically, after choosing one
overall sign, sorted effective gains must satisfy 0 < a ≤ b ≤ c < a+b.
The strongest singleton is below the weakest pair. This ensures recoverable
counts by thresholds, even with unequal step sizes.

All qualifying pairs were retained. In the fly, 1,031 block–pair records
collapse to 560 unique output pairs. In the worm, 264 collapse to 42.
A shared target must be a seventh neuron, outside the original six.
“Exclusive” means the third output does not project to that target. Other
inputs can still reach it. The primary proxy requires an exclusive target,
equal contact counts from the two arms and opposite assigned signs. For
common input u to both arms the net contribution is
a(x+u) − b(y+u) = ax − by + (a−b)u. It cancels every common input if and
only if a=b. Equal anatomical counts are an imperfect proxy for that
functional equality.

## Conditional enrichment tests

| Endpoint, counted once per block | Fly | Rewire mean | Weight mean | Worm | Rewire mean | Weight mean |
|---|---:|---:|---:|---:|---:|---:|
| Any external common target | 626 | 751.95 | 626 | 228 | 223.02 | 228 |
| Exclusive target | 580 | 726.95 | 580 | 199 | 199.46 | 199 |
| Equal contacts, either sign or unknown | 324 | 379.60 | 329.94 | 187 | 174.90 | 171.24 |
| Opposite assigned signs, any contact counts | 69 | 96.60 | 69 | 1 | 0.63 | 1 |
| **Equal contacts and opposite signs** | **19** | **50.03** | **26.97** | **0** | **0.37** | **0** |
| Same test with ≥2 contacts per arm | 5 | 22.55 | 10.36 | 0 | 0 | 0 |
| Opposite signs, actual gains still order counts | 48 | 74.61 | 47.42 | 0 | 0.37 | 0 |

The last two columns of means for topology-only criteria under fixed
wiring necessarily reproduce the observation. The 19 fly blocks comprise
11 distinct eligible output pairs, 15 targets and 37 block–pair–target
records. The count of 11 pairs compares with means 21.15 and 13.21.
The inclusive upper-tail probabilities for equal opposite-sign blocks
were 1.000 and 0.938 for fly, 1.000 and 1.000 for worm. For equal contacts
regardless of sign they were 1.000 and 0.670 for fly, 0.286 and 0.072
for worm. All four corrected primary p values were 1. These were
enrichment tests. The smaller fly count relative to rewiring is sensitive
to what is preserved and does not establish selection against subtraction.
In worm the fixed-mask null never produced a qualifying signed block,
so it has no power here.

### Controls and scope

* Freeze the union of the nine upstream edges of all selected blocks
  (3,938 fly, 371 worm). This asks about downstream organisation given
  these candidates. It does not refit the upstream discovery process.
* Rewiring uses directed endpoint switches within equal-weight, source
  class, target class, sign and source transmitter strata. Reject loops,
  occupied edges and duplicates. Preserve each endpoint’s degree, strength
  and sign counts. Propose four times the number of unfrozen edges. From
  the observed state take one reversible walk to a common intermediate
  state. From there take 499 separately seeded walks of identical length.
  Within this conditional null the observed graph and draws are exchangeable
  given the intermediate state under a uniform stationary law. This
  requires symmetric proposals, including rejections. It does not require
  claiming independent samples from a globally mixed chain. In worm,
  predicted edge signs travel with the stubs within transmitter strata.
  Newly proposed contacts have no measured sign.
* A separate fixed-mask control permutes weights within source, target
  class and sign. Each of 499 draws preserves every original edge,
  outgoing strength and polarity, with incoming strength allowed to vary.
  Overlapping blocks see the same randomized edges. The mean numbers of
  changed original contacts on eligible sender rows were 6,297 and 5,076
  of 8,846 in fly, 135 and 130 of 410 in worm. Neither null controls
  continuous position or every unmeasured cell subtype.
* Primary p = (1 + draws at least as large)/500. Require enrichment
  under both controls by taking the larger p, then multiply by four for
  two species and two primary criteria, capped at one. Auxiliary columns
  and follow-ups are descriptive. The generic adjusted fields in the
  auxiliary JSON files are unused. Refer to the raw upper tails.

## Sign assignment and missing information

We joined [larval skeleton metadata](https://github.com/neurodata/bilateral-connectome/blob/0ff9bbe0515504b88ac827c6a31481db47a92ad2/data/processed-elife/unmatched_full_nodes.csv)
to [larval transmitter records](https://github.com/flyconnectome/drosophila_neurotransmitters/blob/a9417412c8a70fcc9f80a65ca5bc6064eba07be3/gt_data.csv)
by exact skeleton ID and unique cell name. We required only one transmitter
with positive evidence across the rows. The main model assumes acetylcholine
is positive and GABA negative. Glutamate, conflicts and missing labels are
unassigned. Signs at individual postsynaptic receptors remain unmeasured.
The [worm expression workbook](https://linkgroup.hu/docs/S5_Data.xlsx),
Varshney sheet, supplies receptor-informed predictions. Multiple rows for
one directed edge agreed on predicted polarity. Summed edge weights matched
all 2,194 processed connections exactly. “Complex” and “no pred” remain
unassigned. The sources are input data only. See [hashes](dataset.py).

Only 100/324 balanced fly blocks and 36/187 balanced worm blocks contained
a balanced target with both signs assigned. In 151 worm blocks all balanced
options were unresolved. Every resolved balanced worm pair had the same
assigned sign. Zero detected therefore leaves considerable uncertainty.

| Alternative fly sign assumption | Blocks | Switch mean | Weight mean | Upper tails |
|---|---:|---:|---:|---|
| Both downstream assignments at confidence ≥4 | 17 | 26.44 | 20.53 | .986, .844 |
| Treat glutamate as inhibitory | 50 | 79.99 | 52.91 | 1, .660 |
| Treat glutamate as excitatory | 76 | 116.49 | 85.03 | 1, .808 |

An initial sensitivity replay changed the randomisation strata when low
confidence labels were masked. The equality check rejected it. The saved
analysis applies all three readings to unchanged draws, with matching
switch acceptance, mobility and both primary counts on every draw.

## Following all two-step paths

For an additional check require (i) the same assigned sign on all six
incoming arm edges, (ii) no direct edge from any input to the target and
(iii) a balanced opposite-sign pair. Four fly blocks passed. In two,
the pair forms the only two-step paths from those inputs to the target.
The others can be influenced by parallel routes. These filters were
chosen after inspecting the initial traces.

| Fly block index | Readouts (+, −) | Target ID | Difference gains | Gains if both arms positive |
|---|---|---|---|---|
| 43 | MBE18 R, MBE11b R | 3913629 | 4, 11, 14 | 6, 17, 24 |
| 1810 | MBE18 R, MBE6 R | 17913199 | 10, 4, 12 | 32, 8, 18 |

Both examples share MBE18 right (8980589). Each arm supplies just one
contact at its target and each target receives many other inputs (50 and
44 senders). For block 43 the maximum singleton is 14 and the minimum
pair is 15. Same-sign addition gives 24 versus 23 and loses the separation.
For both examples removing either arm also loses separation. In the two
networks the observed isolated counts were 2 and 0. The fly null means
were 2.07 and 0.93 (upper p=.678 and .212). The worm nulls were both
identically zero. Requiring all routes resolved, loss upon removing either
arm and loss upon changing the inhibitory arm to excitation gave 2 fly
blocks versus 2.26 and 0.98 (p=.748 and .236).

Block 24205 illustrates why a local match can mislead. Two contacts per
arm from MBE7b R and MBE15b R reach 13806524. Eight other intermediates
carry signals from the same inputs to this target. In a two-step linear
model, each path contributes the product of signed contact counts. Bound
unknown paths by either sign independently and consider the worst adjacent
gap for count separation. This gap was 247 with both arms, 243 without
both. The proposed pair was dispensable under that model. Treating
downstream confidence below 4 as unknown removed this guarantee. These
units are contact products. No gain, temporal integration, saturation,
background drive or sign has been physiologically calibrated.

**What would change the conclusion?** Record outputs under all eight input
patterns. Estimate both gains and signs independently. Vary common drive
while holding the difference fixed. Test whether silencing each arm
separately abolishes count separation and whether it returns on restoration.
The weakest candidate margins are only one or two contact units. If
single-contact paths are unreliable, both isolated examples disappear.
A separate disynaptic inhibitory relay, recurrence and other compartments
are outside this direct-target screen.
