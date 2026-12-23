# Reasoning Helper — new chat, 23 December 2026

New chat, separate from the 21–22 December conversation. User prompts below are verbatim; assistant responses are summarised except for the approved README wording, which is preserved in the preceding README commit (afe7fa516354a71105b9c158611459f2fecd7a32). This is a user-prompt record, not a full transcript.

## User prompts

1. can you summarise this repo? should I use it or not
[https://github.com/jutaipal/reasoning_helper](https://github.com/jutaipal/reasoning_helper)

2. does it have the prompts? or not

3. but the prompts that were used to generate it?

4. can you summarise the main failure modes?

5. I like the formulation, can you suggest short edit to the readme?

6. can we state that most of the listed ones are related to those 2. I would also like to state that the repo is intended for a patch in reasoning (preventing common or very harmful failure modes) rather than a full enumeration of the foundations of rational thought. Humans have already searched for solutions based on data, and most have been found. The remaining set is enriched in ones that are hidden behind the common failure modes.

7. can you add, and also load this prompt chain, indicate new chat

## Decisions and assistant contributions

- Use the repository selectively; effectiveness and computational benefit remain unvalidated.
- The prompts branch contains role-specific prompts and the earlier partial conversation archive.
- Group most failure modes under premature information loss and unjustified information gain. This is a proposed synthesis, not an exhaustive classification.
- Define the project as a targeted reasoning patch rather than a complete theory of rational thought.
- Treat enrichment of remaining discoveries behind systematic reasoning failures as a hypothesis, not an established empirical result.
- Insert the approved Scope and rationale section after Objective in README.md on the prompts branch, preserving main.

## Follow-up in the same new chat

### User prompts (verbatim)

8. did you commit to main readme? I want the scope and rationale below objective

9. should we cite johnson-laird as evidence that human reasoning fails?

10. is there evidence that these are copied by LLMs? can we citte that also?

11. please add this to main readme, with the references

12. is it now cleaner?

13. OK, can you commit this prompt chain also

### Assistant contributions and decisions (summary)

- Added Scope and rationale immediately below Objective on main (f436177c51603d3a1203e4c410c8e58051041eb5).
- Discussed Johnson-Laird's mental-model theory and experimental evidence of systematic human deductive errors, including the possibility of targeted corrective instructions.
- Distinguished empirical reproduction of human-like errors by LLMs from the causal hypothesis that these errors are inherited through training on human text.
- Added the approved empirical motivation and three references (Johnson-Laird 2010, Lampinen et al. 2024, Eisape et al. 2024) to main README (b667eb6aaa448defeb2c1f91178144594454e810).
- Assessed the README as conceptually clearer, with some remaining repetition; recommended experimental validation rather than further theoretical expansion.
- This archive records user prompts and summarised assistant contributions, not a complete transcript. Bibliographic claims in the discussion are not independently revalidated by this archival commit.
