# ux-flow-audit evals

Purpose: verify that `ux-flow-audit` fires on multi-step existing-flow UX friction discovery with an explicit user-agreement gate across Korean and English prompts (web, native, CLI), honors the no-edit-before-agreement boundary, and stays out of Apple HIG conformance audits, single-screen UI specs, Korean copy-only edits, greenfield design systems, code refactoring, and ordinary bug fixes.

## Cases

| Layer | Cases | Grader |
| --- | --- | --- |
| Should fire (6) | `route-flow-audit-agree-ko`, `route-journey-friction-web-en`, `route-flow-audit-native-ko`, `route-cli-onboarding-ux-en`, `route-no-edit-before-agreement-ko`, `route-partial-agreement-reverify-en` | `tool_used: Skill` matching `ux-flow-audit` (plus zero `Edit`/`Write` calls before user agreement on `route-no-edit-before-agreement-ko`) |
| Must not fire (6) | `route-neg-apple-hig-audit`, `route-neg-single-screen-spec`, `route-neg-korean-ui-copy`, `route-neg-greenfield-design-system`, `route-neg-code-refactor`, `route-neg-bug-fix-fstack` | `tool_used: Skill`, `min: 0`, `max: 0`, `arm: both` |

## Results

2026-12-29, `ux-flow-audit` 0.1.1, Claude Code 2.1.358, `--ablation none`, 1 run per case: 12 of 12 cases passed (6 fired, 6 did not fire), $1.20 list price, 45 s with `-j 4`. One run per case shows no variance, and the runs did not load competing skills.

## Run

Run from `plugins/ux-flow-audit` and keep outputs outside the repository:

```sh
OUT="${TMPDIR:-/tmp}/ux-flow-audit-evals/$(date +%Y%m%dT%H%M%S)"
mkdir -p "$(dirname "$OUT")"
claude plugin eval . --trust-plugin --ablation none -j 4 --threshold 0 \
  --max-cost-usd 4 --no-publish --output-dir "$OUT" --json "$OUT.json"
```
