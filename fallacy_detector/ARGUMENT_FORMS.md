# Argument forms

Generated from `catalogue.tsv`. Each form is a fallacy only when its last column fails. F01–F44 are the repository's patch set (see `../FAILURE_MODES.md`); S01–S28 are standard fallacies for reference. The nearest-standard mapping is this project's judgement: `=` equivalent, `~` partly overlapping, `-` none in the S list (some, such as base-rate neglect, are well known elsewhere).

## Patch set

| ID | Name | Argument from … | to … | Sound when | Nearest standard |
|---|---|---|---|---|---|
| F01 | Objects versus kinds | the number of objects | the number of kinds | identical objects were collapsed first | ~ Equivocation |
| F02 | Statistics to biology | a statistical enrichment | a biological mechanism | an intervention or equivalent design identifies the mechanism | ~ False cause |
| F03 | Imposed pattern | a pattern fixed by selection | a preference of the system | it exceeds a null selected in the same way | ~ Circular reasoning |
| F04 | Ecological fallacy | a group-level association | an individual-level association | the conclusion stays at group level, or individual data agree | ~ Division |
| F05 | Known positives | recovery of known positives | correctness of the new candidates | specificity was measured separately | - |
| F06 | Incomplete possibilities | the cases considered | all possible cases | the listed cases are exhaustive | ~ False dilemma |
| F07 | Assumed trade-off | an observed trade-off | a necessary trade-off | a bound or a failed search for joint improvement supports it | ~ False dilemma |
| F08 | Assumed independence | separate probabilities | their product | independence is justified, or only a bound is claimed | - |
| F09 | Significance as size | statistical significance | a large or important effect | the effect size and its interval are given | - |
| F10 | Resemblance as rule | superficial resemblance | the same rule | the derivation carries over | ~ False analogy |
| F11 | Selection (collider) bias | an association among the selected | an association in the population | selection does not depend on both variables | ~ Hasty generalisation |
| F12 | Survivorship bias | the survivors | everyone who started | failures are in the denominator | ~ Cherry picking |
| F13 | Pseudoreplication | the number of measurements | the number of replicates | the analysis uses the experimental unit | ~ Hasty generalisation |
| F14 | Regression to the mean | recovery from an extreme | the effect of an intervention | a comparable untreated group was followed | ~ False cause |
| F15 | Confounding | a correlation | a cause | randomisation or an equivalent design excludes other causes | = False cause |
| F16 | Multiple testing | the best of many tests | a real effect | the number of tests is corrected for | ~ Cherry picking |
| F17 | Data leakage | performance on related data | performance on new data | test data are independent of training data | - |
| F18 | Base-rate neglect | the accuracy of a test | the probability of the condition | prevalence is included | - |
| F19 | Simpson's paradox | a pooled trend | the trend in each group | each group was examined | ~ Division |
| F20 | Metric as goal | improvement in a proxy | improvement in the goal | the goal was measured separately | - |
| F21 | Single-cause fixation | one plausible explanation | the only explanation | rivals were tested | ~ False cause |
| F22 | Fit as mechanism | predictive fit | the true mechanism | the claim is limited to prediction, or interventions agree | - |
| F23 | Absence of evidence | not having seen it | its absence | it would very probably have been seen | = Appeal to ignorance |
| F24 | Omitted quadrants | the rejection of one option | the truth of the other | the options are exhaustive and exclusive | = False dilemma |
| F25 | Broken null | a shuffle that ignores dependence | a valid p-value | dependent units were shuffled together | - |
| F26 | Quantifier reversal | "each has some" | "some one fits each" | the argument runs the other way | - |
| F27 | Conditional reversal | "if A then B" | "if B then A" | the condition is also necessary, or the contrapositive is used | = Affirming the consequent |
| F28 | Order of operations | one order of operations | any order of operations | the operations commute | - |
| F29 | Invalid composition | parts that each work | a whole that works | the combination was tested | = Composition |
| F30 | Belief bias | a believable conclusion | a valid argument | the form itself is valid | - |
| F31 | Correlated reviewers | agreement between similar judges | independent confirmation | an independent check agrees | ~ Appeal to popularity |
| F32 | Premature rejection | failure in a weak test | falsity | the test had high power, or the candidate is only deferred | ~ Appeal to ignorance |
| F33 | Dimensionality | the number of possible inputs | the difficulty of the rule | no lower-dimensional structure exists | - |
| F34 | One factor at a time | many factors changed at once | nothing learned about any one | the factors were completely confounded | - |
| F35 | Built-in structure | a structure the analysis assumes | a structure in the world | it recurs in independent evidence | ~ Circular reasoning |
| F36 | Failed transfer | a lesson learned in one field | a lesson only for that field | the structure really differs | - |
| F37 | Noisy parts | unreliable individual values | an unreliable average | errors are shared or biased | ~ Composition |
| F38 | Completeness | incomplete sampling | no possible inference | the sampling is uninformative about the target | - |
| F39 | Useless labels | the cost of labels | their lack of information | the labels reveal no grouping | - |
| F40 | More data, no error | a large sample | an accurate answer | errors are unbiased and not shared | - |
| F41 | Many effects | many measured changes | many separate causes | the causes were separated | - |
| F42 | All or nothing | an imperfect effect | no effect (or a complete one) | the magnitude is kept | ~ False dilemma |
| F43 | Perfect measurement | a measured value | the true value | the error is small relative to the difference | - |
| F44 | Garbage in, pattern out | a pattern after processing | a pattern in nature | it exceeds null data put through the same processing | ~ Circular reasoning |

