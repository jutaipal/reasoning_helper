# Argument forms

Generated from `catalogue.tsv` by `make_forms.py`. Each form is a fallacy only when its "sound when" condition fails. F01–F44 are the repository's patch set (see `../FAILURE_MODES.md`); S01–S28 are standard fallacies for reference.

**These are not verdicts.** `Graded` means that the reason usually gives some support, so the error is claiming too much: a correlation is evidence for a cause, but does not establish one. `None` means a wrong quantity, a wrong step or an irrelevant reason, which gives no support as stated. See `../theory/GRADED_RULES.md`. The split, and the nearest-standard mapping (`=` equivalent, `~` partly overlapping, `-` none in the S list), are this project's judgement.

## Patch set

| ID | Name | Argument from … | to … | Support | Sound when | Nearest standard |
|---|---|---|---|---|---|---|
| F01 | Objects versus kinds | the number of objects | the number of kinds | None | identical objects were collapsed first | ~ Equivocation |
| F02 | Statistics to biology | a statistical enrichment, or the lack of one | a biological mechanism, or its absence | Graded | an intervention or equivalent design identifies the mechanism; for absence, the test would have shown it | ~ False cause |
| F03 | Imposed pattern | a pattern fixed by selection | a preference of the system | None | it exceeds a null selected in the same way | ~ Circular reasoning |
| F04 | Ecological fallacy | a group-level association | an individual-level association | Graded | the conclusion stays at group level, or individual data agree | ~ Division |
| F05 | Known positives | recovery of known positives, or few false positives | correctness of the new candidates, or that little was missed | Graded | the error rate in question was measured separately | - |
| F06 | Incomplete possibilities | the cases considered | all possible cases | Graded | the listed cases are exhaustive | ~ False dilemma |
| F07 | Assumed trade-off | an observed trade-off | a necessary trade-off | Graded | a bound or a failed search for joint improvement supports it | ~ False dilemma |
| F08 | Assumed independence | separate probabilities | their product | None | independence is justified, or only a bound is claimed | - |
| F09 | Significance as size | statistical significance, or the lack of it | a large or important effect, or no effect | Graded | the effect size and its interval are given; for no effect, the interval excludes every effect that matters | - |
| F10 | Resemblance as rule | superficial resemblance | the same rule | None | the derivation carries over | ~ False analogy |
| F11 | Selection (collider) bias | an association among the selected | an association in the population | Graded | selection does not depend on both variables | ~ Hasty generalisation |
| F12 | Survivorship bias | the survivors | everyone who started | Graded | failures are in the denominator | ~ Cherry picking |
| F13 | Pseudoreplication | the number of measurements | the number of replicates | None | the analysis uses the experimental unit | ~ Hasty generalisation |
| F14 | Regression to the mean | recovery from an extreme | the effect of an intervention | Graded | a comparable untreated group was followed | ~ False cause |
| F15 | Correlation as proof of cause | a correlation | a cause | Graded | other explanations are excluded or made unlikely, or the claim is only that a cause is more likely | = False cause |
| F16 | Multiple testing | the best of many tests | a real effect | Graded | the number of tests is corrected for | ~ Cherry picking |
| F17 | Data leakage | performance on related data | performance on new data | Graded | test data are independent of training data | - |
| F18 | Base-rate neglect | the accuracy of a test | the probability of the condition | None | prevalence is included | - |
| F19 | Simpson's paradox | a pooled trend | the trend in each group | Graded | each group was examined | ~ Division |
| F20 | Metric as goal | improvement in a proxy | improvement in the goal | Graded | the goal was measured separately | - |
| F21 | Single-cause fixation | one plausible explanation | the only explanation | Graded | rivals were tested | ~ False cause |
| F22 | Fit as mechanism | predictive fit | the true mechanism | Graded | the claim is limited to prediction, or interventions agree | - |
| F23 | Absence of evidence | not having seen it | its absence | Graded | it would very probably have been seen | = Appeal to ignorance |
| F24 | Omitted quadrants | the rejection of one option | the truth of the other | Graded | the options are exhaustive and exclusive | = False dilemma |
| F25 | Broken null | a shuffle that ignores dependence | a valid p-value | None | dependent units were shuffled together | - |
| F26 | Quantifier reversal | "each has some" | "some one fits each" | Graded | the argument runs the other way | - |
| F27 | Conditional reversal | "if A then B" | "if B then A" | Graded | the condition is also necessary, or the contrapositive is used | = Affirming the consequent |
| F28 | Order of operations | one order of operations | any order of operations | None | the operations commute | - |
| F29 | Invalid composition | parts that each work | a whole that works | Graded | the combination was tested | = Composition |
| F30 | Belief bias | a believable conclusion | a valid argument | None | the form itself is valid | - |
| F31 | Correlated reviewers | agreement between similar judges | independent confirmation | Graded | an independent check agrees | ~ Appeal to popularity |
| F32 | Premature rejection | failure in a weak test | falsity | Graded | the test had high power, or the candidate is only deferred | ~ Appeal to ignorance |
| F33 | Dimensionality | the number of possible inputs | the difficulty of the rule | Graded | no lower-dimensional structure exists | - |
| F34 | One factor at a time | many factors changed at once | nothing learned about any one | None | the factors were completely confounded | - |
| F35 | Built-in structure | a structure the analysis assumes | a structure in the world | None | it recurs in independent evidence | ~ Circular reasoning |
| F36 | Failed transfer | a lesson learned in one field | a lesson only for that field | None | the structure really differs | - |
| F37 | Noisy parts | unreliable individual values | an unreliable average | None | errors are shared or biased | ~ Composition |
| F38 | Completeness | incomplete sampling | no possible inference | None | the sampling is uninformative about the target | - |
| F39 | Useless labels | the cost of labels | their lack of information | None | the labels reveal no grouping | - |
| F40 | Random and systematic error | a large sample, or noisy data | an accurate answer, or a useless one | None | the errors average out (accurate), or are biased or shared (useless) | - |
| F41 | Many effects | many measured changes | many separate causes | Graded | the causes were separated | - |
| F42 | All or nothing | an imperfect effect | no effect (or a complete one) | None | the magnitude is kept | ~ False dilemma |
| F43 | Perfect measurement | a measured value | the true value | None | the error is small relative to the difference | - |
| F44 | Garbage in, pattern out | a pattern after processing | a pattern in nature | Graded | it exceeds null data put through the same processing | ~ Circular reasoning |

