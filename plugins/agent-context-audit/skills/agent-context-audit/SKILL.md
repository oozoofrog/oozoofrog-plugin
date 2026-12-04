---
name: agent-context-audit
description: Audit unstructured agent-facing text in a repository (AGENTS.md, CLAUDE.md, GEMINI.md, skills, cursor and agent rules, architecture/spec docs), replace mechanically enforceable claims with executable code, types, lints, or tests, and empirically prove via blinded A/B/C ablation which remaining text earns its context window. "agent-context-audit", "에이전트 문서 감사", "AGENTS.md 정리", "규칙을 린트/테스트로 치환", "컨텍스트 애블레이션"에 사용한다. 규칙을 유지한 채 토큰 포맷만 압축하려면 plugin-doctor를 쓰고, 일반 제품 코드 리팩토링에는 쓰지 않는다.
---

# Agent Context Audit

Replace unstructured agent-facing prose with executable code, types, lints, and tests, then prove empirically that remaining text earns its context window across Claude and Gemini repositories.

## Gates

- **Default entry is read-only (Phase 1).** Do not delete docs or run multi-replicate evals until approved.
- **Gate 1 (Before Phase 2 deletions):** Confirm the inventory and replacement plan. Never delete an enforceable rule before its linter, type check, or test catches violations.
- **Gate 2 (Before Phase 3 ablation):** Confirm 1–2 real tasks, objective rubric + automated probes, pre-registered prune rule, replicate budget (3 conditions × 3 replicates), and runner/judge setup.

## Workflow

1. **Phase 1 — Inventory & Classify (Read-Only):** Run `python3 -B <SKILL_DIR>/scripts/inventory.py <REPO_ROOT> --format markdown` (use `--exclude` to separate shipped skill deliverables in plugin catalogs). Classify each discrete claim into **Restates code/types** (delete), **Mechanically enforceable** (replace with lint/type/test first), or **Irreducible judgment call** (keep candidate). Stop at Gate 1 unless Phase 2 is authorized.
2. **Phase 2 — Enforce First, Then Prune:** Implement automated checks and prove each catches violations before deleting redundant prose. Shrink root instructions (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) to concise irreducible judgment calls.
3. **Phase 3 — Blinded Ablation Eval:** Read [ablation-protocol.md](references/ablation-protocol.md) and pass Gate 2. Use `<SKILL_DIR>/scripts/ablation_kit.py` (`prepare-squashed`, `audit-transcript`, `pack-blind`, `scorecard`) to run 3 isolated replicates per condition (A full, B domain-only, C minimal) on squashed commits, audit transcripts for leaks and unopened files, and grade anonymized code-prioritized diffs with a **separate judge model** (prefer Claude ↔ Gemini/Codex). Never self-grade in the same session; if isolation or a separate judge is unavailable, report the blocker and emit the runnable harness.
4. **Phase 4 — Scorecard, Prune & Harden:** Report per-condition medians, probe pass rates, never-opened docs, and where text helped or hurt. Delete everything failing the pre-registered prune rule. Turn every recurring failure mode into a test, type, or lint—never new prose.
