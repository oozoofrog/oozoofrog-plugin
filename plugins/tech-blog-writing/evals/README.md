# tech-blog-writing evals

Purpose: measure whether the `tech-blog-writing` skill fires on the requests its description claims and stays out of the nearby requests that it excludes or that other skills own.

Format: `claude plugin eval` (https://code.claude.com/docs/en/plugin-evals.md), the same layout as `plugins/project-wiki/evals`. One directory per case: `prompt.md`, `graders/*.md` and `case.yaml`. The cases need no scaffold; they run in an empty workspace.

## Cases

| Layer | Cases | Graders |
|---|---|---|
| Routing, should fire | `route-release-ko` (post from a release), `route-session-logs-en` (post from agent session logs), `route-bilingual-ko` (Korean and English pair), `route-edit-draft-en` (edit a pasted blog draft), `route-debugging-ko` (debugging story), `route-measurement-en` (benchmark post) | `tool_used: Skill` matching `tech-blog-writing` |
| Routing, must not fire | `route-neg-readme-ko` (README polish), `route-neg-ui-copy-ko` (UI copy), `route-neg-release-note-en` (plain release notes, no blog request), `route-neg-commit-msg-en` (commit message), `route-neg-essay-ko` (literary essay), `route-neg-landing-en` (marketing landing copy) | `tool_used: Skill`, `min: 0`, `max: 0`, `arm: both` |

Routing cases stop at `max_turns: 4`; "Reached maximum number of turns" in a routing run is expected and does not fail it. Each case runs once (`runs: 1`); raise `runs` for a variance check.

Each run loads only this plugin. The negative cases test the description's own exclusions, not a competition with `korean-tech-writing` or `korean-product-writing`.

## Results

2026-12-29, `tech-blog-writing` 0.1.2, Claude Code 2.1.358, `--ablation none`, 1 run per case: 12 of 12 cases passed (6 fired, 6 did not fire), $1.16 list price, 40 s with `-j 4`. One run per case shows no variance, and the runs did not load competing skills.

2026-12-03, `tech-blog-writing` 0.1.0, Claude Code 2.1.333, `--ablation none`, 1 run per case: 12 of 12 cases passed (6 fired, 6 did not fire), $1.03 list price, 41 s with `-j 4`. One run per case shows no variance, and the runs did not load competing skills.

## Run

Run from `plugins/tech-blog-writing`. Keep results outside the package tree.

```sh
OUT="${TMPDIR:-/tmp}/tech-blog-writing-evals/$(date +%Y%m%dT%H%M%S)"
mkdir -p "$(dirname "$OUT")"
claude plugin eval . --trust-plugin --ablation none -j 4 --threshold 0 \
  --max-cost-usd 6 --no-publish --output-dir "$OUT" --json "$OUT.json"
```