## Standard set

| ID | Name | Argument from … | to … | Support | Sound when |
|---|---|---|---|---|---|
| S01 | Ad hominem | a flaw in the speaker | a flaw in the claim | Graded | the claim rests on the speaker's word and the flaw bears on it |
| S02 | Tu quoque | the speaker's inconsistency | the falsity of the claim | Graded | the speaker is a counterexample to the claim |
| S03 | Appeal to authority | an expert's word | the truth of the claim | Graded | the expertise is relevant and reflects the evidence |
| S04 | Appeal to popularity | many believers | the truth of the belief | Graded | the claim is about what people choose or believe |
| S05 | Appeal to tradition | long practice | good practice | Graded | the record shows that it works |
| S06 | Appeal to nature | naturalness | safety or goodness | Graded | the property follows from what it contains |
| S07 | Appeal to emotion | a strong feeling | a fact | None | evidence for the fact is given |
| S08 | Appeal to consequences | an unwelcome result | falsity | None | the consequence is a failed prediction |
| S09 | Straw man | a distorted version of a view | the failure of the view | None | the actual view is addressed |
| S10 | Red herring | an irrelevant point | the point at issue | None | the point bears on the question |
| S11 | False dilemma | two listed options | only two options | Graded | no other option exists |
| S12 | Slippery slope | a first step | a disastrous last step | Graded | each link is supported |
| S13 | False cause | what came before | what caused it | Graded | repeated intervention shows it |
| S14 | Hasty generalisation | a few cases | all cases | Graded | the sample is large and representative |
| S15 | False analogy | one similarity | another similarity | Graded | the shared features produce the property |
| S16 | Composition | a property of the parts | a property of the whole | Graded | the property adds up |
| S17 | Division | a property of the whole | a property of each part | Graded | the property is required of each part |
| S18 | Equivocation | one sense of a word | another sense of it | None | the sense is constant |
| S19 | Circular reasoning | a claim | the same claim | None | the support is independent |
| S20 | Appeal to ignorance | no disproof | truth | Graded | a search would have found it |
| S21 | Denying the antecedent | "if A then B" and not A | not B | Graded | the condition is "if and only if" |
| S22 | Gambler's fallacy | a run of outcomes | a reversal | None | the claim is about the process and not the next draw |
| S23 | Cherry picking | chosen cases | the overall record | Graded | all cases are shown |
| S24 | Sunk cost | past spending | future value | None | future costs and gains decide |
| S25 | No true Scotsman | a counterexample | a narrower definition | None | the definition was fixed beforehand |
| S26 | Middle ground | two opposed claims | the truth halfway | Graded | the values are equally good measurements of one thing |
| S27 | Genetic fallacy | the origin of an idea | its worth | Graded | the worth is judged by tests |
| S28 | Affirming the consequent | "if A then B" and B | A | Graded | B is denied and so A is denied |
