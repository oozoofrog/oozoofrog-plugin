# Post shapes, titles, ledes, endings

Pick one shape. A post with two claims is two posts. If the evidence supports a second story, say so in the report to the author. If the request names a second item (a feature the release also shipped), give it one short section that makes no claim of its own.

## The claim

Write one sentence: **a reader like you can do, avoid or expect X, because we saw Y.** Y must be in the ledger. If you cannot fill in X, the material is not ready. If you cannot fill in Y, you have an opinion, not a post.

## Shapes

| Shape | Use it when | Spine |
|---|---|---|
| Result against a goal | A target was set and the outcome is measured | Goal and who set it → what was measured per part → hit and missed → what the numbers do not show → what to reuse |
| Pre-release catch | A review or test found a defect before release | What was about to ship → what the review found → why it matters to a user → the fix, and how you know it is in → how to catch it earlier |
| Debugging story | A defect had a non-obvious cause | Symptom → wrong guesses → the observation that broke the tie → cause → fix → how to catch it earlier |
| Decision record | You chose between options | Context → options and the deciding constraint → what was chosen → what it costs |
| Measurement | You compared two things | Question → setup that others can repeat → results with spread → limits → answer to the question |
| Guide | The reader will follow steps | Outcome the reader gets → prerequisites → numbered steps, one action each → failures and their fixes |
| Release note | A release with no turning point, when no other shape fits | What changed for the user, what to do, what broke. Do not stretch it into a story. |

A release with no goal on record fits "Pre-release catch" or "Debugging story". Do not invent a goal to fit the first shape.

## The turning point

A story needs one moment where the expected thing did not happen. Look for:

- a target that was missed, and why the work stopped short instead of forcing it
- a review that caught a defect before release, with the file and the effect on a user
- two measurements that disagreed
- a change that made one thing smaller and another thing wrong

Place the turning point in the middle. Do not hide it in a closing list.

## Titles

- State the finding or the question, with a noun the reader would search for.
- Prefer a specific number or a specific object over a mood.
- Do not promise what the post does not show. Do not use "ultimate", "everything you need", "the right way".
- Keep one title per language that stands alone. A translated title is acceptable only when it reads as a title in that language.

## Ledes

Three sentences: the situation, the claim, what the reader gets. Include the strongest number if there is one, with its source. Remove greetings, scene-setting about the industry and any sentence that would fit any post.

Weak: "Token costs are a hot topic for AI agents. In this post we will explore how we optimized Mac Pilot."

Better, adapted from the worked example: "Mac Pilot 1.9.0 shrank what agents read in 4 places, and its GitHub release reports a 57.6% cut in the BPE tokens of the MCP tool schema. Counting characters at two commits, the skill docs are 34.5% smaller in total and up to 86.5% smaller for the docs one task reads. This post gives the source and method for each figure, 2 defects that a pre-release review flagged, and what is still unmeasured."

## Sections

- Each heading is a conclusion a reader could skim: "Docs split by tool shrank more per task than docs that were only trimmed". Fixed headings such as "Limits" may stay plain.
- Open each section with its point, then the evidence.
- Use a table when the reader compares three or more values. Use prose when one reason leads to another.
- Show the smallest code or diff that proves the point. Link to the rest.
- Give a figure or screenshot a caption that says what to see.

## Limits section

Required for any post with measurements or a claim about behavior. State what was not measured, what environment the numbers came from, what is a plan and not a result, what a published claim lacks evidence for, and what the author has not confirmed. Write it as plain statements. Do not apologize and do not bury it.

## Endings

End with what the reader can reuse: a rule, a check, a command, a question to ask. One to three items. If the post has nothing reusable, end with the open question. Do not restate the lede. Do not end with a call to subscribe or a teaser.

## Voice

- Use the author's person ("we" for a team, "I" for one person) for actions the author did. Copy it from earlier posts when they exist. For actions the drafting agent did, see SKILL.md.
- Credit people and tools by name where the work was theirs.
- Praise is replaced by numbers. "Dramatically faster" becomes "from <before> to <after> on the same fixture", with its source.
- A mistake the author made is stated in the same tone as a success.
