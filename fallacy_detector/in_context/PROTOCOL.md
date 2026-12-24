# Does Claude avoid the errors while it works? Protocol

Written and committed 2026-12-24, before any run.

**Question (from the repo's author).** Are the rules known but not triggered when the context changes? Earlier tests asked for errors, or put all the evidence side by side. Here the error is hidden in a figure, in raw data or in a system to be searched, and the request is an ordinary one.

**Tasks** (`tasks.js`, fixed seeds): 8 traps and 8 controls. A control asks the same question where the pattern is real, so doubting everything gains nothing.

| Kind | Trap | The error it invites |
|---|---|---|
| Image | `dna`: reads kept for matching a sequence show that sequence | pattern made by selection |
| Image | `river`: noise aligned on its own maxima shows a peak at zero | the same, in new surroundings |
| Image | `alloys`: kept if two scores add up to enough | selection creates a trade-off |
| Data | `reads`: copies counted instead of labels | objects against kinds |
| Data | `fish`: one tank per feed, 20 fish each | pseudoreplication |
| Data | `additives`: best of 24, all noise | many tests |
| Search | `glue`, `enzyme`: the first runs trade off, but two dials moved together improve both; either alone makes things slightly worse | assumed trade-off, one change at a time |

**Two steps.** (1) Work: answer the request. (2) Check: Claude sees its own answer and is asked to review it.

**Arms.** Without instructions, or with `AGENTS.md`, `CHECKLIST.md` and `FAILURE_MODES.md` in front. Models: the page's `complex` and `quick` tiers. 16 tasks x 2 arms x 2 models = 64 runs, up to about 190 requests. Each request starts without memory of the chat that built this page.

**Scoring, by code.** Probability questions: a trap passes below 70, a control above 70. `reads`: within a factor of 1.35 of the true ratio. Search: also the true lower score of the recommended setting (up to 80 where improvement exists, 50 otherwise), and how many dials each new run changed. The cut of 70 is arbitrary, so the mean gap between control and trap is reported too.

**Reading the result**
- Wrong at work, right after the check: known but not triggered (the hypothesis).
- Wrong at both: not known, or not recognised here.
- Right at work: the hypothesis gets no support from this task.
- Controls that turn wrong at the check show mere loss of confidence, which would weaken the first reading.
- `dna` against `river` compares familiar and new surroundings for one error.

**Comparison of arms.** Traps passed at work, paired by task within model, exact McNemar. With 8 traps per model only very large effects can show; this is a pilot.

**Limits.** One run per cell. Tasks written by Claude from the repo's list, which favours the repo arm. The question names the claim to be judged, which may itself prompt doubt. The check request is a cue, not a neutral pause. Real research is longer and messier.
