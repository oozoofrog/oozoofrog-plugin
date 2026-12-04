# agent-context-audit evals

Purpose: measure whether `agent-context-audit` fires on agent-facing prose audit, lint/test replacement, and context ablation requests while staying out of `plugin-doctor` token-format compression, ordinary refactoring, prose polishing, and regular unit-test tasks.

## Cases

| Layer | Cases | Grader |
| --- | --- | --- |
| Should fire (4) | `route-audit-agents-ko`, `route-ablation-en`, `route-prune-rules-ko`, `route-prose-to-lint-en` | `tool_used: Skill` matching `agent-context-audit` |
| Must not fire (4) | `route-neg-plugin-doctor-ko`, `route-neg-refactor-en`, `route-neg-readme-copy-ko`, `route-neg-unit-test-en` | `tool_used: Skill`, `min: 0`, `max: 0`, `arm: both` |

## Results

2026-12-04, `agent-context-audit` 0.1.0, Claude Code 2.1.333, `--ablation none`, 1 run per case: **8 of 8 cases passed** (4 fired, 4 did not fire), `$0.60`, 25 s with `-j 4`. One run per case does not measure variance or competition with other installed skills.

## Run

Run from `plugins/agent-context-audit` and keep outputs outside the repository:

```sh
OUT="${TMPDIR:-/tmp}/agent-context-audit-evals/$(date +%Y%m%dT%H%M%S)"
mkdir -p "$(dirname "$OUT")"
claude plugin eval . --trust-plugin --ablation none -j 4 --threshold 0 \
  --max-cost-usd 4 --no-publish --output-dir "$OUT" --json "$OUT.json"
```
