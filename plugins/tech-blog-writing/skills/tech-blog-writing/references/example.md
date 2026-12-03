# Worked example: Mac Pilot 1.9.0 token reduction

The material is a real release of the public Mac Pilot repository and the sessions that produced it. The example is optional. Open it to see a finished ledger or a parity-checked pair, not to copy its headings or its shape. Another release needs another claim and another structure.

- [ledger.md](../examples/mac-pilot-token-diet/ledger.md): the evidence ledger the posts were written from.
- [post.ko.md](../examples/mac-pilot-token-diet/post.ko.md): the canonical Korean post. The changelog and the author's requests are in Korean.
- [post.en.md](../examples/mac-pilot-token-diet/post.en.md): the English post, written from the ledger and outline.

Both are drafts. The pair passes `scripts/check_parity.py`.

## Steps, in the order they ran

1. **Source.** The 1.9.0 sessions in the project's log directory were dispatched workers and reviewers, not the main thread. Their first messages are briefs written by an orchestrating agent, and their final messages are reports. The repository holds the facts, and the commits `50341af` (before) and `82b1779` (after) fix the two states. The GitHub release holds the published figures.
2. **Claim.** Size figures for agent-facing text mislead unless each surface and each task is measured, and a change that shortens output needs a recheck wherever its numbers or messages are used. The measurements support the first half. The review findings support the second. Shape: result against a goal, with a review catch as the turning point.
3. **Ledger.** Each figure got a level and an owner of the measurement. Cheap figures were measured again from git instead of copied from a report.
4. **Outline.** Five conclusion headings: the surfaces and how each is measured; split versus trimmed docs; the review catch; what is not shown; what to reuse.
5. **Korean first, English second.** The English post was written from the ledger and outline. Titles, lede wording and bullet phrasing differ. Numbers, tables, code blocks and the heading order match.
6. **Parity check and a read of both ledes side by side.**

## What the ledger changed

- **A unit mismatch in the first lede.** The first plan compared the total docs cut with the per-task goal. The goal and the result used different units. The post now has separate rows for the total and for one task, compares like with like, and says that the per-task goal was in tokens while the count is in characters.
- **Two counts of the docs corpus.** The docs brief counted 100.6K characters. Counting `SKILL.md` and `references/*.md` gives 98,560, which matches the planning figure. Counting every `.md` under the skill directories gives 110,529, which adds README, an asset and a prompt file that no task reads. The post uses the corpus that the target was set on, and the dropped counts are in the ledger.
- **Two baselines for the schema.** The planning brief said 22,498 characters; the GitHub release says 21,714. The post uses the published one and names the source.
- **A target set by an agent.** The 65% and 38K-character targets came from an agent-written brief. The post says "the brief set" and does not present them as the author's goal.
- **A headline that no record supports.** The GitHub release reports a 58% to 77% cut per end-to-end workflow. No method or measurement is in the repository. The post does not use it as a result and says so in its limits. The report to the author lists it as a row to confirm.
- **A defect that no commit holds.** The defective state existed only in the unreleased diff. The post says its evidence is the review report, and that the fixes were read in the released source, not run.
- **Voice.** The drafting agent ran the counts and the reads. The post writes them without "I", and the report lists them for the author to rerun.

## What was cut

- The 1.8.0 code reduction (−34.6% against a goal of half). It is a second goal-versus-result story.
- How the work was divided across workers.
- The 14 other review findings.
- Paths, session and message identifiers.

## Where the two languages differ on purpose

| Place | Korean | English |
|---|---|---|
| First use of BPE | "BPE 토큰(모델이 글을 세는 단위)" | "byte-pair encoding (BPE) tokens … a BPE token is the unit a model counts" |
| Measured source cell | "두 커밋에서 센 값" | "Counted at the two commits" |
| Credit for the review finding | "리뷰는 … 지적했습니다" | "The review pointed out that …" |
| Heading 2 | "쪼갠 문서는 크게 줄었고, 쪼개지 않은 문서는 덜 줄었습니다" | "Docs split by tool shrank more per task than docs that were only trimmed" |
| Table unit | 자 | chars |

The facts, numbers, code blocks, links and heading order are the same.

## Open questions for the author

- Is a first-person voice wanted? The draft uses none, because the drafting agent ran the counts.
- Is there a live before-and-after token measurement behind the GitHub release's per-workflow figures? The draft assumes none exists.
- Do the findings in the review report match the author's own account? The draft relies on the report.
