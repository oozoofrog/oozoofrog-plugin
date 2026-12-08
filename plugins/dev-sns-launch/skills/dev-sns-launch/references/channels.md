# Channel Judgment Guide

Load only the section for the channel you are drafting. Mechanical checks (lengths, syntax, cooldowns, 9:1 ratio, AI-slop blocklists, fact drift) are enforced by `scripts/sns_guard.py`—do not duplicate them manually.

## X (Developer Tools & OSS)

- **Distribution lens (Phoenix ranker):** Open with the concrete claim and topic in the first 8–10 words. Optimize for **dwell time** and **DM-forward** ("would a developer send this to a teammate?"), not vanity likes.
- **Media:** Prefer a native clip or screenshot showing real output/UI; bare link posts depress reach because viewers leave the feed immediately.
- **Content angle:** Focus on developer tools, Swift/Apple engineering, open-source releases, and transparent agent-assisted workflows rather than generic consumer marketing.

## Hacker News (Show HN)

- **Tone:** Matter-of-fact, dry, and peer-to-peer. State what it does, why existing tools didn't fit, and at least one honest limitation or benchmark where the baseline still wins.
- **First comment structure:**
  1. Why you built it and the core architectural trade-off.
  2. Benchmarks with hardware/input conditions (including where alternatives win).
  3. One reproducible command to test it locally.
  4. Honest limits and what you want feedback on.
- **If silently `[dead]`:** Never delete and resubmit. If the account has legitimate history, email `hn@ycombinator.com` with the submission ID, a one-sentence description of the project, and a polite vouch request, while building normal comment participation.

## GeekNews (Show GN)

- **Tone:** Natural Korean developer peer tone—no translated-ese, no hype.
- **Angle:** Highlight the real problem encountered, technical trade-offs, honest limits, and (when relevant) how AI agents were used in the workflow and verified.

## Reddit & Developer Forums (CRED)

- **C — Contribute first:** Answer unanswered technical questions with verified first-hand code, SDK headers, or a reproduction project.
- **R — Represent, don't promote:** In help replies, solve the user's problem without mentioning your own apps or repos.
- **E — Earn with evidence:** Cite exact behavior, API symbols, or measured outputs; never claim untested behavior.
- **D — Disclose & defer:** On promotional posts (only after preflight passes), plainly state that you built the project and follow the subreddit's current sidebar rules and flair requirements.

## Conversational Replies (X, YouTube, HN)

- Match the owner's short, natural 1–2 sentence conversational voice and answer the specific point raised.
