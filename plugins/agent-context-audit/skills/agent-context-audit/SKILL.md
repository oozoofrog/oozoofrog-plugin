---
name: agent-context-audit
description: Audit what agents load. Prose audit: move enforceable rules in AGENTS.md, CLAUDE.md, GEMINI.md, skills and agent rules into lints, types or tests, then test the remaining text with a blinded A/B/C ablation. Token audit: measure and cut the context cost of skills, MCP schemas, CLI JSON and screenshots while keeping every rule. "에이전트 문서 감사", "AGENTS.md 정리", "규칙을 린트/테스트로 치환", "컨텍스트 애블레이션", "토큰 진단", "스킬 다이어트", "MCP 토큰 절감", "플러그인 닥터"에 사용한다. 제품 코드 리팩토링에는 쓰지 않는다.
---

# Agent Context Audit

Agent-facing text and tool output cost context on every task. Remove what code can enforce, prove that the rest helps, and shrink what must stay.

## Choose the audit

| Request | Audit | Reads first |
| --- | --- | --- |
| Is this rule or document worth keeping? Can a lint or test replace it? | **Prose audit** | [ablation-protocol.md](references/ablation-protocol.md), before Phase 3 only |
| Make skills, MCP schemas, CLI output or screenshots cheaper without losing a rule | **Token audit** | [token-checks.md](references/token-checks.md) |

Run the prose audit first when both apply: text that gets deleted needs no compression. Both start read-only. Change files only after the user approves the plan or has asked for the change.

## Prose audit

1. **Inventory and classify.** Run `python3 -B <SKILL_DIR>/scripts/inventory.py <REPO_ROOT> --format markdown` (use `--exclude` to separate shipped skill deliverables in plugin catalogs). Record the total bytes. Classify each claim, not each file: **restates code or types** (delete), **mechanically enforceable** (replace with a lint, type or test first), or **irreducible judgment call** (keep as a candidate).
   - **Gate 1:** confirm the inventory and replacement plan before deleting anything.
2. **Enforce, then prune.** Add each automated check and prove that it catches a violation before deleting the rule it replaces. Keep an operational, security or policy guardrail until its check exists and passes; a planned check is not enough. Shrink root instructions to the remaining judgment calls, and keep task-specific ones in on-demand skills or path-scoped rules.
   - **Stop here** when no text survives, or when a short file holds only guardrails that no check can express. Report briefly, without an ablation plan.
   - **Gate 2:** before the ablation, confirm 1–2 real tasks, an objective rubric with automated probes, the pre-registered prune rule, the replicate budget (3 conditions × 3 replicates), and the runner and judge setup.
3. **Blinded ablation.** Use `<SKILL_DIR>/scripts/ablation_kit.py` (`prepare-squashed`, `audit-transcript`, `pack-blind`, `scorecard`) to run 3 isolated replicates per condition (A full, B domain-only, C minimal) on squashed commits, audit transcripts for leaks and unopened files, and grade anonymized diffs with a **separate judge model** (prefer another vendor). Never self-grade in the same session. If isolation or a separate judge is unavailable, report the blocker and deliver the runnable harness.
4. **Scorecard and prune.** Report medians and spread per condition, probe pass rates, bytes before and after, documents that were never opened, and where text helped or hurt. Delete what fails the pre-registered rule. Turn a recurring failure into a test, type or lint, not new prose.

## Token audit

1. **Measure the baseline.** `python3 -B <SKILL_DIR>/scripts/token_scan.py <TARGET_DIR> --out <BASELINE.json>`. Add `--mcp-cmd "<server command>"` to measure the real `tools/list` of a stdio MCP server.
2. **Rank the findings** by recurring cost per real task, using the thresholds and fixes in [token-checks.md](references/token-checks.md): skill and reference load, MCP schemas, repeated state dumps, duplicate or pretty-printed payloads, and screenshots. For a diagnosis request, report here and stop.
3. **Apply the approved fixes.** Read [token-safety-gates.md](references/token-safety-gates.md) first: every safety rule, enum, bound, ID contract and manifest match must survive.
4. **Compare.** Run the repository's own tests and `python3 -B <SKILL_DIR>/scripts/token_scan.py <TARGET_DIR> --compare <BASELINE.json>`. Report measured before and after values, and mark each check that did not run `not measured`.
