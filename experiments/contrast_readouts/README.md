# When does a circuit actually subtract?

**We found two plausible one-contact-per-arm fly examples. We found no
evidence for enrichment in either connectome.** In a separate frozen
language model, subtracting responses to relabelled inputs exposed a
frequency preference. Changing “more” to “less” showed that the preference
did not reliably follow the instruction.

[Plan and user questions](DESIGN.md) · [Connectome data](CONNECTOMES.md) ·
[Attention derivations](ATTENTION.md) · [Lean proofs](../../proofs/ContrastReadouts.lean) ·
[Reproduction](REPRODUCE.md) · [Raw results](results)

## A check for existing reasoning failures

**Rule of thumb.** Change what the answer should depend on, then change
what it should ignore. **Formal check.** Define a transformation P that
preserves the correct answer and an involution R that exchanges the two
correct choices. For a fixed, non-tied input x and a signed answer margin
z, require sign z(Px) = sign z(x) and sign z(Rx) = −sign z(x).
Verify the choice against truth as well. An always-inverted solver could
pass both symmetry tests. Treat zero margins separately. Report paired
success, individual accuracy, order sensitivity and the smallest margin.
Use the original input group as the unit of replication.

| Existing concern | Finding | What would justify a stronger conclusion? |
|---|---|---|
| F02, F27 · inferring a mechanism from a possible readout | Two output differences can order counts using the assumed signs and gains in the fly. | Record both arms and the target, estimate gains independently and perturb one arm. |
| F13, F25 · overlap and null choice | 246 worm candidates use only 42 different eligible pairs. | Shuffle whole networks with the upstream evidence fixed. Count pairs as well as blocks. |
| F20, F36 · proxy scores and transfer | The four-query readout solved 63 of 66 majority groups and 0 of 66 groups in both directions. | Reverse the instruction, preserve the list and require success on both tasks. |
| F45 · losing a decision in a small residual | A 3.27% matrix error in the parent study reversed a winning fly output. | A gap above twice the worst per-output perturbation certifies the winner. Below it, check directly. |

These checks sharpen existing entries in [FAILURE_MODES.md](../../FAILURE_MODES.md).
The two systems were evaluated independently. The data do not identify a
shared psychological cause, an animal counting limit, or a universal
failure of language models.
