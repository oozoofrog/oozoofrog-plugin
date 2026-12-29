### Eval

**You own the experiment design. Plan, blind, run, synthesize.** Scale the design to the change. Skip a full eval for a mechanical fix, and use only the controls that can change the merge decision.

**Non-negotiables for blinding:**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, `arena`, or `compare-solutions` in any directory, file, or prompt the candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Don't tell the candidate other candidates exist.
- The judge can know it's judging but sees outputs by sanitized label only, never by model name.
- Comparing two variants: one judge scores both sets in a single pass on one scale, blind to which set each output came from. For pairwise judging, run two passes with the A/B order swapped, count a flipped verdict as a tie, and check whether the winners are simply longer.

**Steps:**

1. **Frame and preregister.** Before any run, freeze the variants, tasks, grading checks, exclusion rule and promote threshold.
   - Pair the variant with an unmodified control on the same `(task, model)` cells.
   - Add a negative-control task when the edit could over-trigger or bloat unrelated work.
   - For an edit with several parts, run an ablation (minimal subset or leave-one-out) so that a dead clause does not ship with a useful one.
   - Define deterministic checks first. Write a rubric of 3-6 criteria only for what a judge must score. Hold both back from candidates.
2. **Set up sanitized environments.** Per-candidate working dir with the variant in place. Plant any context an organic task would have: a project skeleton, the skills the candidate would naturally read.
3. **Author organic prompts.** What a user would type. No leakage of what's being measured. Run the control once first. If it already scores at the top or the bottom, the task cannot show a difference, so pick another.
4. **Spawn N parallel candidates** on different models per the **compare-solutions** skill's Phase B. Each works in its own sanitized dir. Same prompt within a `(task, model)` cell. Run at least 2 independent trials per cell when chance could flip the verdict. Report the spread, and call a gap inside it inconclusive. Pick each subagent's reasoning level for the job, per the Subagents section. An agent that only dispatches, polls, or packs results runs on the available low-cost worker model.
5. **Grade deterministically, then spawn one blinded judge** per the **compare-solutions** skill's Phase C, from a vendor other than yours when one is available. Skip the judge when the deterministic checks decide the outcome. Judge sees outputs by sanitized label and the rubric, never a model name.
6. **Verify adherence and contamination from transcripts, not self-report.** Read each candidate’s project-scoped transcript. Mark absent evidence as unavailable. Confirm that the treatment opened the variant, and that the control never read a sibling variant, git history or another run. Grade chain-following from the files it really read plus the shape of the code, never from the candidate's own claims. When a run drops out or does not adhere, report totals over all assigned runs before any slice that excludes it.
7. **Read every candidate output yourself** end to end. Compare to the judge's verdict. Disagreement means a model is biased or the rubric is ambiguous. When people will read the output as prose or judgment, include blinded control and variant pairs so the user can judge quality directly. Synthesize.

**Reply:** variant under test, checks and rubric, per-candidate notes, judge's verdict if one ran, blinded pairs when quality needs a reader, your synthesis, and a recommendation to promote, trim or reject the variant.
