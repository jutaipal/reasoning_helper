# Contrast readouts • 1 January 2027

Branch downstream-subtraction-and-attention, reasoning_helper at bc7cc70a.
Parent data and previous questions are in jutaipal/autoseed_graph
04ed5b538d9278dfe35d26936811d35cdc10b024, benchmarks/neural_forms/larger.
Analysis by OpenAI Codex (GPT-6).

> OK, but can you follow those 938 fly and 246 worm blocks downstream and see whether the actual wiring does the subtraction? are such circuits enriched compared to matched shuffles?

> can you commit to reasoning helper. and can you derive problems of current LLM design from the math inside?

## Plan fixed before inspecting downstream hits

We have inspected upstream membership, annotation names, confidence and
source coverage. These are conditional follow-ups on a previously selected
set, not an independent replication. Keep the original triads with ordered
output differences but no ordered single output. Test every qualifying
output pair. Require the common downstream target to be outside all six
nodes. Count each original block at most once per endpoint.

1. Primary signed proxy for literal subtraction requires equal nonzero
   contacts, opposite putative signs, and no contact from the third output.
   Primary anatomical opportunity has the same criteria except for sign.
   Fly proxies use unambiguously labelled larval acetylcholine and GABA
   (respectively + and −), matched by skeleton ID and unique name. Leave
   glutamate unassigned in the main test. Worm proxies require + or −
   in the expression-based Varshney prediction, leaving mixed and unknown
   edges unassigned. No transfer from adult flies. Treat confidence ≥4
   in fly, stronger edges, direct bypasses, same signs, unequal gains,
   independent output pairs and fully signed paths as sensitivity checks.
2. Compare with 499 draws under each of two matched nulls. Freeze all
   selected upstream edges. In the first null, use same-weight, same-sign,
   same-cell-class-pair directed edge switches, preserving both endpoint
   degrees and strengths. Use reversible transitions from a common random
   intermediate state to test conditionally. In the second, fix topology
   and signs and permute weights within source, target class and sign.
   Re-evaluate all pairs and all targets in each draw. Use the larger
   inclusive upper-tail plus-one p times four for two endpoints by two
   animals. Report opportunity and support, including immobile nulls.
   No inference of measured inhibitory currents, firing or behaviour.

## Language-model plan

Derive the repeated-token invariant for normalised causal attention with
position-independent values and no sentinel. Test 1–16 identical tokens
with and without a distinct prefix on the frozen checkpoint. Inspect a
counterexample with a distinguished item and bound dilution of one value.
On the previous 264 prompts, decompose the two-option logit contrast on
each balanced 2 × 2 of first-letter identity and true majority. Test if
subtracting the effect of letter identity by relabelling and averaging
over the first swap improves decisions. Hold wording fixed. Confirm on
new lowercase pairs ab, cd, ef, gh, ij, kl and new seed 78352, with no
calibration. Compare ordinary, position averaging, label differencing
and both. The first two letters differ by design. Test at the level of
letter pairs, disclose multiplicity, and retain failures.

## New falsification after observing lowercase majority scores

A four-query external contrast scored 252/264 on lowercase majority.
It may reveal token-frequency sensitivity with no understanding of
comparison direction. Replace only "more" with "less" on the same lists.
A task-sensitive answer must reverse. On fresh pairs mn, op, qr, st, uv,
wx, hold the gap at two (9 vs 7), put three identical letters last and
cross their identity with majority. Compare with a four-query mean over
order permutations without relabelling. Inspect the effect of controlling
option bias directly. No new model fitting.

## Mechanism audit after comparator reversal failed

For each more/less prompt decompose the two-token margin via the final
residual stream and LayerNorm, holding its observed scale per example.
Separate attention, feed-forward and embedding/bias components. This
is a direct projection, not a causal intervention on earlier layers.
Test the eight-query projection odd under both identity and instruction
flips as an exploratory control. Check for mixed/unknown input signs,
for additional two-edge routes from the input triad into the nominated
downstream fly cell, and for a strict signed balance beyond the first
pair. Do not promote a local path to an isolated operation.

## Additional conditional endpoint, chosen after inspecting the routes

Re-evaluate both shuffles using only equal, signed, no-bypass hits for
which the six edges into the two readouts have a common assigned sign.
Require no other two-hop path in one test. In a second test retain all
two-hop paths, require every path to have assigned signs, and require
ordered separation to disappear upon removal of either arm alone and
upon flipping the cancelling arm to the same sign. These are exploratory
sensitivity analyses motivated by the observed hits.
