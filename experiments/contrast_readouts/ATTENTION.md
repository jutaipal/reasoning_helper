# What the mathematics of attention can lose

The following claims have different scopes. The first is an exact
conditional invariant, the second is a quantitative design constraint,
and the third is a failure measured in one small frozen model. The
[Lean file](../../proofs/ContrastReadouts.lean) verifies the algebraic steps
and the constant-preserving induction. It does not certify the numerical
forward pass or a universal explanation of reasoning failures.

## 1. Normalisation can discard multiplicity (F01, F03, F45)

**Rule of thumb.** Check whether the representation keeps the quantity
the problem asks for. **Formal check.** For a query with positive masses
w_i and values v_i, a head returns

$$
A=\frac{\sum_i w_i v_i}{\sum_i w_i}.
$$

If all v_i equal v then A=v, regardless of the masses. If a fixed
key/value multiset including its scores is replicated r times, numerator
and denominator both scale by r. Exact multiplicity disappears from this
readout. A downstream computation receiving only the same summary on two
different counts must fail on at least one.

A stronger example applies to an entire causal stack. Take an identical
token repeated n times with no other token, no position in the residual
stream or values, position only in query/key scores, each causal row
nonempty, and shared pointwise updates. All value vectors are initially
identical in each head. Normalised weighted averaging returns the same
vector at every position, even when positional rotation changes the
scores. Residuals, pointwise normalisation and feed-forward updates
preserve that equality. Induction on depth makes the final prediction
independent of n in exact arithmetic. This example covers a bare
rotary-query/key decoder under the stated assumptions.

**Near-match that breaks the proof.** Add a distinct sentinel with value
zero, give it and n items of value one equal weight, and the head returns
n/(n+1). The count is now identifiable in exact arithmetic, although the
adjacent gap is only 1/((n+1)(n+2)). A length-dependent channel, positional
values or a different token in the question can also break the premise.
A sentinel recovers a possible signal. A trained decoder still has to
use it. This is why the theorem cannot explain ordinary prompted counting
failure by itself.

**Direct numerical check.** For each of six space-prefixed token IDs
(A,C,X,a,c,x), compare lengths 1 through 16 with length 1. Pythia-70M
changed its top token on 0/90 nontrivial contrasts without a prefix. The
maximum absolute change in mean-centred logits was 0.0005404 in float32
and 1.14 × 10⁻¹² in float64. With a fixed extra token ID 0 at the start,
the maximum in float64 was 13.306 and all 90 top-token comparisons
changed. That control shows length sensitivity, not correct enumeration.
A practical design test is to preserve count or total mass alongside
normalised content and ablate each channel on unseen lengths.

## 2. Competing context can dilute an exception (F18, F38, F46)

**Rule of thumb.** Test a rare decisive item against varying numbers of
irrelevant items. **Formal check.** Hold the query and scores fixed. With
one item at logit s and n distractors at t, the mass on the item is

$$
\alpha=\frac{1}{1+n\exp(t-s)}.
$$

It exceeds half exactly when s−t > log n. At fixed logit advantage log 9,
one distractor leaves 90% mass, nine leave 50%, and 81 leave 10%.
Changing only the rare value by Δv changes the readout by αΔv.
This is a constraint on this head. Other heads, adaptive scores,
structured retrieval, residual routes and value magnitude can compensate.
A decisive test varies distractor count while holding content and
answer fixed, measures both attention mass and the answer margin,
and repeats with an equally long informative control. The example is
analytical and was not fitted to the language-model trials.

## 3. A frequency signal can survive while instruction reversal fails (F20, F36)

**Rule of thumb.** Pair every frequency comparison with its inverse.
**Formal check.** Write z as the first option's logit minus the second's.
The two options are held in fixed question order. For a given list with
two different leading items let S exchange just those two positions and
R exchange the two symbols throughout the list. S preserves the correct
answer. R reverses it. Four evaluations isolate the part that is invariant
to S and changes sign under R,

$$
D(x)=\tfrac14[z(x)+z(Sx)-z(Rx)-z(SRx)].
$$

This external readout never consults the true majority. It uses extra
queries and known task symmetries. It is meaningful only for the binary
non-tied task with the intended invariances. In a 2 × 2 decomposition
z = a + bH + cM + dHM for leading identity H and majority M coded ±1,
D = cM. This coefficient can encode arbitrary tail cues correlated with
majority. No count representation is implied by a positive c.

