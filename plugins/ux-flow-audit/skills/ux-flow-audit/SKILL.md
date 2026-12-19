---
name: ux-flow-audit
description: Walk existing user flows in a live product or codebase, extract user-felt UX friction themes with observed evidence, stop at an explicit user agreement gate to approve, re-scope, defer, or reject themes, then implement only agreed changes and re-verify on the same flows. 기존 동선에서 UX를 살펴보고 사용자 체감 문제 중심으로 주제를 추출해 동의받은 항목만 변경·재검증할 때 사용한다. "기존 동선 UX 점검", "사용자 관점 문제 추출", "UX 문제 동의 후 개선", "유저 플로우 마찰 분석"에 쓴다. Apple HIG·Liquid Glass 준수 점검은 apple-app-design-audit, 단일 화면 구조·조작 설계는 interface-first-design, 한국어 문구 전용 교정은 korean-product-writing, 초기 비주얼 디자인 시스템 설계는 design-workbench, 일반 코드 검토·리팩토링은 fstack·refactor를 쓴다.
---

# UX Flow Audit

Walk existing user journeys in the real product, synthesize user-felt friction into a small set of problem themes, pause for explicit user agreement, and then change only what the user approved and re-verify on the same flows.

## Core boundary

- **Phase 1 (Gates 1–4) is strictly read-only on product source.** Never edit product files, stage patches, or "fix the obvious ones first" before the user explicitly decides on the extracted problem themes.
- **User-felt friction, not taste or internals.** Frame every theme around what a user actually hits in a flow (blocked task, lost context, silent state change, dead end, redundant hops, broken recovery) rather than code structure or aesthetic preference.

## Five-gate workflow

1. **Gate 1 — Lock existing flow scope.** List the existing journeys (`entry -> core steps -> completion/recovery`) from an existing project verification feature map (`verify-<app>/features/`) when present, or from routes, tabs, menus, commands, and docs. Stay within existing flows; do not invent new features or a greenfield redesign.
2. **Gate 2 — Walk live flows before speculating from code.** Exercise each flow end-to-end on the running product using the closest available driver: repo-local `verify-<app>` harness first, then host drivers (browser automation for web, simulator/device driver for mobile, desktop UI automation for native apps, PTY for CLI/TUI). Inspect source code *after* observing runtime behavior to confirm causes. Classify every finding by exact evidence tier:
   - `observed-live`: triggered and observed on the running product (capture, AX/DOM snapshot, log, or transcript).
   - `code-inferred`: inferred from reading source because live execution was unavailable; state the blocker explicitly.
   - `unreached`: flow or state could not be entered (auth wall, missing seed data, destructive live dependency); list why.
3. **Gate 3 — Synthesize 3–6 user-felt problem themes.** Cluster step-level friction into numbered themes (`T1`, `T2`, ...) ranked by user harm (blocked task or data loss > broken recovery or misleading state > high-friction detour or lost context > label or layout friction). Separate blocking functional bugs from UX friction themes instead of dumping a flat micro-bug list. Each theme includes:
   - `ID` and 1-sentence **user-felt problem** (plain user terms, no implementation jargon)
   - **Flow & step(s)** affected
   - **Evidence tier** + exact pointer (capture/AX/DOM/log path and root-cause `file:line`)
   - **1-line directional hypothesis** (what changes for the user, not a code diff)
4. **Gate 4 — Mandatory user agreement gate (HARD STOP).** Present the Theme & Decision Table and stop for the user's decision per theme (`approve`, `re-scope`, `defer`, or `reject`; use a structured choice prompt when the host supports it). Implement only `approve` (and confirmed `re-scope`) themes. If zero themes are approved, stop cleanly with zero product edits.
5. **Gate 5 — Theme-traced implementation and same-flow re-verification.** Map every edited file and change back to an approved theme ID; reject unapproved drive-by edits. Apply sibling domain skills where relevant (`interface-first-design` for visible controls and states, `apple-app-design-audit` for native HIG components, `korean-product-writing` for Korean microcopy). Re-walk the exact same flow steps (including error and recovery branches) and report `Before -> After` per approved theme using `verified-live`, `verified-test`, or `not measured` (a static screenshot alone never proves interactive navigation, saving, or recovery).

See [references/examples.md](references/examples.md) for a worked end-to-end example, decision table format, and failure counterexamples.
