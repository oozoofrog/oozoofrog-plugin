### Opening a PR

Use when publishing a PR is within the user’s request. Otherwise finish with the verified local change.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run a diff cleanup pass over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`. When the repository or request uses a non-English language, write both the body and those section headings in that language instead of leaking English headings.

Stack follow-ups by base branch. Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.