### Forced-choice results on the same 264 variants per panel

| Question and alphabet | Original | Average S | Difference R | Combined D |
|---|---:|---:|---:|---:|
| More, earlier uppercase test | 158 | 152 | 158 | 256 |
| More, six fresh lowercase pairs | 155 | 172 | 148 | 252 |
| Less, same lowercase lists | 104 | 100 | 114 | 8 |
| Correct for both instructions, lowercase | 3 | 14 | 2 | 0 |

The precise prompts are “Which is more common, a or b?” followed by
space-separated letters, a newline and “Answer:”. Change only “more” to
“less”. One space-prefixed token per option. At most two answers are
available for this comparison. Unrestricted next-token accuracy on
lowercase “more” was 0/264, so the diagnostic cannot be interpreted as
free generation. The first two items differ by design. Mean squared
margin contributions on the fresh “more” panel were 63.3% fixed label,
24.2% leading item, 12.0% majority-correlated and 0.4% interaction.
These components are orthogonal on this balanced design only.

Each 264 comprises 66 groups of four transformations, clustered further
into six pairs of letters. Combined D solved 63 of 66 groups for “more”.
The six paired gains over raw answers on lowercase were +9, +18, +21,
+14, +15 and +20 out of 44 each. Under independent sign exchangeability
of letter-pair gains, a two-sided sign randomisation gives p=.03125,
or .09375 after three alternative scoring rules. Shapes, one model,
one wording and shared prompts limit generalisation. Lowercase is new
in this test. Its symbols are not claimed to be unseen in pretraining.

**The missing operation.** On switching the question the four-query
choice changed on only 4/264 variants. For a list whose first option is
more frequent, let E=(D_more+D_less)/2 be the common part and
G=(D_more−D_less)/2 the instruction-sensitive part. Both choices are
correct exactly when G > |E|. On the 66 canonical lists oriented this
way, mean E was +0.25123 logits and mean G was −0.00130. G was positive
on 27 of 66. No group passed both instructions. This falsifies the
interpretation that a high majority score alone demonstrates a working
comparator. The model can prefer the frequent symbol for both questions.

A further 48 examples (12 groups, six other letter pairs, 9 against 7,
last three items identical) gave 25/48 original, 24/48 combined and
27/48 for a four-query average over orderings keeping the suffix fixed.
The combined score was 12/24 both when the suffix agreed and when it
conflicted with the majority. The transfer of the apparent benefit to
this small stress set failed. Multiple factors changed, so it does not
identify which one caused the drop.

### Where the margin comes from

For final residual h = embedding + sum of attention and feed-forward
updates, let u be the difference between output rows. With the observed
final LayerNorm standard deviation σ, scale γ and bias β, the margin is

$$
z = u^T\beta + \sum_r
\frac{(u\odot\gamma)^T(h_r-\overline{h_r}\mathbf 1)}{\sigma(h)}.
$$

This is additive for contributions at the realised scale. The numerical
reconstruction matched every raw two-option margin on both prompts to
within 0.000805 logits. Apply the same four-query contrast to each term.
The mean direct contributions were as follows, in logits oriented to
the more frequent symbol.

| Prompt | Attention updates | Feed-forward updates | Embedding and bias | Total |
|---|---:|---:|---:|---:|
| More | +0.25383 | −0.00428 | +0.00038 | +0.24993 |
| Less | +0.24480 | +0.00736 | +0.00034 | +0.25253 |

The largest direct mean attention component was layer 4 for both prompts
(+0.11636 and +0.11138). A small mean feed-forward term can hide large
opposing terms. Earlier updates also affect later ones. This decomposition
does not localise a causal circuit. Test that separately by exchanging
instruction-dependent activations at fixed list content and comparing
with norm-matched and irrelevant-word controls on fresh wordings.

## Boundary for model design

The exact invariant belongs to the specified architecture and inputs.
The lack of a reliable instruction reversal belongs to this checkpoint
and assay. A more explicit division between estimating a statistic and
applying an instruction is a testable design hypothesis. A useful model
must beat a direct counting program on a broader criterion such as cost
and coverage before a four-query correction would be justified. For
this literal task a deterministic counter computes both answers exactly.
