# unslop evals

Purpose: verify that `unslop` fires on multilingual AI-slop audits, deterministic orthotypography lints, PR heading leaks, and rewrite passes across locales while staying out of sibling authoring, SNS launch, repo context audit, and refactoring plugins.

## Cases

| Layer | Cases | Grader |
| --- | --- | --- |
| Should fire (7) | `route-audit-multilingual-ko`, `route-lint-pr-ja`, `route-rewrite-en-slop`, `route-zh-tw-orthotypo`, `route-de-fr-punct`, `route-fa-zwnj-ar-bidi`, `route-strip-self-meta-ko` | `tool_used: Skill` matching `unslop` |
| Must not fire (6) | `route-neg-korean-tech-doc`, `route-neg-korean-ui-copy`, `route-neg-tech-blog-draft`, `route-neg-dev-sns-launch`, `route-neg-agent-context-audit`, `route-neg-code-refactor` | `tool_used: Skill`, `min: 0`, `max: 0`, `arm: both` |

## Results

2026-12-29, `unslop` 0.2.1, Claude Code 2.1.358, `--ablation none`, 1 run per case: 13 of 13 cases passed (7 fired, 6 did not fire), $1.32 list price, 68 s with `-j 4`. One run per case shows no variance, and the runs did not load competing skills.

## Run

Run from `plugins/unslop` and keep outputs outside the repository:

```sh
OUT="${TMPDIR:-/tmp}/unslop-evals/$(date +%Y%m%dT%H%M%S)"
mkdir -p "$(dirname "$OUT")"
claude plugin eval . --trust-plugin --ablation none -j 4 --threshold 0 \
  --max-cost-usd 4 --no-publish --output-dir "$OUT" --json "$OUT.json"
```