## Standard set

| ID | Name | Argument from … | to … | Sound when |
|---|---|---|---|---|
| S01 | Ad hominem | a flaw in the speaker | a flaw in the claim | the claim rests on the speaker's word and the flaw bears on it |
| S02 | Tu quoque | the speaker's inconsistency | the falsity of the claim | the speaker is a counterexample to the claim |
| S03 | Appeal to authority | an expert's word | the truth of the claim | the expertise is relevant and reflects the evidence |
| S04 | Appeal to popularity | many believers | the truth of the belief | the claim is about what people choose or believe |
| S05 | Appeal to tradition | long practice | good practice | the record shows that it works |
| S06 | Appeal to nature | naturalness | safety or goodness | the property follows from what it contains |
| S07 | Appeal to emotion | a strong feeling | a fact | evidence for the fact is given |
| S08 | Appeal to consequences | an unwelcome result | falsity | the consequence is a failed prediction |
| S09 | Straw man | a distorted version of a view | the failure of the view | the actual view is addressed |
| S10 | Red herring | an irrelevant point | the point at issue | the point bears on the question |
| S11 | False dilemma | two listed options | only two options | no other option exists |
| S12 | Slippery slope | a first step | a disastrous last step | each link is supported |
| S13 | False cause | what came before | what caused it | repeated intervention shows it |
| S14 | Hasty generalisation | a few cases | all cases | the sample is large and representative |
| S15 | False analogy | one similarity | another similarity | the shared features produce the property |
| S16 | Composition | a property of the parts | a property of the whole | the property adds up |
| S17 | Division | a property of the whole | a property of each part | the property is required of each part |
| S18 | Equivocation | one sense of a word | another sense of it | the sense is constant |
| S19 | Circular reasoning | a claim | the same claim | the support is independent |
| S20 | Appeal to ignorance | no disproof | truth | a search would have found it |
| S21 | Denying the antecedent | "if A then B" and not A | not B | the condition is "if and only if" |
| S22 | Gambler's fallacy | a run of outcomes | a reversal | the claim is about the process and not the next draw |
| S23 | Cherry picking | chosen cases | the overall record | all cases are shown |
| S24 | Sunk cost | past spending | future value | future costs and gains decide |
| S25 | No true Scotsman | a counterexample | a narrower definition | the definition was fixed beforehand |
| S26 | Middle ground | two opposed claims | the truth halfway | the values are equally good measurements of one thing |
| S27 | Genetic fallacy | the origin of an idea | its worth | the worth is judged by tests |
| S28 | Affirming the consequent | "if A then B" and B | A | B is denied and so A is denied |
