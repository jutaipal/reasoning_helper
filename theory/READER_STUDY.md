# Plan: does disclosure make readers better informed?

**Work in progress. No data collected; not preregistered; needs ethical review before use with people.**

**Question.** Does telling readers that a result is the best of five improve their beliefs, or do they ignore it?

**Design.** Two arms, assigned at random. Each reader judges 12 short invented studies whose true answer is fixed by a computer draw. For each they give the probability that the claim is true, before and after reading.
- *Not told:* "An experiment found evidence for the claim" (the best of five, selection not mentioned).
- *Told:* the same, plus "Five experiments were run; this is the most favourable."
- Items with no favourable result are included and worded the same way in both arms. All readers know that each experiment is right 70% of the time and that half of the claims are true.
- Consider a third arm that shows all five results, which needs no correction by the reader.

**Outcome.** Mean change in log₂ probability of the truth, per reader (net gain, bits), with answers limited to 1–99%. The reader is the unit, not the answer. Because the correct posterior is known here, misleading bits can be calculated too.

**Hypotheses.** Main: net gain is higher when told. Rival: readers ignore the disclosure and the arms do not differ. If told readers do no better, "disclosure makes a report harmless" fails in practice.

**Size.** Simulated power, two-sided 5% test, 12 items, random answer noise (SD 0.5 on the log-odds scale):

| Readers per arm | All correct for it | Half ignore it |
|---|---|---|
| 50 | 83% | 25% |
| 100 | 97% | 47% |
| 200 | 100% | 78% |
| 400 | 100% | 96% |

If everyone ignores the disclosure, 5.7% of simulated studies find a difference, close to the intended 5%. The half-ignoring case is the realistic one, given [Enke (2020)](https://doi.org/10.1093/qje/qjaa012), so plan for about 200 to 250 per arm. Real answers may be noisier, so run a small pilot first.

**Before running.** Fix the exclusions and analysis in advance, check that readers understand the 70%, tell participants that the studies are invented, and explain the selection to the untold arm afterwards.

Code: `misleading_extensions.py`.
