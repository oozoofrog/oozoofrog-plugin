# unslop evals

Purpose: verify that `unslop` fires on multilingual AI-slop audits, deterministic orthotypography lints, PR heading leaks, and rewrite passes across locales while staying out of sibling authoring, SNS launch, repo context audit, and refactoring plugins.

## Cases

| Layer | Cases | Grader |
| --- | --- | --- |
| Should fire (7) | `route-audit-multilingual-ko`, `route-lint-pr-ja`, `route-rewrite-en-slop`, `route-zh-tw-orthotypo`, `route-de-fr-punct`, `route-fa-zwnj-ar-bidi`, `route-strip-self-meta-ko` | `tool_used: Skill` matching `unslop` |
| Must not fire (6) | `route-neg-korean-tech-doc`, `route-neg-korean-ui-copy`, `route-neg-tech-blog-draft`, `route-neg-dev-sns-launch`, `route-neg-agent-context-audit`, `route-neg-code-refactor` | `tool_used: Skill`, `min: 0`, `max: 0`, `arm: both` |

## Results

Live `claude plugin eval` routing runs against fresh sessions are `not measured` yet.

## Run

Run from `plugins/unslop` and keep outputs outside the repository:

```sh
OUT="${TMPDIR:-/tmp}/unslop-evals/$(date +%Y%m%dT%H%M%S)"
mkdir -p "$(dirname "$OUT")"
claude plugin eval . --trust-plugin --ablation none -j 4 --threshold 0 \
  --max-cost-usd 4 --no-publish --output-dir "$OUT" --json "$OUT.json"
```
