---
name: tech-blog-writing
description: Use when writing, drafting or editing a technical blog post in Korean, English or both from real engineering work (a release, a debugging session, a design decision, a measurement, agent session logs, commits or a changelog), so that the post has one claim, every number traces to evidence, limits and missed targets are stated, and each language reads as native text instead of a translation. 한국어·영어 기술 블로그 글을 작업 기록(릴리스, 디버깅, 설계 결정, 측정, 에이전트 세션 기록, 커밋, 변경 이력)으로 쓰거나 다듬을 때 사용한다. 개발 문서와 README는 korean-tech-writing, 제품 UI 문구는 korean-product-writing을 쓰고, 문학 창작·광고 문구·법률 문서는 제외한다.
---

# Technical blog writing

Write a post that a peer engineer can read in five minutes, act on, and check. Every number comes from a source. Each language is written for its readers, not translated from the other. In this file, `<skill-dir>` is the directory that contains this SKILL.md.

## Before drafting

1. Settle four inputs from the request and the material. Ask only when a missing input changes the post. Put the recommended answer first and state the default you use otherwise.
   - **Reader.** Default: a peer engineer who did not see the work.
   - **Languages.** One language, or Korean and English. For two, the canonical version is the language of the author's own writing about the work (changelog, commit messages, the request). Ask when these differ. If you cannot ask, use the language of the published release text and record the choice.
   - **Venue.** Platform, length, front matter, voice, register. Copy them from the author's earlier posts when they exist. Defaults: Korean in 합니다체 and one register throughout; English in US spelling; counts from evidence as digits; no front matter unless the platform needs it; about 1,000 to 1,300 English words or 2,500 to 3,500 Korean characters (spaces included, code excluded) for a five-minute read.
   - **Source.** Repository, release, measurements, session logs, notes. If the author gives only a finished draft and no source, edit structure and language, mark every figure as author-reported, and add no fact.
2. Build the evidence ledger before writing a sentence. Format, levels, source trust order and the rules for mining agent sessions are in [references/evidence.md](references/evidence.md).
3. State the claim in one sentence: what a reader like you can do, avoid or expect, and the observation that supports it. Choose the post shape and find the turning point (a miss, a surprise, a review catch, a reversal) with [references/post-shapes.md](references/post-shapes.md). If a release has several stories and you cannot ask, pick the one with the strongest evidence and a turning point, and list the others in the report. A story shape (result against a goal, pre-release catch, debugging story) needs a turning point; a measurement, guide or decision record follows its own spine and does not. If the material fits only a story shape and has no turning point, it is a release note: say so, and write a short one only if the author agrees or asked for one.
4. Write a language-neutral outline: one line per section with the conclusion it states, the ledger rows it uses, and its table or code. Both languages use it.

## Draft

- Open with the situation, the claim and what the reader gets, in three sentences. No greeting, no "in this post we will".
- Make each heading state its conclusion. A fixed heading such as "Limits" may stay plain. Put the strongest result first and the limits in their own section.
- Give every number its baseline, unit, method and scope on first use. Compare a result with the goal that was set when one was set, including a missed goal. Say who set the goal: a target in an agent-written brief is not the author's goal.
- Use a table for before and after values, a short code block or diff for the one change that matters, and prose for reasons.
- Keep identifiers, commands, paths and error text verbatim in code formatting. Keep a paragraph only if it supports a ledger row that the claim uses.
- Write "I" or "we" only for actions the author did. For counts, reads and runs that the drafting agent did, write the action without a subject (in English, the passive or "Counting … gives") or name its result, and list it for the author to confirm or rerun.
- Name each actor so a public reader can tell what it is ("a reviewing agent"), not "the worker".
- Leave out the writing process, praise of the work and a summary that repeats the lede. Leave out private names you cannot ask about, and list them in the report.

## Language passes

Run each language once on its own, after the facts are fixed.

- Korean: [references/korean.md](references/korean.md).
- English: [references/english.md](references/english.md).
- Both languages: [references/bilingual.md](references/bilingual.md), including the term table. Write the second version from the ledger and outline, then run `scripts/check_parity.py`.

## Verify

1. Map each paragraph to the ledger rows it relies on, in the scratch ledger and not in the post. Delete or rewrite the sentences that have no row. Label an illustration as an example.
2. Recompute each derived number (percent change, totals) from the ledger values.
3. For two languages, run `python3 -I -B <skill-dir>/scripts/check_parity.py <first> <second>` and resolve each difference or record why it is intended. A pass means the digits, table rows, code, links and heading count match. It does not mean the facts match: read the claims in both languages.
4. Check that each claim's strength matches its verification level, and that no target is written as a result.
5. Read the lede and the headings alone. They must still tell the story.

## Deliver

- Write the files where the author keeps posts. If no place is known, write `<slug>.<lang>.md` in the current directory, and say where.
- Report the files, the checks that ran, the ledger rows still unverified, and the first-person or action claims the author must confirm or rerun. Name the rows that need the author's input, such as a figure no record supports.
- Do not publish, push, commit or send unless asked. Treat a draft as a draft.
- Do not copy private session text, paths, account names or tokens into the post.

## References

- Evidence ledger and session mining: [references/evidence.md](references/evidence.md)
- Post shapes, titles, ledes, endings: [references/post-shapes.md](references/post-shapes.md)
- Korean: [references/korean.md](references/korean.md)
- English: [references/english.md](references/english.md)
- Two languages and the parity check: [references/bilingual.md](references/bilingual.md)
- Optional worked example, from the Mac Pilot 1.9.0 token reduction (ledger, Korean post, English post): [references/example.md](references/example.md). Open it to see a finished ledger or a parity-checked pair, not to copy its headings.
