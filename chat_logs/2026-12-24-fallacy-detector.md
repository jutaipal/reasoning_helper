# Reasoning Helper — fallacy detector chat, 24 December 2026

New chat with Claude. User prompts are verbatim, except where marked; assistant work is summarised. This is a prompt record, not a transcript.

## User prompts

1. can you review this repo and suggest improvements?
https://github.com/jutaipal/reasoning_helper

2. please apply the repo content and then reason again

3. OK, but can you summarise the errors first in standard "fallacy" format
"Argument from X to Y"
and the do something bit more interesting,
Write a test, like pangram to find false logical inferences in text?
you can add standard fallacies also, for reference (global set vs patch idea to see if there is enrichment of error types)

   so review what is known about fallacy detectors, and standard logical fallacies, and then implement please and commit

4. explain again, why did the push fail? you should have permission. if not, ask for it

5. give me the button

6. now should work. can you run a pilot to see how common are the reasoning helper type errors vs standard reasoning fallacies in different types of academic literature. short trial please

7. do not put identifiable entries on the repo, just summaries. [Rest of this prompt omitted from the public log.]

8. yes please. but resample and generate another graph. can you make pangram type tool that highlights the statement that is problematic, and also assigns it to the groups. check carefully also, it looks like you may have false positives (it does not matter here during testing, we want informationally optimal type I vs type II error balance, but for practical use, it may be important to be able to set the thresholds).

   Also, out of interest, why does machine learning score so high on the patch only?

9. OK, I like it, but are you working?

10. OK please add from correlation to cause. but qualify it, in a finite system, inferring from correlation to cause is not always false, and correlation has value to predict cause, so in itself some of the rules easily represent the false discretisation. please remember to load the prompts also to the repo

11. so assuming infinite, is that clearly stated?

12. OK, does it still say Correlation is evidence for a cause, and dismissing it outright is itself the false discretisation error (F42).

13. yes please. is the balance of type I and type II now information theoretically correct?

14. OK, for abstracts, people often focus on clarity, and the full text will be more formally correct, can we have some kind of "excuse" for that, so score minor errors and major ones separately? have yellow highlight and dotted line underline or something in the text thing?

15. OK, great! Is there other similar work that people have done?

16. OK, add references where relevant. Also, there are 2 ways to mislead, outright lies, and ambiguity. So telling everyone what they want to hear and ignore consistency, and state something ambiguous that the listener assumes means one thing but technically means another. Science should have neither type. can you identify others?

17. yes, add. and can you do some theory, communication is channel, speaker and listener. misleading information vs correct one=

18. but so like shannon, input distribution on the speaker, output on the listener, correlation or something, then how many bits were misleading? or something like that

19. OK, is this helpful for the repo on a theory branch, mark as work in progress

20. OK, and then go on

21. OK, but run the test with cloud computer, the linux died somehow.

22. OK, please do that

23. can we first add helper that actually suggests alternative phrasing that is logically correct (allow some wiggle for clarity if text is short like abstract)?

24. OK try the mafalda now, if you think we are ready and will not overfit badly with repeated trials. Could we just test a subset that gets contaminated?

25. does the plain prompt use the repo or runs independently of it?

26. but is the test set the standard stuff?

27. can you synthesize problematic arguments from the repo, and test the short prompt vs the long one. I know it is overfit but if the reasoning is already good, it should catch them

28. OK, try that. and does claude now survive the Johnson Laird test, particularly the charles and diana thing that tripped LLMs before

29. do we need to add that? next, try both in the wild, read abstracts, see if they spot the same problems and call them using correlated terms. try also weaker models, would they benefit?

30. why did I then write this repo? it was inspired by constant AI failure on similar research questions. Is it because AI has not really generalised the rules, and can only spot them in text, not in research when the context is different? can we test that somehow, using images or search or optimisation problems?

31. OK try this, commit progress thus far

## Assistant contributions and decisions (summary)

- Review: links from main to files that exist only on `prompts`; gaps in the numerical pilot's checks; the benchmark is likely too easy. On a second pass, noted that broader exploration needs stricter verification. These suggestions have not been applied.
- `fallacy_detector/`: 72 argument forms, matched sound and unsound pairs, enrichment test, highlighter page.
- Literature pilot: two samples of 32 abstracts, one coder, summaries only. No sign that either error group is commoner.
- F15 rewritten as correlation to cause, with its qualification. The same point applied to all rules: each form is marked `graded` or `none` (`theory/GRADED_RULES.md`).
- Later the same day, one blind run with Claude Opus 5.6 separated all 72 pairs; the test is too easy to rank models or prompts. Effectiveness of the prompts remains untested.
- Tests of long (repo) against short prompt with Opus 5.6: no difference on 60 MAFALDA texts, 39 new planted-error pairs or 32 abstracts. The other 140 MAFALDA texts stay locked. Results in `fallacy_detector/mafalda_test/`, `hard_pairs/`, `wild/`.
- Claude Haiku 5.5 did better with the long prompt on the planted errors (31 against 25 of 39 pairs, p = 0.07; passages written from the list).
- Open tasks: no measured benefit of the repo's instructions. The "everyone loves anyone who loves someone" problem failed in 1 of 4 Opus runs and 4 of 4 Haiku runs (`open_tasks/`, `wild/`). A rule for iterating is proposed, not added.
- These tests asked for errors or set the evidence side by side. The assistant's remark that "the reasoning is already good enough" went beyond them and was withdrawn. `in_context/` tests whether errors are avoided during work; protocol committed before any run.
