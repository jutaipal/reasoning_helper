# T006 — Reasoning rules as graded evidence

2026-12-24. Elementary results applied to this repository's own rules; no novelty claim.

**Prior work.** Treating named fallacies as arguments of graded strength is an established idea: Hahn and Oaksford (2007), [The rationality of informal argumentation](https://doi.org/10.1037/0033-295x.114.3.704) (not read in full), and (2006), [A normative theory of argument strength](https://doi.org/10.22329/il.v26i1.428) (not read in full), measure it with Bayesian probability. Hahn and Hornikx (2015), [A normative framework for argument quality](https://doi.org/10.1007/s11229-015-0815-0) (not read in full), extend it to argument schemes. This note applies the idea to the repository's own rules.

**Problem.** "Correlation is not causation" is often used as if it meant "correlation is no evidence of causation". That commits F42: a degree of support is replaced by yes or no. Any rule here can be misused this way. Naming a fallacy shows that a conclusion is overstated, not that it is false or that the reason is worthless.

## 1. Weak evidence has a direction

Observation E raises the probability of H exactly when P(E|H) > P(E|not H). In odds, posterior = prior × P(E|H)/P(E|not H).

**Proposition.** If H implies E, 0 < P(H) and P(E) < 1, then P(H|E) = P(H)/P(E) > P(H). Proof: P(H and E) = P(H). So some deductively invalid steps still give support:
- affirming the consequent (F27): seeing B raises the probability of A when A implies B;
- quantifier reversal (F26): "one drug works for all" implies "each patient responds to some drug", so the second supports the first;
- absence of evidence (F23): if absence guarantees a negative test, a negative test supports absence. The support is weak when the test often misses.

The increase can be tiny. It says how to update, not what to conclude.

## 2. From a correlation to a cause

Let the possible explanations of a dependence between X and Y be H₁…H_m: X causes Y, Y causes X, a common cause, selection, chance, and combinations. Then

P(H_i | data) = P(H_i) P(data|H_i) / Σ_j P(H_j) P(data|H_j).

**Assumption to state first: is the set of explanations open or closed?** The usual rule, "correlation does not establish causation", assumes an open set: possibly infinite, with some alternative always unexamined. It does not hold in that form for a closed set.

| Set of explanations | What a correlation can do |
|---|---|
| Closed and finite, all listed | Raise the probability of a cause; with the alternatives eliminated, establish it |
| Infinite, but covered by classes that a design can exclude | The same, class by class: randomisation makes all pre-existing common causes, however many, independent of the treatment |
| Open: something unlisted may remain, finite or infinite | Raise the probability, but only up to the cap below |

So the dividing line is open against closed. Infinity matters because an infinite set cannot be checked one member at a time. In no row is the correlation worthless.

- **A closed list allows inference by elimination.** In a finite system whose variables and explanations are all listed, ruling out the others leaves the cause. Time order removes Y → X, randomisation removes common causes, and a suitable null makes chance unlikely.
- **An open list caps the conclusion.** If "something not listed" keeps probability u after the data, no listed explanation can exceed 1 − u. The work is in showing that u is small.
- **Direction needs more than one correlation.** Two linear-Gaussian models, X → Y and Y → X, can fit one correlation equally well. Time order, interventions or other variables must separate them.
- **No correlation is not proof of no cause.** Effects can cancel or be nonlinear.

## 3. Check in simulated finite systems

`causal_support.py`: random linear systems of six observed variables; X and Y are picked at random, so before seeing data P(X causes Y) is about 0.16. Ranges cover three seeds.

| | X causes Y | Either causes the other |
|---|---|---|
| All variables observed, correlation below 0.1 | 0.03 | 0.06 |
| All variables observed, correlation 0.7 or more | 0.48–0.49 | 0.96–0.97 |
| Two hidden common causes, correlation below 0.1 | 0.05 | 0.10 |
| Two hidden common causes, correlation 0.7 or more | 0.38–0.40 | 0.76–0.78 |

A strong correlation roughly triples the probability here, and much of the remaining doubt is direction. Hidden causes weaken this without removing it. These numbers describe one family of random systems with known priors. They are not rates for real studies, and sampling error and selection are left out.

## 4. How to use the rules

- **Discovery:** use correlations, analogies, expert opinion and other weak evidence to rank candidates. Do not drop a candidate because its support has a fallacy's name.
- **Verification:** compare the strength of the wording with the strength of the evidence. "X causes Y" needs the alternatives made unlikely; "X is a more likely cause than before" needs only a likelihood ratio above one.
- **Some errors are not matters of degree:** a wrong count, a wrong formula or an irrelevant premise gives no support as stated. `fallacy_detector/catalogue.tsv` marks each form `graded` or `none`. This split is a judgement and depends on context.

## 5. Balancing false alarms and misses

Let a detector flag unsound steps at rate a and sound steps at rate b, and let q be the share of steps that are unsound. With h the binary entropy, one flag carries

I = h(qa + (1 − q)b) − q h(a) − (1 − q) h(b) bits about whether the step is unsound.

- **The most informative threshold maximises I.** It depends on q, so a threshold tuned on half-and-half pairs need not suit real text. The highlighter page takes q as an input.
- **It is not the 0.5 rule.** For calibrated confidence, the threshold with least expected cost is C_fp/(C_fp + C_miss), which is 0.5 for equal costs. That minimises mistakes, not lost information. When errors are rare, the most informative threshold is lower.
- **Any flag loses information.** A flag is a function of the confidence score, so it cannot carry more information than the score (data-processing inequality). Reporting only the flag is F42 again: keep the score.

Illustration, not a measurement (scores normal with unit variance, means 1.5 apart):

| Unsound steps | Flag at the most informative cut | Flag at probability 0.5 | Full score |
|---|---|---|---|
| 50% | 0.23 bits | 0.23 | 0.32 |
| 20% | 0.15 | 0.12 | 0.22 |
| 5% | 0.048 | 0.017 | 0.071 |

On the synthetic pairs, every threshold from 0.3 to 0.8 gave the same perfect result, so they cannot choose one. The checker's a, b and q for real texts are not known, so no threshold in this repository has been shown to be optimal.

## 6. Major errors and shorthand

How sure we are that a step is unsupported and how much it matters are different quantities, so the checker scores them separately.

- **Major:** a reader who trusted the sentence would believe or do something the evidence does not support.
- **Minor:** shorthand that a careful reader would take in its supported sense, and that a small rewording would fix.

Abstracts trade precision for clarity, and the full text is usually more exact, so conventional shorthand there counts as minor. The allowance changes severity, never confidence, and minor flags stay visible. It has a limit: many readers see only the abstract, so an unsupported cause, treatment or safety claim stays major even if the full text corrects it. The split is a judgement and has not been tested for agreement between people.
